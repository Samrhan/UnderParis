"""Export of the canonical model to the map: static files in viewer/public/data/.

    uv run python -m pipeline.export.tiles [--republiable-seulement] [--step-terrain 100]

No tile server: the browser loads directly
  manifeste.json            volumes per layer, lines and colours, sources, footprint, terrain (meta)
  couches/<couche>.json     one file per schema layer (empty list if the layer does not exist yet);
                            null keys omitted, values common to the whole layer grouped in `common`
  graphe.json               rail and pedestrian graphs (track plan, routes)
  stations.json             index of the stations and of the pilot hub
  poles.json                large hubs whose interiors are modelled
  relief.bin                regular lon/lat grid, little-endian Int16, NGF decimetres
  eau.geojson               water bodies (offline base map)

Coordinates: WGS84 (lon, lat) + z in NGF metres + ground altitude at each vertex.
The canonical model is re-read on each run; data/canonical/ is never modified.
Every feature keeps `rep` (republishable): false if the source of its route is non-republishable or unknown, or if one
of its sources is a private reading (D-016).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
import yaml
from pyproj import Transformer

from pipeline import schema
from pipeline.export import contributed_accesses

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data/canonical"
OUTPUT = ROOT / "viewer/public/data"
DEM = ROOT / "data/interim/terrain/dem.tif"
WATER = ROOT / "data/interim/osm/water.parquet"
GAUGES = ROOT / "data/interim/estimator/gauges.yaml"
JOIN = ROOT / "data/interim/station_join.parquet"

TO_WGS = Transformer.from_crs(schema.EPSG, 4326, always_xy=True)
TO_L93 = Transformer.from_crs(4326, schema.EPSG, always_xy=True)

# Colours from the line colour chart (IDFM / RATP). A line missing from the table gets grey.
COLORS = {
    "M1": "#FFCD00", "M2": "#003CA6", "M3": "#837902", "M3bis": "#6EC4E8", "M4": "#CF009E",
    "M5": "#FF7E2E", "M6": "#6ECA97", "M7": "#FA9ABA", "M7bis": "#6ECA97", "M8": "#E19BDF",
    "M9": "#B6BD00", "M10": "#C9910D", "M11": "#704B1C", "M12": "#007852", "M13": "#6EC4E8",
    "M14": "#62259D", "RER A": "#E3051C", "RER B": "#5291CE", "RER C": "#FFCE00",
    "RER D": "#00814F", "RER E": "#C04191",
}
# Default cross-section when width or height is missing (display values, not measurements).
SECTION_DEFAULT = {
    "track": (3.5, 5.0), "tunnel": (2.0, 2.5), "corridor": (3.0, 2.6), "stair": (2.0, 2.6),
    "escalator": (1.5, 2.6), "elevator": (2.0, 2.6), "platform": (4.0, 1.0),
    "hall": (None, 4.0), "zone": (None, 3.0), "access": (3.0, None), "switch": (None, None),
}


_MISSING = object()


def _txt(v):
    """Clean string or None (NaN, None, empty string)."""
    if v is None:
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    if v is pd.NA:
        return None
    s = str(v).strip()
    return s or None


def _num(v, nd=2):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if not math.isfinite(f) else round(f, nd)


_SUFFIX = re.compile(r"_(?:metro_de_paris|metro|rer|train|line|surface_banlieue|\d+(?:bis|b)?(?:_\d+)*|[a-e])$")
_KNOWN: set | None = None


def _station(sid):
    """Graph station identifier for an identifier taken from an OSM feature name (« Châtelet (Métro 1) » ->
    chatelet_metro_1 -> chatelet): mode and line suffixes are removed as long as the remainder is a known station."""
    global _KNOWN
    sid = _txt(sid)
    if not sid:
        return sid
    if _KNOWN is None:
        _KNOWN = set()
        for f, col in ((ROOT / "data/interim/model/rail_stations.parquet", "station_id"), (JOIN, "station_id")):
            if f.exists():
                _KNOWN |= {v for v in pd.read_parquet(f)[col].dropna().astype(str)}
    if sid in _KNOWN or not _KNOWN:
        return sid
    b = sid
    while True:
        b2 = _SUFFIX.sub("", b)
        if b2 == b:
            return sid
        if b2 in _KNOWN:
            return b2
        b = b2


def _pretty(slug: str) -> str:
    return " ".join(m.capitalize() if len(m) > 2 else m for m in slug.split("_"))


def _key_sorting(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def _key_line(l: str):
    m = re.match(r"^(M|RER )(\d+|[A-Z])(bis)?$", l)
    if not m:
        return (9, 0, l)
    n = m.group(2)
    return (0 if m.group(1) == "M" else 1, int(n) if n.isdigit() else ord(n), 1 if m.group(3) else 0)


class Ground:
    """Ground altitude (Lambert-93 DEM) by bilinear interpolation."""

    def __init__(self, path: Path):
        self.ok = path.exists()
        if not self.ok:
            return
        with rasterio.open(path) as r:
            self.a = r.read(1).astype("float64")
            if r.nodata is not None and not (isinstance(r.nodata, float) and math.isnan(r.nodata)):
                self.a[self.a == r.nodata] = np.nan
            self.t = r.transform
            self.bounds = r.bounds
        self.h, self.w = self.a.shape

    def z(self, x, y):
        x = np.asarray(x, dtype="float64"); y = np.asarray(y, dtype="float64")
        if not self.ok:
            return np.full(x.shape, np.nan)
        c = (x - self.t.c) / self.t.a - 0.5
        l = (y - self.t.f) / self.t.e - 0.5
        outside = (c < -0.5) | (l < -0.5) | (c > self.w - 0.5) | (l > self.h - 0.5)
        c = np.clip(c, 0, self.w - 1); l = np.clip(l, 0, self.h - 1)
        c0 = np.floor(c).astype(int); l0 = np.floor(l).astype(int)
        c1 = np.minimum(c0 + 1, self.w - 1); l1 = np.minimum(l0 + 1, self.h - 1)
        fc = c - c0; fl = l - l0
        v = (self.a[l0, c0] * (1 - fc) * (1 - fl) + self.a[l0, c1] * fc * (1 - fl)
             + self.a[l1, c0] * (1 - fc) * fl + self.a[l1, c1] * fc * fl)
        v = np.where(outside, np.nan, v)
        return v


class Dict:
    """Encoding dictionary: string -> index."""

    def __init__(self):
        self.list: list[str] = []
        self.idx: dict[str, int] = {}

    def __call__(self, v) -> int:
        s = _txt(v) or ""
        i = self.idx.get(s)
        if i is None:
            i = self.idx[s] = len(self.list)
            self.list.append(s)
        return i


def _read(display_name: str, geo=False):
    f = CANON / display_name
    if not f.exists():
        return None
    try:
        return gpd.read_parquet(f) if geo else pd.read_parquet(f)
    except Exception as e:  # file being rewritten by another task
        print(f"  ! {display_name} unreadable ({type(e).__name__}): ignored")
        return None


def _sources() -> dict:
    """Register: id -> {title, license, rep}. Source: the canonical data, otherwise SOURCES.yaml."""
    s = _read("sources.parquet")
    lines = []
    if s is not None and len(s):
        lines = s.to_dict("records")
    elif (ROOT / "SOURCES.yaml").exists():
        lines = yaml.safe_load((ROOT / "SOURCES.yaml").read_text()).get("sources") or []
    # sources declared by the apports_acces batch (open datasets submitted by the user, missing from SOURCES.yaml)
    known = {_txt(r.get("id")) for r in lines}
    lines = list(lines) + [r for r in contributed_accesses.sources_annexes() if r.get("id") not in known]
    out = {}
    for r in lines:
        i = _txt(r.get("id"))
        if not i:
            continue
        rep = (_txt(r.get("republishable")) or "").lower() in ("yes", "oui", "true", "1")
        out[i] = {"title": _txt(r.get("title")), "license": _txt(r.get("license")), "rep": rep}
    return out


PRIVATE = ("cartometro",)      # private readings (data/private): everything derived from them is non-republishable (instructions, section 2)


def _private_reading(source_id) -> bool:
    return any(j.strip().startswith(PRIVATE) for j in re.split(r"[+;,]", _txt(source_id) or ""))


def object_republishable(source_id, assumed: bool, registry: dict, cache: dict) -> bool:
    """D-016 / D-018: the route of an ASSUMED feature is the project's own; its source attests only its existence and therefore
    does not make it non-republishable. Exception without appeal: the private reading (cartometro)."""
    if _private_reading(source_id):
        return False
    return (assumed == assumed and bool(assumed)) or _republishable(source_id, registry, cache)      # NaN = not assumed


def _republishable(source_id, registry: dict, cache: dict) -> bool:
    """True if all the cited sources (separated by + ; ,) are known and republishable.
    A short token ('osm', 'ign_rge_alti') designates the family of sources with the same prefix.
    Unknown source or unknown licence = non-republishable (rule of section 5)."""
    s = _txt(source_id)
    if s is None:
        return False
    if s in cache:
        return cache[s]
    ok = True
    for token in re.split(r"[+;,]", s):
        token = token.strip()
        if not token or token.startswith("regle:"):      # a project rule is not a third-party source
            continue
        if token in registry:
            ok &= registry[token]["rep"]
            continue
        family = [v["rep"] for k, v in registry.items() if k.startswith(token + "_")]
        ok &= bool(family) and all(family)
    cache[s] = ok
    return ok


def _compact(vals: list):
    """List per vertex -> scalar if uniform."""
    return vals[0] if all(v == vals[0] for v in vals) else vals


def _wgs(xy: np.ndarray):
    lon, lat = TO_WGS.transform(xy[:, 0], xy[:, 1])
    return np.round(lon, 7), np.round(lat, 7)


def _parts(geom):
    """Splits a geometry into simple parts: (kind, [xyz coordinate arrays])."""
    t = geom.geom_type
    if t == "Point":
        return [("Pt", [shapely.get_coordinates(geom, include_z=True)])]
    if t == "LineString":
        return [("L", [shapely.get_coordinates(geom, include_z=True)])]
    if t == "Polygon":
        rings = [geom.exterior, *geom.interiors]
        return [("P", [shapely.get_coordinates(a, include_z=True) for a in rings])]
    if t in ("MultiPoint", "MultiLineString", "MultiPolygon", "GeometryCollection"):
        out = []
        for g in geom.geoms:
            out += _parts(g)
        return out
    return []


def export_layers(f, z, registry, ground: Ground, republishable_only: bool):
    rules, sources_z, methods, anchors = Dict(), Dict(), Dict(), Dict()
    for m in schema.METHODS:
        methods(m)
    cache_rep: dict = {}
    # altitudes per object
    zpar: dict[str, pd.DataFrame] = {}
    if z is not None and len(z):
        z = z.sort_values(["feature_id", "vertex_idx"])
        cols = {c: z[c].to_numpy() for c in ["vertex_idx", "method", "sigma", "source_id", "rule", "anchor"] if c in z}
        ids = z["feature_id"].to_numpy()
        bounds = np.flatnonzero(np.r_[True, ids[1:] != ids[:-1], True])
        for a, b in zip(bounds[:-1], bounds[1:]):
            zpar[ids[a]] = (a, b)
    else:
        cols = {}

    def zcol(display_name, a, b):
        return cols[display_name][a:b] if display_name in cols else [None] * (b - a)

    by_layer: dict[str, list] = {c: [] for c in schema.LAYERS}
    discarded = Counter()
    stats_st: dict[str, dict] = {}
    all_zsol = []
    for r in f.itertuples(index=False):
        layer = _txt(getattr(r, "layer", None))
        typ = _txt(getattr(r, "type", None))
        geom = r.geometry
        if layer not in by_layer:
            discarded["couche_inconnue"] += 1
            continue
        if geom is None or geom.is_empty:
            discarded["geometrie_vide"] += 1
            continue
        src = _txt(getattr(r, "source_id", None))
        shape = _txt(getattr(r, "shape_source", None))
        if shape and typ == "access":
            src = f"{src}+{shape}" if src else shape      # position and existence: OSM; ground shape: Plan de voirie
        fid = str(r.id)
        # altitude: method, sigma, rule, source
        sl = zpar.get(fid)
        n_total = len(shapely.get_coordinates(geom))
        by_vertex = None
        if sl is not None:
            a, b = sl
            vi = cols["vertex_idx"][a:b]
            mask = vi >= 0
            if mask.sum() == n_total and n_total > 0:
                order = np.argsort(vi[mask], kind="stable")
                by_vertex = {k: np.asarray(zcol(k, a, b), dtype=object)[mask][order]
                              for k in ["method", "sigma", "source_id", "rule", "anchor"]}
            else:
                k0 = int(np.flatnonzero(~mask)[0]) if (~mask).any() else 0
                glob = {k: zcol(k, a, b)[k0] for k in ["method", "sigma", "source_id", "rule", "anchor"]}
        if sl is None:
            glob = {"method": getattr(r, "method", None), "sigma": getattr(r, "sigma", None),
                    "source_id": src, "rule": None, "anchor": None}
        # D-016: a feature is non-republishable if its ROUTE comes from a non-republishable or unknown source, or if one of
        # its sources (route or altitude) is a private reading. An altitude taken as a mere value from a cited document
        # (a fact, not a copy) is not enough: the document's licence remains displayed with the source.
        rep = object_republishable(src, bool(getattr(r, "assumed", False)), registry, cache_rep)
        if by_vertex is not None:
            for s in set(by_vertex["source_id"]):
                rep &= not _private_reading(s)
        elif _txt(glob["source_id"]):
            rep &= not _private_reading(glob["source_id"])
        if republishable_only and not rep:
            discarded["non_republishable"] += 1
            continue
        larg, top = _num(getattr(r, "width", None)), _num(getattr(r, "height", None))
        dl, dh = SECTION_DEFAULT.get(typ, (None, None))
        base = {
            "id": fid, "t": typ,
            "la": larg if larg is not None else dl, "ha": top if top is not None else dh,
            "nv": _num(getattr(r, "floor_level", None), 1), "st": _station(getattr(r, "station", None)),
            "li": _txt(getattr(r, "line", None)), "rv": _txt(getattr(r, "ref_track", None)),
            "en": _txt(getattr(r, "entity", None)), "src": src,
            "sup": 1 if bool(getattr(r, "assumed", False)) else 0,
            "aer": 1 if bool(getattr(r, "elevated", False)) else 0,
            "m": methods(getattr(r, "method", None) or (glob["method"] if by_vertex is None else None)),
            "s": _num(getattr(r, "sigma", None)), "cl": _txt(getattr(r, "category", None)),
            "display_name": _txt(getattr(r, "display_name", None)), "rep": 1 if rep else 0,
            # documented interchange (table data/interim/hubs/documented_connections.yaml): what the text says
            "doc": _txt(getattr(r, "doc_text", None)),
            # what comes from the text and what is assumed (documented halls and corridors)
            "dp": _txt(getattr(r, "doc_part", None)),
            # method label specific to the feature (e.g. floor written relative to the platform), instead of the generic label
            "ml": _txt(getattr(r, "method_caption", None)),
            # entrances enriched by the open contributions (pipeline.export.contributed_accesses): name and direction declared by IDFM,
            # source of these attributes, source and rule of the ground shape, mention of an added entrance
            "ni": _txt(getattr(r, "name_idfm", None)), "se": _txt(getattr(r, "sens_idfm", None)),
            "sa": _txt(getattr(r, "src_attributes", None)), "fs": shape if typ == "access" else None,
            "fr": _txt(getattr(r, "shape_rule", None)) if typ == "access" else None,
            "na": _txt(getattr(r, "note_access", None)),
        }
        if base["fs"]:
            base["la"] = None       # the shape is that of the footprint: no display width
        if (larg is None or top is None) and not base["fs"]:
            base["sd"] = 1  # default display cross-section (width or height missing from the canonical model)
        # compact files: null keys are omitted (the browser reads them back as null), `rep` is always written
        base = {k: v for k, v in base.items() if v is not None and not (k in ("sup", "aer") and v == 0)}
        offset = 0
        for k, (link_kind, rings) in enumerate(_parts(geom)):
            n_part = sum(len(a) for a in rings)
            coords = np.vstack(rings)
            if coords.shape[1] < 3 or not np.isfinite(coords).all():
                discarded["sans_altitude"] += 1
                offset += n_part
                continue
            lon, lat = _wgs(coords)
            zs = ground.z(coords[:, 0], coords[:, 1])
            o = dict(base)
            o["g"] = link_kind
            if k:
                o["pa"] = k
            flat_list, i0 = [], 0
            for a in rings:
                i1 = i0 + len(a)
                flat = np.column_stack([lon[i0:i1], lat[i0:i1], np.round(coords[i0:i1, 2], 2)]).ravel().tolist()
                flat_list.append(flat)
                i0 = i1
            o["c"] = flat_list if link_kind == "P" else flat_list[0]
            o["zs"] = _compact([None if not math.isfinite(v) else round(float(v), 1) for v in zs])
            if by_vertex is not None:
                sl_ = slice(offset, offset + n_part)
                o["sg"] = _compact([_num(v) for v in by_vertex["sigma"][sl_]])
                o["me"] = _compact([methods(v) for v in by_vertex["method"][sl_]])
                o["rg"] = _compact([rules(v) for v in by_vertex["rule"][sl_]])
                o["sz"] = _compact([sources_z(v) for v in by_vertex["source_id"][sl_]])
                an = [anchors(_txt(v)) if _txt(v) else -1 for v in by_vertex["anchor"][sl_]]
                if any(v >= 0 for v in an):
                    o["an"] = _compact(an)
            else:
                o["sg"] = _num(glob["sigma"])
                o["me"] = methods(glob["method"])
                o["rg"] = rules(glob["rule"])
                o["sz"] = sources_z(glob["source_id"])
                if _txt(glob.get("anchor")):
                    o["an"] = anchors(_txt(glob["anchor"]))
            offset += n_part
            by_layer[layer].append(o)
            all_zsol.append(zs[np.isfinite(zs)])
            st = base.get("st")
            if st:
                d = stats_st.setdefault(st, {"lon": [], "lat": [], "z": [], "zs": [], "lines": Counter(),
                                             "layers": Counter(), "types": Counter(), "qlon": [], "qlat": []})
                d["lon"] += [lon.min(), lon.max()]; d["lat"] += [lat.min(), lat.max()]
                d["z"] += [coords[:, 2].min(), coords[:, 2].max()]
                d["zs"].append(float(np.nanmean(zs)) if np.isfinite(zs).any() else np.nan)
                d["layers"][layer] += 1; d["types"][typ] += 1
                for l in (base.get("li") or "").split(";"):
                    if l.strip():
                        d["lines"][l.strip()] += 1
                if typ in ("platform", "track", "hall"):
                    d["qlon"].append(float(lon.mean())); d["qlat"].append(float(lat.mean()))
    zref = float(np.median(np.concatenate(all_zsol))) if all_zsol and sum(len(a) for a in all_zsol) else 35.0
    return by_layer, {"rules": rules.list, "sources_z": sources_z.list, "methods": methods.list,
                        "anchors": anchors.list}, \
        discarded, stats_st, zref


def export_graph(n, e, ground: Ground):
    out = {}
    for g in ("rail", "pedestrian"):
        nn = n[n.graph == g] if n is not None and len(n) and "graph" in n else None
        ee = e[e.graph == g] if e is not None and len(e) and "graph" in e else None
        if nn is None or not len(nn):
            out[g] = {"nodes": {k: [] for k in ["id", "t", "lon", "lat", "z", "zs", "li", "st", "sup"]},
                      "arcs": {k: [] for k in ["id", "u", "v", "t", "li", "st", "rv", "f", "lg", "sup"]}}
            continue
        nn = nn[np.isfinite(nn.x.astype(float)) & np.isfinite(nn.y.astype(float))]
        lon, lat = TO_WGS.transform(nn.x.to_numpy(float), nn.y.to_numpy(float))
        zs = ground.z(nn.x.to_numpy(float), nn.y.to_numpy(float))
        idx = {i: k for k, i in enumerate(nn.id)}
        nodes = {
            "id": [str(i) for i in nn.id], "t": [_txt(v) for v in nn.type],
            "lon": np.round(lon, 7).tolist(), "lat": np.round(lat, 7).tolist(),
            "z": [_num(v) for v in nn.z], "zs": [_num(v, 1) for v in zs],
            "li": [_txt(v) for v in nn.line], "st": [_station(v) for v in nn.station],
            "sup": [1 if bool(v) and v == v else 0 for v in nn.assumed],
        }
        arcs = {k: [] for k in ["id", "u", "v", "t", "li", "st", "rv", "f", "lg", "sup"]}
        if ee is not None:
            for r in ee.itertuples(index=False):
                if r.u not in idx or r.v not in idx:
                    continue
                arcs["id"].append(str(r.id)); arcs["u"].append(idx[r.u]); arcs["v"].append(idx[r.v])
                arcs["t"].append(_txt(r.type)); arcs["li"].append(_txt(r.line)); arcs["st"].append(_station(r.station))
                arcs["rv"].append(_txt(r.ref_track)); arcs["f"].append(_txt(r.feature_id))
                arcs["lg"].append(_num(r.length, 1)); arcs["sup"].append(1 if bool(r.assumed) and r.assumed == r.assumed else 0)
        out[g] = {"nodes": nodes, "arcs": arcs}
    return out


def names_stations() -> dict:
    names = {}
    if (ROOT / "ENTITIES.yaml").exists():
        try:
            for ent in yaml.safe_load((ROOT / "ENTITIES.yaml").read_text()).get("entities") or []:
                if ent.get("type") == "hub" and ent.get("station"):
                    names[ent["station"]] = re.sub(r"^P[ôo]le\s+", "", ent.get("display_name") or "")
        except Exception as ex:
            print(f"  ! ENTITES.yaml unreadable ({type(ex).__name__})")
    if JOIN.exists():
        try:
            j = pd.read_parquet(JOIN)
            for sid, display_name in zip(j.get("station_id", []), j.get("name_osm", [])):
                if _txt(sid) and _txt(display_name) and sid not in names:
                    names[sid] = display_name
        except Exception as ex:
            print(f"  ! jointure_stations unreadable ({type(ex).__name__})")
    fr = ROOT / "data/interim/model/rail_stations.parquet"      # OSM name of the graph station, for those outside the reference list
    if fr.exists():
        r = pd.read_parquet(fr)
        for sid, display_name in zip(r.station_id, r.display_name):
            if _txt(sid) and _txt(display_name) and sid not in names:
                names[sid] = display_name
    return names


def export_stations(stats_st: dict, graph: dict):
    names = names_stations()
    aig = Counter(s for s, t in zip(graph["rail"]["nodes"]["st"], graph["rail"]["nodes"]["t"]) if s and t == "switch")
    out = []
    for sid, d in stats_st.items():
        lon_c = float(np.mean(d["qlon"])) if d["qlon"] else (min(d["lon"]) + max(d["lon"])) / 2
        lat_c = float(np.mean(d["qlat"])) if d["qlat"] else (min(d["lat"]) + max(d["lat"])) / 2
        zs = [v for v in d["zs"] if v == v]
        out.append({
            "id": sid, "display_name": names.get(sid) or _pretty(sid), "lon": round(lon_c, 6), "lat": round(lat_c, 6),
            "bbox": [round(min(d["lon"]), 6), round(min(d["lat"]), 6), round(max(d["lon"]), 6), round(max(d["lat"]), 6)],
            "lines": sorted(d["lines"], key=_key_line), "n": int(sum(d["layers"].values())),
            "layers": dict(d["layers"]), "types": dict(d["types"]), "switches": int(aig.get(sid, 0)),
            "zmin": round(float(min(d["z"])), 1), "zmax": round(float(max(d["z"])), 1),
            "zsol": round(float(np.mean(zs)), 1) if zs else None, "pilot": sid == schema.PILOT,
        })
    out.sort(key=lambda s: _key_sorting(s["display_name"]))
    return out


def export_terrain(ground: Ground, step_m: float):
    if not ground.ok:
        return None
    b = ground.bounds
    lon, lat = TO_WGS.transform([b.left, b.right, b.left, b.right], [b.bottom, b.bottom, b.top, b.top])
    west, east, south, north = max(lon[0], lon[2]), min(lon[1], lon[3]), max(lat[0], lat[1]), min(lat[2], lat[3])
    lat0 = math.radians((south + north) / 2)
    nx = max(2, int(round((east - west) * 111320 * math.cos(lat0) / step_m)) + 1)
    ny = max(2, int(round((north - south) * 110540 / step_m)) + 1)
    glon, glat = np.meshgrid(np.linspace(west, east, nx), np.linspace(south, north, ny))
    x, y = TO_L93.transform(glon.ravel(), glat.ravel())
    z = ground.z(x, y)
    q = np.where(np.isfinite(z), np.round(z * 10), -32768).astype("<i2")
    (OUTPUT / "terrain.bin").write_bytes(q.tobytes())
    zf = z[np.isfinite(z)]
    return {"file": "terrain.bin", "nx": nx, "ny": ny, "west": round(west, 7), "south": round(south, 7),
            "east": round(east, 7), "north": round(north, 7), "scale": 0.1, "nodata": -32768, "type": "int16le",
            "order": "rows from south to north, columns from west to east", "step_m": step_m,
            "zmin": round(float(zf.min()), 1) if len(zf) else None, "zmax": round(float(zf.max()), 1) if len(zf) else None,
            "source": "ign_rge_alti (data/interim/relief/mnt.tif, resampled)"}


def export_water():
    empty = {"type": "FeatureCollection", "features": []}
    if not WATER.exists():
        return empty, 0
    try:
        e = gpd.read_parquet(WATER)
    except Exception as ex:
        print(f"  ! eau illisible ({type(ex).__name__})")
        return empty, 0
    if not len(e):
        return empty, 0
    e = e[~e.geometry.is_empty & e.geometry.notna()].copy()
    e["geometry"] = e.geometry.simplify(2.0)
    e = e.to_crs(4326)
    e["geometry"] = shapely.set_precision(e.geometry.values, 1e-6)
    e = e[~e.geometry.is_empty]
    feats = []
    for r in e.itertuples(index=False):
        props = {"display_name": _txt(getattr(r, "name", None)), "type": _txt(getattr(r, "type", None)),
                 "cours": _txt(getattr(r, "cours", None)), "tunnel": _txt(getattr(r, "tunnel", None))}
        feats.append({"type": "Feature", "properties": props, "geometry": shapely.geometry.mapping(r.geometry)})
    return {"type": "FeatureCollection", "features": feats}, len(feats)


def _facts() -> dict:
    """Published facts (data/canonical/facts.parquet), indexed by identifier: what is needed to describe an anchor."""
    fa = _read("facts.parquet")
    if fa is None or not len(fa) or "id" not in fa:
        return {}
    out = {}
    for r in fa.to_dict("records"):
        out[str(r["id"])] = r
    return out


def _describe_anchor(key: str, facts: dict) -> dict:
    """Short description of an anchor (one or more facts joined by « + »): never the quote itself."""
    pieces = []
    rep = True
    for i in key.split("+"):
        r = facts.get(i.strip())
        if r is None:
            pieces.append({"id": i.strip()})
            rep = False
            continue
        val = None
        for k, lib, unit in (("depth_m", "depth", "m"), ("altitude_ngf_m", "altitude", "m NGF")):
            v = _num(r.get(k), 2)
            if v is not None:
                val = f"{lib} {v:g} {unit}"
                break
        if val is None and _txt(r.get("quantity")) and _num(r.get("value")) is not None:
            val = f"{_txt(r.get('quantity'))} {_num(r.get('value')):g} {_txt(r.get('unit')) or ''}".strip()
        rp = _txt(r.get("republishable"))
        if not (rp or "").lower().startswith(("yes", "oui")):
            rep = False
        pieces.append({"id": i.strip(), "source": _txt(r.get("source_id")), "value": val,
                        "object": _txt(r.get("measured_object")), "page": _txt(r.get("page"))})
    return {"id": key, "facts": pieces, "rep": rep}


def _write(display_name: str, obj) -> int:
    f = OUTPUT / display_name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    return f.stat().st_size


def _hub_map(p: dict) -> dict:
    """Lightweight entry of a hub for the map: selector, info card, framing, filter of `poles:<pôle>:` features."""
    q = p.get("quality_detail") or {}
    # name without a repeated segment (« Javel - Javel - André Citroën » -> « Javel - André Citroën »)
    seen, parts = set(), []
    for s in str(p.get("display_name") or p["id"]).split(" - "):
        if s.strip() and s.strip() not in seen:
            seen.add(s.strip())
            parts.append(s.strip())
    return {
        "id": p["id"], "display_name": " - ".join(parts), "large_hub": bool(p.get("large_hub")),
        "station_id": p["station_id"], "station_ids": p.get("station_ids") or [p["station_id"]],
        "lines": p.get("lines") or [], "center": p["center"],
        "footprint_south_west_north_east": p["footprint_south_west_north_east"],
        "objects_models": p.get("objects_models", 0), "types": p.get("types") or {},
        "quality": p.get("quality"), "source_id": p.get("source_id"), "prefix_ids": p["prefix_ids"],
        # share of assumed routes (links and flights added by the model, not in OpenStreetMap)
        "assumed": q.get("assumed"), "assumed_part_objects": q.get("assumed_part_objects"),
        "assumed_part_meters": q.get("assumed_part_meters"),
        # origin of assumed routes: attested by texts (assumed route) or generic links; cited texts
        "assumed_documented": q.get("assumed_documented"), "assumed_generic": q.get("assumed_generic"),
        "texts": q.get("texts") or [], "texts_annotations": q.get("texts_annotations") or [],
        # nature of the hub's altitudes (written elevation, height written relative to a platform, OSM floors, typical value)
        "sentence_altitudes": q.get("sentence_altitudes"),
    }


def gauges_resume() -> dict:
    """A few gauges useful for display (typical floor height for the exploded view)."""
    out = {}
    if not GAUGES.exists():
        return out
    try:
        g = yaml.safe_load(GAUGES.read_text())
        g = g if isinstance(g, list) else g.get("gauges", [])
        for r in g:
            i = r.get("id", "")
            if i in ("pieton_osm_level_hauteur_metro", "pieton_hauteur_etage_type", "metro_tunnel_hauteur_type",
                     "metro_tunnel_largeur_double_voie_type"):
                out[i] = {"value": r.get("value_type"), "sigma": r.get("sigma"), "status": r.get("status")}
    except Exception as ex:
        print(f"  ! gabarits illisibles ({type(ex).__name__})")
    return out


def export(republishable_only=True, step_terrain=100.0):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    f = _read("features.parquet", geo=True)
    if f is None:
        raise SystemExit("data/canonical/features.parquet missing or unreadable: nothing to export")
    if f.crs is not None and f.crs.to_epsg() != schema.EPSG:
        f = f.to_crs(schema.EPSG)
    z = _read("z_values.parquet")
    n = _read("topology_nodes.parquet")
    e = _read("topology_edges.parquet")
    f = contributed_accesses.enrich(f)       # without data/interim/hubs/access_contributions.parquet: f unchanged
    contributions = None
    if "name_idfm" in f:
        ac = f[f["type"] == "access"]
        contributions = {"confirmed": int((ac.name_idfm.notna() & ac.note_access.isna()).sum()),
                   "footprints": int(ac.shape_source.notna().sum()), "added": int(ac.note_access.notna().sum()),
                   "attributions": contributed_accesses.ATTRIBUTIONS}
    registry = _sources()
    facts = _facts()
    ground = Ground(DEM)
    sizes = {}

    by_layer, dicts, discarded, stats_st, zref = export_layers(f, z, registry, ground, republishable_only)
    layers = {}
    lines = Counter(); methods = Counter(); lines_layer = {}
    for c in schema.LAYERS:
        objs = by_layer[c]
        display_name = f"layers/{c}.json"
        # values common to all features of the layer: written once in `common`
        common = {}
        if len(objs) > 1:
            for k in ("t", "g", "src", "sup", "aer", "m", "cl", "display_name", "rep", "me", "rg", "sz", "sd", "la", "ha"):
                v0 = objs[0].get(k, _MISSING)
                if v0 is not _MISSING and not isinstance(v0, list) and all(o.get(k, _MISSING) == v0 for o in objs):
                    common[k] = v0
        lightened = [{k: v for k, v in o.items() if k not in common} for o in objs] if common else objs
        sizes[display_name] = _write(display_name, {"layer": c, "common": common, "objects": lightened})
        ids = {o["id"] for o in objs}
        layers[c] = {
            "objects": len(ids), "parts": len(objs), "file": display_name,
            "types": dict(Counter(o["t"] for o in objs)),
            "assumed": sum(o.get("sup", 0) for o in objs), "non_republishable": sum(1 - o["rep"] for o in objs),
            "vertices": sum((len(o["c"]) if o["g"] != "P" else sum(len(a) for a in o["c"])) // 3 for o in objs),
        }
        for o in objs:
            methods[dicts["methods"][o["m"]]] += 1
            for l in (o.get("li") or "").split(";"):
                if l.strip():
                    lines[l.strip()] += 1
                    lines_layer.setdefault(l.strip(), c)

    graph = export_graph(n, e, ground)
    sizes["graph.json"] = _write("graph.json", graph)
    stations = export_stations(stats_st, graph)
    sizes["stations.json"] = _write("stations.json", stations)
    # hubs and stations whose interiors are modelled (pipeline.export.hub_interiors): only the fields
    # the map uses; the full file (audit, links, components) stays in data/interim/hubs/
    fp = ROOT / "data/interim/hubs/hubs.json"
    hubs = [_hub_map(p) for p in json.loads(fp.read_text())["hubs"]] if fp.exists() else []
    sizes["hubs.json"] = _write("hubs.json", hubs)
    terrain = export_terrain(ground, step_terrain)
    if terrain:
        sizes["terrain.bin"] = (OUTPUT / "terrain.bin").stat().st_size
    water, n_water = export_water()
    sizes["water.geojson"] = _write("water.geojson", water)

    bounds = f.total_bounds if len(f) else [ground.bounds.left, ground.bounds.bottom, ground.bounds.right, ground.bounds.top]
    blon, blat = TO_WGS.transform([bounds[0], bounds[2]], [bounds[1], bounds[3]])
    pilot = next((s for s in stations if s["id"] == schema.PILOT), None)
    # reference plane of the base map: median ground at the stations (the centre of the footprint)
    zsols = [s["zsol"] for s in stations if s["zsol"] is not None]
    if zsols:
        zref = float(np.median(zsols))
    manifest = {
        "generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "crs": "WGS84 (lon, lat) + z NGF in metres; ground altitude from the IGN DEM",
        "layers": layers,
        "ordre_couches": schema.LAYERS, "types": schema.TYPES,
        "methods": dicts["methods"], "methodes_volumes": dict(methods),
        "rules": dicts["rules"], "sources_z": dicts["sources_z"],
        # anchors: published facts (depth or altitude) on which the altitude of a vertex rests
        "anchors": [_describe_anchor(a, facts) for a in dicts["anchors"]],
        "lines": [{"id": l, "color": COLORS.get(l, "#9AA0A6"), "layer": lines_layer[l], "n": lines[l]}
                   for l in sorted(lines, key=_key_line)],
        "sources": {k: v for k, v in registry.items()},
        "footprint": [round(float(blon[0]), 6), round(float(blat[0]), 6), round(float(blon[1]), 6), round(float(blat[1]), 6)],
        "zref": round(zref, 1),
        "terrain": terrain, "water": {"file": "water.geojson", "objects": n_water},
        "graph": {g: {"nodes": len(graph[g]["nodes"]["id"]), "arcs": len(graph[g]["arcs"]["id"])} for g in graph},
        "stations": len(stations),
        "pilot": {"id": schema.PILOT, "present": pilot is not None, "objects": pilot["n"] if pilot else 0,
                   "tracks": schema.TRACKS_PILOT},
        "gauges": gauges_resume(),
        "discarded": dict(discarded), "republishable_only": republishable_only,
        "hubs": [p["id"] for p in hubs],
        "contributed_accesses": contributions,
        "files": sizes,
    }
    sizes["manifest.json"] = _write("manifest.json", manifest)
    total = sum(sizes.values())
    print("export carte ->", OUTPUT.relative_to(ROOT))
    for c in schema.LAYERS:
        print(f"  {c:10s} {layers[c]['objects']:6d} objects  {layers[c]['vertices']:7d} vertices  "
              f"{sizes[layers[c]['file']] / 1e6:5.2f} MB  (non-republishable: {layers[c]['non_republishable']})")
    print(f"  rail graph {manifest['graph']['rail']['nodes']} nodes / {manifest['graph']['rail']['arcs']} edges; "
          f"pedestrian {manifest['graph']['pedestrian']['nodes']} / {manifest['graph']['pedestrian']['arcs']}")
    print(f"  stations {len(stations)} (pilot present: {pilot is not None}); water {n_water}; "
          f"relief {terrain['nx']}x{terrain['ny']}" if terrain else "  terrain missing")
    if discarded:
        print("  discarded:", dict(discarded))
    print(f"  total {total / 1e6:.2f} MB in {len(sizes)} files")
    return manifest


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--all", action="store_true",
                   help="local use: also keeps the non-republishable features (by default they are discarded, D-018)")
    p.add_argument("--step-terrain", type=float, default=100.0, help="terrain grid step, in metres")
    a = p.parse_args()
    export(not a.all, a.step_terrain)
