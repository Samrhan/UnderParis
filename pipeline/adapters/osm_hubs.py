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
from shapely.geometry import LineString, Point, box, mapping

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


# --------------------------------------------------------------------------- remaining stations
#
# All model stations outside the pilot and outside the 12 hubs above, generated from
# rail_stations.parquet: one hub per station_id (identifier = station_id), except interchange
# complexes grouped by the following rule (agent's choice, cautious):
#   two station_id are in the same complex if their points (mean of the station×line points,
#   EPSG:2154) are less than DIST_GROUPING_M apart AND
#     (a) their OSM station objects (osm_type, osm_id) belong to the same stop_area_group
#         relation (column stop_area_group_id of data/interim/osm/network_stations.parquet), or
#     (b) their names have the same root: the set of significant words of one (normalised name,
#         without accents or generic words « gare », « paris », « rer », articles, line letters)
#         is included in that of the other;
#   transitive closure (union-find). Distance alone is not enough (Mabillon and Saint-Germain-
#   des-Prés are 89 m apart without being an interchange).
# Identifier of a group: the station_id with the most lines in the model, then the shortest,
# then the first alphabetically.
#
# Download in batches: one Overpass query covers at most STATIONS_BY_BATCH footprints (union
# of the requete_pole statements repeated per footprint, same filters), raw file
# data/raw/osm/poles_lot_<nn>.json; each footprint is preceded in the query by a comment
# /* pole=<id> stations=<ids> */ that lets the replay reread the composition of the batch from the cache.
# Batches formed by successive bisections (longest axis, median) of the footprint centres, on
# only the hubs not covered by a batch already cached; numbering continues from the largest existing batch.
# Local distribution: a node or a way goes to the hub whose WGS84 footprint intersects its geometry
# (Overpass selection criterion); a relation, if the geometry of a member intersects the footprint
# or if a member is already assigned to the hub (parent relations, like `relation(bn/bw/br.o)`).

PILOT_STATIONS = {"chatelet", "les_halles", "chatelet_les_halles"}   # module pilote, exclu
DIST_GROUPING_M = 400.0
STATIONS_BY_BATCH = 16
NETWORK_STATIONS = osm.INTERIM / "network_stations.parquet"
GENERIC_WORDS = {"rail_station", "paris", "rer", "de", "du", "des", "la", "le", "les", "d", "l", "et",
                   "a", "b", "c", "e", "aux", "au", "sur"}
_BATCH_RE = re.compile(r"/\* pole=(\S+) stations=(\S+) \*/\s*\n\s*nwr\[\"railway\"\]"
                     r"\(([-0-9.]+),([-0-9.]+),([-0-9.]+),([-0-9.]+)\)")


def root(display_name: str) -> frozenset:
    return frozenset(m for m in osm.normalize(display_name).split() if m not in GENERIC_WORDS)


def _key_line(li: str) -> tuple:
    m = re.match(r"^(M|RER )(\d+|[A-Z])(bis)?$", li)
    if not m:
        return (9, li)
    return (0 if m.group(1) == "M" else 1, int(m.group(2)) if m.group(2).isdigit() else 0,
            m.group(2), m.group(3) or "")


def sort_lines(lines) -> list[str]:
    return sorted(set(lines), key=_key_line)


