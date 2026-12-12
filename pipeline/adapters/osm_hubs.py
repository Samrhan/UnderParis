"""OSM Cartographer: interiors of the major hubs (excluding the Châtelet-Les Halles pilot).

Replayable:  uv run python -m pipeline.adapters.osm_hubs            (cache only)
             uv run python -m pipeline.adapters.osm_hubs --network   (downloads the missing raw files)
  1. footprint of each hub = bounding rectangle of its model stations
     (data/interim/model/rail_stations.parquet, EPSG:2154) widened by 150 m,
     converted to a WGS84 rectangle rounded outwards to 1e-4 degree;
  2. one Overpass query per hub (same content as PILOT_OBJECTS, plus room=*,
     named area=yes and type=level/site relations), through pipeline.adapters.overpass
     (immutable cache data/raw/osm/poles_<pole>.json + SHA-256, delay, one query at a time);
     if the raw file exists, its footprint is reread from its query (.overpassql): the replay
     does not depend on a later change of the model;
  3. writes data/interim/osm/hubs_objects.parquet (columns of pilote_objets + pole + nature),
     data/interim/osm/hubs_footprints.geojson and reports/audit_osm_hubs.md.

Read-only: no writing to OpenStreetMap. Geometries and tags are taken
as they are; inconsistencies are recorded, never corrected.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

import geopandas as gpd
import pandas as pd
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import Point, box, mapping

from . import osm
from . import osm_queries as Q
from . import overpass

ROOT = overpass.ROOT
STATIONS = ROOT / "data" / "interim" / "model" / "rail_stations.parquet"
OUTPUT_OBJECTS = osm.INTERIM / "hubs_objects.parquet"
OUTPUT_FOOTPRINTS = osm.INTERIM / "hubs_footprints.geojson"
REPORT = ROOT / "reports" / "audit_osm_hubs.md"
MARGIN_M = 150.0
_TO_WGS = Transformer.from_crs(2154, 4326, always_xy=True)

# Hub -> model stations (station_id); label and expected lines.
HUBS: dict[str, dict] = {
    "gare_de_lyon": {"stations": ["gare_de_lyon"],
                     "lines": ["M1", "M14", "RER A", "RER D"]},
    "gare_du_nord": {"stations": ["gare_du_nord", "paris_gare_du_nord", "magenta", "la_chapelle"],
                     "lines": ["M2", "M4", "M5", "RER B", "RER D", "RER E"]},
    "saint_lazare_auber_opera": {
        "stations": ["saint_lazare", "haussmann_saint_lazare", "auber", "opera",
                     "havre_caumartin", "saint_augustin"],
        "lines": ["M3", "M7", "M8", "M9", "M12", "M13", "M14", "RER A", "RER E"]},
    "montparnasse_bienvenue": {"stations": ["montparnasse_bienvenue"],
                               "lines": ["M4", "M6", "M12", "M13"]},
    "gare_de_l_est": {"stations": ["gare_de_l_est"], "lines": ["M4", "M5", "M7"]},
    "la_defense": {"stations": ["la_defense_grande_arche"], "lines": ["M1", "RER A", "RER E"]},
    "nation": {"stations": ["nation"], "lines": ["M1", "M2", "M6", "M9", "RER A"]},
    "republique": {"stations": ["republique"], "lines": ["M3", "M5", "M8", "M9", "M11"]},
    "charles_de_gaulle_etoile": {"stations": ["charles_de_gaulle_etoile"],
                                 "lines": ["M1", "M2", "M6", "RER A"]},
    "saint_michel_notre_dame": {
        "stations": ["saint_michel", "saint_michel_notre_dame", "cluny_la_sorbonne", "odeon"],
        "lines": ["M4", "M10", "RER B", "RER C"]},
    "bibliotheque_francois_mitterrand": {"stations": ["bibliotheque_francois_mitterrand"],
                                         "lines": ["M14", "RER C"]},
    "invalides": {"stations": ["invalides"], "lines": ["M8", "M13", "RER C"]},
}


# --------------------------------------------------------------------------- emprises

def computed_footprint(stations: pd.DataFrame, ids: list[str]) -> tuple[tuple, list[str]]:
    s = stations[stations["station_id"].isin(ids)]
    missing = sorted(set(ids) - set(s["station_id"]))
    x0, x1 = s["x"].min() - MARGIN_M, s["x"].max() + MARGIN_M
    y0, y1 = s["y"].min() - MARGIN_M, s["y"].max() + MARGIN_M
    lons, lats = _TO_WGS.transform([x0, x1, x1, x0], [y0, y0, y1, y1])
    f = 1e4
    bb = (math.floor(min(lats) * f) / f, math.floor(min(lons) * f) / f,
          math.ceil(max(lats) * f) / f, math.ceil(max(lons) * f) / f)
    return bb, missing


def query_hub(bb: tuple) -> str:
    b = ",".join(f"{v:g}" for v in bb)
    return f"""{Q.HEADER}
