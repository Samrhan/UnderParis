"""Surface terrain: IGN RGE ALTI DEM of the project footprint.

Build (replayable, the raw files are cached):

    uv run python -m pipeline.adapters.terrain            # 10 m step (default)
    uv run python -m pipeline.adapters.terrain --step 25   # lighter variant

Query:

    from pipeline.adapters.terrain import altitude
    z = altitude(x, y)          # Lambert-93 (EPSG:2154), metres NGF-IGN69

Source: WMS-Raster service of the Géoplateforme (no key), layer
ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES (DEM RGE ALTI, Licence Ouverte Etalab),
requested in Lambert-93 at a 5 m step, as uncompressed float32 GeoTIFF.
The service resamples the 1 m pyramid; we then aggregate by block
mean (2 x 2 for 10 m, 5 x 5 for 25 m), which limits the aliasing caused by
openings, platform walls and cuttings. The written altitudes are rounded to
1/64 of a metre (error of at most 0.8 cm, far below the accuracy of the
product): the compressed file is half the size.

The RGE ALTI source mask (WFS, layer ...QUALITY:source_fra) is
downloaded too: it gives, by zone, the origin of the measurement and the accuracy
announced by IGN. It is rasterised on the same grid (mnt_source.tif).

Outliers: the product's nodata (-99999), non-finite values and
those outside [ALT_MIN, ALT_MAX] are counted then replaced by NaN.
Nothing is filled by interpolation: a hole stays a hole.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.transform import from_origin

from pipeline.adapters.download import INTERIM, ROOT, RAW, sha256_file, download

SOURCE_ID = "ign_alti"
WMS = "https://data.geopf.fr/wms-r/wms"
LAYER_DEM = "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES"
WFS = "https://data.geopf.fr/wfs/ows"
LAYER_SOURCE = "ELEVATIONGRIDCOVERAGE.HIGHRES.QUALITY:source_fra"
API_ALTI = "https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json"
RESOURCE_API = "ign_rge_alti_wld"
N_CHECK = 200       # control points requested from the altimetry API (one query)

FOOTPRINT_GEO = (2.17, 48.74, 2.57, 48.96)  # lon min, lat min, lon max, lat max
ROUNDING_FOOTPRINT = 100  # m: the Lambert-93 footprint is rounded outwards
RAW_STEP = 5           # m: step requested from the WMS
STEP_DEFAULT = 10        # m: step of mnt.tif
TILE_PX = 2000        # pixels per tile side (service maximum: 5010)
DELAY = 1.5            # s between two queries
QUANTUM = 1 / 64      # m: rounding of the mnt.tif altitudes (1.6 cm), for compression
NODATA_IGN = -99999.0
ALT_MIN, ALT_MAX = -5.0, 300.0  # plausible range in Île-de-France (m NGF)

FOLDER = INTERIM / "terrain"
DEM = FOLDER / "dem.tif"
DEM_SOURCE = FOLDER / "dem_source.tif"
DEM_META = FOLDER / "dem_meta.json"
REGISTRY = INTERIM / "sources" / "relief.yaml"

# Announced altimetric accuracy (RMSE), in metres, by source mask code.
# Upper bound of the class published by IGN in the source_fra layer; see
# also annex A of the RGE ALTI 2.0 content description.
EMQ_BY_CODE = {1: 0.3, 2: 0.5, 3: 0.5, 4: 0.7, 5: 0.7, 6: 7.0, 7: 7.0, 8: 8.0}

_TO_L93 = Transformer.from_crs(4326, 2154, always_xy=True)


# --------------------------------------------------------------------------
# Footprint and tiles
# --------------------------------------------------------------------------
def footprint_l93() -> tuple[int, int, int, int]:
    """Lambert-93 rectangle bounding the geographic footprint, rounded outwards."""
    lon0, lat0, lon1, lat1 = FOOTPRINT_GEO
    # Edge walked point by point: parallels are arcs in Lambert-93.
    t = np.linspace(0.0, 1.0, 201)
    lon = np.concatenate([lon0 + (lon1 - lon0) * t, lon0 + (lon1 - lon0) * t,
                          np.full_like(t, lon0), np.full_like(t, lon1)])
    lat = np.concatenate([np.full_like(t, lat0), np.full_like(t, lat1),
                          lat0 + (lat1 - lat0) * t, lat0 + (lat1 - lat0) * t])
    x, y = _TO_L93.transform(lon, lat)
    a = ROUNDING_FOOTPRINT
    return (int(math.floor(x.min() / a) * a), int(math.floor(y.min() / a) * a),
            int(math.ceil(x.max() / a) * a), int(math.ceil(y.max() / a) * a))


def tiles(footprint: tuple[int, int, int, int]) -> list[tuple[int, int, int, int]]:
    """Splits the footprint into tiles (x0, y0, x1, y1) of at most TILE_PX pixels per side."""
    x0, y0, x1, y1 = footprint
    elevation = TILE_PX * RAW_STEP
    return [(tx, ty, min(tx + elevation, x1), min(ty + elevation, y1))
            for ty in range(y0, y1, elevation) for tx in range(x0, x1, elevation)]


def name_tile(t: tuple[int, int, int, int]) -> str:
    return f"rgealti_mnt_wms_{RAW_STEP}m_{t[0]}_{t[1]}_{t[2]}_{t[3]}.tif"


def download_tile(t: tuple[int, int, int, int]) -> Path:
    x0, y0, x1, y1 = t
    params = {
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap",
        "LAYERS": LAYER_DEM, "STYLES": "", "CRS": "EPSG:2154",
        "BBOX": f"{x0},{y0},{x1},{y1}",
        "WIDTH": (x1 - x0) // RAW_STEP, "HEIGHT": (y1 - y0) // RAW_STEP,
        "FORMAT": "image/geotiff",
    }
    path = download(WMS, SOURCE_ID, name_tile(t), params=params, delay=DELAY, timeout=300)
    with open(path, "rb") as f:
        signature = f.read(4)
    if signature not in (b"II*\x00", b"MM\x00*"):
        # Error response from the service (XML): set aside from the cache without destroying it.
        for suffix in ("", ".sha256", ".meta.json"):
            p = path.with_name(path.name + suffix)
            if p.exists():
                p.rename(p.with_name(p.name + ".erreur"))
        raise RuntimeError(f"non-TIFF WMS response for tile {t} (see {path.name}.erreur)")
    return path


def download_mask_source(footprint: tuple[int, int, int, int]) -> Path:
    x0, y0, x1, y1 = footprint
    params = {
        "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
        "TYPENAMES": LAYER_SOURCE, "SRSNAME": "EPSG:2154",
        "BBOX": f"{x0},{y0},{x1},{y1},EPSG:2154",
        "OUTPUTFORMAT": "application/json", "COUNT": 5000, "SORTBY": "code",
    }
    display_name = f"rgealti_source_fra_{x0}_{y0}_{x1}_{y1}.geojson"
    path = download(WFS, SOURCE_ID, display_name, params=params, delay=DELAY, timeout=300)
    d = json.loads(path.read_text())
    if d.get("numberReturned") != d.get("numberMatched"):
        raise RuntimeError(f"incomplete source mask: {d.get('numberReturned')} objects out of "
                           f"{d.get('numberMatched')} (pagination to be added)")
    return path


def download_check_api() -> Path:
    """Altitudes of N_CHECK randomly drawn points (fixed seed) from the altimetry API."""
    lon0, lat0, lon1, lat1 = FOOTPRINT_GEO
    rng = np.random.default_rng(2154)
    lon = np.round(rng.uniform(lon0, lon1, N_CHECK), 6)
    lat = np.round(rng.uniform(lat0, lat1, N_CHECK), 6)
    params = {"lon": "|".join(f"{v:.6f}" for v in lon), "lat": "|".join(f"{v:.6f}" for v in lat),
              "resource": RESOURCE_API, "delimiter": "|", "zonly": "false"}
    return download(API_ALTI, SOURCE_ID, f"controle_api_altimetrie_{N_CHECK}pts.json",
                       params=params, delay=DELAY, timeout=120)


def compare_api(path: Path) -> dict:
    """Deviations between mnt.tif (interpolated) and the altimetry API at the control points."""
    pts = json.loads(path.read_text())["elevations"]
    lon = np.array([p["lon"] for p in pts])
    lat = np.array([p["lat"] for p in pts])
    z_api = np.array([p["z"] for p in pts], dtype=np.float64)
    z_api[z_api <= NODATA_IGN + 1] = np.nan
    d = altitude_lonlat(lon, lat) - z_api
    ok = np.isfinite(d)
    a = np.abs(d[ok])
    return {"points": int(len(pts)), "points_compared": int(ok.sum()),
            "mean_deviation_m": round(float(d[ok].mean()), 3),
            "deviation_median_abs_m": round(float(np.median(a)), 3),
            "emq_m": round(float(np.sqrt((d[ok] ** 2).mean())), 3),
            "p90_abs_m": round(float(np.percentile(a, 90)), 3),
            "max_abs_m": round(float(a.max()), 3),
            "part_under_1m": round(float((a < 1).mean()), 3)}


# --------------------------------------------------------------------------
# Assemblage
# --------------------------------------------------------------------------
def assemble(footprint, paths: dict) -> tuple[np.ndarray, dict]:
    """Mosaic at the raw step (float32, NaN for discarded values) and count of anomalies."""
    x0, y0, x1, y1 = footprint
    l, h = (x1 - x0) // RAW_STEP, (y1 - y0) // RAW_STEP
    mosaic = np.full((h, l), np.nan, dtype=np.float32)
    anomalies = {"nodata_-99999": 0, "non_finished": 0, "outside_range": 0, "tiles": {}}
    for t, path in paths.items():
        tx0, ty0, tx1, ty1 = t
        with rasterio.open(path) as ds:
            a = ds.read(1).astype(np.float32)
            g = ds.transform
            expected = ((ty1 - ty0) // RAW_STEP, (tx1 - tx0) // RAW_STEP)
            if a.shape != expected or abs(g.a - RAW_STEP) > 1e-6 or abs(g.e + RAW_STEP) > 1e-6 \
                    or abs(g.c - tx0) > 1e-3 or abs(g.f - ty1) > 1e-3:
                raise RuntimeError(f"unexpected georeferencing for {path.name}: {a.shape}, {g}")
        nodata = a == NODATA_IGN
        non_finished = ~np.isfinite(a)
        outside = ~nodata & ~non_finished & ((a < ALT_MIN) | (a > ALT_MAX))
        n = (int(nodata.sum()), int(non_finished.sum()), int(outside.sum()))
        anomalies["nodata_-99999"] += n[0]
        anomalies["non_finished"] += n[1]
        anomalies["outside_range"] += n[2]
        if any(n):
            anomalies["tiles"][path.name] = {"nodata_-99999": n[0], "non_finished": n[1],
                                                "outside_range": n[2]}
        a[nodata | non_finished | outside] = np.nan
        c0, r0 = (tx0 - x0) // RAW_STEP, (y1 - ty1) // RAW_STEP
        mosaic[r0:r0 + a.shape[0], c0:c0 + a.shape[1]] = a
    return mosaic, anomalies


def aggregate(a: np.ndarray, factor: int) -> np.ndarray:
    """Block mean factor x factor. NaN only if the whole block is NaN."""
    h, l = a.shape
    blocks = a.reshape(h // factor, factor, l // factor, factor)
    valid = np.isfinite(blocks)
    n = valid.sum(axis=(1, 3))
    sum_ = np.where(valid, blocks, 0).sum(axis=(1, 3), dtype=np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(n > 0, sum_ / n, np.nan)
    return (np.round(mean / QUANTUM) * QUANTUM).astype(np.float32)


def rasterize_source(geojson: Path, footprint, step: int) -> tuple[np.ndarray, dict]:
    """Source mask codes on the DEM grid (0: not filled in) and legend."""
    from rasterio import features
    from shapely.geometry import shape

    x0, y0, x1, y1 = footprint
    d = json.loads(geojson.read_text())
    legend: dict[int, dict] = {}
    shapes = []
    # Order: from least to most accurate, so that an overlap keeps the best.
    objects = sorted(d["features"], key=lambda f: -int(f["properties"]["code"]))
    for f in objects:
        p = f["properties"]
        code = int(p["code"])
        legend[code] = {"origin": p.get("origin"), "resolution": p.get("resolution"),
                         "precision": p.get("precision")}
        shapes.append((shape(f["geometry"]), code))
    grid = features.rasterize(
        shapes, out_shape=((y1 - y0) // step, (x1 - x0) // step),
        transform=from_origin(x0, y1, step, step), fill=0, dtype="uint8")
    return grid, legend


def write_tif(path: Path, a: np.ndarray, footprint, step: int, nodata, tags: dict) -> None:
    x0, _, _, y1 = footprint
    profile = {
        "driver": "GTiff", "height": a.shape[0], "width": a.shape[1], "count": 1,
        "dtype": a.dtype.name, "crs": "EPSG:2154", "transform": from_origin(x0, y1, step, step),
        "nodata": nodata, "compress": "deflate", "zlevel": 9, "tiled": True,
        "blockxsize": 256, "blockysize": 256,
    }
    if a.dtype.kind == "f":
        profile["predictor"] = 3
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    with rasterio.open(tmp, "w", **profile) as ds:
        ds.write(a, 1)
        ds.update_tags(**tags)
    tmp.replace(path)


def hash_batch(folder: Path, names: list[str]) -> tuple[Path, str]:
    """Writes SHA256SUMS (`shasum -c` format) for the raw files of the batch; returns its hash."""
    lines = [folder.joinpath(n + ".sha256").read_text().strip() for n in sorted(names)]
    sums = folder / "SHA256SUMS"
    sums.write_text("\n".join(lines) + "\n")
    return sums, hashlib.sha256(sums.read_bytes()).hexdigest()


def build(step: int = STEP_DEFAULT) -> dict:
    if step % RAW_STEP:
        raise ValueError(f"the step must be a multiple of {RAW_STEP} m")
    footprint = footprint_l93()
    x0, y0, x1, y1 = footprint
    if (x1 - x0) % step or (y1 - y0) % step:
        raise ValueError(f"the footprint {footprint} is not divisible by a step of {step} m")
    print(f"Lambert-93 footprint: {footprint} ({(x1 - x0) / 1000:g} km x {(y1 - y0) / 1000:g} km)")

    paths = {}
    for i, t in enumerate(tiles(footprint), 1):
        paths[t] = download_tile(t)
        print(f"  tuile {i} : {paths[t].name}")
    mask = download_mask_source(footprint)
    check = download_check_api()

    raw, anomalies = assemble(footprint, paths)
    dem = aggregate(raw, step // RAW_STEP)
    source, legend = rasterize_source(mask, footprint, step)

    metas = [json.loads(p.with_name(p.name + ".meta.json").read_text()) for p in paths.values()]
    date = min(m["date_download"] for m in metas)[:10]
    raw_names = [p.name for p in paths.values()] + [mask.name, check.name]
    sums, sha_batch = hash_batch(RAW / SOURCE_ID, raw_names)

    tags = {
        "source": f"IGN RGE ALTI (DEM), WMS-Raster Géoplateforme, layer {LAYER_DEM}",
        "license": "Licence Ouverte / Open Licence Etalab",
        "unit": "m", "systeme_altimetrique": "NGF-IGN69",
        "step_m": str(step), "raw_step_m": str(RAW_STEP),
        "method": f"block mean {step // RAW_STEP} x {step // RAW_STEP} of the raw step, "
                   f"rounded to 1/{round(1 / QUANTUM)} m",
        "date_download": date,
    }
    write_tif(DEM, dem, footprint, step, float("nan"), tags)
    write_tif(DEM_SOURCE, source, footprint, step, 0,
               {"source": f"IGN, RGE ALTI source mask, WFS {LAYER_SOURCE}",
                "legend": json.dumps(legend, ensure_ascii=False)})
    _load.cache_clear()

    finished = np.isfinite(dem)
    total = source.size
    parts = {}
    for code in sorted(int(c) for c in np.unique(source)):
        n = int((source == code).sum())
        parts[str(code)] = {"part_footprint": round(n / total, 4),
                            **legend.get(code, {"origin": "not filled in"})}
    paris = _window(footprint, step, *box_l93(PARIS_BBOX_GEO))
    parts_paris = {str(int(c)): round(float((source[paris] == c).mean()), 4)
                   for c in np.unique(source[paris])}
    # Isolated cells: deviation from the median of the 3 x 3 neighbours. Reported, never corrected
    # (real cuttings and openings mix there with a few artefacts of the product).
    from scipy import ndimage
    deviation = np.abs(dem - ndimage.median_filter(dem, size=3, mode="nearest"))
    isolated = {f"plus_of_{s}_m": int((deviation > s).sum()) for s in (3, 5, 10)}
    worst = np.argsort(deviation, axis=None)[::-1][:10]
    isolated["ten_plus_strong"] = [
        {"x": x0 + (int(c) + 0.5) * step, "y": y1 - (int(r) + 0.5) * step,
         "z": round(float(dem[r, c]), 2), "deviation_m": round(float(deviation[r, c]), 2)}
        for r, c in zip(*np.unravel_index(worst, dem.shape))]
    imin = np.unravel_index(np.nanargmin(dem), dem.shape)
    imax = np.unravel_index(np.nanargmax(dem), dem.shape)
    stats = {
        "file": str(DEM.relative_to(ROOT)), "sha256": sha256_file(DEM),
        "crs": "EPSG:2154", "step_m": step, "raw_step_m": RAW_STEP,
        "footprint_l93": list(footprint), "footprint_geo": list(FOOTPRINT_GEO),
        "width_px": int(dem.shape[1]), "height_px": int(dem.shape[0]),
        "z_min": round(float(np.nanmin(dem)), 2), "z_max": round(float(np.nanmax(dem)), 2),
        "z_min_xy": [x0 + (imin[1] + 0.5) * step, y1 - (imin[0] + 0.5) * step],
        "z_max_xy": [x0 + (imax[1] + 0.5) * step, y1 - (imax[0] + 0.5) * step],
        "z_mean": round(float(np.nanmean(dem)), 2),
        "z_median": round(float(np.nanmedian(dem)), 2),
        "nan_px": int((~finished).sum()), "nan_px_paris": int((~finished[paris]).sum()),
        "raw_z_min": round(float(np.nanmin(raw)), 2),
        "raw_z_max": round(float(np.nanmax(raw)), 2),
        "raw_anomalies_px": anomalies,
        "isolated_cells_median_deviation_3x3": isolated,
        "check_api_altimetry": compare_api(check),
        "source_by_code": parts, "source_by_code_bbox_paris": parts_paris,
        "raw": {"folder": str((RAW / SOURCE_ID).relative_to(ROOT)), "files": sorted(raw_names),
                  "sha256sums": str(sums.relative_to(ROOT)), "batch_sha256": sha_batch},
        "date_download": date,
        "size_bytes": DEM.stat().st_size,
    }
    DEM_META.write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n")
    write_registry(stats, mask)
    return stats


def write_registry(stats: dict, mask: Path) -> None:
    import yaml

    x0, y0, x1, y1 = stats["footprint_l93"]
    records = [
        {
            "id": "ign_rge_alti_wms",
            "title": "IGN, RGE ALTI (digital elevation model), WMS-Raster service of the Géoplateforme",
            "url": f"{WMS}?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={LAYER_DEM}"
                   f"&CRS=EPSG:2154&BBOX={x0},{y0},{x1},{y1}&FORMAT=image/geotiff",
            "format": f"GeoTIFF float32, EPSG:2154, pas de {RAW_STEP} m, "
                      f"{sum(n.endswith('.tif') for n in stats['raw']['files'])} tuiles",
            "license": "Licence Ouverte / Open Licence Etalab (attribution: IGN, RGE ALTI)",
            "republishable": "yes",
            "date": stats["date_download"],
            "sha256": stats["raw"]["batch_sha256"],
            "access": "ok",
            "file": stats["raw"]["sha256sums"],
            "note": (
                "No key. The sha256 field is the hash of SHA256SUMS, which lists the hash of "
                "each raw file of data/raw/ign_alti/ (tiles, source mask, points of the "
                "altimetry API check). Derived product: "
                f"{stats['file']} (pas de {stats['step_m']} m, sha256 {stats['sha256']}). "
                "NGF-IGN69 ground altitudes (DEM); water bodies are modelled at the surface of "
                "the water, bridges are open. Altimetric accuracy announced by IGN (RMSE): "
                "0.2 m checked in LiDAR areas (published class « Emq < 30 cm »), 0.5 to 0.7 m with "
                "image correlation, 2 to 8 m where BD ALTI 25 m is incorporated; planimetric "
                "accuracy 0.6 m in LiDAR areas. Product updates stopped in 2024. "
                "Metadata: https://data.geopf.fr/csw?REQUEST=GetRecordById&SERVICE=CSW"
                "&VERSION=2.0.2&elementSetName=full&ID=IGNF_RGE-ALTI; content description: "
                "https://data.geopf.fr/annexes/ressources/documentation/DC_RGEALTI_2-0.pdf"
            ),
        },
        {
            "id": "ign_rge_alti_masque_source",
            "title": "IGN, RGE ALTI source mask (origin and accuracy by zone), WFS Géoplateforme",
            "url": f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES={LAYER_SOURCE}"
                   f"&SRSNAME=EPSG:2154&BBOX={x0},{y0},{x1},{y1},EPSG:2154&OUTPUTFORMAT=application/json",
            "format": "GeoJSON, EPSG:2154",
            "license": "Licence Ouverte / Open Licence Etalab (attribution: IGN, RGE ALTI)",
            "republishable": "yes",
            "date": stats["date_download"],
            "sha256": sha256_file(mask),
            "access": "ok",
            "file": str(mask.relative_to(ROOT)),
            "note": "No key. Rasterised into data/interim/relief/mnt_source.tif (codes 1 to 8, 0: not "
                    "filled in). Used to give an uncertainty to the terrain: see emq_annoncee().",
        },
    ]
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(
        "# Batch « relief »: records to merge into SOURCES.yaml.\n"
        "# Written by pipeline/adapters/relief.py; do not modify by hand.\n"
        + yaml.safe_dump({"sources": records}, allow_unicode=True, sort_keys=False, width=100))


# --------------------------------------------------------------------------
# Interrogation
# --------------------------------------------------------------------------
PARIS_BBOX_GEO = (2.2242, 48.8156, 2.4698, 48.9022)  # rectangle bounding Paris and its two woods


def box_l93(bbox_geo) -> tuple[float, float, float, float]:
    """Lambert-93 rectangle inscribed in a geographic rectangle (innermost corners)."""
    lon0, lat0, lon1, lat1 = bbox_geo
    xs, ys = _TO_L93.transform([lon0, lon0, lon1, lon1], [lat0, lat1, lat0, lat1])
    return max(xs[0], xs[1]), max(ys[0], ys[2]), min(xs[2], xs[3]), min(ys[1], ys[3])


def _window(footprint, step, xa, ya, xb, yb) -> tuple[slice, slice]:
    x0, _, _, y1 = footprint
    return (slice(int(math.ceil((y1 - yb) / step)), int(math.floor((y1 - ya) / step))),
            slice(int(math.ceil((xa - x0) / step)), int(math.floor((xb - x0) / step))))


def _load_key(path: Path) -> tuple[str, int, int]:
    s = path.stat()
    return str(path), s.st_mtime_ns, s.st_size


@lru_cache(maxsize=4)
def _load(key: tuple[str, int, int]):
    with rasterio.open(key[0]) as ds:
        a = ds.read(1)
        g = ds.transform
        if g.b or g.d or abs(g.a + g.e) > 1e-9:
            raise ValueError(f"non-square or rotated grid: {key[0]}")
        if ds.nodata is not None and not np.isnan(ds.nodata) and a.dtype.kind == "f":
            a = np.where(a == ds.nodata, np.nan, a)
        return a, g.c, g.f, g.a


def altitude(x, y, path: Path | str | None = None):
    """Ground altitude (m NGF-IGN69) at the Lambert-93 points (x, y), by bilinear interpolation.

    x and y: scalars or numpy arrays of compatible shapes (numpy broadcasting).
    Returns a float64 array of the broadcast shape (a numpy scalar for two scalars).
    NaN outside the file footprint, for a NaN coordinate, and where one of the cells
    carrying a non-zero weight has no data.

    Values are carried by the cell centres; in the border half-cell,
    the value of the edge cell is extended (no slope extrapolation).
    """
    a, x0, y1, step = _load(_load_key(Path(path) if path else DEM))
    h, l = a.shape
    x, y = np.broadcast_arrays(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
    with np.errstate(invalid="ignore"):
        inside = (x >= x0) & (x <= x0 + l * step) & (y <= y1) & (y >= y1 - h * step)
    # Position in cell-centre indices (column towards the east, row towards the south).
    c = np.clip(np.where(inside, (x - x0) / step - 0.5, 0.0), 0.0, l - 1.0)
    r = np.clip(np.where(inside, (y1 - y) / step - 0.5, 0.0), 0.0, h - 1.0)
    c0 = np.minimum(np.floor(c).astype(np.intp), max(l - 2, 0))
    r0 = np.minimum(np.floor(r).astype(np.intp), max(h - 2, 0))
    c1, r1 = np.minimum(c0 + 1, l - 1), np.minimum(r0 + 1, h - 1)
    fc, fr = c - c0, r - r0
    z = np.zeros(x.shape, dtype=np.float64)
    for rr, cc, w in ((r0, c0, (1 - fr) * (1 - fc)), (r0, c1, (1 - fr) * fc),
                      (r1, c0, fr * (1 - fc)), (r1, c1, fr * fc)):
        v = a[rr, cc].astype(np.float64)
        # A cell with zero weight does not count, even if it has no data.
        z += np.where(w > 0, v * w, 0.0)
    z = np.where(inside, z, np.nan)
    return z[()]


def altitude_lonlat(lon, lat, path: Path | str | None = None):
    """Like altitude(), for WGS 84 geographic coordinates (degrees)."""
    x, y = _TO_L93.transform(np.asarray(lon, dtype=np.float64), np.asarray(lat, dtype=np.float64))
    return altitude(x, y, path)


def code_source(x, y):
    """RGE ALTI source mask code at the point (nearest cell). 0: unknown or outside the footprint."""
    a, x0, y1, step = _load(_load_key(DEM_SOURCE))
    h, l = a.shape
    x, y = np.broadcast_arrays(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
    with np.errstate(invalid="ignore"):
        inside = (x >= x0) & (x < x0 + l * step) & (y <= y1) & (y > y1 - h * step)
    c = np.where(inside, np.floor((x - x0) / step), 0).astype(np.intp)
    r = np.where(inside, np.floor((y1 - y) / step), 0).astype(np.intp)
    return np.where(inside, a[r, c], 0).astype(np.uint8)[()]


def emq_announced(x, y):
    """Altimetric accuracy announced by IGN (RMSE, m) at the point; NaN if unknown.

    This is the accuracy of the product on open ground, not that of the aggregated cell:
    in rough terrain (embankments, platforms, openings), the deviation within a 10 m
    cell can exceed several metres.
    """
    code = np.asarray(code_source(x, y))
    emq = np.full(code.shape, np.nan)
    for k, v in EMQ_BY_CODE.items():
        emq[code == k] = v
    return emq[()]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--step", type=int, default=STEP_DEFAULT, help="grid step in metres (default: 10)")
    args = p.parse_args()
    stats = build(args.step)
    print(json.dumps({k: stats[k] for k in (
        "file", "step_m", "width_px", "height_px", "z_min", "z_max", "nan_px",
        "nan_px_paris", "raw_anomalies_px", "check_api_altimetry", "size_bytes", "sha256")},
        indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
