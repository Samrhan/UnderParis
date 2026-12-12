"""OSM Cartographer: Overpass extraction -> intermediate GeoParquet tables (EPSG:2154).

Replayable:  uv run python -m pipeline.adapters.osm
  1. downloads (or rereads from the data/raw/osm/ cache) the Overpass responses;
  2. writes data/interim/osm/*.parquet;
  3. writes reports/audit_osm.md.

OSM geometries are taken as they are (no correction); the
inconsistencies are recorded in the audit.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import polygonize, unary_union

from . import osm_queries as Q
from . import overpass

ROOT = overpass.ROOT
INTERIM = ROOT / "data" / "interim" / "osm"
REPORT = ROOT / "reports" / "audit_osm.md"
EPSG = 2154
_T = Transformer.from_crs(4326, EPSG, always_xy=True)

LINES_METRO = ["M1", "M2", "M3", "M3bis", "M4", "M5", "M6", "M7", "M7bis",
                "M8", "M9", "M10", "M11", "M12", "M13", "M14"]
LINES_RER = ["RER A", "RER B", "RER C", "RER D", "RER E"]
LINES = LINES_METRO + LINES_RER


def label_relation(tags: dict) -> str | None:
    """Line label ("M4", "M3bis", "RER B") of a line relation, otherwise None."""
    ref = (tags.get("ref") or "").strip()
    if tags.get("route") == "subway" or tags.get("route_master") == "subway":
        lab = "M" + ref.replace(" ", "").lower()
        return lab if lab in LINES_METRO else None
    if tags.get("route") == "train" or tags.get("route_master") == "train":
        lab = "RER " + ref.upper()
        if lab in LINES_RER and "RER" in (tags.get("network") or ""):
            return lab
    return None


def relations_of_lines(doc: dict) -> dict[int, dict]:
    return {e["id"]: e for e in doc.get("elements", [])
            if e["type"] == "relation" and e.get("tags", {}).get("type") == "route"}


def download(verbeux: bool = True) -> tuple[dict[str, dict], list[str]]:
    """Loads all raw responses (cache or network). Returns (raw, failures)."""
    raw: dict[str, dict] = {}
    failures: list[str] = []

    def obtain(display_name: str, ql: str) -> None:
        try:
            raw[display_name] = overpass.query(display_name, ql, verbeux=verbeux)
        except overpass.OverpassFailure as exc:
            failures.append(str(exc))
            raw[display_name] = {"elements": []}
            print(f"[osm] FAILURE {exc}", file=sys.stderr)

    obtain("reseau_relations", Q.NETWORK_RELATIONS)
    rels = relations_of_lines(raw["reseau_relations"])
    ids_rer = [i for i, e in rels.items()
               if (label_relation(e["tags"]) or "").startswith("RER")]
    ids_lines = [i for i, e in rels.items() if label_relation(e["tags"])]
    obtain("reseau_metro_voies", Q.NETWORK_METRO_TRACKS)
    if ids_rer:
        obtain("network_rer_tracks", Q.network_rer_tracks(ids_rer))
    obtain("reseau_rail_connexe", Q.NETWORK_RAIL_CONNECTED)
    obtain("network_stations", Q.NETWORK_STATIONS)
    obtain("network_stations_footprints", Q.NETWORK_STATIONS_FOOTPRINTS)
    if ids_lines:
        obtain("network_platforms", Q.network_platforms(ids_lines))
    obtain("reseau_eau", Q.NETWORK_WATER)
    obtain("pilot_objects", Q.PILOT_OBJECTS)
    return raw, failures


# --------------------------------------------------------------------------- outils

def join(labels) -> str | None:
    """"M1;M4;RER A" in canonical order; None if empty."""
    known = [l for l in LINES if l in labels]
    return ";".join(known) if known else None


def other(labels) -> str | None:
    rest = sorted(l for l in labels if l not in LINES)
    return ";".join(rest) if rest else None


def tags_json(t: dict | None) -> str:
    return json.dumps(t or {}, ensure_ascii=False, sort_keys=True)


def by_type(doc: dict) -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {"node": {}, "way": {}, "relation": {}}
    for e in doc.get("elements", []):
        prec = out[e["type"]].get(e["id"])
        if prec is None or len(e) > len(prec):
            out[e["type"]][e["id"]] = e
    return out


def inside(footprint, lat: float, lon: float) -> bool:
    return footprint[0] <= lat <= footprint[2] and footprint[1] <= lon <= footprint[3]


def point_l93(lon: float, lat: float) -> Point:
    return Point(*_T.transform(lon, lat))


def coords_l93(geom: list[dict]) -> list[tuple[float, float]]:
    xs, ys = _T.transform([g["lon"] for g in geom], [g["lat"] for g in geom])
    return list(zip(xs, ys))


def footprint_l93(footprint) -> Polygon:
    s, o, n, e = footprint
    return Polygon(coords_l93([{"lat": a, "lon": b} for a, b in
                               [(s, o), (s, e), (n, e), (n, o), (s, o)]]))


def normalize(display_name: str | None) -> str:
    if not isinstance(display_name, str) or not display_name:
        return ""
    s = unicodedata.normalize("NFKD", display_name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def true(v) -> bool:
    """Is a tunnel/bridge/covered... tag filled in and different from 'no'?
    (None and NaN, a missing value in a pandas column, count as not filled in)"""
    return isinstance(v, str) and v != "no"


def gdf(lines: list[dict], columns: list[str]) -> gpd.GeoDataFrame:
    df = pd.DataFrame(lines, columns=columns)
    return gpd.GeoDataFrame(df, geometry="geometry", crs=EPSG)


def polygon_relation(rel: dict) -> Polygon | MultiPolygon | None:
    """Assembles a multipolygon from the members (geometry provided by `out geom`)."""
    ext, int_ = [], []
    for m in rel.get("members", []):
        if m["type"] != "way" or not m.get("geometry"):
            continue
        g = [p for p in m["geometry"] if p]
        if len(g) < 2:
            continue
        (int_ if m.get("role") == "inner" else ext).append(LineString(coords_l93(g)))
    if not ext:
        return None
    polys = list(polygonize(unary_union(ext)))
    if not polys:
        return None
    surf = unary_union(polys)
    if int_:
        holes = list(polygonize(unary_union(int_)))
        if holes:
            surf = surf.difference(unary_union(holes))
    if surf.is_empty:
        return None
    return surf


# --------------------------------------------------------------------------- lignes

class Lines:
    """Memberships taken from line relations (route=subway, route=train RER)."""

    def __init__(self, doc: dict):
        self.relations = relations_of_lines(doc)
        self.track: dict[int, set[str]] = defaultdict(set)
        self.stop: dict[int, set[str]] = defaultdict(set)
        self.platform: dict[tuple[str, int], set[str]] = defaultdict(set)
        for e in self.relations.values():
            lab = label_relation(e["tags"]) or (e["tags"].get("ref") or "?")
            for m in e.get("members", []):
                role = m.get("role") or ""
                if role.startswith("platform"):
                    self.platform[(m["type"], m["ref"])].add(lab)
                elif role.startswith("stop"):
                    if m["type"] == "node":
                        self.stop[m["ref"]].add(lab)
                elif m["type"] == "way":
                    self.track[m["ref"]].add(lab)


def propagate(assigned: dict[int, frozenset], free: set[int],
             nodes: dict[int, list[int]]) -> dict[int, tuple[frozenset | None, frozenset]]:
    """Assigns tracks without a relation by connectivity.

    `free` tracks linked to each other by shared nodes form
    components. A component receives the lines of its assigned neighbours if
    all these neighbours carry exactly the same set of lines; otherwise nothing.
    Returns {way: (lines or None, union of neighbouring lines)}.
    """
    by_node: dict[int, list[int]] = defaultdict(list)
    for w in list(assigned) + list(free):
        for n in set(nodes[w]):
            by_node[n].append(w)
    seen: set[int] = set()
    res: dict[int, tuple[frozenset | None, frozenset]] = {}
    for departure in sorted(free):
        if departure in seen:
            continue
        comp, stack, neighbors = [], [departure], set()
        seen.add(departure)
        while stack:
            w = stack.pop()
            comp.append(w)
            for n in set(nodes[w]):
                for w2 in by_node[n]:
                    if w2 in assigned:
                        neighbors.add(assigned[w2])
                    elif w2 not in seen:
                        seen.add(w2)
                        stack.append(w2)
        union = frozenset().union(*neighbors) if neighbors else frozenset()
        choice = next(iter(neighbors)) if len(neighbors) == 1 else None
        for w in comp:
            res[w] = (choice, union)
    return res


def cut(el: dict, footprint) -> list[tuple[list[int], list[dict]]]:
    """Clips a way to the footprint, to the nearest node: we keep the segments that have at
    least one end inside the footprint (so the way overshoots by at most one segment)."""
    nodes, geom = el["nodes"], el["geometry"]
    within = [inside(footprint, g["lat"], g["lon"]) for g in geom]
    if all(within):
        return [(nodes, geom)]
    spans, yard = [], None
    for i in range(len(nodes) - 1):
        if within[i] or within[i + 1]:
            yard = [i, i + 1] if yard is None else [yard[0], i + 1]
        elif yard:
            spans.append(yard)
            yard = None
    if yard:
        spans.append(yard)
    return [(nodes[a:b + 1], geom[a:b + 1]) for a, b in spans]


# --------------------------------------------------------------------------- voies

COLS_TRACKS = ["osm_id", "geometry", "node_ids", "railway", "service", "usage", "tunnel",
              "bridge", "covered", "cutting", "embankment", "layer", "level", "lines",
              "name", "maxspeed", "gauge", "electrified", "tags",
              # added columns
              "network", "line_source", "neighboring_lines", "other_lines", "part",
              "cut", "jumps", "line_tag"]
JUMPS_SURFACE = 2
TAGS_TRACKS = ["railway", "service", "usage", "tunnel", "bridge", "covered", "cutting",
              "embankment", "layer", "level", "name", "maxspeed", "gauge", "electrified"]


def line_by_tags(t: dict) -> str | None:
    """Line read from the name/ref tags of the track ("Métro 7", "RER B", ref=RERA).

    Indication only: it does not feed `lines` (relation or propagation),
    and may fall outside the list M1..M14 (e.g. "M15" for Grand Paris Express tracks).
    """
    display_name, ref = t.get("name") or "", t.get("ref") or ""
    if t.get("railway") == "subway":
        m = re.match(r"^M[ée]tro (\d{1,2})\s?(bis)?\b", display_name) or re.match(r"^(\d{1,2})\s?(bis)?$", ref)
        if m:
            return f"M{int(m.group(1))}{'bis' if m.group(2) else ''}"
        m = re.search(r"\bLigne (\d{1,2})\b", display_name)
        return f"M{int(m.group(1))}" if m else None
    m = re.match(r"^RER ([A-E])\b", display_name) or re.match(r"^RER\s?([A-E])$", ref)
    return f"RER {m.group(1)}" if m else None


def build_tracks(raw: dict, L: Lines) -> gpd.GeoDataFrame:
    metro = by_type(raw["reseau_metro_voies"])["way"]
    rer_all = by_type(raw.get("network_rer_tracks", {}))["way"]
    rer = {i: e for i, e in rer_all.items()
           if any(l in LINES_RER for l in L.track.get(i, ()))}
    cand_all = by_type(raw["reseau_rail_connexe"])["way"]

    def in_paris(el) -> bool:
        g = el["geometry"]
        return 2 * sum(inside(Q.FOOTPRINT_PARIS, p["lat"], p["lon"]) for p in g) >= len(g)

    def eligible(el) -> bool:
        t = el.get("tags", {})
        underground = true(t.get("tunnel")) or true(t.get("covered"))
        return underground or ("service" in t and in_paris(el))

    cand = {i: e for i, e in cand_all.items() if i not in rer and eligible(e)}

    # Connected RER tracks: breadth-first search from the relation tracks, through
    # the candidates. An underground track is kept whatever its
    # distance; a surface service track (within Paris) only if it is at most
    # JUMPS_SURFACE tracks away from a relation track (crossover, then passing
    # loop), so as not to pull in the surface track fans of the major stations.
    by_node: dict[int, list[int]] = defaultdict(list)
    for i, e in cand.items():
        for n in set(e["nodes"]):
            by_node[n].append(i)
    jumps: dict[int, int] = {}
    front = {n for e in rer.values() for n in e["nodes"]}
    seen_n = set(front)
    floor_level = 0
    while front:
        floor_level += 1
        next_: set[int] = set()
        for n in front:
            for w in by_node.get(n, ()):
                if w in jumps:
                    continue
                t = cand[w].get("tags", {})
                underground = true(t.get("tunnel")) or true(t.get("covered"))
                if not underground and floor_level > JUMPS_SURFACE:
                    continue
                jumps[w] = floor_level
                for n2 in cand[w]["nodes"]:
                    if n2 not in seen_n:
                        seen_n.add(n2)
                        next_.add(n2)
        front = next_
    connected = set(jumps)

    lines: list[dict] = []

    def add(network: str, ways: dict[int, dict], assigned: dict[int, frozenset],
                propagated: dict[int, tuple[frozenset | None, frozenset]]) -> None:
        for i in sorted(ways):
            el = ways[i]
            t = el.get("tags", {})
            if i in assigned:
                labs, source, vois = assigned[i], "relation", None
            else:
                choice, union = propagated.get(i, (None, frozenset()))
                labs = choice or frozenset()
                source = "propagation" if choice else None
                vois = join(union) if not choice else None
            spans = cut(el, Q.FOOTPRINT_NETWORK)
            for k, (nds, geom) in enumerate(spans):
                if len(nds) < 2:
                    continue
                lines.append({
                    "osm_id": i, "geometry": LineString(coords_l93(geom)),
                    "node_ids": [int(n) for n in nds],
                    **{c: t.get(c) for c in TAGS_TRACKS},
                    "lines": join(labs), "tags": tags_json(t),
                    "network": network, "line_source": source, "neighboring_lines": vois,
                    "other_lines": other(labs), "part": k,
                    "cut": len(spans) > 1 or len(nds) < len(el["nodes"]),
                    "jumps": jumps.get(i, 0) if network == "rer" else None,
                    "line_tag": line_by_tags(t),
                })

    # metro
    a_metro = {i: frozenset(L.track[i]) for i in metro if L.track.get(i)}
    free = set(metro) - set(a_metro)
    nds = {i: e["nodes"] for i, e in metro.items()}
    add("metro", metro, a_metro, propagate(a_metro, free, nds))
    # RER
    all_rer = {**rer, **{i: cand[i] for i in connected}}
    a_rer = {i: frozenset(l for l in L.track[i] if l in LINES_RER) for i in rer}
    nds = {i: e["nodes"] for i, e in all_rer.items()}
    add("rer", all_rer, a_rer, propagate(a_rer, set(connected), nds))
    g = gdf(lines, COLS_TRACKS)
    g["jumps"] = g["jumps"].astype("Int64")
    return g


# --------------------------------------------------------------------------- nodes

COLS_NODES = ["osm_id", "geometry", "type", "lines", "name", "ref", "tags",
               "lines_source", "num_tracks"]


def type_node(t: dict) -> str | None:
    rw = set((t.get("railway") or "").split(";"))
    if "switch" in rw:
        return "switch"
    if "railway_crossing" in rw:
        return "crossing"
    if "buffer_stop" in rw:
        return "buffer_stop"
    if "stop" in rw or t.get("public_transport") == "stop_position":
        return "stop_position"
    return None


def index_nodes_tracks(tracks: gpd.GeoDataFrame) -> dict[int, list[int]]:
    idx: dict[int, list[int]] = defaultdict(list)
    for k, nds in enumerate(tracks["node_ids"]):
        for n in set(nds):
            idx[n].append(k)
    return idx


def build_nodes(raw: dict, L: Lines, tracks: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    nodes: dict[int, dict] = {}
    for display_name in ("reseau_metro_voies", "network_rer_tracks", "reseau_rail_connexe",
                "network_stations"):
        for i, e in by_type(raw.get(display_name, {}))["node"].items():
            nodes.setdefault(i, e)
    idx = index_nodes_tracks(tracks)
    ln_tracks = tracks["lines"].tolist()
    lines = []
    for i in sorted(nodes):
        e = nodes[i]
        t = e.get("tags", {})
        typ = type_node(t)
        if typ is None:
            continue
        on = idx.get(i, [])
        labs_rel = {l for l in L.stop.get(i, ()) if l in LINES}
        if not on and not labs_rel:
            continue                        # node outside the extracted metro/RER network
        labs_tracks = {l for k in on for l in split(ln_tracks[k])}
        if typ == "stop_position" and labs_rel:
            labs, source = labs_rel, "relation"
        else:
            labs, source = labs_tracks, ("tracks" if labs_tracks else None)
        lines.append({"osm_id": i, "geometry": point_l93(e["lon"], e["lat"]), "type": typ,
                       "lines": join(labs), "name": t.get("name"), "ref": t.get("ref"),
                       "tags": tags_json(t), "lines_source": source, "num_tracks": len(on)})
    return gdf(lines, COLS_NODES)


# --------------------------------------------------------------------------- stops

def split(v) -> set[str]:
    return set(v.split(";")) if isinstance(v, str) and v else set()


def mode_of(line: str) -> str:
    return "rer" if line.startswith("RER") else "metro"


class Stops:
    """stop_area, stop_area_group and lines of the stop positions."""

    def __init__(self, doc: dict, nodes: gpd.GeoDataFrame):
        self.T = by_type(doc)
        rel = self.T["relation"]
        self.sa = {i: e for i, e in rel.items()
                   if e.get("tags", {}).get("public_transport") == "stop_area"}
        self.sag = {i: e for i, e in rel.items()
                    if e.get("tags", {}).get("public_transport") == "stop_area_group"}
        self.sa_of: dict[tuple[str, int], list[int]] = defaultdict(list)
        for i in sorted(self.sa):
            for m in self.sa[i].get("members", []):
                self.sa_of[(m["type"], m["ref"])].append(i)
        self.group_of: dict[int, int] = {}
        for i in sorted(self.sag):
            for m in self.sag[i].get("members", []):
                if m["type"] == "relation":
                    self.group_of.setdefault(m["ref"], i)
        arr = nodes[nodes["type"] == "stop_position"]
        self.lines_stop: dict[int, set[str]] = {
            int(i): split(l) for i, l in zip(arr["osm_id"], arr["lines"]) if l}
        self.xy_stop: dict[int, Point] = dict(zip(arr["osm_id"].astype(int), arr.geometry))
        self.name_stop: dict[int, str] = {
            int(i): normalize(n) for i, n in zip(arr["osm_id"], arr["name"])}
        self.stops_sa: dict[int, list[int]] = {}
        self.lines_sa: dict[int, set[str]] = {}
        for i, e in self.sa.items():
            ids = [m["ref"] for m in e.get("members", [])
                   if m["type"] == "node" and m["ref"] in self.lines_stop]
            self.stops_sa[i] = ids
            self.lines_sa[i] = set().union(*(self.lines_stop[a] for a in ids)) if ids else set()

    def main_sa(self, key: tuple[str, int], mode: str | None = None) -> int | None:
        """stop_area of an object; failing uniqueness, the one that carries lines of the mode."""
        airlock = self.sa_of.get(key, [])
        if not airlock:
            return None
        if mode:
            for s in airlock:
                if any(mode_of(l) == mode for l in self.lines_sa.get(s, ())):
                    return s
        return airlock[0]


def position(e: dict) -> Point | None:
    if "lat" in e:
        return point_l93(e["lon"], e["lat"])
    c = e.get("center")
    if c:
        return point_l93(c["lon"], c["lat"])
    return None


EXCLUDED_AMENITY = ("ferry_terminal", "bus_station", "bicycle_parking")
EXCLUDED_RAILWAY = ("tram_stop", "proposed", "construction", "stop")
EXCLUDED_STATION = ("light_rail", "tram", "funicular", "monorail", "miniature")


def outside_service(t: dict) -> bool:
    return (t.get("railway") in ("abandoned", "disused") or "abandoned" in t or "disused" in t
            or normalize(t.get("name")).startswith("ancienne station"))


def is_station(t: dict) -> bool:
    """Metro or rail station object (not a stop position, a tram, a ferry, a bus)."""
    rw = t.get("railway")
    if t.get("amenity") in EXCLUDED_AMENITY or t.get("ferry") == "yes" \
            or rw in EXCLUDED_RAILWAY or t.get("station") in EXCLUDED_STATION \
            or t.get("aerialway") or t.get("public_transport") == "stop_area":
        return False
    if t.get("public_transport") == "stop_position" and rw not in ("station", "halt"):
        return False
    rail = t.get("train") == "yes" or t.get("subway") == "yes" or rw in ("station", "halt") \
        or t.get("station") in ("subway", "train")
    if not rail and (t.get("tram") == "yes" or t.get("bus") == "yes"):
        return False
    return rw in ("station", "halt") or t.get("public_transport") == "station" \
        or t.get("station") == "subway"


def modes_tags(t: dict) -> set[str]:
    """Modes that a station may carry according to its tags."""
    m = set()
    if t.get("station") == "subway" or t.get("subway") == "yes":
        m.add("metro")
    if t.get("train") == "yes" or t.get("station") == "train":
        m.add("rer")
    if not m:
        m = {"rer"} if t.get("railway") in ("station", "halt") else {"metro", "rer"}
    return m


def names_compatible(a: str, b: str) -> bool:
    """Normalised names equal, or one contained in the other (« Saint-Lazare (Métro 14) »)."""
    if not a or not b:
        return False
    return a == b or f" {a} " in f" {b} " or f" {b} " in f" {a} "


COLS_STATIONS = ["osm_type", "osm_id", "geometry", "name", "lines", "mode", "ref_fr_stif",
                 "ref_fr_ratp", "wikidata", "wikipedia", "stop_area_id", "stop_area_group_id",
                 "tags", "stop_position_ids",
                 # added columns
                 "uic_ref", "lines_source", "object", "outside_service", "other_osm_ids",
                 "footprint_osm_ids", "stop_area_name", "stop_area_ref_fr_stif",
                 "stop_area_wikidata"]
COLS_FOOTPRINTS = ["osm_type", "osm_id", "geometry", "name", "level", "layer", "station_osm_ids",
                 "tags"]
DIST_NAME = 400.0        # m: stops or footprints with the same name attached to a station
DIST_DUPLICATE = 200.0    # m: station nodes with the same name and the same mode merged
DIST_TRACK = 60.0        # m: last resort, nearest track of the mode
DIST_STOP_TRACK = 150.0


def build_stations(raw: dict, A: Stops, tracks: gpd.GeoDataFrame
                        ) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame, dict]:
    stats: Counter = Counter()
    objects = []
    for typ in ("node", "way", "relation"):
        for i in sorted(A.T[typ]):
            e = A.T[typ][i]
            t = e.get("tags", {})
            if not (t.get("railway") in ("station", "halt") or t.get("public_transport") == "station"
                    or t.get("station") == "subway"):
                continue
            if not is_station(t) or position(e) is None:
                stats["objets_station_ecartes_tram_bus_bac_arret"] += 1
                continue
            objects.append({"typ": typ, "id": i, "t": t, "pos": position(e),
                           "modes": modes_tags(t), "display_name": normalize(t.get("name")),
                           "hs": outside_service(t)})

    def primary(o) -> bool:
        return o["typ"] == "node" and (o["t"].get("railway") in ("station", "halt")
                                       or o["t"].get("station") == "subway")

    prim = [o for o in objects if primary(o)]
    sec = [o for o in objects if not primary(o)]

    # merge of duplicate station nodes (same name, same modes, < DIST_DUPLICATE)
    def rank(o):
        t = o["t"]
        return ("ref:FR:STIF" not in t, t.get("public_transport") != "station", o["id"])

    prim.sort(key=rank)
    groups: list[dict] = []
    for o in prim:
        for g in groups:
            if g["display_name"] and g["display_name"] == o["display_name"] and g["modes"] == o["modes"] \
                    and g["hs"] == o["hs"] and g["pos"].distance(o["pos"]) < DIST_DUPLICATE:
                g["other"].append(o)
                stats["noeuds_station_doublons_fusionnes"] += 1
                break
        else:
            groups.append({**o, "other": [], "footprints": []})

    # footprints and other representations (ways public_transport=station...): attachment
    def airlock(o) -> set[int]:
        return set(A.sa_of.get((o["typ"], o["id"]), []))

    for g in groups:
        g["airlock"] = airlock(g).union(*(airlock(x) for x in g["other"]))
    orphans = []
    for o in sec:
        linked = []
        for g in groups:
            if not (o["modes"] & g["modes"]):
                continue
            d = g["pos"].distance(o["pos"])
            if (airlock(o) & g["airlock"] and d < 2 * DIST_NAME) \
                    or (names_compatible(o["display_name"], g["display_name"]) and d < DIST_NAME):
                linked.append(g)
        if linked:
            for g in linked:
                g["footprints"].append(o)
                g["airlock"] |= airlock(o)
            o["stations"] = [g["id"] for g in linked]
        else:
            orphans.append(o)
    for o in orphans:                       # station without a railway=station node
        groups.append({**o, "other": [], "footprints": [], "airlock": airlock(o)})
        o["stations"] = [o["id"]]

    # 1. stops of the stop_area -> nearest station of the same mode in the stop_area
    stops_of: dict[tuple[int, str], list[int]] = defaultdict(list)
    source_of: dict[tuple[int, str], set[str]] = defaultdict(set)
    taken: set[tuple[int, str]] = set()
    for sa_id in sorted(A.sa):
        cands = [k for k, g in enumerate(groups) if sa_id in g["airlock"]]
        for stop in A.stops_sa[sa_id]:
            for mode in sorted({mode_of(l) for l in A.lines_stop[stop]}):
                cm = [k for k in cands if mode in groups[k]["modes"] and not groups[k]["hs"]]
                if not cm or (stop, mode) in taken:
                    continue
                k = min(cm, key=lambda k: groups[k]["pos"].distance(A.xy_stop[stop]))
                stops_of[(k, mode)].append(stop)
                source_of[(k, mode)].add("stop_area")
                taken.add((stop, mode))
    # 2. nearby stops with the same name, not yet attached
    ids_stops = sorted(A.lines_stop)
    for k, g in enumerate(groups):
        if not g["display_name"] or g["hs"]:
            continue
        for stop in ids_stops:
            if A.name_stop.get(stop) != g["display_name"]:
                continue
            if A.xy_stop[stop].distance(g["pos"]) >= DIST_NAME:
                continue
            for mode in sorted({mode_of(l) for l in A.lines_stop[stop]} & g["modes"]):
                if (stop, mode) in taken:
                    continue
                stops_of[(k, mode)].append(stop)
                source_of[(k, mode)].add("nom_proche")
                taken.add((stop, mode))

    tree = STRtree(tracks.geometry.values)
    ln_tracks = tracks["lines"].tolist()
    lines = []

    def line(typ, i, pos, t, labs, mode, sa_id, stops, source, object, g=None):
        sa_t = A.sa[sa_id].get("tags", {}) if sa_id else {}
        return {
            "osm_type": typ, "osm_id": i, "geometry": pos, "name": t.get("name"),
            "lines": join(labs), "mode": mode,
            "ref_fr_stif": t.get("ref:FR:STIF"), "ref_fr_ratp": t.get("ref:FR:RATP"),
            "wikidata": t.get("wikidata"), "wikipedia": t.get("wikipedia"),
            "stop_area_id": sa_id, "stop_area_group_id": A.group_of.get(sa_id),
            "tags": tags_json(t), "stop_position_ids": [int(x) for x in sorted(set(stops))],
            "uic_ref": t.get("uic_ref"), "lines_source": source, "object": object,
            "outside_service": bool(g and g["hs"]),
            "other_osm_ids": [f"node/{x['id']}" for x in g["other"]] if g else [],
            "footprint_osm_ids": [f"{x['typ']}/{x['id']}" for x in g["footprints"]] if g else [],
            "stop_area_name": sa_t.get("name"),
            "stop_area_ref_fr_stif": sa_t.get("ref:FR:STIF"),
            "stop_area_wikidata": sa_t.get("wikidata"),
        }

    def sa_of_line(g, mode, stops):
        with_ = [s for s in sorted(g["airlock"])
                if any(mode_of(l) == mode for l in A.lines_sa.get(s, ()))]
        sa_stops = Counter(s for ar in stops for s in A.sa_of.get(("node", ar), []))
        return (with_ or sorted(g["airlock"]) or [s for s, _ in sa_stops.most_common(1)]
                or [None])[0]

    # pass A: stations whose lines come from their stop positions
    facts: list[tuple[dict, str, set[str], dict]] = []     # (group, mode, lines, table row)
    rest: list[tuple[int, str]] = []
    for k, g in enumerate(groups):
        for mode in ("metro", "rer"):
            if mode not in g["modes"]:
                continue
            stops = stops_of.get((k, mode), [])
            labs = {l for ar in stops for l in A.lines_stop[ar] if mode_of(l) == mode}
            if not labs:
                rest.append((k, mode))
                continue
            source = "+".join(sorted(source_of[(k, mode)]))
            row = line(g["typ"], g["id"], g["pos"], g["t"], labs, mode,
                        sa_of_line(g, mode, stops), stops, source, "station", g)
            lines.append(row)
            facts.append((g, mode, labs, row))
            g["produit"] = True

    # pass B: last resort, nearest track of the mode (only for a station
    # node; a footprint alone is not enough). A station already described by
    # another object (same name within DIST_NAME, or same lines within 250 m)
    # is a duplicate: it is noted in autres_osm_ids, without a new row.
    for k, mode in rest:
        g = groups[k]
        t, pos = g["t"], g["pos"]
        if not primary(g):
            continue
        labs, stops, source = set(), [], None
        close = [j for j in tree.query(pos.buffer(DIST_TRACK), predicate="intersects")
                   if any(mode_of(l) == mode for l in split(ln_tracks[j]))]
        if close:
            j = min(close, key=lambda j: tracks.geometry.values[j].distance(pos))
            labs = {l for l in split(ln_tracks[j]) if mode_of(l) == mode}
            source = "track_close"
        duplicate = None
        for g2, mode2, labs2, row2 in facts:
            if mode2 != mode or g2 is g or g2["hs"] != g["hs"]:
                continue
            d = g2["pos"].distance(pos)
            same_name = names_compatible(g["display_name"], g2["display_name"])
            if (same_name and d < DIST_NAME and (mode == "rer" or not labs or labs <= labs2)) \
                    or (d < 250 and labs and labs <= labs2 and (mode == "rer" or same_name)):
                duplicate = row2
                break
        if duplicate is not None:
            duplicate["other_osm_ids"] = duplicate["other_osm_ids"] + [f"{g['typ']}/{g['id']}"]
            stats["stations_doublons_d_une_autre"] += 1
            g["produit"] = True
            continue
        if not labs and not (mode == "metro" and t.get("station") == "subway"):
            continue
        if labs and not g["hs"]:
            stops = [ar for ar in ids_stops
                      if A.lines_stop[ar] & labs and (ar, mode) not in taken
                      and A.xy_stop[ar].distance(pos) < DIST_STOP_TRACK]
            taken.update((ar, mode) for ar in stops)
        row = line(g["typ"], g["id"], pos, t, labs, mode, sa_of_line(g, mode, stops),
                    stops, source, "station", g)
        lines.append(row)
        facts.append((g, mode, labs, row))
        g["produit"] = True
    stats["stations_ecartees_sans_metro_ni_rer"] = sum(1 for g in groups if not g.get("produit"))

    # stop_area with stops still lacking a station: substitute row
    for sa_id in sorted(A.sa):
        by_mode: dict[str, list[int]] = defaultdict(list)
        for stop in A.stops_sa[sa_id]:
            for mode in {mode_of(l) for l in A.lines_stop[stop]}:
                if (stop, mode) not in taken:
                    by_mode[mode].append(stop)
        for mode, stops in sorted(by_mode.items()):
            labs = {l for ar in stops for l in A.lines_stop[ar] if mode_of(l) == mode}
            pts = [A.xy_stop[ar] for ar in stops]
            pos = Point(float(np.mean([p.x for p in pts])), float(np.mean([p.y for p in pts])))
            lines.append(line("relation", sa_id, pos, A.sa[sa_id].get("tags", {}), labs, mode,
                                sa_id, stops, "stop_area", "stop_area_without_station"))
            taken.update((ar, mode) for ar in stops)
            stats["stop_area_without_station"] += 1
    stats["arrets_sans_station"] = sum(
        1 for ar in ids_stops
        if not any((ar, m) in taken for m in ("metro", "rer")))

    g = gdf(lines, COLS_STATIONS)
    for c in ("stop_area_id", "stop_area_group_id"):
        g[c] = g[c].astype("Int64")

    # footprints (public_transport=station polygons) of the kept stations
    kept = {(r.osm_type, r.osm_id) for r in g.itertuples()}
    E = by_type(raw.get("network_stations_footprints", {}))
    emp = []
    for o in sec:
        linked_stations = [s for s in o.get("stations", [])
                          if ("node", s) in kept or (o["typ"], s) in kept]
        if not linked_stations or o["typ"] == "node":
            continue
        e = E[o["typ"]].get(o["id"])
        geom = geometry(e, areal=True) if e and o["typ"] == "way" else (
            geometry(e) if e else None)
        if geom is None:
            stats["emprises_sans_geometrie"] += 1
            continue
        emp.append({"osm_type": o["typ"], "osm_id": o["id"], "geometry": geom,
                    "name": o["t"].get("name"), "level": o["t"].get("level"),
                    "layer": o["t"].get("layer"),
                    "station_osm_ids": [int(s) for s in linked_stations],
                    "tags": tags_json(o["t"])})
    return g, gdf(emp, COLS_FOOTPRINTS), dict(stats)


# --------------------------------------------------------------------------- quais

COLS_PLATFORMS = ["osm_type", "osm_id", "geometry", "name", "ref", "lines", "level", "layer",
              "station", "stop_area_id", "tags",
              # added columns
              "lines_source", "railway", "public_transport", "local_ref"]
DIST_PLATFORM_TRACK = 8.0        # m: a platform runs along its track
DIST_PLATFORM_STATION = 300.0   # m: attachment of a platform without a stop_area to a station
TOLERANCE_PLATFORM = 2.5        # m: offset allowed relative to the nearest track


def count(v) -> float | None:
    """First numeric value of a layer/level tag ("-2", "-5;-4", "-3.5"), otherwise None."""
    if not isinstance(v, str):
        return None
    for piece in v.split(";"):
        try:
            return float(piece.strip())
        except ValueError:
            continue
    return None


def is_surface(e: dict) -> bool:
    n = e.get("nodes", [])
    t = e.get("tags", {})
    return len(n) >= 4 and n[0] == n[-1] and t.get("area") != "no"


def geometry(e: dict, areal: bool | None = None):
    """L93 geometry of an element returned by `out geom`."""
    if e["type"] == "node":
        return point_l93(e["lon"], e["lat"])
    if e["type"] == "way":
        g = [p for p in e.get("geometry", []) if p]
        if len(g) < 2:
            return None
        c = coords_l93(g)
        if (is_surface(e) if areal is None else areal) and len(c) >= 4:
            p = Polygon(c)
            return p if p.is_valid and not p.is_empty else LineString(c)
        return LineString(c)
    if e.get("tags", {}).get("type") in ("multipolygon", "boundary") or \
            any(m.get("role") in ("outer", "inner") for m in e.get("members", [])):
        return polygon_relation(e)
    return None


def build_platforms(raw: dict, L: Lines, A: Stops, tracks: gpd.GeoDataFrame,
                     stations: gpd.GeoDataFrame) -> tuple[gpd.GeoDataFrame, dict]:
    T = by_type(raw.get("network_platforms", {}))
    tree = STRtree(tracks.geometry.values)
    ln_tracks = tracks["lines"].tolist()
    layer_tracks = [count(x) for x in tracks["layer"]]
    st_geom = stations.geometry.values
    st_tree = STRtree(st_geom) if len(stations) else None
    lines, stats = [], Counter()
    for typ in ("node", "way", "relation"):
        for i in sorted(T[typ]):
            e = T[typ][i]
            t = e.get("tags", {})
            if not (t.get("railway") == "platform" or t.get("public_transport") == "platform"):
                continue
            g = geometry(e)
            if g is None:
                stats["quais_sans_geometrie"] += 1
                continue
            if t.get("subway") == "yes":
                modes = {"metro"}
            elif t.get("train") == "yes":
                modes = {"rer"}
            elif any(t.get(k) == "yes" for k in ("tram", "bus", "light_rail", "funicular",
                                                  "trolleybus", "coach")):
                modes = set()
            else:
                modes = {"metro", "rer"}
            airlock = A.sa_of.get((typ, i), [])
            l_sa = set().union(*(A.lines_sa.get(s, set()) for s in airlock)) if airlock else set()
            # tracks along the platform: within DIST_PLATFORM_TRACK, at the level closest to
            # that of the platform if both are known (stacked lines), then within
            # TOLERANCE_PLATFORM of the nearest one
            cands = [(int(j), tracks.geometry.values[j].distance(g))
                     for j in tree.query(g.buffer(DIST_PLATFORM_TRACK), predicate="intersects")
                     if split(ln_tracks[j])]
            lvl = count(t.get("layer"))
            if lvl is None:
                lvl = count(t.get("level"))
            if lvl is not None and cands:
                deviations = {j: abs(layer_tracks[j] - lvl) for j, _ in cands
                          if layer_tracks[j] is not None}
                if deviations:
                    mini = min(deviations.values())
                    cands = [(j, d) for j, d in cands if deviations.get(j, 99) <= mini + 1.0]
            if cands:
                dmin = min(d for _, d in cands)
                cands = [(j, d) for j, d in cands if d <= dmin + TOLERANCE_PLATFORM]
            close = {l for j, _ in cands for l in split(ln_tracks[j])}
            labs = {l for l in L.platform.get((typ, i), ()) if l in LINES}
            source = "relation" if labs else None
            if not labs and (close & l_sa):
                labs, source = {l for l in close & l_sa if mode_of(l) in modes}, "stop_area+proximite"
            if not labs and close:
                labs, source = {l for l in close if mode_of(l) in modes}, "proximity"
            if not labs and len(l_sa) == 1 and mode_of(next(iter(l_sa))) in modes:
                labs, source = set(l_sa), "stop_area"
            if not labs:
                source = None
                if t.get("subway") != "yes":
                    stats["quais_ecartes_hors_metro_rer"] += 1
                    continue
            mode = mode_of(sorted(labs)[0]) if labs else "metro"
            sa_id = A.main_sa((typ, i), mode)
            name_station = A.sa[sa_id].get("tags", {}).get("name") if sa_id else None
            if st_tree is not None and not name_station:
                js = [j for j in st_tree.query(g.buffer(DIST_PLATFORM_STATION), predicate="intersects")
                      if stations["mode"].iat[j] == mode]
                if labs:
                    same = [j for j in js if split(stations["lines"].iat[j]) & labs]
                    js = same or js
                if js:
                    j = min(js, key=lambda j: st_geom[j].distance(g))
                    name_station = stations["name"].iat[j]
            lines.append({
                "osm_type": typ, "osm_id": i, "geometry": g, "name": t.get("name"),
                "ref": t.get("ref"), "lines": join(labs), "level": t.get("level"),
                "layer": t.get("layer"), "station": name_station, "stop_area_id": sa_id,
                "tags": tags_json(t), "lines_source": source, "railway": t.get("railway"),
                "public_transport": t.get("public_transport"), "local_ref": t.get("local_ref"),
            })
    g = gdf(lines, COLS_PLATFORMS)
    g["stop_area_id"] = g["stop_area_id"].astype("Int64")
    return g, dict(stats)


# --------------------------------------------------------------------------- entrances

COLS_ENTRANCES = ["osm_id", "geometry", "name", "ref", "level", "wheelchair", "stop_area_id",
                "tags", "railway", "stop_area_name", "lines_stop_area"]


def build_entrances(A: Stops) -> gpd.GeoDataFrame:
    lines = []
    for i in sorted(A.T["node"]):
        e = A.T["node"][i]
        t = e.get("tags", {})
        rw = t.get("railway")
        if rw not in ("subway_entrance", "train_station_entrance"):
            continue
        airlock = A.sa_of.get(("node", i), [])
        with_ = [s for s in airlock if A.lines_sa.get(s)]
        if rw == "train_station_entrance" and not with_:
            continue                         # rail station entrance without metro or RER
        sa_id = (with_ or airlock or [None])[0]
        lines.append({
            "osm_id": i, "geometry": point_l93(e["lon"], e["lat"]), "name": t.get("name"),
            "ref": t.get("ref"), "level": t.get("level"), "wheelchair": t.get("wheelchair"),
            "stop_area_id": sa_id, "tags": tags_json(t), "railway": rw,
            "stop_area_name": A.sa[sa_id].get("tags", {}).get("name") if sa_id else None,
            "lines_stop_area": join(A.lines_sa.get(sa_id, ())) if sa_id else None,
        })
    g = gdf(lines, COLS_ENTRANCES)
    g["stop_area_id"] = g["stop_area_id"].astype("Int64")
    return g


# --------------------------------------------------------------------------- pilote

COLS_PILOT = ["osm_type", "osm_id", "geometry", "node_ids", "railway", "public_transport",
               "indoor", "level", "layer", "highway", "conveying", "inclined", "step_count",
               "tunnel", "name", "ref", "tags",
               # added columns
               "selection", "members", "in_footprint"]
TAGS_PILOT = ["railway", "public_transport", "indoor", "level", "layer", "highway",
               "conveying", "inclined", "step_count", "tunnel", "name", "ref"]
KEYS_PILOT = ("railway", "public_transport", "indoor", "level", "conveying", "entrance",
               "tunnel")
HIGHWAY_PILOT = ("footway", "steps", "corridor", "elevator", "pedestrian")
KEYS_SURFACE = ("indoor", "building", "building:part", "room", "landuse", "amenity", "shop")
RELATIONS_OUTSIDE_SUBJECT = ("associatedStreet", "street", "boundary", "restriction")
ROUTES_RAIL = ("subway", "train", "railway", "tracks", "light_rail")


def kept_pilot(t: dict) -> bool:
    return any(k in t for k in KEYS_PILOT) or t.get("highway") in HIGHWAY_PILOT


def surface_pilot(e: dict) -> bool:
    """Is a closed way of the pilot an area (hall, platform, building)?"""
    if not is_surface(e):
        return False
    t = e.get("tags", {})
    if t.get("area") == "yes" or t.get("railway") == "platform" \
            or t.get("public_transport") == "platform":
        return True
    if t.get("indoor") in ("wall", "door", "line"):
        return False
    if "highway" in t or t.get("railway") in ("rail", "subway", "light_rail", "tram"):
        return False
    return any(k in t for k in KEYS_SURFACE)


def build_pilot(raw: dict) -> gpd.GeoDataFrame:
    T = by_type(raw.get("pilot_objects", {}))
    frame = footprint_l93(Q.FOOTPRINT_PILOT)
    lines = []
    for typ in ("node", "way", "relation"):
        for i in sorted(T[typ]):
            e = T[typ][i]
            t = e.get("tags", {})
            if typ == "relation":
                g = geometry(e)
                members = json.dumps([{"type": m["type"], "ref": m["ref"], "role": m.get("role", "")}
                                      for m in e.get("members", [])], ensure_ascii=False)
                selection = "object" if kept_pilot(t) else "relation_concerned"
                if selection == "relation_concerned" and (
                        t.get("type") in RELATIONS_OUTSIDE_SUBJECT
                        or (t.get("type") == "route" and t.get("route") not in ROUTES_RAIL)):
                    continue
            else:
                if not kept_pilot(t):
                    continue
                g = geometry(e, areal=surface_pilot(e)) if typ == "way" else geometry(e)
                members, selection = None, "object"
            lines.append({
                "osm_type": typ, "osm_id": i, "geometry": g,
                "node_ids": [int(n) for n in e["nodes"]] if typ == "way" else None,
                **{c: t.get(c) for c in TAGS_PILOT}, "tags": tags_json(t),
                "selection": selection, "members": members,
                "in_footprint": bool(g is not None and g.intersects(frame)),
            })
    return gdf(lines, COLS_PILOT)


# --------------------------------------------------------------------------- eau

COLS_WATER = ["osm_id", "geometry", "name", "type", "tunnel",
            # added columns
            "osm_type", "cours", "main", "water", "geom_source", "tags"]
# watercourses covered by the brief: (pattern on the normalised name, label, type)
COURS_TARGETED = [
    (r"\bseine\b", "La Seine", "river"),
    (r"\bmarne\b", "La Marne", "river"),
    (r"saint martin|voute|arsenal|bastille", "Canal Saint-Martin", "canal"),
    (r"saint denis", "Canal Saint-Denis", "canal"),
    (r"ourcq", "Canal de l'Ourcq", "canal"),
    (r"villette", "Bassin de la Villette", "canal"),
]
HALF_WIDTH_VAULT = 8.0     # m, typical value if a covered section has no polygon


def cours_targeted(display_name: str | None) -> tuple[str, str] | None:
    n = normalize(display_name)
    if not n or "aqueduc" in n:
        return None
    for rationale, caption, typ in COURS_TARGETED:
        if re.search(rationale, n):
            return caption, typ
    return None


def build_water(raw: dict) -> tuple[gpd.GeoDataFrame, dict]:
    T = by_type(raw.get("reseau_eau", {}))
    frame = footprint_l93(Q.FOOTPRINT_NETWORK)
    stats: Counter = Counter()
    # named axes
    axes = []
    for i, e in T["way"].items():
        t = e.get("tags", {})
        if t.get("waterway") in ("river", "canal") and e.get("geometry"):
            if t.get("tunnel") in ("culvert", "flooded", "pipe"):
                continue                       # conduites, aqueducs
            axes.append({"id": i, "geom": LineString(coords_l93(e["geometry"])),
                         "name": t.get("name"), "waterway": t["waterway"],
                         "tunnel": true(t.get("tunnel")) or true(t.get("covered"))})
    tree = STRtree([a["geom"] for a in axes]) if axes else None

    polys = []
    for typ in ("way", "relation"):
        for i in sorted(T[typ]):
            e = T[typ][i]
            t = e.get("tags", {})
            if not (t.get("natural") == "water" or t.get("waterway") in ("riverbank", "dock")):
                continue
            if typ == "way" and not is_surface(e):
                continue
            g = geometry(e, areal=True) if typ == "way" else polygon_relation(e)
            if g is None or g.is_empty or g.geom_type not in ("Polygon", "MultiPolygon"):
                stats["polygones_eau_sans_geometrie"] += 1
                continue
            if not g.is_valid:
                g = g.buffer(0)
            polys.append((typ, i, t, g))

    lines = []
    covered = []
    for typ, i, t, g in polys:
        water = t.get("water") or t.get("waterway")
        # watercourse name: proper name if it designates a targeted watercourse, otherwise longest named axis
        targeted = cours_targeted(t.get("name"))
        cours_name = t.get("name")
        by_axis = None
        if tree is not None:
            lengths: dict[str, float] = defaultdict(float)
            for j in tree.query(g, predicate="intersects"):
                a = axes[j]
                if a["name"]:
                    lengths[a["name"]] += a["geom"].intersection(g).length
            if lengths:
                by_axis = max(lengths, key=lengths.get)
        if targeted is None and by_axis:
            targeted = cours_targeted(by_axis)
            cours_name = cours_name or by_axis
        if targeted is None:
            # outside targeted watercourses: only named branches and canals are kept
            if water not in ("river", "canal", "lock", "riverbank") or not (t.get("name") or by_axis):
                stats["polygones_eau_ecartes"] += 1
                continue
            cours, typ_water, main = (by_axis or t.get("name")), (
                "river" if water in ("river", "riverbank") else "canal"), False
        else:
            (cours, typ_water), main = targeted, True
        g = g.intersection(frame)
        if g.is_empty:
            continue
        if g.geom_type == "GeometryCollection":
            g = unary_union([p for p in g.geoms if p.geom_type in ("Polygon", "MultiPolygon")])
            if g.is_empty:
                continue
        tunnel = "yes" if (true(t.get("tunnel")) or true(t.get("covered"))) else None
        lines.append({"osm_id": i, "geometry": g, "name": t.get("name") or cours,
                       "type": typ_water, "tunnel": tunnel, "osm_type": typ, "cours": cours,
                       "main": main, "water": water, "geom_source": "polygon_osm",
                       "tags": tags_json(t)})
        covered.append(g)

    # covered sections known only by their axis: buffer of typical width
    union = unary_union(covered) if covered else None
    for a in axes:
        targeted = cours_targeted(a["name"])
        if not a["tunnel"] or targeted is None:
            continue
        rest = a["geom"].difference(union.buffer(1.0)) if union is not None else a["geom"]
        if rest.length < 20:
            continue
        g = rest.buffer(HALF_WIDTH_VAULT, cap_style="flat").intersection(frame)
        if g.is_empty:
            continue
        lines.append({"osm_id": a["id"], "geometry": g, "name": a["name"], "type": targeted[1],
                       "tunnel": "yes", "osm_type": "way", "cours": targeted[0], "main": True,
                       "water": a["waterway"], "geom_source": "tampon_axe_heuristique",
                       "tags": tags_json(T["way"][a["id"]].get("tags", {}))})
        stats["sections_couvertes_par_tampon"] += 1
    return gdf(lines, COLS_WATER), dict(stats)


# --------------------------------------------------------------------------- writing

def write(g: gpd.GeoDataFrame, display_name: str) -> Path:
    INTERIM.mkdir(parents=True, exist_ok=True)
    path = INTERIM / f"{display_name}.parquet"
    g.to_parquet(path, index=False)
    return path


def write_sources() -> Path:
    """Record of the raw files for the registry (SOURCES.yaml is maintained by the main agent)."""
    import yaml
    cards = []
    for f in sorted(overpass.RAW_DIR.glob("*.meta.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        cards.append({
            "id": f"osm_{m['display_name']}", "url": m.get("url"),
            "query": f"data/raw/osm/{m['display_name']}.overpassql",
            "file": f"data/raw/osm/{m['display_name']}.json", "format": "Overpass JSON",
            "license": "ODbL 1.0 (© les contributeurs d'OpenStreetMap)", "republishable": True,
            "date": m.get("date_download"), "state_osm": m.get("osm_base"),
            "sha256": m.get("sha256"), "access_state": "ok"})
    path = INTERIM / "sources_osm.yaml"
    path.write_text(yaml.safe_dump(cards, allow_unicode=True, sort_keys=False),
                      encoding="utf-8")
    return path


def build(raw: dict) -> tuple[dict[str, gpd.GeoDataFrame], dict]:
    L = Lines(raw["reseau_relations"])
    tracks = build_tracks(raw, L)
    nodes = build_nodes(raw, L, tracks)
    A = Stops(raw["network_stations"], nodes)
    stations, footprints, st_stats = build_stations(raw, A, tracks)
    platforms, q_stats = build_platforms(raw, L, A, tracks, stations)
    entrances = build_entrances(A)
    water, e_stats = build_water(raw)
    pilot = build_pilot(raw)
    tables = {"network_tracks": tracks, "network_nodes": nodes, "network_stations": stations,
              "network_stations_footprints": footprints, "network_platforms": platforms,
              "network_entrances": entrances, "water": water, "pilot_objects": pilot}
    return tables, {"stations": st_stats, "platforms": q_stats, "water": e_stats}


def main() -> int:
    raw, failures = download()
    tables, stats = build(raw)
    for display_name, g in tables.items():
        path = write(g, display_name)
        print(f"[osm] {path.relative_to(ROOT)} : {len(g)} lignes")
    write_sources()
    from . import osm_audit
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(osm_audit.report(tables, stats, failures), encoding="utf-8")
    print(f"[osm] {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
