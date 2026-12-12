"""OSM extraction of the stairs and lifts around the network stations (one Overpass query).

Anchor of the query: the OSM objects of the stations (rail_stations), the platforms (reseau_quais)
and the entrances (reseau_entrees), by identifier; `around:150` around this set.
The fine sorting (nearest station, 150 m from the station point or from a platform / an entrance of the
same station) is done locally.

Output: data/interim/stairs/stairs.parquet (GeoParquet EPSG:2154).
Read-only access to OSM, always through pipeline.adapters.overpass.query (cache, delay, SHA-256).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pipeline.adapters.overpass import query  # noqa: E402

OUT = ROOT / "data/interim/stairs"
NAME = "reseau_escaliers_ascenseurs"
RADIUS = 150.0


def build_ql() -> str:
    s = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    q = gpd.read_parquet(ROOT / "data/interim/osm/network_platforms.parquet")
    e = gpd.read_parquet(ROOT / "data/interim/osm/network_entrances.parquet")
    ids = {"node": set(), "way": set(), "relation": set()}
    for t, i in zip(s.osm_type, s.osm_id):
        ids[t].add(int(i))
    for t, i in zip(q.osm_type, q.osm_id):
        ids[t].add(int(i))
    ids["node"].update(int(i) for i in e.osm_id)
    parts = []
    for t, kw in (("node", "node"), ("way", "way"), ("relation", "rel")):
        if ids[t]:
            parts.append(f"  {kw}(id:{','.join(str(i) for i in sorted(ids[t]))});")
    return ("[out:json][timeout:180][maxsize:536870912];\n(\n" + "\n".join(parts) + "\n)->.a;\n"
            "(\n"
            f'  way["highway"="steps"](around.a:{RADIUS:g});\n'
            f'  way["highway"="elevator"](around.a:{RADIUS:g});\n'
            f'  node["highway"="elevator"](around.a:{RADIUS:g});\n'
            ")->.r;\n.r out body geom qt;\n")


def floor_levels(level: str | None):
    """'-1;-3' -> (-1.0, -3.0); '-2' -> (-2, -2); inconsistent -> (None, None, raw)."""
    if level is None or (isinstance(level, float) and np.isnan(level)):
        return None, None
    pieces = [m.strip() for m in str(level).replace(",", ".").split(";") if m.strip()]
    try:
        v = [float(m) for m in pieces]
    except ValueError:
        # possible range "-3--1"
        return None, None
    if len(v) == 1:
        return v[0], v[0]
    return v[0], v[-1]


def main() -> None:
    doc = query(NAME, build_ql())
    lines = []
    for el in doc["elements"]:
        tags = el.get("tags", {})
        if el["type"] == "node":
            geom = Point(el["lon"], el["lat"])
        elif el["type"] == "way" and el.get("geometry"):
            pts = [(g["lon"], g["lat"]) for g in el["geometry"]]
            geom = LineString(pts) if len(pts) > 1 else Point(pts[0])
        else:
            continue
        lv = tags.get("level")
        d, a = floor_levels(lv)
        sc = tags.get("step_count")
        try:
            sc_v = int(float(sc)) if sc is not None else None
        except ValueError:
            sc_v = None
        lines.append({
            "osm_type": el["type"], "osm_id": el["id"],
            "highway": tags.get("highway"),
            "level": lv, "level_departure": d, "level_arrival": a,
            "valid_level": (lv is None) or (d is not None),
            "step_raw_count": sc, "step_count": sc_v,
            "conveying": tags.get("conveying"), "inclined": tags.get("inclined"),
            "indoor": tags.get("indoor"), "tunnel": tags.get("tunnel"),
            "layer": tags.get("layer"), "repeat_on": tags.get("repeat_on"),
            "nodes": el.get("nodes", []),
            "tags": json.dumps(tags, ensure_ascii=False),
            "geometry": geom,
        })
    g = gpd.GeoDataFrame(lines, geometry="geometry", crs=4326).to_crs(2154)
    g["length_plan_m"] = np.where(g.geom_type == "LineString", g.length, 0.0)

    # nearest station: station point, attached platforms and entrances
    s = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    st = s.groupby("station_id").agg(display_name=("display_name", "first"), x=("x", "mean"), y=("y", "mean"),
                                     lines=("line", lambda v: ",".join(sorted(set(v))))).reset_index()
    pts = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.x, st.y), crs=2154)
    near = gpd.sjoin_nearest(g[["geometry"]], pts[["station_id", "display_name", "lines", "geometry"]],
                             how="left", distance_col="dist_station_m")
    near = near[~near.index.duplicated()]
    g["station_id"] = near["station_id"]
    g["station_name"] = near["display_name"]
    g["station_lines"] = near["lines"]
    g["dist_station_m"] = near["dist_station_m"]
    # distance to a platform or an entrance (any of them): the large hubs extend beyond 150 m from the point
    q = gpd.read_parquet(ROOT / "data/interim/osm/network_platforms.parquet").to_crs(2154)
    e = gpd.read_parquet(ROOT / "data/interim/osm/network_entrances.parquet").to_crs(2154)
    anchor = pd.concat([q[["geometry"]], e[["geometry"]]], ignore_index=True)
    anchor = gpd.GeoDataFrame(anchor, geometry="geometry", crs=2154)
    d2 = gpd.sjoin_nearest(g[["geometry"]], anchor, how="left", distance_col="d")
    d2 = d2[~d2.index.duplicated()]
    g["dist_platform_entrance_m"] = d2["d"]
    g["in_radius"] = (g.dist_station_m <= RADIUS) | (g.dist_platform_entrance_m <= RADIUS)
    g = g[g.dist_station_m <= 400].copy()  # safeguard: a station within 400 m
    g.to_parquet(OUT / "stairs.parquet")
    print(len(doc["elements"]), "éléments ;", len(g), "retenus ;", int(g.in_radius.sum()), "dans 150 m")


if __name__ == "__main__":
    main()