(
  nwr["railway"]({b});
  nwr["public_transport"]({b});
  nwr["indoor"]({b});
  nwr["level"]({b});
  nwr["highway"~"^(footway|steps|corridor|elevator|pedestrian)$"]({b});
  nwr["conveying"]({b});
  nwr["entrance"]({b});
  nwr["tunnel"]({b});
  nwr["room"]({b});
  nwr["area"="yes"]["name"]({b});
  relation["type"~"^(level|site)$"]({b});
)->.o;
.o out body geom qt;
(
  relation(bn.o);
  relation(bw.o);
  relation(br.o);
)->.rel;
(.rel; - .o;);
out body qt;
"""


_BB_RE = re.compile(r'nwr\["railway"\]\(([-0-9.]+),([-0-9.]+),([-0-9.]+),([-0-9.]+)\)')


def footprint_of_cache(display_name: str) -> tuple | None:
    p = overpass.paths(display_name)["ql"]
    if not p.exists():
        return None
    m = _BB_RE.search(p.read_text(encoding="utf-8"))
    return tuple(float(v) for v in m.groups()) if m else None


def _politique_network() -> None:
    """Batch instruction: main server only (no mirror, « pas d'autre service »),
    one attempt then, in case of refusal or rate limit, a wait and a single new attempt."""
    overpass.MIRRORS = []
    overpass.MAIN_TRIALS = 2
    overpass.EXPECTATIONS_S = [90.0]


def download(verbeux: bool = True, network: bool = False) -> tuple[dict, dict, dict]:
    """reseau=False (default): cache only, a hub without a raw file is noted as not extracted."""
    _politique_network()
    stations = pd.read_parquet(STATIONS)
    raw, footprints, states = {}, {}, {}
    for hub, d in HUBS.items():
        display_name = f"poles_{hub}"
        bb_calc, missing = computed_footprint(stations, d["stations"])
        bb_cache = footprint_of_cache(display_name) if overpass.in_cache(display_name) else None
        bb = bb_cache or bb_calc
        footprints[hub] = {"bbox": bb, "bbox_recalculee": bb_calc,
                          "stations_absentes_du_modele": missing}
        if not network and not bb_cache:
            previous = [e for e in overpass.failures() if e.get("display_name") == display_name]
            states[hub] = ("not extracted: " + " | ".join(
                f"{e['date'][:16]} " + ", ".join(j["diagnostic"] for j in e["trials"])
                for e in previous)) if previous else "not extracted: no raw file in cache"
            continue
        try:
            raw[hub] = overpass.query(display_name, query_hub(bb), verbeux=verbeux)
            states[hub] = "cache" if bb_cache else "downloaded"
        except overpass.OverpassFailure as exc:
            states[hub] = f"echec : {exc}"[:400]
            print(f"[poles] {hub} not extracted: {exc}", file=sys.stderr)
    return raw, footprints, states


# --------------------------------------------------------------------------- objets

COLS = osm.COLS_PILOT + ["hub", "nature"]
OUTSIDE_BUS = ("bus", "tram", "trolleybus", "coach")


def kept(t: dict) -> bool:
    return (osm.kept_pilot(t) or "room" in t
            or (t.get("area") == "yes" and "name" in t)
            or t.get("type") in ("level", "site"))


def under_ground(t: dict) -> bool:
    """Hint of an off-surface object (corridor, hall): level, indoor, tunnel, covered, layer<0."""
    lay = osm.count(t.get("layer"))
    return ("level" in t or "indoor" in t or osm.true(t.get("tunnel"))
            or osm.true(t.get("covered")) or (lay is not None and lay < 0))


def nature(osm_type: str, t: dict, geom) -> str:
    """Object nature for the audit (inferred from the tags, method documented in the report)."""
    hw, rw, pt, ind = t.get("highway"), t.get("railway"), t.get("public_transport"), t.get("indoor")
    poly = geom is not None and geom.geom_type in ("Polygon", "MultiPolygon")
    if osm_type == "relation" and t.get("type") in ("level", "site", "stop_area",
                                                    "stop_area_group", "public_transport"):
        return "relation_structure"
    if t.get("conveying") and t.get("conveying") != "no":
        return "escalator" if hw == "steps" or t.get("conveying") != "yes" or \
            "incline" in t else "moving_walkway"
    if hw == "elevator" or t.get("elevator") == "yes" or ind == "elevator" or \
            t.get("building:part") == "elevator":
        return "elevator"
    if rw in ("subway_entrance", "train_station_entrance"):
        return "access"
    if osm_type == "node" and "entrance" in t:
        if "addr:housenumber" in t or "shop" in t:
            return "entrance_building"
        return "inner_gate" if ("indoor" in t or "door" in t or "level" in t) \
            else "other_entrance"
    if rw == "platform" or pt == "platform":
        if any(t.get(m) == "yes" for m in OUTSIDE_BUS) and not any(
                t.get(m) == "yes" for m in ("subway", "train", "light_rail")):
            return "platform_bus_tram"
        return "platform_polygon" if poly else ("platform_line" if osm_type == "way" else "platform_point")
    if hw == "steps":
        return "stair" if under_ground(t) else "stair_surface"
    if hw == "corridor" or ind == "corridor":
        return "space_polygonal" if poly else "corridor"
    if hw in ("footway", "pedestrian"):
        return "corridor" if under_ground(t) else "walkway_surface"
    if poly and (ind in ("room", "area", "level") or "room" in t or
                 (t.get("area") == "yes" and "name" in t and "level" in t)):
        return "space_polygonal"
    if ind in ("wall", "door", "line", "column"):
        return f"indoor_{ind}"
    if rw in ("subway", "rail", "light_rail"):
        return "track"
    if rw in ("switch", "buffer_stop", "railway_crossing", "signal"):
        return "equipment_railway"
    if pt == "stop_position" or rw == "stop":
        return "point_stop"
    if pt == "station" or rw in ("station", "halt"):
        return "station"
    return "other"


def build_hub(hub: str, doc: dict, bb: tuple) -> list[dict]:
    T = osm.by_type(doc)
    frame = osm.footprint_l93(bb)
    lines = []
    for typ in ("node", "way", "relation"):
        for i in sorted(T[typ]):
            e = T[typ][i]
            t = e.get("tags", {})
            if typ == "relation":
                g = osm.geometry(e)
                members = json.dumps([{"type": m["type"], "ref": m["ref"], "role": m.get("role", "")}
                                      for m in e.get("members", [])], ensure_ascii=False)
                selection = "object" if kept(t) else "relation_concerned"
                if selection == "relation_concerned" and (
                        t.get("type") in osm.RELATIONS_OUTSIDE_SUBJECT
                        or (t.get("type") == "route" and t.get("route") not in osm.ROUTES_RAIL)):
                    continue
            else:
                if not kept(t):
                    continue
                g = osm.geometry(e, areal=osm.surface_pilot(e)) if typ == "way" \
                    else osm.geometry(e)
                members, selection = None, "object"
            lines.append({
                "osm_type": typ, "osm_id": i, "geometry": g,
                "node_ids": [int(n) for n in e["nodes"]] if typ == "way" else None,
                **{c: t.get(c) for c in osm.TAGS_PILOT}, "tags": osm.tags_json(t),
                "selection": selection, "members": members,
                "in_footprint": bool(g is not None and g.intersects(frame)),
                "hub": hub, "nature": nature(typ, t, g) if selection == "object" else "relation_concerned",
            })
    return lines


# --------------------------------------------------------------------------- analyses

_NUM = r"-?\d+(?:\.\d+)?"
_LEVEL_OK = re.compile(rf"^\s*{_NUM}\s*(?:(?:;\s*{_NUM}\s*)*|-\s*{_NUM}\s*)$")


def floor_levels(v) -> list[float] | None:
    """Numeric values of a level ("-1", "-2;-1", "-2--1"); None if unusable."""
    if not isinstance(v, str) or not _LEVEL_OK.match(v):
        return None
    if ";" in v:
        return [float(x) for x in v.split(";")]
    m = re.match(rf"^\s*({_NUM})\s*-\s*({_NUM})\s*$", v)
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        return [a, b]
    return [float(v)]


NATURES_INTERIOR = ["space_polygonal", "corridor", "stair", "escalator",
                     "moving_walkway", "elevator", "platform_polygon", "platform_line",
                     "platform_point", "access", "inner_gate"]
PEDESTRIAN_NATURES = ("corridor", "stair", "escalator", "moving_walkway",
                  "elevator", "stair_surface", "walkway_surface", "space_polygonal")


class Graph:
    """Union-find on hashable identifiers."""

    def __init__(self):
        self.p: dict = {}

    def r(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.r(a)] = self.r(b)


def platforms_lines() -> dict[tuple[str, int], set[str]]:
    q = gpd.read_parquet(osm.INTERIM / "network_platforms.parquet")
    out = {}
    for r in q.itertuples():
        if isinstance(r.lines, str):
            out[(r.osm_type, int(r.osm_id))] = osm.split(r.lines)
    return out


# Agent's assignments (recorded choice, not OSM data): platforms without a line tag that the
# network table attaches to a clearly wrong line.
ATTRIBUTIONS_AGENT: dict[tuple[str, int], tuple[set[str], str]] = {
    ("way", 319644590): ({"M14"}, "BFM: level -3, without a line tag, 5 m from the M14 point of the model; "
                                  "the RER C platforms are the relations « Quai A/B, C/D, E/F » (level -1); "
                                  "reseau_quais gives RER C"),
    ("way", 319644591): ({"M14"}, "BFM: same, 3 m from the M14 point"),
}


def lines_platform(row, ql: dict, lines_hub: list[str]) -> tuple[set[str], str]:
    """Lines of a platform and method: agent's assignment, reseau_quais table, tags
    (lines:train, route_ref, network RER/Métro when the hub has only one line of the mode)."""
    k = (row.osm_type, int(row.osm_id))
    if k in ATTRIBUTIONS_AGENT:
        return set(ATTRIBUTIONS_AGENT[k][0]), "agent"
    if k in ql:
        return ql[k], "network_platforms"
    t = json.loads(row.tags)
    found = set()
    for x in re.split(r"[;,]", t.get("lines:train", "") or ""):
        if x.strip().upper() in "ABCDE" and x.strip():
            found.add(f"RER {x.strip().upper()}")
    for x in re.split(r"[;,]", t.get("route_ref", "") or ""):
        x = x.strip()
        if f"M{x}" in lines_hub:
            found.add(f"M{x}")
        elif f"RER {x}" in lines_hub:
            found.add(f"RER {x}")
    if found:
        return found, "tags"
    net = (t.get("network") or "").lower()
    rer = [l for l in lines_hub if l.startswith("RER")]
    met = [l for l in lines_hub if l.startswith("M")]
    if "rer" in net and len(rer) == 1:
        return {rer[0]}, "tags"
    if ("métro" in net or "metro" in net) and "rer" not in net and len(met) == 1:
        return {met[0]}, "tags"
    return set(), ""


def analyze(hub: str, o: gpd.GeoDataFrame, st_hub: pd.DataFrame, ql: dict,
             expected_lines: list[str]) -> dict:
    o = o[o["selection"] == "object"].copy()
    o["t"] = o["tags"].map(json.loads)
    o["lvl"] = o["level"].map(floor_levels)
    res: dict = {"n_objects": len(o)}
    inter = o[o["nature"].isin(NATURES_INTERIOR)]
    cnt = inter["nature"].value_counts().to_dict()
    res["comptes"] = {k: int(cnt.get(k, 0)) for k in NATURES_INTERIOR}
    res["comptes_level"] = {k: int(inter[(inter.nature == k) & inter.lvl.notna()].shape[0])
                            for k in NATURES_INTERIOR}
    # Polygonal spaces with level
    res["espaces_avec_level"] = int(((inter.nature == "space_polygonal") & inter.lvl.notna()).sum())
    res["indoor"] = o["indoor"].value_counts().to_dict()
    res["n_interieur"] = len(inter)
    res["n_interieur_level"] = int(inter["lvl"].notna().sum())
    # levels present
    vals: Counter = Counter()
    for v in o["lvl"].dropna():
        for x in v:
            vals[x] += 1
    res["floor_levels"] = dict(sorted(vals.items()))
    raw_nn = Counter(v for v, n in zip(o["level"], o["lvl"]) if isinstance(v, str) and n is None)
    res["level_non_numerique"] = dict(raw_nn)

    # ---- platforms per line
    platforms = o[o["nature"].isin(["platform_polygon", "platform_line", "platform_point"])].copy()
    att = [lines_platform(r, ql, expected_lines) for r in platforms.itertuples()]
    platforms["lignes_q"] = [a[0] for a in att]
    platforms["methode_q"] = [a[1] for a in att]
    # assignment by nearest station if only one expected line within < 80 m
    tree_st = st_hub.reset_index(drop=True)
    for idx, r in platforms.iterrows():
        if r["lignes_q"] or r.geometry is None:
            continue
        d = tree_st.geometry.distance(r.geometry)
        close = tree_st[d < 40]
        if close["line"].nunique() == 1:
            platforms.at[idx, "lignes_q"] = {close["line"].iloc[0]}
            platforms.at[idx, "methode_q"] = "proximity"
    by_line = {}
    for li in expected_lines:
        q = platforms[platforms["lignes_q"].map(lambda s: li in s)]
        by_line[li] = {
            "polygons": int((q.nature == "platform_polygon").sum()),
            "lines": int((q.nature == "platform_line").sum()),
            "points": int((q.nature == "platform_point").sum()),
            "levels": sorted({x for v in q["lvl"].dropna() for x in v}),
            "layers": sorted({str(x) for x in q["layer"].dropna()}),
        }
    res["quais_par_ligne"] = by_line
    res["quais_sans_ligne"] = int((platforms["lignes_q"].map(len) == 0).sum())
    res["quais_methodes"] = platforms.loc[platforms["lignes_q"].map(len) > 0, "methode_q"].value_counts().to_dict()
    res["quais_agent"] = [f"{t}/{i} -> {', '.join(sorted(ATTRIBUTIONS_AGENT[(t, i)][0]))} "
                          f"({ATTRIBUTIONS_AGENT[(t, i)][1]})"
                          for t, i in zip(platforms.osm_type, platforms.osm_id) if (t, int(i)) in ATTRIBUTIONS_AGENT]

    # ---- pedestrian graph: pedestrian ways linked by shared nodes, plus platforms and entrances
    G = Graph()
    pedestrian = o[o["nature"].isin(PEDESTRIAN_NATURES) & (o["osm_type"] == "way")]
    for r in pedestrian.itertuples():
        nds = r.node_ids
        if nds is None or len(nds) == 0:
            continue
        for n in nds:
            G.u(("n", int(n)), ("w", int(r.osm_id)))
    # platforms (ways): shared nodes + 3 m proximity to the ends of pedestrian ways
    extremities = []
    for r in pedestrian.itertuples():
        if r.geometry is not None and r.geometry.geom_type == "LineString":
            c = list(r.geometry.coords)
            extremities += [(Point(c[0]), int(r.osm_id)), (Point(c[-1]), int(r.osm_id))]
    tree_ext = STRtree([p for p, _ in extremities]) if extremities else None
    for r in platforms.itertuples():
        key = ("q", r.osm_type, int(r.osm_id))
        G.r(key)
        if r.osm_type == "way" and r.node_ids is not None:
            for n in r.node_ids:
                if ("n", int(n)) in G.p:
                    G.u(key, ("n", int(n)))
        if tree_ext is not None and r.geometry is not None:
            for j in tree_ext.query(r.geometry.buffer(3.0)):
                G.u(key, ("w", extremities[j][1]))
    # lift nodes and entrance nodes
    for r in o[(o.osm_type == "node") & o.nature.isin(["elevator", "access"])].itertuples():
        if ("n", int(r.osm_id)) in G.p:
            pass
        G.r(("n", int(r.osm_id)))
    comp_q = {li: {G.r(("q", r.osm_type, int(r.osm_id)))
                   for r in platforms[platforms["lignes_q"].map(lambda s: li in s)].itertuples()}
              for li in expected_lines}
    access = o[(o.osm_type == "node") & (o.nature == "access")]
    comp_access = {G.r(("n", int(r.osm_id))) for r in access.itertuples()
                  if ("n", int(r.osm_id)) in G.p}
    # components containing at least one pedestrian way
    comp_with_way = Counter(G.r(("w", int(r.osm_id))) for r in pedestrian.itertuples()
                            if r.node_ids is not None and len(r.node_ids))
    pairs = []
    for i, a in enumerate(expected_lines):
        for b in expected_lines[i + 1:]:
            if not comp_q[a] or not comp_q[b]:
                state = "platform missing"
            elif comp_q[a] & comp_q[b] and any(c in comp_with_way for c in comp_q[a] & comp_q[b]):
                state = "linked"
            else:
                state = "not linked"
            pairs.append((a, b, state))
    res["connections"] = pairs
    res["lignes_vers_acces"] = {
        li: ("platform missing" if not comp_q[li] else
             "yes" if comp_q[li] & comp_access else "no")
        for li in expected_lines}
    res["n_acces"] = len(access)
    res["n_acces_relies"] = sum(1 for r in access.itertuples()
                                if G.r(("n", int(r.osm_id))) in comp_with_way)
    res["n_composantes_pietonnes"] = len(comp_with_way)

    # ---- level inconsistencies
    inc = []
    # (a) node shared by two flat ways (neither stairs, nor lift, nor ramp) with different levels
    flat = pedestrian[pedestrian["nature"].isin(["corridor", "walkway_surface"]) & pedestrian["level"].notna()]
    by_node = defaultdict(list)
    for r in flat.itertuples():
        nv = floor_levels(r.level)
        if nv is None or len(nv) != 1 or osm.true(r.inclined) or r.node_ids is None:
            continue
        for n in (r.node_ids[0], r.node_ids[-1]):
            by_node[int(n)].append((nv[0], int(r.osm_id)))
    jumps = [(n, l) for n, l in by_node.items() if len({x for x, _ in l}) > 1]
    if jumps:
        inc.append(f"{len(jumps)} nodes where two flat corridors with different `level` connect "
                   f"without stairs or ramp (e.g. nodes {', '.join(str(n) for n, _ in jumps[:6])})")
    # (b) stairs with a single level (neither range nor list)
    esc = o[o.nature.isin(["stair", "escalator"]) & o.lvl.notna()]
    uniq = esc[esc.lvl.map(len) == 1]
    if len(uniq):
        inc.append(f"{len(uniq)}/{len(esc)} stairs (fixed or mechanical) with a single `level` "
                   "(starting or arrival level? ambiguous)")
    # (c) tunnel objects with level >= 0 or platforms with level > 0 and layer < 0
    tun = o[o["t"].map(lambda x: osm.true(x.get("tunnel"))) & o.lvl.notna()
            & o.nature.isin(NATURES_INTERIOR)]
    pos = tun[tun.lvl.map(lambda v: max(v) > 0)]
    if len(pos):
        inc.append(f"{len(pos)} pedestrian `tunnel=*` objects with `level` > 0")
    q_inc = platforms[platforms.lvl.notna() & platforms["layer"].notna()]
    q_inc = q_inc[[(max(v) > 0 and (osm.count(l) or 0) < 0) or (min(v) < 0 and (osm.count(l) or 0) > 0)
                   for v, l in zip(q_inc.lvl, q_inc.layer)]]
    if len(q_inc):
        inc.append(f"{len(q_inc)} platforms whose `level` and `layer` have opposite signs")
    # (d) non-numeric level
    if raw_nn:
        inc.append("Non-numeric `level`: " + ", ".join(f"`{k}` ({v})" for k, v in raw_nn.most_common(8)))
    # (e) lift nodes without a multiple level
    asc = o[(o.nature == "elevator")]
    asc_mono = asc[asc.lvl.map(lambda v: v is not None and len(v) == 1)]
    if len(asc_mono):
        inc.append(f"{len(asc_mono)}/{len(asc)} lifts with a single `level` (levels served not stated)")
    res["incoherences"] = inc

    # ---- level scale: shared or specific to each station
    res["scale"] = scale(o, platforms, st_hub)
    res["tags_niveaux"] = {
        "level:ref": int(o["t"].map(lambda x: "level:ref" in x).sum()),
        "repeat_on": int(o["t"].map(lambda x: "repeat_on" in x).sum()),
        "indoor=level": int((o["indoor"] == "level").sum()),
        "relations type=level": int(o["t"].map(lambda x: x.get("type") == "level").sum()),
    }
    return res


_Z = None


def z_model():
    """Elevations of the track model (data/interim/model/z_rail.parquet): used only to order
    the lines of a hub by depth in order to judge the scale of the OSM levels (read only, no writing)."""
    global _Z
    if _Z is None:
        z = pd.read_parquet(ROOT / "data" / "interim" / "model" / "z_rail.parquet")
        _Z = gpd.GeoDataFrame(z, geometry=gpd.points_from_xy(z.x, z.y), crs=2154)
    return _Z


def scale(o, platforms, st_hub) -> dict:
    """For each (station_id, line): levels of the line's platforms, median elevation of the modelled rail
    of this line within 120 m of the station point, and depth ground - z."""
    z = z_model()
    out = {}
    for (sid, li), g in st_hub.groupby(["station_id", "line"]):
        pt = g.geometry.iloc[0]
        q = platforms[platforms["lignes_q"].map(lambda s: li in s) & platforms.lvl.notna()]
        zl = z[(z["line_dom"] == li) & (z.geometry.distance(pt) < 120)]
        zm = float(zl["z"].median()) if len(zl) else None
        depth = float((zl["ground"] - zl["z"]).median()) if len(zl) else None
        out[f"{sid}|{li}"] = {"levels": sorted({x for v in q.lvl for x in v}), "z": zm, "depth": depth,
                              "platforms": {f"{a}/{b}" for a, b in zip(q.osm_type, q.osm_id)}}
    return out


def compare_scale(e: dict, dz_min: float = 4.0) -> dict:
    """Pairs of lines with a known level (lowest platform level) and a known modelled elevation, whose
    elevations differ by more than dz_min: concordant (the lowest one has the lowest level), equal
    (same level), discordant. Intra-station and inter-station pairs counted separately."""
    pts = []
    for k, v in e.items():
        if v["levels"] and v["z"] is not None:
            lv = min(v["levels"])          # lowest platform of the line
            pts.append((k.split("|")[0], k.split("|")[1], lv, v["z"], v["platforms"]))
    res = {"intra": Counter(), "inter": Counter(), "examples": []}
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if abs(a[3] - b[3]) < dz_min or a[4] & b[4]:
                continue          # close elevations, or shared platforms (same level by construction)
            bottom, top = (a, b) if a[3] < b[3] else (b, a)
            state = "concordante" if bottom[2] < top[2] else "egale" if bottom[2] == top[2] else "discordante"
            res["intra" if a[0] == b[0] else "inter"][state] += 1
            if state != "concordante":
                res["examples"].append(f"{bottom[1]} (z {bottom[3]:.1f}, level {bottom[2]:g}) / "
                                       f"{top[1]} (z {top[3]:.1f}, level {top[2]:g})")
    return res


# --------------------------------------------------------------------------- rapport

def group(res: dict, lines: list[str]) -> tuple[str, str]:
    c = res["comptes"]
    n_corridors = c["corridor"] + c["space_polygonal"]
    n_vertic = c["stair"] + c["escalator"] + c["elevator"]
    part = res["n_interieur_level"] / res["n_interieur"] if res["n_interieur"] else 0
    platforms_poly = sum(1 for li in lines if res["quais_par_ligne"][li]["polygons"] > 0)
    linked = sum(1 for _, _, e in res["connections"] if e == "linked")
    n_pairs = len(res["connections"])
    crit = (f"corridors+spaces {n_corridors}, vertical links {n_vertic}, level share "
            f"{part:.0%}, lines with a polygonal platform {platforms_poly}/{len(lines)}, interchanges "
            f"drawn {linked}/{n_pairs}")
    if n_corridors >= 40 and n_vertic >= 15 and part >= 0.5 \
            and platforms_poly >= 0.6 * len(lines) and linked >= max(1, n_pairs / 2):
        return "modelable like the pilot", crit
    if res["n_acces"] >= 2 and n_vertic >= 3:
        return "partly modelable (entrances and links only)", crit
    return "trop pauvre", crit


def fmt_lvl(v) -> str:
    return ", ".join(f"{x:g}" for x in v) if v else "–"


def judgment_scale(res: dict, hub: str, n_stations: int) -> str:
    c = compare_scale(res["scale"])
    tn = res["tags_niveaux"]
    known = [k for k, v in res["scale"].items() if v["levels"]]
    if len(known) < 2:
        return "undetermined (fewer than two lines with a platform carrying `level`)"
    words = []
    for carried, display_name in (("intra", "within the same station"), ("inter", "between stations of the complex")):
        n = sum(c[carried].values())
        if not n:
            continue
        conc = c[carried]["concordante"]
        eg, di = c[carried]["egale"], c[carried]["discordante"]
        if conc == n:
            verdict = "common scale"
        elif conc >= 0.75 * n:
            verdict = "common scale with deviations"
        elif eg >= n / 2 and eg > di:
            verdict = "probable local levels (lines with different elevations at the same level)"
        elif di >= n / 2:
            verdict = "inconsistent scale"
        else:
            verdict = "mixte"
        words.append(f"{display_name}: {verdict} ({conc}/{n} pairs concordant with the order of the elevations of the "
                    f"model, {c[carried]['egale']} at the same level, {c[carried]['discordante']} inverted)")
    if not words:
        words.append("lines too close in elevation (< 4 m) to judge")
    if c["examples"]:
        words.append("ex. " + " ; ".join(c["examples"][:3]))
    if tn["level:ref"] or tn["relations type=level"] or tn["repeat_on"]:
        words.append(f"`level:ref` {tn['level:ref']}, `repeat_on` {tn['repeat_on']}, relations level "
                    f"{tn['relations type=level']}")
    return " ; ".join(words)


def report(tables: dict, analyses: dict, footprints: dict, states: dict, st: pd.DataFrame) -> str:
    out = ["# OSM audit: interiors of the major hubs\n",
           f"Generated by `uv run python -m pipeline.adapters.osm_hubs` on "
           f"{datetime.now(timezone.utc).date().isoformat()}. Source: OpenStreetMap via Overpass "
           "(ODbL, republishable with attribution), one query per hub, raw files in "
           "`data/raw/osm/poles_<pole>.json` (+ `.sha256`, `.overpassql`, `.meta.json`). "
           "Nothing is corrected: counts and inconsistencies concern the tags as they are.\n",
           "## Method\n",
           f"- Footprint: rectangle bounding the points of the model stations "
           f"(`rail_stations.parquet`) widened by {MARGIN_M:.0f} m, converted to WGS84 and rounded "
           "outwards (1e-4°). The model points are platform centres: a 225 m RER platform "
           "barely exceeds the footprint, but distant entrances and long interchanges "
           "(La Défense, Saint-Lazare towards Haussmann) may fall outside it.",
           "- Query: same content as the pilot's (`railway`, `public_transport`, `indoor`, "
           "`level`, `highway` footway/steps/corridor/elevator/pedestrian, `conveying`, `entrance`, "
           "`tunnel`) plus `room=*`, named `area=yes` and `type=level|site` relations, with the "
           "relations parentes.",
           "- Natures (column `nature`, inferred from the tags): `space_polygonal` (closed way indoor="
           "room/area/corridor or room=*), `corridor` (highway=corridor, or footway/pedestrian with "
           "level, indoor, tunnel, covered ou layer<0), `stair` (highway=steps hors surface), "
           "`escalator` (conveying), `elevator` (highway=elevator, elevator=yes, indoor="
           "elevator), `platform_polygon`/`platform_line`/`platform_point` (railway ou public_transport=platform, "
           "excluding bus and tram), `access` (railway=subway_entrance/train_station_entrance), `inner_gate` (entrance=* node with "
           "level, indoor or door, without an address; building and shop entrances are excluded). "
           "Footways and stairs without any underground hint are `walkway_surface` and "
           "`stair_surface`, excluded from interior counts.",
           "- Usable `level`: numeric value, list « a;b » or range « a-b ».",
           "- Platform lines: agent's assignment (2 platforms, justified), otherwise network table "
           "`network_platforms.parquet`, otherwise tags (`lines:train`, `route_ref`, `network` RER or Métro when "
           "the hub has only one line of this mode), otherwise the only model station within 40 m.",
           "- Drawn interchange: the platforms of both lines are in the same component of the "
           "pedestrian graph (pedestrian ways linked by shared nodes; platform connected by shared node "
           "or way end within 3 m). Connected entrance: entrance node on a pedestrian way.",
           "- Level scale: for each pair of lines of the hub whose platforms carry a "
           "`level` and whose modelled rails (`data/interim/model/z_rail.parquet`, median elevation within "
           "120 m of the station point) differ by more than 4 m, without a shared platform, we check whether the lowest one "
           "has the lowest level. All concordant: common scale; lines with different "
           "elevations at the same level: probable local levels. Pairs within the same station and "
           "between stations of the complex judged separately.",
           "- Group: « like the pilot » if corridors+spaces >= 40, vertical links >= 15, share "
           "with level >= 50 %, polygonal platforms for at least 60 % of the lines, and at least "
           "half of the interchanges drawn (the pilot, recomputed by these rules, qualifies: "
           "418 corridors and spaces, 202 vertical links, 6/8 lines with a polygonal platform, 21/28 "
           "interchanges); « partly » if at least 2 entrances and 3 vertical "
           "links; otherwise « too poor ». Agent's rule, thresholds chosen from the pilot.\n"]
    # summary
    lines_syn = []
    for hub, d in HUBS.items():
        if hub not in analyses:
            lines_syn.append([hub, "not extracted", states.get(hub, ""), "", "", ""])
            continue
        r = analyses[hub]
        g, _ = group(r, d["lines"])
        part = r["n_interieur_level"] / r["n_interieur"] if r["n_interieur"] else 0
        linked = sum(1 for _, _, e in r["connections"] if e == "linked")
        lines_syn.append([hub, g, f"{r['n_interieur']}", f"{part:.0%}",
                           f"{linked}/{len(r['connections'])}",
                           judgment_scale(r, hub, len(d["stations"])).split(" ; ")[0]])
    out.append("## Summary\n")
    out.append(osm_audit_table(["hub", "group", "interior objects", "share with level",
                                "drawn interchanges", "level scale (main indicator)"],
                               lines_syn))
    out.append("")
    # per hub
    for k, (hub, d) in enumerate(HUBS.items(), 1):
        em = footprints[hub]
        out.append(f"## {k}. {hub}\n")
        out.append(f"Model stations: {', '.join(d['stations'])}; lines: {', '.join(d['lines'])}. "
                   f"Footprint (south, west, north, east): {em['bbox']}. Query: {states.get(hub)}.\n")
        if em["stations_absentes_du_modele"]:
            out.append(f"Stations missing from the model: {em['stations_absentes_du_modele']}.\n")
        if tuple(em["bbox"]) != tuple(em["bbox_recalculee"]):
            out.append(f"Footprint recomputed today is different ({em['bbox_recalculee']}): "
                       "the cached raw file is authoritative.\n")
        if hub not in analyses:
            out.append("**Not extracted.**\n")
            continue
        r = analyses[hub]
        g, crit = group(r, d["lines"])
        out.append(f"**Group: {g}** ({crit}).\n")
        c, cl = r["comptes"], r["comptes_level"]
        names = {"space_polygonal": "polygonal spaces (halls, area corridors)",
                "corridor": "corridors (lines)", "stair": "fixed stairs",
                "escalator": "escalators", "moving_walkway": "trottoirs roulants",
                "elevator": "elevators", "platform_polygon": "quais polygonaux",
                "platform_line": "line-shaped platforms", "platform_point": "point platforms",
                "access": "passenger entrances (railway=*_entrance)",
                "inner_gate": "interior doors (entrance + level/indoor/door)"}
        out.append(osm_audit_table(["nature", "count", "dont level exploitable"],
                                   [[names[n], c[n], cl[n]] for n in NATURES_INTERIOR]))
        part = r["n_interieur_level"] / r["n_interieur"] if r["n_interieur"] else 0
        out.append(f"\nShare of interior objects with a usable `level`: {r['n_interieur_level']}/"
                   f"{r['n_interieur']} ({part:.0%}). `indoor=*` : "
                   + (", ".join(f"{a} {b}" for a, b in r["indoor"].items()) or "none") + ".\n")
        out.append("Levels present (value: number of objects): "
                   + (", ".join(f"`{x:g}` ({n})" for x, n in r["floor_levels"].items()) or "none") + ".\n")
        out.append(osm_audit_table(
            ["line", "quais polygonaux", "line-shaped", "en point", "level of the platforms", "layer"],
            [[li, v["polygons"], v["lines"], v["points"], fmt_lvl(v["levels"]),
              ", ".join(v["layers"]) or "–"] for li, v in r["quais_par_ligne"].items()]))
        out.append("")
        gap = [li for li, v in r["quais_par_ligne"].items() if v["polygons"] == 0]
        nr = [f"{a}-{b}" for a, b, e in r["connections"] if e != "linked"]
        out.append("What is missing: "
                   + (f"platforms without a polygon for {', '.join(gap)}" if gap else "all platforms have a polygon")
                   + (f"; interchanges not drawn: {', '.join(nr)}" if nr else "; all interchanges are drawn")
                   + f"; platforms without an assigned line: {r['quais_sans_ligne']} (often surface SNCF "
                   "platforms or node/relation duplicates); assignment of platforms by method: "
                   + (", ".join(f"{k} {v}" for k, v in r["quais_methodes"].items()) or "none") + ".\n")
        if r["quais_agent"]:
            out.append("Agent's assignments (recorded choice): " + " ; ".join(r["quais_agent"]) + ".\n")
        out.append("Lines with a platform that reaches an entrance through the graph: "
                   + ", ".join(f"{li} {e}" for li, e in r["lignes_vers_acces"].items())
                   + f". Entrances on a pedestrian way: {r['n_acces_relies']}/{r['n_acces']}; "
                   f"{r['n_composantes_pietonnes']} pedestrian components.\n")
        out.append("Level inconsistencies: "
                   + (" ; ".join(r["incoherences"]) if r["incoherences"] else "none found") + ".\n")
        ech = " ; ".join(f"{k.replace('|', ' ')} : level {fmt_lvl(v['levels'])}"
                        + (f", model z {v['z']:.1f} m (depth {v['depth']:.1f} m)" if v["z"] is not None else "")
                        for k, v in r["scale"].items())
        out.append(f"Platform levels and modelled rail elevation (z_rail, model value, not a "
                   f"measurement) by station and line: {ech}.\n")
        out.append(f"Level scale: {judgment_scale(r, hub, len(d['stations']))}.\n")
        note = NOTES.get(hub)
        if note:
            out.append(f"Agent's reading: {note}\n")
    out.append("## Pitfalls for the Interior Modeler\n")
    out += [f"- {p}" for p in TRAPS]
    out.append("")
    return "\n".join(out)


def osm_audit_table(headers, lines) -> str:
    from .osm_audit import table
    return table(headers, lines)


# Reading notes written after examining the data (method: reading the tables
# above and the raw tags; these are interpretations, not measurements).
NOTES: dict[str, str] = {
    "gare_de_lyon": "rich interior (halls and corridors with level, 58 `level:ref`) but the surface SNCF "
    "station (levels 0 to 2, platforms « Voies I et J »… level 1) is in the footprint: filter level >= 0 "
    "for the underground. No M14 platform in OSM; M1 has polygonal platforms without level (layer -2). "
    "RER A and D share the platforms « Voies 1 et 3 » and « 2 et 4 » (level -3). The z_rail elevation of RER D "
    "within 120 m (25.6 m) probably mixes in the access ramp: it does not contradict the platform sharing. "
    "Scale: a single reference (RER level -3); probably common to the station (SNCF platforms level 1 "
    "above hall 0).",
    "montparnasse_bienvenue": "rich interior; scale cannot be judged from the elevations (the four lines "
    "within 4 m of each other in the model), but M4 and M6 at level -2, M12/M13 at -3 with "
    "levels -1.5 (interchange hall, moving walkways): common scale plausible. The SNCF station "
    "(levels 1 to 5, one isolated value 56) is in the footprint. 8 platforms with level and layer of opposite "
    "signs: surface SNCF platforms.",
    "gare_de_l_est": "rich interior, platforms of the three lines polygonal and connected; common scale "
    "(M4 -3 below M5/M7 -2). An M7 platform at level 0: surface SNCF platform wrongly attached by the network "
    "table or tagging error, to be discarded.",
    "la_defense": "the most detailed hub (levels -7 to 5); RER E (level -7) is under the CNIT, at the "
    "northern limit of the footprint; levels -1 of the M1 and RER A platforms: platforms duplicated by "
    "deck objects (layer -1), to be checked; the levels are those of the business district (shopping centre, "
    "deck at level 0), common to the whole complex.",
    "nation": "platforms drawn (polygons, levels -2 for M1/M2/M6, -7 for RER A) but almost no "
    "corridors or halls; the « drawn interchanges » go through 13 corridors without level: link "
    "topologique seulement.",
    "charles_de_gaulle_etoile": "platforms drawn for the four lines (RER A at level -5, assigned through "
    "the network tag) but interior almost empty (11 corridors without level); levels consistent with "
    "the order of depths (M6 and M1 -2, M2 -3, RER A -5).",
    "saint_michel_notre_dame": "partial interior around Saint-Michel Notre-Dame (RER B -6, RER C -2, "
    "M4 -3); Cluny-La Sorbonne and Odéon have neither platforms nor interior in OSM (no M10 platform). "
    "Common scale between Saint-Michel and the RER; unknown for Cluny and Odéon.",
    "bibliotheque_francois_mitterrand": "rich interior (levels -3 to 1, many -2.5 and -1.5); "
    "M14 platforms = two ways without a line tag attached to RER C by the network table, reassigned "
    "by the agent (see above); common scale (M14 -3 below RER C -1).",
    "invalides": "average but complete interior (halls and corridors with level, polygonal platforms connected); "
    "M8 and M13 at the same level -2 whereas the model places M8 10 m lower: the z_rail elevation of M8 "
    "(10.7 m) is suspect, the two lines are close in depth; RER C at level -1, above. "
    "Common scale probable.",
}
TRAPS: list[str] = [
    "OSM `level` is a relative floor index, not an elevation: it gives neither depth nor "
    "height; fractional levels (-0.5, -1.5) are mezzanines or landings.",
    "A staircase or an escalator often carries a single `level` (start or arrival); "
    "the range « a;b » is not systematic: the ends are inferred from the connected ways.",
    "Lifts are often nodes with a single or missing `level`: the levels served are "
    "to be inferred from the connected corridors.",
    "Objects may appear in two hubs if the footprints overlap (column `hub`); "
    "deduplicate by (osm_type, osm_id).",
    "Line-shaped or point platforms have no width: volume to be set from a labelled typical value "
    "« heuristique ».",
    "The surface SNCF stations (Gare de Lyon, Montparnasse, Gare de l'Est) and the La Défense deck "
    "bring thousands of objects with level >= 0 (halls, shops, surface platforms): filter on "
    "level < 0 or tunnel/indoor for the underground, and look at the level 0 objects that carry "
    "stairs going down (entrances).",
    "Isolated outliers (level 56 at Montparnasse, 29 at La Défense, 12 at l'Étoile, 7 at "
    "Saint-Michel): building tags, to be ignored.",
    "« Drawn interchange » only means that an OSM pedestrian path links the platforms (shared "
    "nodes or end within 3 m); at Nation and at l'Étoile it goes through corridors without "
    "level: the topology is there, not the vertical geometry.",
    "Flat corridors with different levels connect without stairs (4 to 16 nodes per hub, listed): "
    "untagged ramp or error; do not infer a floor jump from it.",
    "Platforms without a line: SNCF platforms, relation/way duplicates, untagged bus platforms; the line of each "
    "platform is in the network table, not in poles_objets (column `nature` only).",
    "Three hubs not extracted (Overpass answered HTTP 502 twice): gare_du_nord, "
    "saint_lazare_auber_opera, republique ; `uv run python -m pipeline.adapters.osm_hubs --network` "
    "will retry only those (raw files present are never redone).",
]


# --------------------------------------------------------------------------- main

def main() -> int:
    raw, footprints, states = download(network="--network" in sys.argv)
    st = pd.read_parquet(STATIONS)
    st = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.x, st.y), crs=2154)
    ql = platforms_lines()
    lines, analyses = [], {}
    for hub, d in HUBS.items():
        if hub not in raw:
            continue
        rows = build_hub(hub, raw[hub], footprints[hub]["bbox"])
        lines += rows
        g = gpd.GeoDataFrame(pd.DataFrame(rows, columns=COLS), geometry="geometry", crs=2154)
        analyses[hub] = analyze(hub, g, st[st.station_id.isin(d["stations"])], ql, d["lines"])
    objects = gpd.GeoDataFrame(pd.DataFrame(lines, columns=COLS), geometry="geometry", crs=2154)
    osm.INTERIM.mkdir(parents=True, exist_ok=True)
    objects.to_parquet(OUTPUT_OBJECTS, index=False)
    print(f"[poles] {OUTPUT_OBJECTS.relative_to(ROOT)} : {len(objects)} lignes")
    feats = []
    for hub, d in HUBS.items():
        s, o_, n, e = footprints[hub]["bbox"]
        feats.append({"type": "Feature", "geometry": mapping(box(o_, s, e, n)), "properties": {
            "hub": hub, "station_ids": d["stations"], "lines": d["lines"],
            "bbox_south_west_north_east": list(footprints[hub]["bbox"]), "margin_m": MARGIN_M,
            "cache": f"data/raw/osm/poles_{hub}.json", "state": states.get(hub),
            "group": group(analyses[hub], d["lines"])[0] if hub in analyses else "not extracted"}})
    OUTPUT_FOOTPRINTS.write_text(json.dumps({"type": "FeatureCollection", "name": "hubs_footprints",
                                           "crs_note": "WGS84 (EPSG:4326)", "features": feats},
                                          ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[poles] {OUTPUT_FOOTPRINTS.relative_to(ROOT)}")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(report({}, analyses, footprints, states, st), encoding="utf-8")
    print(f"[poles] {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