def name_station(stations: pd.DataFrame, sid: str) -> str:
    vc = stations.loc[stations.station_id == sid, "display_name"].value_counts()
    return sorted(vc.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def name_hub(stations: pd.DataFrame, ids: list[str]) -> str:
    return " - ".join(name_station(stations, s) for s in ids)


def hubs_stations(stations: pd.DataFrame) -> dict[str, dict]:
    """Hubs generated for the remaining stations (grouping rule at the head of the section)."""
    already = PILOT_STATIONS | {s for d in HUBS.values() for s in d["stations"]}
    rs = pd.read_parquet(NETWORK_STATIONS, columns=["osm_type", "osm_id", "stop_area_group_id"])
    m = stations.merge(rs, on=["osm_type", "osm_id"], how="left")
    st = m[~m.station_id.isin(already)]
    g = st.groupby("station_id").agg(x=("x", "mean"), y=("y", "mean"),
                                     n_lines=("line", "nunique"),
                                     sag=("stop_area_group_id",
                                          lambda v: frozenset(int(a) for a in v.dropna())))
    g = g.sort_index()
    ids = list(g.index)
    names = {s: name_station(stations, s) for s in ids}
    U = Graph()
    rationales: dict[frozenset, str] = {}
    for i, a in enumerate(ids):
        U.r(a)
        for b in ids[i + 1:]:
            d = math.hypot(g.at[a, "x"] - g.at[b, "x"], g.at[a, "y"] - g.at[b, "y"])
            if d >= DIST_GROUPING_M:
                continue
            ra, rb = root(names[a]), root(names[b])
            common = g.at[a, "sag"] & g.at[b, "sag"]
            same_root = bool(ra and rb and (ra <= rb or rb <= ra))
            if common or same_root:
                U.u(a, b)
                rationales[frozenset((a, b))] = (
                    f"{a} / {b} : {d:.0f} m, "
                    + " et ".join(([f"stop_area_group {', '.join(str(x) for x in sorted(common))}"]
                                   if common else []) + (["same name root"] if same_root else [])))
    comp: dict[str, list[str]] = defaultdict(list)
    for s in ids:
        comp[U.r(s)].append(s)
    out: dict[str, dict] = {}
    for members in comp.values():
        members = sorted(members)
        pid = sorted(members, key=lambda s: (-g.at[s, "n_lines"], len(s), s))[0]
        lines = sort_lines(stations.loc[stations.station_id.isin(members), "line"])
        rule = [v for k, v in sorted(rationales.items(), key=lambda kv: sorted(kv[0]))
                 if k <= set(members)]
        out[pid] = {"stations": members, "lines": lines, "display_name": name_hub(stations, members),
                    "regroupement": rule}
    collision = set(out) & set(HUBS)
    assert not collision, f"colliding hub identifiers: {collision}"
    return dict(sorted(out.items()))


def query_batch(blocks: list[tuple[str, list[str], tuple]]) -> str:
    """Union of the requete_pole statements for several footprints (same filters, same outputs)."""
    body = []
    for hub, ids, bb in blocks:
        body.append(f"  /* pole={hub} stations={','.join(ids)} */")
        body += [l for l in query_hub(bb).split("\n")
                  if l.startswith("  nwr[") or l.startswith("  relation[")]
    return f"""{Q.HEADER}
(
{chr(10).join(body)}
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


def batches_in_cache() -> dict[str, list[tuple[str, list[str], tuple]]]:
    out = {}
    for p in sorted(overpass.RAW_DIR.glob("poles_lot_*.overpassql")):
        display_name = p.name[: -len(".overpassql")]
        if not overpass.in_cache(display_name):
            continue
        out[display_name] = [(m.group(1), m.group(2).split(","), tuple(float(v) for v in m.groups()[2:]))
                    for m in _BATCH_RE.finditer(p.read_text(encoding="utf-8"))]
    return out


def plan_batches(centers: dict[str, tuple[float, float]], size: int) -> list[list[str]]:
    """Successive bisections (widest axis, median) until <= taille hubs per batch."""
    def section(ids: list[str]) -> list[list[str]]:
        if len(ids) <= size:
            return [sorted(ids)]
        xs = [centers[i][0] for i in ids]
        ys = [centers[i][1] for i in ids]
        axis = 0 if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else 1
        ids = sorted(ids, key=lambda i: (centers[i][axis], i))
        k = len(ids) // 2
        return section(ids[:k]) + section(ids[k:])
    return section(sorted(centers)) if centers else []


def _num_batch(display_name: str) -> int:
    return int(display_name.rsplit("_", 1)[1])


def download_stations(stations: pd.DataFrame, new: dict[str, dict], network: bool,
                         verbeux: bool = True) -> tuple[dict, dict, dict]:
    """Returns (batches {name: (doc, blocks)}, footprints {pole: {...}}, states {pole: str}).
    Without network: only cached batches are read; hubs not covered are not extracted."""
    _politique_network()
    batches: dict[str, tuple[dict | None, list]] = {}
    footprints, states = {}, {}
    caches = batches_in_cache()
    covered = set()
    for display_name, blocks in caches.items():
        doc = overpass.query(display_name, overpass.paths(display_name)["ql"].read_text(encoding="utf-8"),
                               verbeux=verbeux)
        batches[display_name] = (doc, blocks)
        for hub, ids, bb in blocks:
            covered.add(hub)
            bb_calc, manq = computed_footprint(stations, ids) if hub in new else (None, [])
            footprints[hub] = {"bbox": bb, "bbox_recalculee": bb_calc or bb,
                              "stations_absentes_du_modele": manq, "cache": display_name,
                              "stations_cache": ids}
            states[hub] = "cache"
    remaining = {p: d for p, d in new.items() if p not in covered}
    bbs = {p: computed_footprint(stations, d["stations"]) for p, d in remaining.items()}
    centers = {p: ((b[0][1] + b[0][3]) / 2, (b[0][0] + b[0][2]) / 2) for p, b in bbs.items()}
    n0 = max((_num_batch(n) for n in caches), default=0)
    for k, members in enumerate(plan_batches(centers, STATIONS_BY_BATCH), n0 + 1):
        display_name = f"poles_lot_{k:02d}"
        blocks = [(p, remaining[p]["stations"], bbs[p][0]) for p in members]
        for p, ids, bb in blocks:
            footprints[p] = {"bbox": bb, "bbox_recalculee": bb,
                           "stations_absentes_du_modele": bbs[p][1], "cache": display_name,
                           "stations_cache": ids}
        if not network:
            previous = [e for e in overpass.failures() if e.get("display_name") == display_name]
            msg = ("not extracted: " + " | ".join(
                f"{e['date'][:16]} " + ", ".join(j["diagnostic"] for j in e["trials"])
                for e in previous)) if previous else "not extracted: no raw file in cache"
            for p in members:
                states[p] = msg
            continue
        try:
            doc = overpass.query(display_name, query_batch(blocks), verbeux=verbeux)
            batches[display_name] = (doc, blocks)
            for p in members:
                states[p] = "downloaded"
        except overpass.OverpassFailure as exc:
            for p in members:
                states[p] = f"echec : {exc}"[:400]
            print(f"[poles] {display_name} not extracted: {exc}", file=sys.stderr)
    return batches, footprints, states


def _geom_wgs(e: dict):
    """Raw WGS84 geometry (lon, lat) of a node or way returned by `out geom`."""
    if "lat" in e and "lon" in e:
        return Point(e["lon"], e["lat"])
    g = [(p["lon"], p["lat"]) for p in e.get("geometry", []) or [] if p]
    if len(g) >= 2:
        return LineString(g)
    if len(g) == 1:
        return Point(g[0])
    return None


def distribute(doc: dict, blocks: list[tuple[str, list[str], tuple]]) -> dict[str, dict]:
    """Overpass sub-documents per hub of a batch (rule at the head of the section)."""
    T = osm.by_type(doc)
    frames = {p: box(bb[1], bb[0], bb[3], bb[2]) for p, _, bb in blocks}
    attrib: dict[str, set] = {p: set() for p in frames}
    for typ in ("node", "way"):
        for i, e in T[typ].items():
            g = _geom_wgs(e)
            if g is None:
                continue
            for p, c in frames.items():
                if g.intersects(c):
                    attrib[p].add((typ, i))
    rels = T["relation"]
    geoms_rel = {}
    for i, e in rels.items():
        gs = [_geom_wgs(m) for m in e.get("members", []) if m.get("type") in ("node", "way")]
        geoms_rel[i] = [g for g in gs if g is not None]
    for p, c in frames.items():
        for i in sorted(rels):
            if any(g.intersects(c) for g in geoms_rel[i]):
                attrib[p].add(("relation", i))
    # parent relations of a selected object (a single level, like relation(bn/bw/br.o))
    for p in frames:
        selection = set(attrib[p])
        for i, e in rels.items():
            if ("relation", i) not in selection and any(
                    (m.get("type"), m.get("ref")) in selection for m in e.get("members", [])):
                attrib[p].add(("relation", i))
    return {p: {"elements": [T[t][i] for t, i in sorted(attrib[p])]} for p in frames}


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
        q = platforms[platforms["lignes_q"].map(lambda s: li in s).astype(bool)]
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
                   for r in platforms[platforms["lignes_q"].map(lambda s: li in s).astype(bool)].itertuples()}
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
        q = platforms[platforms["lignes_q"].map(lambda s: li in s).astype(bool) & platforms.lvl.notna().astype(bool)]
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


def report(tables: dict, analyses: dict, footprints: dict, states: dict, st: pd.DataFrame,
            section_stations: str = "") -> str:
    out = ["# OSM audit: interiors of the major hubs and of the other stations\n",
           f"Generated by `uv run python -m pipeline.adapters.osm_hubs` on "
           f"{datetime.now(timezone.utc).date().isoformat()}. Source: OpenStreetMap via Overpass "
           "(ODbL, republishable with attribution), one query per major hub, raw files in "
           "`data/raw/osm/poles_<pole>.json` (+ `.sha256`, `.overpassql`, `.meta.json`); the other "
           "model stations are extracted in batches (`poles_lot_<nn>.json`, dedicated section at the end "
           "of the report). "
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
    if section_stations:
        out.append(section_stations)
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
    "`uv run python -m pipeline.adapters.osm_hubs --network` only retries the hubs and batches without "
    "a cached raw file (raw files present are never redone); without `--network`, replay on the cache alone.",
    "Remaining stations: one hub per `station_id` (or per grouped complex, list in the dedicated "
    "section); property `display_name` of the footprints = model names joined by « - ». In dense areas (inner "
    "Paris, stations 100-400 m apart), the footprint of a station often contains corridors, "
    "stairs and entrances of the neighbouring station (Mabillon / Saint-Germain-des-Prés, Rennes / "
    "Saint-Placide): attach an object to its station through the pedestrian graph and the platforms, not through the "
    "seule colonne `hub`.",
    "Remaining stations without any pedestrian object with level < 0: OSM does not describe the interior there (or "
    "describes it without `level`); the entrances (`railway=subway_entrance`) and platforms remain usable.",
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
    # ---- stations restantes (lots)
    new = hubs_stations(st)
    batches, emprises2, etats2 = download_stations(st, new, network="--network" in sys.argv)
    for display_name, (doc, blocks) in batches.items():
        for hub, ids, bb in blocks:
            if hub not in new or new[hub]["stations"] != ids:
                # the cache is authoritative: composition reread from the batch query
                new[hub] = {"stations": ids,
                                  "lines": sort_lines(st.loc[st.station_id.isin(ids), "line"]),
                                  "display_name": name_hub(st, ids),
                                  "regroupement": ["composition reread from the cache " + display_name]}
    new = dict(sorted(new.items()))
    analyses2, indic2, rows2 = {}, {}, {}
    for display_name, (doc, blocks) in sorted(batches.items()):
        under = distribute(doc, blocks)
        for hub, ids, bb in blocks:
            rows2[hub] = build_hub(hub, under[hub], bb)
    for hub, d in new.items():
        if hub not in rows2:
            continue
        lines += rows2[hub]
        g = gpd.GeoDataFrame(pd.DataFrame(rows2[hub], columns=COLS), geometry="geometry", crs=2154)
        analyses2[hub] = analyze(hub, g, st[st.station_id.isin(d["stations"])], ql, d["lines"])
        indic2[hub] = indicators(g)

    objects = gpd.GeoDataFrame(pd.DataFrame(lines, columns=COLS), geometry="geometry", crs=2154)
    osm.INTERIM.mkdir(parents=True, exist_ok=True)
    objects.to_parquet(OUTPUT_OBJECTS, index=False)
    print(f"[poles] {OUTPUT_OBJECTS.relative_to(ROOT)}: {len(objects)} rows, "
          f"{objects.hub.nunique()} hubs")
    feats = []
    for hub, d in HUBS.items():
        s, o_, n, e = footprints[hub]["bbox"]
        feats.append({"type": "Feature", "geometry": mapping(box(o_, s, e, n)), "properties": {
            "hub": hub, "station_ids": d["stations"], "lines": d["lines"],
            "bbox_south_west_north_east": list(footprints[hub]["bbox"]), "margin_m": MARGIN_M,
            "cache": f"data/raw/osm/poles_{hub}.json", "state": states.get(hub),
            "group": group(analyses[hub], d["lines"])[0] if hub in analyses else "not extracted",
            "display_name": name_hub(st, d["stations"])}})
    for hub, d in new.items():
        em = emprises2[hub]
        s, o_, n, e = em["bbox"]
        feats.append({"type": "Feature", "geometry": mapping(box(o_, s, e, n)), "properties": {
            "hub": hub, "station_ids": d["stations"], "lines": d["lines"],
            "bbox_south_west_north_east": list(em["bbox"]), "margin_m": MARGIN_M,
            "cache": f"data/raw/osm/{em['cache']}.json", "state": etats2.get(hub),
            "group": group(analyses2[hub], d["lines"])[0] if hub in analyses2 else "not extracted",
            "display_name": d["display_name"]}})
    OUTPUT_FOOTPRINTS.write_text(json.dumps({"type": "FeatureCollection", "name": "hubs_footprints",
                                           "crs_note": "WGS84 (EPSG:4326)", "features": feats},
                                          ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[poles] {OUTPUT_FOOTPRINTS.relative_to(ROOT)}")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    section = report_stations(new, analyses2, indic2, emprises2, etats2, batches, objects, st)
    REPORT.write_text(report({}, analyses, footprints, states, st, section), encoding="utf-8")
    print(f"[poles] {REPORT.relative_to(ROOT)}")
    return 0


# --------------------------------------------------------------------------- stations: audit

UNDERGROUND_NATURES = ["corridor", "stair", "escalator", "elevator",
                      "space_polygonal", "access"]
NATURES_PLATFORM = ("platform_polygon", "platform_line", "platform_point")


def indicators(g: gpd.GeoDataFrame) -> dict:
    """Summary indicators of a hub (retained objects only, tags as they are)."""
    o = g[g["selection"] == "object"]
    lvl = o["level"].map(floor_levels)
    cnt = o["nature"].value_counts()
    esc = o["nature"].isin(["stair", "escalator"])
    platform = o["nature"].isin(NATURES_PLATFORM)
    pedestrian = o["nature"].isin(PEDESTRIAN_NATURES)
    neg = lvl.map(lambda v: v is not None and min(v) < 0)
    return {"comptes": {k: int(cnt.get(k, 0)) for k in UNDERGROUND_NATURES},
            "n_esc": int(esc.sum()), "n_esc_level": int((esc & lvl.notna()).sum()),
            "n_platforms": int(platform.sum()), "n_quais_level": int((platform & lvl.notna()).sum()),
            "n_pieton_negatif": int((pedestrian & neg).sum()),
            "n_pieton_negatif_hors_quais": int((pedestrian & neg & ~platform).sum())}


def report_stations(new, analyses, indic, footprints, states, batches, objects, st) -> str:
    out = ["## Remaining stations (excluding the pilot and the 12 hubs)\n"]
    sizes = {n: overpass.meta(n) for n in batches}
    n_planned_batches = sorted({footprints[p]["cache"] for p in new if p in footprints})
    failure = [n for n in n_planned_batches if n not in batches]
    vol = sum(m.get("octets", 0) for m in sizes.values()) / 1e6
    out.append(
        f"{len(new)} hubs generated from `rail_stations.parquet` (one per `station_id`, excluding "
        f"pilot {', '.join(sorted(PILOT_STATIONS))} and excluding stations of the 12 hubs), downloaded in "
        f"{len(n_planned_batches)} Overpass batches of at most {STATIONS_BY_BATCH} footprints "
        f"(`data/raw/osm/poles_lot_<nn>.json`, {vol:.1f} MB in total, main server only); "
        f"batches not extracted: {', '.join(failure) if failure else 'none'}. Hubs extracted: "
        f"{len(analyses)}/{len(new)}.\n")
    out.append("### Method specific to the remaining stations\n")
    out += [
        f"- Footprint: as for the 12 hubs (rectangle of the model points + {MARGIN_M:.0f} m, "
        "WGS84 rounded outwards).",
        f"- Grouping (agent's rule): two `station_id` form the same hub if their points "
        f"are less than {DIST_GROUPING_M:.0f} m apart AND (same OSM `stop_area_group` relation, read "
        "in `network_stations.parquet`, OR same name root: significant words of one included "
        "in those of the other, generic words « gare », « paris », « rer », articles and letters "
        "removed). Distance alone is not enough: Mabillon and Saint-Germain-des-Prés are 89 m apart, "
        "Rennes and Saint-Placide 135 m, without an interchange. Group identifier: the station "
        "with the most lines, then the shortest identifier. `display_name`: station names joined "
        "par « - ».",
        "- Batch: union of the `query_hub` statements repeated for each footprint (identical filters and "
        "outputs), preceded by a comment `/* pole=… stations=… */` that lets the replay "
        "reread the composition of the batch from the cache. Batches formed by successive bisections of the "
        "footprint centres (longest axis, median).",
        "- Local distribution: node or way assigned to each hub whose footprint (WGS84) intersects "
        "its geometry; relation, if the geometry of one of its members intersects it, or if it is "
        "the direct parent of an assigned object (equivalent of `relation(bn/bw/br.o)`). A parent "
        "relation can thus carry its full geometry (returned for another hub of the batch) where an "
        "isolated query would have returned it only without geometry.",
        "- Table columns: counts by `nature` (corridors = lines, polygonal spaces = halls "
        "and area corridors, entrances = `railway=subway_entrance|train_station_entrance`); « pedestrian "
        "level<0 » = corridors, stairs, escalators, moving walkways, lifts, spaces "
        "with a negative `level`, platforms excluded; stairs with level = fixed stairs and escalators "
        "with a usable `level`; platforms with level = platforms (polygon, line, point) with a usable `level`; "
        "audit group = same rule as for the 12 hubs.\n"]
    grp = [(p, d) for p, d in new.items() if len(d["stations"]) > 1]
    out.append(f"### Station groups ({len(grp)})\n")
    for p, d in grp:
        out.append(f"- `{p}` : {', '.join(d['stations'])} ({d['display_name']}) ; lignes {', '.join(d['lines'])} ; "
                   + " ; ".join(d["regroupement"]))
    out.append("")
    # pilote
    frame_pil = osm.footprint_l93(Q.FOOTPRINT_PILOT)
    in_pil = sorted({s for s, x, y in zip(st.station_id, st.x, st.y)
                       if frame_pil.contains(Point(x, y)) and s not in PILOT_STATIONS})
    if in_pil:
        out.append(f"Stations outside the Châtelet-Les Halles complex but whose point is in the footprint "
                   f"of the pilot: {', '.join(in_pil)}; they have their own hub here (their objects "
                   "figurent aussi dans `pilot_objects`).\n")
    # lots
    out.append("### Lots\n")
    lines_l = []
    for n in n_planned_batches:
        members = [p for p in new if footprints.get(p, {}).get("cache") == n]
        m = sizes.get(n, {})
        lines_l.append([n, len(members), f"{m.get('octets', 0) / 1e6:.1f}" if m else "–",
                         (m.get("date_download") or "")[:16] or "–",
                         "extrait" if n in batches else states.get(members[0], "not extracted")[:120]])
    out.append(osm_audit_table(["batch", "hubs", "Mo", "downloaded (UTC)", "state"], lines_l))
    out.append("")
    hist = [e for e in overpass.failures() if e.get("display_name", "").startswith("poles_lot_")
            and not overpass.in_cache(e["display_name"])]
    if hist:
        out.append("Recorded failures of batches without a raw file (`_echecs.jsonl`); their hubs were rescheduled "
                   "in a later batch on the `--network` replay: " + " ; ".join(
                       f"{e['display_name']} {e['date'][:16]} ({', '.join(j['diagnostic'] for j in e['trials'])})"
                       for e in hist) + ".\n")
    # summary table
    out.append("### Summary by hub\n")
    rows = []
    for p, d in new.items():
        if p not in analyses:
            rows.append([p, d["display_name"], ", ".join(d["lines"])] + ["–"] * 9 + [states.get(p, "not extracted")[:60]])
            continue
        i, r = indic[p], analyses[p]
        c = i["comptes"]
        rows.append([p, d["display_name"], ", ".join(d["lines"]), c["corridor"], c["stair"],
                     c["escalator"], c["elevator"], c["space_polygonal"], c["access"],
                     i["n_pieton_negatif_hors_quais"],
                     f"{i['n_esc_level']}/{i['n_esc']}" if i["n_esc"] else "–",
                     f"{i['n_quais_level']}/{i['n_platforms']}" if i["n_platforms"] else "–",
                     group(r, d["lines"])[0]])
    out.append(osm_audit_table(["hub", "display_name", "lines", "corridors", "stairs", "escal.",
                                "elevators", "espaces polyg.", "entrances", "pedestrian level<0",
                                "stairs with level", "platforms with level", "groupe d'audit"], rows))
    out.append("")
    # bilan
    gcount = Counter(group(analyses[p], new[p]["lines"])[0] for p in analyses)
    with_ = [p for p in analyses if indic[p]["n_pieton_negatif_hors_quais"] > 0]
    top = sorted(analyses, key=lambda p: (-indic[p]["n_pieton_negatif_hors_quais"], p))[:10]
    out.append("### Bilan\n")
    out.append("Audit groups: " + ", ".join(f"{k} {v}" for k, v in gcount.most_common()) + ".\n")
    out.append(f"Hubs with at least one pedestrian object with `level` < 0 excluding platforms: {len(with_)}/"
               f"{len(analyses)}. The best described (pedestrian objects with level < 0): "
               + ", ".join(f"{p} ({indic[p]['n_pieton_negatif_hors_quais']})" for p in top) + ".\n")
    sub = objects[objects.hub.isin(list(analyses))]
    dup = sub.groupby(["osm_type", "osm_id"]).hub.nunique()
    out.append(f"Objects present in several hubs (overlapping footprints): {int((dup > 1).sum())} "
               f"out of {len(dup)} distinct objects; deduplicate by (osm_type, osm_id).\n")
    # inconsistencies
    out.append("### Tag inconsistencies (recorded, not corrected)\n")
    agg: Counter = Counter()
    lines_inc = []
    for p in analyses:
        inc = analyses[p]["incoherences"]
        for x in inc:
            agg[re.sub(r"\s*\(ex\..*$", "", re.sub(r"^\d+(/\d+)?\s*", "", x)).split(" : ")[0]] += 1
        if inc:
            lines_inc.append(f"- `{p}` : " + " ; ".join(inc))
    out.append("Types of inconsistency (number of hubs concerned): "
               + ("; ".join(f"{k} ({v})" for k, v in agg.most_common()) or "none") + ".\n")
    out += lines_inc
    out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
