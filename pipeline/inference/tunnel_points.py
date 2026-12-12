"""Open-line anchors: published elevations at a tunnel point named by a street or a watercourse.

The works of 1900-1908 give the rail elevation where the line passes under a sewer main or a canal (« 25,40 rue
Crozatier »). The point is placed at the intersection of the line and the named street (OpenStreetMap axes, one cached
Overpass query); the Verifier judged each point locatable to within 50 m (reports/verification/ancrages_c.md).

`uv run python -m pipeline.inference.tunnel_points` -> data/interim/anchors_points.parquet
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from shapely.geometry import LineString

from pipeline.adapters import overpass
from pipeline.adapters.osm_queries import HEADER_LIGHT, PARIS

ROOT = Path(__file__).resolve().parents[2]
# anchor id -> (line, reference). Link made by hand from the `place` field of each value.
DATUMS = {
    "m01_m04_a031": ("M1", "Rue Crozatier"),
    "m01_m04_a032": ("M1", "Avenue Ledru-Rollin"),
    "m01_m04_a033": ("M1", "Boulevard de Sébastopol"),     # Sébastopol sewer main, grating of the square Saint-Jacques
    "m01_m04_a034": ("M1", "Boulevard de Sébastopol"),
    "m01_m04_a037": ("M3", "Rue Scribe"),
    "m01_m04_a038": ("M3", "Canal Saint-Martin"),
    "m01_m04_a039": ("M3", "Canal Saint-Martin"),
    "m01_m04_a040": ("M4", "seine:chatelet:cite"),          # middle of the nodes under the Seine between these stations
    # Line 12 (Nord-Sud) under the Seine, Van Bonn 1910, fig. 2: elevations of the UNDERSIDE OF THE TUBE, reread by the Verifier
    # (reports/verification/ancrages_h.md). Rail = underside of the tube + 1,25 m (dimensioned section from La Revue électrique 1911,
    # remeasured: tube axis 1,37 ± 0,05 m from the rail, outer diameter 5,24 m).
    "v4_x_001": ("M12", "depuis:assemblee_nationale:concorde:60"),    # start of the tubes, ~25 m beyond the gable wall of the station
    "v4_x_002": ("M12", "seine:assemblee_nationale:concorde"),        # low point under the river bed
    "v4_x_003": ("M12", "depuis:assemblee_nationale:concorde:600"),   # end of the tubes (average length 540 m) under the Concorde
}
BATCHES = ("m01_m04", "v4_rer_bd_m7_m12")
# object with an elevation -> (height of the rail above it, uncertainty of the conversion)
TO_RAIL = {"rail": (0.0, 0.0), "invert": (0.7, 0.5), "below_tube": (1.25, 0.5)}
NEIGHBORING_SLOPE = 0.04      # Nord-Sud ramps under the Seine: a 25 m position error shifts the elevation by 1 m
# Points not placed: same elevation (29,73) as the anchor of the Opéra M3 station, 150 m away, taken from the same sentence; kept
# as a duplicate, it would distort cross-validation (the removed station would be given back by the point). The entry stays in
# REPERES so that the cached Overpass query stays the same.
DUPLICATES = {"m01_m04_a037"}
NAMES = sorted({v[1] for v in DATUMS.values() if not v[1].startswith(("seine:", "depuis:"))})
QL = f"""{HEADER_LIGHT}
(
  way["highway"]["name"~"^({'|'.join(NAMES)})$"]({PARIS});
  way["waterway"]["name"~"^Canal Saint-Martin$"]({PARIS});
);
out body geom qt;
"""


def _axes():
    d = overpass.query("points_tunnel_axes", QL)
    tr = Transformer.from_crs(4326, 2154, always_xy=True)
    out = {}
    for el in d["elements"]:
        if el["type"] != "way" or "geometry" not in el:
            continue
        xs, ys = tr.transform([p["lon"] for p in el["geometry"]], [p["lat"] for p in el["geometry"]])
        if len(xs) > 1:
            out.setdefault(el["tags"]["name"], []).append(LineString(list(zip(xs, ys))))
    return {k: shapely.union_all(v) for k, v in out.items()}


def build():
    from pipeline.inference import altitudes as A

    nd, seg, tracks, stl, idx = A.load()
    _, seg = A.naive(nd, seg)
    verdicts, lines = {}, {}
    for batch in BATCHES:
        f = ROOT / f"reports/verification/ancrages_{batch}.json"
        if f.exists():
            verdicts.update({r["id"]: r for r in json.loads(f.read_text())})
        for l in (ROOT / f"data/interim/depth-hunter/{batch}.jsonl").read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                lines[d["id"]] = d
    axes = _axes()
    x, y, ground = nd.x.values, nd.y.values, nd.ground.values
    water = A.nodes_under_water(nd, seg)
    rows = []
    for aid, (line, datum) in DATUMS.items():
        if aid in DUPLICATES:
            continue
        v, d = verdicts.get(aid), lines.get(aid)
        if d is None or v is None or v.get("verdict") != "agreement":
            continue
        c = v.get("correction") or {}
        m = seg.line.apply(lambda s: line in s.split(";")).values
        ks = np.unique(np.concatenate([seg.i.values[m], seg.j.values[m]]))
        if datum.startswith("seine:"):
            _, a, b = datum.split(":")
            pa = stl[(stl.station_id == a) & (stl.line == line)].iloc[0]
            pb = stl[(stl.station_id == b) & (stl.line == line)].iloc[0]
            ke = np.intersect1d(ks, water.k.values)
            inside = [k for k in ke if min(pa.x, pb.x) - 50 < x[k] < max(pa.x, pb.x) + 50 and min(pa.y, pb.y) - 50 < y[k] < max(pa.y, pb.y) + 50]
            if not inside:
                continue
            cx, cy = np.mean(x[inside]), np.mean(y[inside])
            k = inside[int(np.argmin(np.hypot(x[inside] - cx, y[inside] - cy)))]
            deviation = 0.0
        elif datum.startswith("depuis:"):      # at a given distance from a station, towards the next one
            _, a, b, dist = datum.split(":")
            pa = stl[(stl.station_id == a) & (stl.line == line)].iloc[0]
            pb = stl[(stl.station_id == b) & (stl.line == line)].iloc[0]
            u = np.array([pb.x - pa.x, pb.y - pa.y]); L = float(np.hypot(*u)); u /= L
            t = (x[ks] - pa.x) * u[0] + (y[ks] - pa.y) * u[1]           # abscissa along the axis a -> b
            across = np.abs(-(x[ks] - pa.x) * u[1] + (y[ks] - pa.y) * u[0])
            ok = (t > 0) & (t < L) & (across < 80)
            if not ok.any():
                continue
            target = min(float(dist), L - 30.0)
            j = int(np.argmin(np.where(ok, np.abs(t - target), np.inf)))
            k = int(ks[j]); deviation = float(abs(t[j] - target))
        else:
            if datum not in axes:
                print("reference absent from OSM:", datum); continue
            dist = shapely.distance(shapely.points(x[ks], y[ks]), axes[datum])
            k = int(ks[int(np.argmin(dist))]); deviation = float(dist.min())
            if deviation > 40:
                print(f"{aid}: line {line} passes {deviation:.0f} m from « {datum} », point not placed"); continue
        object = c.get("measured_object", d.get("measured_object"))
        alt, depth = c.get("altitude_ngf_m", d.get("altitude_ngf_m")), c.get("depth_m", d.get("depth_m"))
        if "altitude_ngf_m" in c:
            depth = None
        if object not in TO_RAIL:
            continue
        dz, ds = TO_RAIL[object]
        s0 = float(c.get("sigma") or d.get("sigma") or 1.0)
        if alt is not None:
            z, sig = float(alt) + dz, float(np.hypot(max(s0, 0.5), ds))
        else:
            z, sig = float(ground[k]) - float(depth) + dz, float(np.sqrt(s0**2 + 1.0))
        if datum.startswith("depuis:"):        # position known to within 25 m on a ramp
            sig = float(np.hypot(sig, NEIGHBORING_SLOPE * 25.0))
        method = "elevation_document" if d.get("evidence") in ("elevation_on_plan", "legend") else "cited"
        rows.append({"id": aid, "line": line, "datum": datum, "k": int(k), "node": nd.id.values[k], "x": float(x[k]), "y": float(y[k]),
                     "ecart_repere_m": deviation, "z_rail": z, "sigma": sig, "ground": float(ground[k]), "depth": float(ground[k] - z),
                     "method": method, "source_id": d.get("source_id")})
    det = pd.DataFrame(rows)
    out = []
    for (line, k), g in det.groupby(["line", "k"]):      # two values at the same point: median, widened sigma
        z = float(np.median(g.z_rail))
        sig = float(max(g.sigma.min(), 0.5 * (g.z_rail.max() - g.z_rail.min())))
        r = g.iloc[0]
        out.append({"anchor_id": "+".join(g.id), "line": line, "datum": r.datum, "node": r.node, "x": r.x, "y": r.y,
                    "z_rail": z, "sigma": sig, "depth": float(r.ground - z), "method": r.method,
                    "source_id": ";".join(sorted({str(s) for s in g.source_id})), "n_values": len(g)})
    out = pd.DataFrame(out)
    out.to_parquet(ROOT / "data/interim/anchors_points.parquet")
    print(out.drop(columns=["node", "x", "y", "source_id"]).round(2).to_string())
    return out


if __name__ == "__main__":
    build()
