"""Underground passenger spaces of the large hubs (outside the pilot): volumes and pedestrian graph, generic module.

    uv run python -m pipeline.export.hub_interiors

Inputs: data/interim/osm/hubs_objects.parquet and poles_emprises.geojson (OSM extraction per hub; a hub is added
without code as soon as it appears there), data/canonical/features.parquet and z_values.parquet (model platforms: elevation,
method, sigma, anchor, re-read on every run; entrances), data/interim/model/rail_stations.parquet (station
points), IGN terrain, gauges.
Outputs: data/interim/parts/{features,z,nodes,edges}_poles.parquet (same schema as *_pilote), data/interim/hubs/
poles.json, data/interim/new_sources/poles_interieurs.yaml, reports/hub_interiors.md.

The pilot (pipeline/export/pilot_interior.py) is not modified: its Modele class and its generic helpers
(spaces, OSM flights, stairwells, attachment, contiguity, flight geometry, internal checks) are imported;
what is specific to the pilot (documented level table, ticket hall, assumed paths) is replaced here by:
  1. Filter: underground only (level < 0), plus the surface ends of links that go down and the short surface
     paths (<= 30 m) that touch such a link or an entrance. Aberrant levels are ignored.
  2. Missing levels of a staircase or a lift: inferred from the level paths connected to its ends.
  3. Level scale per hub (or per station if the platforms of one level diverge by more than 4 m): fixed
     points = IGN ground (level 0) and model platforms (a platform at level L fixes L); non-monotonic fixed points discarded
     (maximum-weight monotonic subset); even spacing between fixed points; beyond them, typical storey
     height. A platform is never moved.
  4. No invented link, except a join of less than 15 m between the end of a staircase or lift and the platform on the same
     level that it serves (`assumed`), and attested interchanges (Apur, Wikipédia, same station) drawn along the shortest path,
     without crossing a track at the same level or exceeding 300 m.
  5. Existence rule: a hub is exported only if OSM describes at least THRESHOLD_OBJECTS_OSM underground passenger objects there
     (counted before repair); quality « complet » / « accès et liaisons seulement » / « fragments » (qualite_pole).
All hubs of poles_emprises.geojson are processed (12 large hubs extracted one by one, then the other stations
extracted in batches); objects already modelled by the pilot are removed.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

import geopandas as gpd
import networkx as nx
from pipeline.adapters.terrain import altitude
import numpy as np
import pandas as pd
import shapely
import yaml
from pyproj import Transformer

from pipeline import schema
from pipeline.export import contributed_accesses
from pipeline.export import pilot_interior as P
from pipeline.export.pilot_interior import Lbl, _long3, _num, _worst, floor_levels, flight
from pipeline.gauges import G, S, rule, table

ROOT = Path(__file__).resolve().parents[2]
OSM = ROOT / "data/interim/osm"
PARTS = ROOT / "data/interim/parts"
CANON = ROOT / "data/canonical"
OUTPUT_HUBS = ROOT / "data/interim/hubs/hubs.json"
NEW_SOURCES = ROOT / "data/interim/new_sources/poles_interieurs.yaml"
REPORT = ROOT / "reports/hub_interiors.md"
TO_WGS = Transformer.from_crs(schema.EPSG, 4326, always_xy=True)

DEVIATION_PLATFORMS_MAX = 4.0        # m: two platforms of the same level further apart than this in elevation -> scale per station
DEVIATION_MIN_BY_FLOOR_LEVEL = 1.0   # m per level unit between two consecutive fixed points (otherwise non-monotonic)
COVER = 0.5             # m of cover above the ceiling of a space close to the surface
LONG_MAX_SURFACE = 30.0      # m: a surface path is kept only if it is short and touches a link
JOIN_MAX = 15.0           # m: assumed join from link end -> platform
LEVEL_MIN, LEVEL_MAX = -10.0, 0.0
SLOPE_SUSPECT = 45.0        # degrees: beyond this, the OSM path is too short for the height difference -> assumed flight
NAMES = {
    "gare_de_lyon": "Gare de Lyon", "gare_du_nord": "Gare du Nord - Magenta - La Chapelle",
    "saint_lazare_auber_opera": "Saint-Lazare - Haussmann - Auber - Opéra", "montparnasse_bienvenue": "Montparnasse-Bienvenüe",
    "gare_de_l_est": "Gare de l'Est", "la_defense": "La Défense", "nation": "Nation", "republique": "République",
    "charles_de_gaulle_etoile": "Charles de Gaulle - Étoile", "saint_michel_notre_dame": "Saint-Michel - Notre-Dame",
    "bibliotheque_francois_mitterrand": "Bibliothèque François-Mitterrand", "invalides": "Invalides",
}
HIGHWAY_FLAT = {"footway", "corridor", "path", "pedestrian"}
INFO = {}                    # loading information carried over to the report
NATURES_PASSENGERS = {"corridor", "stair", "escalator", "elevator", "space_polygonal"}
RAW_HUB, NAME_HUB = {}, {}  # hub -> raw OSM actually read (`cache` property of the footprint); hub -> label


def source_of(hub):
    """Source identifier of the raw OSM of a hub: `osm_` + file name (`osm_poles_<hub>` for a hub extracted alone,
    `osm_poles_lot_<nn>` for a hub extracted in a batch)."""
    b = RAW_HUB.get(hub)
    return f"osm_{Path(b).stem}" if b else f"osm_poles_{hub}"


def name_of(hub):
    return NAMES.get(hub) or NAME_HUB.get(hub) or hub.replace("_", " ").title()


# ------------------------------------------------------------------------------------------------ chargement
def _list(v):
    if isinstance(v, str):
        try:
            return list(json.loads(v))
        except json.JSONDecodeError:
            return [v]
    return list(v) if v is not None else []


def pilot_objects():
    """(osm_type, osm_id) of the OSM objects already modelled by the pilot (features and nodes of *_pilote): the pilot keeps
    priority, no object is modelled twice."""
    out = set()
    for display_name, cols in (("features_pilot.parquet", ["id"]), ("nodes_pilot.parquet", ["id", "feature_id"])):
        fp = PARTS / display_name
        if not fp.exists():
            continue
        d = pd.read_parquet(fp, columns=cols)
        for c in cols:
            for t, i in d[c].dropna().astype(str).str.extract(r"osm:(way|node|relation):(\d+)").dropna().itertuples(index=False):
                out.add((t, int(i)))
    return out


def common_load():
    emp = gpd.read_file(OSM / "hubs_footprints.geojson")
    o = gpd.read_parquet(OSM / "hubs_objects.parquet")
    o = o[o.geometry.notna()].copy()
    # objects already modelled by the pilot (footprints of Étienne Marcel, Louvre-Rivoli, Pont Neuf...): removed
    pil = pilot_objects()
    in_pilot = np.array([(t, int(i)) in pil for t, i in zip(o.osm_type, o.osm_id)], dtype=bool)
    removed_pilot = o[in_pilot].drop_duplicates(["osm_type", "osm_id"]).groupby("hub").size().to_dict()
    o = o[~in_pilot].copy()
    emp = emp.reset_index(drop=True)
    for r in emp.itertuples():
        if isinstance(getattr(r, "cache", None), str) and r.cache:
            RAW_HUB[r.hub] = r.cache
        if isinstance(getattr(r, "display_name", None), str) and r.display_name:
            NAME_HUB[r.hub] = r.display_name
    st = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    canon = gpd.read_parquet(CANON / "features.parquet")
    # deduplication (objects in several footprints): hub whose footprint contains the object, then hub with the nearest
    # station, the distance to a station being the smallest of the distances to its point and to its model
    # platforms (a large hub extends far from its station point: the point alone wrongly attached to the neighbouring station)
    qc = canon[(canon["type"] == "platform") & canon.layer.isin(["metro", "rer"])]
    geo_hub = {}
    for r in emp.itertuples():
        sids = _list(r.station_ids)
        s = st[st.station_id.isin(sids)]
        gs = [shapely.Point(x, y) for x, y in zip(s.x, s.y)] + [shapely.force_2d(g) for g in qc[qc.station.isin(sids)].geometry]
        geo_hub[r.hub] = shapely.union_all(gs) if gs else None
    rank_hub = {p: i for i, p in enumerate(emp.hub)}
    o["_c"] = o.geometry.representative_point()
    o["_rang"] = [0 if de else 1 for de in o.in_footprint]
    o["_d"] = [float(geo_hub[p].distance(c)) if geo_hub.get(p) is not None else 1e9 for p, c in zip(o.hub, o._c)]
    o["_rp"] = o.hub.map(rank_hub).fillna(1e6)
    n0 = len(o)
    lists = o[o.hub.isin(NAMES) & o.nature.isin(NATURES_PASSENGERS)][["osm_type", "osm_id", "hub"]]
    o = o.sort_values(["osm_type", "osm_id", "_rang", "_d", "_rp"]).drop_duplicates(["osm_type", "osm_id"], keep="first")
    guard = dict(zip(zip(o.osm_type, o.osm_id), o.hub))
    INFO["cedes_par_grands"] = Counter((p, guard[(t, i)]) for t, i, p in zip(lists.osm_type, lists.osm_id, lists.hub)
                                      if guard.get((t, i)) not in (None, p) and guard[(t, i)] not in NAMES)
    duplicates = n0 - len(o)
    o = o.drop(columns=["_c", "_rang", "_d", "_rp"])
    INFO["removed_pilot"] = removed_pilot
    o["lv"] = o.level.map(floor_levels)
    o["t"] = o.tags.map(lambda s: json.loads(s) if isinstance(s, str) else {})
    zc = pd.read_parquet(CANON / "z_values.parquet", columns=["feature_id", "anchor"])
    zc = zc[zc.anchor.fillna("") != ""]
    anc = zc.groupby("feature_id").anchor.first().to_dict()
    return emp, o, canon, anc, st, duplicates


# ------------------------------------------------------------------------------------------------ pre-processing
def preprocess(o: gpd.GeoDataFrame, access_ids: set, diag):
    """Aberrant levels removed; missing levels of staircases and lifts inferred from the connected paths;
    surface reduced to the ends of links that go down and to entrances."""
    o = o.copy()
    o["lv"] = [tuple(l for l in lv if LEVEL_MIN <= l <= 8.0) for lv in o.lv]
    aberr = [(t, i, lv) for t, i, lv, lv2 in zip(o.osm_type, o.osm_id, o.level.map(floor_levels), o.lv) if lv != lv2]
    diag["levels_aberrants"] += aberr
    o["lv"] = [tuple(l for l in lv if l <= 5.0) for lv in o.lv]
    w = (o.osm_type == "way") & (o.geometry.geom_type == "LineString")
    flat = w & o.highway.isin(HIGHWAY_FLAT)
    lvl_node = defaultdict(set)
    for ids, lv in zip(o[flat].node_ids, o[flat].lv):
        if ids is None or len(lv) != 1:
            continue
        for i in ids:
            lvl_node[int(i)].add(lv[0])
    # an entrance (railway=*_entrance) with an explicit level carries its level
    entrances = set()
    for r in o[(o.osm_type == "node") & (o.nature == "access")].itertuples():
        entrances.add(int(r.osm_id))
        for l in r.lv:
            if l <= 0:
                lvl_node[int(r.osm_id)].add(l)
    # surface street nodes: on a path with no level, no negative layer, neither indoor nor tunnel
    street = set()
    for r in o[flat].itertuples():
        lay = _num(r.layer)
        if not r.lv and not (lay is not None and lay < 0) and r.indoor not in ("yes", "corridor", "area") and r.tunnel not in ("yes", "building_passage") and r.node_ids is not None:
            street |= {int(i) for i in r.node_ids}
    new = {}
    for k, r in o[w & (o.highway == "steps")].iterrows():
        lv = r.lv
        if len(lv) >= 2 or r.node_ids is None or len(r.node_ids) < 2:
            continue
        la, lb = lvl_node.get(int(r.node_ids[0]), set()), lvl_node.get(int(r.node_ids[-1]), set())
        pair = None
        if la and lb:
            c = [(abs(x - y), x, y) for x in la for y in lb if abs(x - y) > 0.35]
            if c:
                _, x, y = min(c)
                pair = tuple(sorted((x, y)))
        if pair is None and len(lv) == 1:
            other = sorted({x for x in la | lb if abs(x - lv[0]) > 0.35}, key=lambda x: abs(x - lv[0]))
            if other:
                pair = tuple(sorted((lv[0], other[0])))
        if pair is None and not lv and bool(la) != bool(lb):
            # entrance staircase with no level: one end on an underground corridor, the other on the street or at an entrance
            known, free = (la, int(r.node_ids[-1])) if la else (lb, int(r.node_ids[0]))
            ends = {int(r.node_ids[0]), int(r.node_ids[-1])}
            if max(known) < 0 and (ends & entrances or free in street):
                new[k] = (max(known), 0.0)
                diag["escaliers_acces_deduits"].append(int(r.osm_id))
                continue
        if pair is not None:
            new[k] = pair
            diag["escaliers_niveaux_raccordes"].append(int(r.osm_id))
        elif len(lv) == 1:
            diag["escaliers_un_seul_niveau_non_deduit"].append(int(r.osm_id))
    for k, r in o[(o.highway == "elevator") & (o.osm_type == "node")].iterrows():
        lv = {l for l in r.lv if l <= 0}
        if len(lv) >= 2:
            continue
        lv2 = lv | {l for l in lvl_node.get(int(r.osm_id), set()) if l <= 0}
        if len(lv2) >= 2:
            new[k] = tuple(sorted(lv2))
            diag["ascenseurs_niveaux_raccordes"].append(int(r.osm_id))
    for k, v in new.items():
        o.at[k, "lv"] = v
    # surface: a level 0 path is kept only if short and connected to a link that goes down or to an entrance
    desc = set(access_ids)
    for r in o[w & ((o.highway == "steps") | o.highway.isin(HIGHWAY_FLAT))].itertuples():
        if len(r.lv) >= 2 and r.lv[0] < 0 and r.lv[-1] >= 0 and r.node_ids is not None:
            desc |= {int(i) for i in r.node_ids}
    for r in o[o.highway == "elevator"].itertuples():
        if len(r.lv) >= 2 and r.lv[0] < 0 and r.osm_type == "node":
            desc.add(int(r.osm_id))
    guard = []
    for k, r in o.iterrows():
        ok = True
        if (r.osm_type == "way" and r.highway in HIGHWAY_FLAT and r.lv and r.lv[-1] >= 0 and r.lv[0] >= 0):
            ids = {int(i) for i in r.node_ids} if r.node_ids is not None else set()
            ok = r.lv == (0.0,) and r.geometry.length <= LONG_MAX_SURFACE and bool(ids & desc)
            if not ok:
                diag["surface_ecartes"].append(int(r.osm_id))
        guard.append(ok)
    return o[guard]


# ------------------------------------------------------------------------------------------------ model
class ModelHub(P.Model):
    """Pilot model, loaded on any hub (no pilot data is read)."""

    def __init__(self, hub, o, platforms, access, stations, diag):
        self.hub = hub
        self.o, self.platforms, self.access = o, platforms, access
        self.assumed_platforms = {i for i in platforms.id if assumed_platform(platforms[platforms.id == i])} if len(platforms) else set()   # D-029
        self.stations = stations
        self.facts, self.rejected = {}, set()
        self.ent = P.entities_osm()
        self.nodes, self.arcs, self.spaces, self.lines, self.stairwells = {}, [], {}, {}, {}
        self.diag = diag
        self.access_ids = {int(i.split(":")[-1]): i for i in access.id}
        self.access_z = {int(r.id.split(":")[-1]): float(r.geometry.z) for r in access.itertuples()}
        self.assumed = []
        self.joins = []
        self.tracks_without_platform = None      # model tracks of the hub's stations, laid only if the hub has no platform

    def build_elevators(self):
        """Pilot variant: a stop is accepted if it touches an OSM space of the level, or a path connected to the
        lift node at that level (the pilot requires a space)."""
        o = self.o
        for r in o[(o.highway == "elevator")].sort_values(["osm_type", "osm_id"]).itertuples():
            lv = [l for l in r.lv if l <= 0]
            if len(lv) < 2:
                self.diag["ascenseurs_sans_niveaux"].append(f"{r.osm_type}/{r.osm_id}")
                continue
            p = r.geometry if r.geometry.geom_type == "Point" else r.geometry.centroid
            fid = f"osm:{r.osm_type}:{r.osm_id}"
            if r.osm_type == "node" and int(r.osm_id) in self.access_ids:
                fid += ":ascenseur"
            stops = []
            for L in sorted(lv, reverse=True):
                kn = ("n", int(r.osm_id), float(L))
                if L == 0:
                    stops.append((L, None))
                    continue
                es = self.spaces_a(r.geometry, L, P.TOL_ASC)
                if es:
                    stops.append((L, es[0]))
                elif r.osm_type == "node" and kn in self.nodes:
                    stops.append((L, None))
            if len(stops) < 2:
                self.diag["ascenseurs_non_rattaches"].append(f"{r.osm_type}/{r.osm_id}")
                continue
            self.lines[fid] = {"fid": fid, "type": "elevator", "osm_id": int(r.osm_id), "x": p.x, "y": p.y,
                                "stops": stops, "display_name": r.name if isinstance(r.name, str) else None, "t": r.t,
                                "slope": False, "osm_type": r.osm_type}
            prec, keys = None, []
            for L, e in stops:
                k = ("n", int(r.osm_id), float(L)) if r.osm_type == "node" else ("a", r.osm_type, int(r.osm_id), L)
                keys.append(k)
                if k not in self.nodes:
                    self.nodes[k] = {"x": p.x, "y": p.y, "L": float(L), "link_kind": "osm" if k[0] == "n" else "elevator",
                                      "osm": int(r.osm_id) if r.osm_type == "node" else None}
                if e is not None:
                    self.arcs.append({"u": k, "v": self._center(e), "type": "corridor", "link_kind": "in_space",
                                      "fid": self.spaces[e]["fid"], "origin": "osm"})
                if prec is not None:
                    self.arcs.append({"u": prec, "v": k, "type": "elevator", "link_kind": "elevator", "fid": fid, "origin": "osm"})
                prec = k
            self.lines[fid]["keys"] = keys

    def all_spaces(self):
        """A centre node for each underground space, even isolated (its volume is exported)."""
        for k in sorted(self.spaces):
            self._center(k)

    def join_platforms(self):
        """Free end of a staircase or lift less than 15 m from a platform on the same level: assumed join."""
        deg = Counter()
        for a in self.arcs:
            deg[a["u"]] += 1; deg[a["v"]] += 1
        platforms = [e for e in self.spaces.values() if e["platform"]]
        if not platforms:
            return
        tips = set()
        for a in self.arcs:
            if a["link_kind"] in ("flight", "elevator"):
                tips |= {a["u"], a["v"]}
        for k in sorted(tips, key=str):
            n = self.nodes[k]
            if deg[k] != 1 or n["L"] is None or n["L"] >= 0:
                continue
            pt = shapely.Point(n["x"], n["y"])
            c = sorted((e["geom"].distance(pt), e["fid"], e["key"]) for e in platforms if abs(e["L"] - n["L"]) <= P.TOL_LVL)
            if not c or c[0][0] > JOIN_MAX:
                continue
            d, qfid, key = c[0]
            q = shapely.ops.nearest_points(self.spaces[key]["geom"], pt)[0]
            fid = f"raccord:{k[1]}@{n['L']:g}"
            self.lines[fid] = {"fid": fid, "type": "corridor", "slope": False, "raccord": (k, (q.x, q.y), key), "t": {},
                                "display_name": "assumed join to the platform"}
            self.arcs.append({"u": k, "v": self._center(key), "type": "corridor", "link_kind": "flat", "fid": fid,
                              "origin": "assumed", "long2d": float(d)})
            self.joins.append((fid, qfid, round(float(d), 1)))

    def prune_surface(self):
        """Components without any underground node: removed (surface streets)."""
        g = self.graph()
        keep = set()
        for comp in nx.connected_components(g):
            if any(self.nodes[k]["L"] is not None and self.nodes[k]["L"] < 0 for k in comp):
                keep |= comp
        self.nodes = {k: n for k, n in self.nodes.items() if k in keep}
        self.arcs = [a for a in self.arcs if a["u"] in keep and a["v"] in keep]
        fids = {a["fid"] for a in self.arcs}
        self.lines = {f: d for f, d in self.lines.items() if f in fids}

    def isolated_discard(self):
        """Component without a platform, none of whose objects carries a public transport tag: it is not a passenger space
        of the hub (car park, basement of another building, street underpass). General rule, without identifier."""
        tags = {(t_, int(i)): t for t_, i, t in zip(self.o.osm_type, self.o.osm_id, self.o.t)}
        g = self.graph()
        platforms_c = {("c",) + k[1:] for k, e in self.spaces.items() if e["platform"]}
        joins = {a["u"] for a in self.arcs if a["fid"].startswith("raccord:")} | {a["v"] for a in self.arcs if a["fid"].startswith("raccord:")}
        by_node = defaultdict(set)
        for a in self.arcs:
            d = self.lines.get(a["fid"])
            if d and d.get("osm_id") is not None:
                by_node[a["u"]].add(("way", int(d["osm_id"])))
                by_node[a["v"]].add(("way", int(d["osm_id"])))
        self.isolated = []
        remove = set()
        for comp in nx.connected_components(g):
            if comp & (platforms_c | joins):
                continue
            objs = set()
            for k in comp:
                objs |= by_node[k]
                if k[0] == "c":
                    objs.add((k[1], int(k[2])))
                elif k[0] == "n":
                    objs.add(("node", int(k[1])))
            ts = [tags.get(x, {}) for x in objs]
            transport = sorted({f"{c}={v}" for t in ts for c, v in t.items() if c in TAGS_TRANSPORT and v not in ("no",)})
            names = sorted({t["name"] for t in ts if isinstance(t.get("name"), str)})
            levels = sorted({str(t["level"]) for t in ts if t.get("level") is not None})
            other = sorted({f"{c}={t[c]}" for t in ts for c in ("amenity", "parking", "building", "indoor", "highway", "tunnel", "layer")
                             if c in t})[:8]
            xs = [self.nodes[k]["x"] for k in comp]
            ys = [self.nodes[k]["y"] for k in comp]
            info = {"nodes": len(comp), "objects": len(objs), "names": names[:6], "levels": levels, "transport": transport[:6],
                    "other_tags": other, "center": (round(float(np.mean(xs))), round(float(np.mean(ys))))}
            near_tracks = None
            if self.tracks_without_platform is not None:
                pts = shapely.MultiPoint([(self.nodes[k]["x"], self.nodes[k]["y"]) for k in comp])
                near_tracks = float(pts.distance(self.tracks_without_platform))
            if transport:
                info["decision"] = "kept (no platform but transport tag)"
            elif near_tracks is not None and near_tracks <= NEAR_TRACKS_WITHOUT_PLATFORM:
                info["decision"] = (f"kept (station without a platform in the model; component {near_tracks:.0f} m from the tracks of the "
                                    "station)")
            else:
                info["decision"] = "discarded (no platform, no transport tag)"
                remove |= comp
            self.isolated.append(info)
        if remove:
            self.nodes = {k: n for k, n in self.nodes.items() if k not in remove}
            self.arcs = [a for a in self.arcs if a["u"] not in remove and a["v"] not in remove]
            fids = {a["fid"] for a in self.arcs}
            self.lines = {f: d for f, d in self.lines.items() if f in fids}
            guards = {self.nodes[k].get("space") for k in self.nodes if self.nodes[k].get("space")}
            self.spaces = {k: e for k, e in self.spaces.items() if k in guards or e["platform"]}


# Station whose model has no platform (recent line, platform missing from OSM): an underground component without a transport tag
# is kept if it passes within NEAR_TRACKS_WITHOUT_PLATFORM m in plan of the station's tracks (otherwise nothing would attach it).
NEAR_TRACKS_WITHOUT_PLATFORM = 30.0
TAGS_TRANSPORT = {"railway", "public_transport", "station", "subway", "train", "light_rail", "tram", "route_ref", "network", "ref:FR:STIF"}


# ------------------------------------------------------------------------------------------------ level scale
class Scale:
    """Elevation of a level: fixed points (IGN ground at level 0, model platforms), even spacing between them,
    typical storey height beyond."""

    def __init__(self, display_name, ground_ref, points, h, h_id, hub, lib_ground=None):
        self.display_name, self.ground, self.h, self.h_id, self.hub = display_name, float(ground_ref), h, h_id, hub
        # reference ground: 10th percentile of the IGN terrain, or WRITTEN ground (table niveaux_ecrits.yaml, key `grounds`)
        self.lib_ground = lib_ground or "sol IGN"
        self.all = points                     # level -> dict (z, s, m, anc, quais, ecart)
        self.discarded = []
        # lines of a known vertical order (KNOWN_ORDERS): their fixed points prevail in case of an order conflict
        self._order = {x for o in KNOWN_ORDERS if o["hub"] == hub for x in (o["below"], o["above"])}
        self.fixed = self._monotone(points)

    def _monotone(self, pts):
        Ls = sorted(pts)
        best, bw = {}, -1.0
        for k in range(len(Ls), -1, -1):
            for sub in itertools.combinations(Ls, k):
                seq = [(0.0, self.ground)] + [(L, pts[L]["z"]) for L in sorted(sub, reverse=True)]
                if all(za - zb >= DEVIATION_MIN_BY_FLOOR_LEVEL * (La - Lb) for (La, za), (Lb, zb) in zip(seq[:-1], seq[1:])):
                    w = sum(pts[L].get("poids_lignes", 1.0) / max(pts[L]["s"], 0.3) * (10.0 if set(pts[L]["lines"]) & self._order else 1.0)
                            for L in sub)
                    if w > bw + 1e-9:
                        best, bw = {L: pts[L] for L in sub}, w
        self.discarded = [(L, pts[L]) for L in Ls if L not in best]
        return best

    def z(self, L) -> Lbl:
        h2 = 0.5 * self.h
        src = source_of(self.hub)
        if L >= 0:
            if self.lib_ground != "sol IGN":
                return Lbl(self.ground, "floor_level_converted", 0.5, None, src, f"surface : {self.lib_ground}")
            return Lbl(self.ground, "interpolated", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude")
        fx = dict(self.fixed)
        if L in fx and fx[L].get("written"):
            p = fx[L]
            return Lbl(p["z"], "floor_level_converted", p["s"], p["anc"], src, f"level {L:g}: {p['written']}; scale {self.display_name}")
        if L in fx:
            p = fx[L]
            return Lbl(p["z"], "floor_level_converted", h2 + p["s"] + p["deviation"] / 2, p["anc"], src,
                        f"level {L:g}: elevation of the platforms of this level re-read from the model ({', '.join(p['lines'])}; "
                        f"{p['z']:.1f} m{', deviation between platforms ' + format(p['deviation'], '.1f') + ' m' if p['deviation'] > 0.05 else ''}); "
                        f"scale {self.display_name}" + (f" ; {p['note']}" if p.get("note") else ""))
        pts = [(0.0, self.ground, 0.5, None, self.lib_ground)] + [(Lf, p["z"], p["s"] + p["deviation"] / 2, p["anc"], p.get("caption") or f"quais {'/'.join(p['lines'])}")
                                                         for Lf, p in sorted(fx.items(), reverse=True)]
        top = [p for p in pts if p[0] > L]
        bottom = [p for p in pts if p[0] < L]
        a = min(top, key=lambda p: p[0])
        if bottom:
            b = max(bottom, key=lambda p: p[0])
            t = (a[0] - L) / (a[0] - b[0])
            z = a[1] + t * (b[1] - a[1])
            r = (f"OSM level {L:g}: spread between level {a[0]:g} ({a[4]}, {a[1]:.1f} m) and level {b[0]:g} "
                 f"({b[4]}, {b[1]:.1f} m); scale {self.display_name}")
            m, s = "floor_level_converted", h2 + max(a[2], b[2])
            anc = ";".join(x for x in (a[3], b[3]) if x) or None
            if a[0] == 0.0:
                # below the surface: minimum height and cover, then 0.5 m per half-level to keep the order
                zmax = self.ground - (float(table()["pieton_salle_billets_hauteur_sous_plafond"]["min"]) + COVER) - max(0.0, -L - 0.5)
                zmin = b[1] + 0.3 * (L - b[0])
                zmax = max(zmax, zmin)
                if z > zmax:
                    z, r = zmax, r + f"; capped at {self.ground - zmax:.1f} m below the reference ground (minimum height and cover)"
            return Lbl(z, m, s, anc, src, r)
        # below the lowest fixed point (or with no platform at any level): typical storey height
        if a[0] == 0.0:
            z1 = self.ground - G("pieton_osm_level_plancher_niveau_moins_1")
            if L >= -1.0:
                z = self.ground + (z1 - self.ground) * (-L)
            else:
                z = z1 - (-1.0 - L) * self.h
            n = max(1.0, -L)
            return Lbl(z, "heuristic", h2 + 1.0 + S(self.h_id) * math.sqrt(n), None, src,
                        f"OSM level {L:g} with no supporting platform: {rule('pieton_osm_level_plancher_niveau_moins_1')} then "
                        f"{rule(self.h_id)} per level; scale {self.display_name}")
        n = a[0] - L
        z = a[1] - n * self.h
        return Lbl(z, "heuristic", h2 + a[2] + S(self.h_id) * math.sqrt(n), a[3], src,
                    f"OSM level {L:g} below level {a[0]:g} ({a[4]}, {a[1]:.1f} m): {rule(self.h_id)} per level; scale {self.display_name}")


# Vertical order facts established outside OSM: safeguard for level splitting (an ORDER, never an elevation).
KNOWN_ORDERS = [
    {"hub": "gare_de_lyon", "below": "RER A", "above": "RER D",
     "source": "user observation, 2026-12-12: the A is one storey below, about 10 m"},
    {"hub": "madeleine", "below": "M12", "above": "M8",
     "source": "line 12 passes under line 8: RATP bulletins 1971 and 1969, 1905 project, Wikipédia (cma_eq_011, cma_eq_018, "
               "cma_eq_038, v4_f020)"},
    {"hub": "denfert_rochereau", "below": "M6", "above": "M4",
     "source": "line 4 passes above line 2 Sud (M6), M6 station deeper: Génie civil 1906, Wikipédia (fr, de, en) "
               "(gc06_m4_074, den_eq_030, campagne_m4_077, den_eq_036, den_eq_038)"},
    {"hub": "denfert_rochereau", "below": "M4", "above": "RER B",
     "source": "Sceaux station in a covered cutting almost at ground level, line 6 passes under line 4 then under the station; "
               "order street, mezzanine, M4 platforms, M6 platforms (den_eq_027, den_eq_025, den_eq_038)"},
    {"hub": "invalides", "below": "M8", "above": "M13",
     "source": "line 8 station at a lower level than the line 14 one (now 13), « légèrement plus bas »: RATP bulletin 1975, "
               "Wikipédia (hl_089, ist_eq_037)"},
    {"hub": "champs_elysees_clemenceau", "below": "M13", "above": "M1",
     "source": "« la ligne n° 13 passant sous la ligne n° 1 »: RATP bulletin 1975-01; « la station de la ligne 13, plus profonde »: "
               "Wikipédia (hl_086, campagne_m1_063)"},
    {"hub": "miromesnil", "below": "M13", "above": "M9",
     "source": "line 13 station « perpendiculairement à la station de la ligne n° 9 et au-dessous d'elle »: RATP bulletin 1973, "
               "Wikipédia (hl_072, m9_031, v4_m13_f019)"},
    {"hub": "reaumur_sebastopol", "below": "M3", "above": "M4",
     "source": "line 4 rails above those of line 3, offset of 4,50 m at the crossing: Hervieu 1908, Génie civil 1903; "
               "« station de la ligne 4, plus haute »: Wikipédia (bvd_eq_030, gc03_m3m6_026, gc03_m3m6_027, bvd_eq_031)"},
    {"hub": "strasbourg_saint_denis", "below": "M9", "above": "M8",
     "source": "« Line 8 is on the higher level and Line 9 in the lower level », stations stacked directly above each other: Wikipédia (en, de, fr) "
               "(bvd_eq_009, bvd_eq_012, bvd_eq_014)"},
    {"hub": "strasbourg_saint_denis", "below": "M8", "above": "M4",
     "source": "line 4 almost flush with the ground, « passant au-dessus des lignes 8, 9 puis 3 »: Wikipédia (campagne_m4_074, v4_f015)"},
    {"hub": "arts_et_metiers", "below": "M11", "above": "M3",
     "source": "levels B2 L3 platforms, B3 L11 platforms (Wikipédia en, table without reference, bvd_eq_036); connection under line 3 and "
               "above line 11 (bvd_eq_033 to bvd_eq_035, m3_107): composition of two written relations"},
    {"hub": "pigalle", "below": "M12", "above": "M2",
     "source": "line 12 station « en courbe sous la ligne 2 », crossed almost at a right angle: Wikipédia (fr, ref. Tricoire 1999; de); "
               "the Nord-Sud goes deeper at place Pigalle to pass under line 2: 1905-1906 projects (dla_eq_005, dla_eq_006, m2_057, "
               "dla_eq_002, dla_eq_004)"},
    {"hub": "sevres_babylone", "below": "M10", "above": "M12",
     "source": "line 12 « au-dessus de la ligne 10 », line 10 passes underneath almost at a right angle: Wikipédia fr and de, without "
               "reference (v4_f_034, dla_eq_019)"},
    # user contributions read by Antigravity, verified (D-031)
    {"hub": "la_defense", "below": "RER E", "above": "RER A",
     "source": "RER E station « beneath the A14 motorway, the metro and RER A »: architizer, read by Antigravity, verified (agy_ap_0013)"},
    {"hub": "la_defense", "below": "RER E", "above": "M1",
     "source": "RER E station « beneath the A14 motorway, the metro and RER A »: architizer, read by Antigravity, verified (agy_ap_0013)"},
    {"hub": "saint_lazare_auber_opera", "below": "RER A", "above": "M3",
     "source": "lift to « descendre au RER A depuis le quai M3 direction Levallois »: RATP lift sheet for Auber, "
               "read by Antigravity, verified (agy_ap_0211, agy_ap_0212)"},
    # written: « ligne 13, ce dernier passant au-dessus de celui de la ligne 14 » (Wikipédia, ligne 3; m3_112). Confirms
    # the assignment of the M14 platforms of OSM level -4 (12,8 m): the level is split instead of discarding these platforms.
    {"hub": "saint_lazare_auber_opera", "below": "M14", "above": "M13",
     "source": "« ligne 13, ce dernier passant au-dessus de celui de la ligne 14 »: Wikipédia, ligne 3 du métro (m3_112)"},
]
# Written floors above the platforms of a low sub-level (split level): only these leave the station scale.
WRITTEN_OVERHANGS = [
    {"hub": "saint_lazare_auber_opera", "station": "saint_lazare", "level": -3, "lines": "M14",
     "source": "« dans la salle au-dessus des quais de la ligne 14 » (RATP lift sheet, read by Antigravity, verified, "
               "agy_ap_0224)"},
]
OVERHANG_MAX, OVERHANG_MARGIN = 20.0, 30.0     # m: floor above a low sub-level (distance in plan, offset)
STEP_UNDER_FLOOR_LEVEL = 0.25       # sub-level k of a split level L: L - 0.25 k (stays between L and the half-level below)


def effective_lines(platforms):
    """Line of a shared platform (« RER A;RER D »): the one whose single-line platforms in the same station have
    the closest model elevation (the model fitted the platform to that line's rail)."""
    out = {}
    simple = platforms[~platforms.line.astype(str).str.contains(";")]
    for r in platforms.itertuples():
        ls = [x for x in str(r.line).split(";") if x]
        if len(ls) <= 1:
            out[r.id] = str(r.line)
            continue
        c = []
        for l in ls:
            q = simple[(simple.station == r.station) & (simple.line == l)]
            if len(q):
                c.append((abs(float(np.median(q.zq)) - r.zq), l))
        out[r.id] = min(c)[1] if c else str(r.line)
    return out


def platforms_line(platforms, ln, station, line):
    """Platforms of a line in a station: those whose effective line is `line`; failing that, those whose label
    (« RER B;RER D ») contains `line` (a platform with several lines counts for each)."""
    q = platforms[platforms.station == station]
    eff = q[q.id.map(lambda i: ln.get(i) == line)]
    if len(eff):
        return eff
    return q[q.line.map(lambda v: line in str(v).split(";"))]


def pair_order(d2, za, zb):
    """Flat indices of the node pairs of two components (d2: squared plan distances, rows A, columns B), in increasing
    plan distance, then increasing height difference (one OSM node split into several levels gives pairs at the same
    distance: the one that invents the least stair comes first), then index order. A and B must be in a fixed order
    (sorted ids), so that the result does not depend on the hash seed."""
    dz = np.abs(np.asarray(za, dtype=float)[:, None] - np.asarray(zb, dtype=float)[None, :])
    return np.lexsort((np.arange(d2.size), dz.ravel(), np.asarray(d2).ravel()))


def assumed_platform(q):
    """True if all platforms of `q` are assumed typical platforms (D-029), not OpenStreetMap platforms."""
    if not len(q):
        return False
    false = pd.Series(False, index=q.index)
    sup = q["assumed"].fillna(False).astype(bool) if "assumed" in q else false
    src = q["source_id"].astype(str).eq("regle:quai_type_suppose") if "source_id" in q else false
    return bool((sup | src).all())


def _point(d, ln, L_osm, under=0, note=None):
    zs = d.zq.to_numpy(float)
    return {"z": float(np.median(zs)), "s": float(np.max(d.sigma)), "deviation": float(np.ptp(zs)),
            "anc": ";".join(sorted({a for a in d.anchor_z if isinstance(a, str) and a})) or None,
            "platforms": sorted(d.id), "lines": sorted({ln[i] for i in d.id}),
            "stations": sorted(set(d.station)), "m": _worst(*d.method), "L_osm": L_osm, "sous": under, "note": note,
            "poids_lignes": float(sum(1.0 if (d[d.id.map(ln) == l].link_kind == "platform").any() else 0.5 for l in {ln[i] for i in d.id}))
            if "link_kind" in d else float(len({ln[i] for i in d.id}))}


def fixed_points(platforms, hub, journal=None):
    """level -> fixed point (model platforms at level < 0), per station. A level whose platforms split into elevation
    groups more than 4 m apart is split: the high group keeps the level, each lower group becomes a
    sub-level L - 0.25 k with its own platforms as fixed point. Returns (points, platform -> level key)."""
    out, sub = {}, {}
    q = platforms[platforms.floor_level.notna() & (platforms.floor_level < 0)]
    # D-029.3: an assumed platform does not serve as a fixed point (its position is a rule, not data)
    q = q[[not assumed_platform(platforms[platforms.id == i]) for i in q.id]] if len(q) else q
    if not len(q):
        return out, sub
    ln = effective_lines(platforms)
    for (st, L), d in q.groupby(["station", "floor_level"]):
        L = float(L)
        d = d.sort_values("zq", ascending=False)
        # groups by effective line, then grouping of lines with nearby elevations (offset <= 4 m)
        by_line = sorted(((float(np.median(g.zq)), l, g) for l, g in d.groupby(d.id.map(ln))), key=lambda t: -t[0])
        grp = [[by_line[0]]]
        for t in by_line[1:]:
            (grp[-1].append(t) if grp[-1][-1][0] - t[0] <= DEVIATION_PLATFORMS_MAX else grp.append([t]))
        frames = [pd.concat([t[2] for t in g_]) for g_ in grp]
        # decision for each split, from top to bottom
        fusion = [frames[0]]
        notes = []
        for f2 in frames[1:]:
            f1 = fusion[-1]
            l1, l2 = {ln[i] for i in f1.id}, {ln[i] for i in f2.id}
            z1, z2 = float(np.median(f1.zq)), float(np.median(f2.zq))
            s1, s2 = float(np.max(f1.sigma)), float(np.max(f2.sigma))
            conf = [o for o in KNOWN_ORDERS if o["hub"] == hub and o["below"] in l2 and o["above"] in l1]
            inv = [o for o in KNOWN_ORDERS if o["hub"] == hub and o["below"] in l1 and o["above"] in l2]
            lab = f"{'/'.join(sorted(l1))} ({z1:.1f} m, sigma {s1:.1f}) et {'/'.join(sorted(l2))} ({z2:.1f} m, sigma {s2:.1f})"
            elsewhere = {ln[i] for i in q[(q.station == st) & (q.floor_level != L)].id}
            # a WRITTEN order (l2 under l1) removes the doubt on the line assignment: split confirmed, no deviation
            if l2 <= elsewhere and not (l2 & l1) and not conf:
                notes.append(("dissociated", f"level {L:g} ({st}): {lab}; platforms {', '.join(sorted(f2.id))} are fitted by the model "
                                          f"to the {'/'.join(sorted(l2))}, which OSM places at another level (tracks or platforms): "
                                          "discarded from the fixed points of this level (doubtful model line assignment)"))
                continue
            if inv:
                notes.append(("inverse", f"level {L:g} ({st}): {lab}; the model contradicts the known order ({inv[0]['below']} under "
                                         f"{inv[0]['above']}: {inv[0]['source']}): NOT split, median kept, to be reviewed"))
                fusion[-1] = pd.concat([f1, f2])
            elif conf:
                notes.append(("confirmed", f"level {L:g} ({st}): {lab}; split according to the model elevations, order confirmed by "
                                          f"ORDRES_CONNUS ({conf[0]['source']}): no elevation is derived from it"))
                fusion.append(f2)
            elif z1 - z2 > s1 + s2:
                notes.append(("model", f"level {L:g} ({st}): {lab}; split according to the model elevations, not confirmed"))
                fusion.append(f2)
            else:
                notes.append(("median", f"level {L:g} ({st}): {lab}; offset {z1 - z2:.1f} m less than the sum of the sigmas "
                                        f"({s1 + s2:.1f} m): groups not separated, a single level at the median"))
                fusion[-1] = pd.concat([f1, f2])
        if journal is not None:
            journal += [(st, L, k, t) for k, t in notes]
        for k, f_ in enumerate(fusion):
            key = round(L - STEP_UNDER_FLOOR_LEVEL * k, 2)
            gen = set(f_.link_kind) if "link_kind" in f_ else {"platform"}
            note = None
            if len(fusion) > 1:
                note = (f"OSM level {L:g} split ({'top' if k == 0 else 'sous-niveau ' + str(k)}): platforms "
                        f"{'/'.join(sorted({ln[i] for i in f_.id}))}")
            if "track" in gen:
                note = ((note + " ; ") if note else "") + ("supported by the OSM tracks of this level (no platform with a level for the line): "
                                                           "model rail + 1,0 m")
            pt = _point(f_, ln, L, k, note)
            if key in out:      # same key in two stations: concatenation (common scale)
                prev = out[key]
                zs = list(platforms[platforms.id.isin(prev["platforms"] + pt["platforms"])].zq)
                pt = dict(pt, z=float(np.median(zs)), s=max(prev["s"], pt["s"]), deviation=float(np.ptp(zs)),
                          platforms=sorted(set(prev["platforms"] + pt["platforms"])), lines=sorted(set(prev["lines"] + pt["lines"])),
                          stations=sorted(set(prev["stations"] + pt["stations"])), m=_worst(prev["m"], pt["m"]),
                          anc=";".join(sorted({x for a_ in (prev["anc"], pt["anc"]) if a_ for x in a_.split(";")})) or None, note=prev["note"] or pt["note"])
            out[key] = pt
            for i in f_.id:
                sub[i] = key
    if journal is not None:
        for o_ in KNOWN_ORDERS:
            if o_["hub"] != hub:
                continue
            zd = [p_["z"] for p_ in out.values() if o_["below"] in p_["lines"]]
            zu = [p_["z"] for p_ in out.values() if o_["above"] in p_["lines"]]
            if zd and zu:
                ok = max(zd) < min(zu)
                journal.append(("*", None, "order_ok" if ok else "order_inverse",
                                f"known order {o_['below']} below {o_['above']} ({o_['source']}): "
                                + ("respected by the fixed points" if ok else "CONTRADICTED by the model fixed points, to be reviewed")
                                + f" ({o_['below']} {min(zd):.1f}-{max(zd):.1f} m, {o_['above']} {min(zu):.1f}-{max(zu):.1f} m)"))
    return out, sub


# OSM levels fitted to a written height difference from a model platform (data/interim/hubs/written_floor_levels.yaml): written
# fixed point of the hub's level scale (model platform + written height difference); never on a level held by a platform.
FLOOR_LEVELS_DOC = ROOT / "data/interim/hubs/written_floor_levels.yaml"


def written_floor_levels():
    """Versioned table of fitted levels; every cited fact must exist (otherwise error)."""
    if "floor_levels" not in _DOC:
        lst = (yaml.safe_load(FLOOR_LEVELS_DOC.read_text()) or {}).get("floor_levels", []) if FLOOR_LEVELS_DOC.exists() else []
        known = known_facts() if lst else set()
        for e in lst:
            missing = [f for f in e.get("facts") or [] if f not in known]
            assert e.get("facts") and not missing, f"written level {e.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(e), f"written level {e.get('id')}")
        _DOC["floor_levels"] = lst
    return _DOC["floor_levels"]


def written_grounds():
    """Written reference grounds (key `grounds` of niveaux_ecrits.yaml); every cited fact must exist (otherwise error)."""
    if "grounds" not in _DOC:
        lst = (yaml.safe_load(FLOOR_LEVELS_DOC.read_text()) or {}).get("grounds", []) if FLOOR_LEVELS_DOC.exists() else []
        known = known_facts() if lst else set()
        for e in lst:
            missing = [f for f in e.get("facts") or [] if f not in known]
            assert e.get("facts") and not missing, f"written ground {e.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(e), f"written ground {e.get('id')}")
        _DOC["grounds"] = lst or []
    return _DOC["grounds"]


def written_ground(hub, station):
    """Written reference ground for the station of a hub (ground elevation from a figure), or None."""
    for e in written_grounds():
        if e["hub"] == hub and e["station"] == station:
            return e
    return None


def written_floor_level_admissible(L, pts):
    """A level already held by a model platform is not refitted (a platform is never moved)."""
    if float(L) in pts:
        return False, f"level {float(L):g} already held by a model platform ({pts[float(L)]['z']:.2f} m): written point not applied, deviation reported"
    return True, None


def written_points(hub, platforms, pts_st, pts_hub):
    """Adds to the fixed points (station and hub) the levels fitted to « model platform + written height difference ». Returns the tracking."""
    tracked = []
    ln = effective_lines(platforms) if len(platforms) else {}
    for e in written_floor_levels():
        if e["hub"] != hub:
            continue
        L, st, dp = float(e["level"]), e["station"], e["from"]
        t = {"id": e["id"], "station": st, "level": L, "dz": float(e["dz"]), "from": dp, "facts": e["facts"],
             "matching": e.get("matching"), "cross_checks": e.get("cross_checks") or [], "disagreements": e.get("disagreements") or [],
             "z": None, "status": None, "notes": []}
        tracked.append(t)
        if e.get("applied") is False:      # entry kept but not applied (a guard rejected it during testing): stated
            t["status"] = f"not applied: {e.get('rationale') or 'entry disabled'}"
            continue
        q = platforms[platforms.id == dp["platform_id"]] if dp.get("platform_id") else platforms_line(platforms, ln, dp["station"], dp["line"])
        if "floor_level" in q:
            q = q[q.floor_level.isna() | (q.floor_level < 0)]      # underground platforms only
        if not len(q):
            t["status"] = "starting platform missing from the model: not applied"
            continue
        zq = float(np.median(q.zq))
        t["z"] = round(zq + t["dz"], 3)
        ok, rationale = written_floor_level_admissible(L, pts_st.get(st, {}))
        if not ok:
            t["status"] = rationale
            continue
        sup_q = assumed_platform(q)
        name_q = (dp.get("platform_id") or f"platform {dp['line']}") if not sup_q else f"assumed platform {dp.get('line') or dp.get('platform_id')}"
        rule_ = (f"{name_q} of the model ({zq:.2f} m) + {_fr(t['dz'])} m written ({e['object']}): written offset added to the model platform, "
                  f"inferred value, not an elevation; matched to OSM level {L:g}: assumed"
                  + ("; relative to an assumed platform (D-029: position and elevation of the platform are a rule, not data)" if sup_q else ""))
        pt = {"z": zq + t["dz"], "s": float(np.max(q.sigma)) + float(e.get("sigma_deviation", 0.5)), "deviation": 0.0,
              "anc": ";".join(sorted({a for a in q.anchor_z if isinstance(a, str) and a})) or None, "platforms": sorted(q.id),
              "lines": [f"{dp.get('line') or name_q} + {_fr(t['dz'])} m written"], "stations": [st], "m": "floor_level_converted",
              "L_osm": L, "sous": 0, "note": None, "poids_lignes": 1.0 if sup_q else 10.0, "written": rule_, "assumed_platform": sup_q,
              "caption": f"{name_q} + {_fr(t['dz'])} m written"}
        pts_st.setdefault(st, {})[L] = pt
        if L not in pts_hub:
            pts_hub[L] = pt
        t["status"] = ("applied relative to an assumed platform (point of the level scale, ordinary weight: not a written fixed point)"
                       if sup_q else "applied (written fixed point of the level scale)")
    return tracked


# ------------------------------------------------------------------------------------------------ altitudes
def altitudes(m: ModelHub, platforms, sts, group_hub, diag):
    h_id = "pieton_osm_level_hauteur_grand_pole" if (any(str(l).startswith("RER") for l in platforms.line)
                                                     or group_hub.startswith("modélisable comme")) else "pieton_osm_level_hauteur_metro"
    h = G(h_id)
    # station of each node: nearest station point
    sx, sy, sid = sts.x.to_numpy(float), sts.y.to_numpy(float), sts.station_id.to_numpy()
    for k, n in m.nodes.items():
        n["st"] = str(sid[int(np.argmin(np.hypot(sx - n["x"], sy - n["y"])))])
    # reference ground: 10th percentile of the terrain above the underground nodes (caution on sloping ground)
    def ground_ref(keys):
        c = np.array([[m.nodes[k]["x"], m.nodes[k]["y"]] for k in keys]) if keys else sts[["x", "y"]].to_numpy(float)
        s = altitude(c[:, 0], c[:, 1])
        s = s[np.isfinite(s)]
        return float(np.percentile(s, 10)) if len(s) else float(np.median(sts.ground))
    underground = [k for k, n in m.nodes.items() if n["L"] is not None and n["L"] < 0]
    m.journal_floor_levels = []
    pts_st, m.platform_under = {}, {}
    for st_ in sorted(set(sts.station_id)):
        pf, sb = fixed_points(platforms[platforms.station == st_], m.hub, m.journal_floor_levels)
        pts_st[st_] = pf
        m.platform_under.update(sb)
    pts_hub, _ = fixed_points(platforms, m.hub)      # concatenation by key (to judge the common scale)
    m.written_floor_levels = written_points(m.hub, getattr(m, "platforms_all", platforms), pts_st, pts_hub)
    # written reference ground (ground elevation from a figure): replaces the 10th percentile of the IGN terrain for its station's scale
    m.written_grounds = []

    def ground_of(st_, default):
        e = written_ground(m.hub, st_)
        if not e:
            return default, None
        m.written_grounds.append({"id": e["id"], "station": st_, "ngf": float(e["ngf"]), "ground_ign_m": round(float(default), 2),
                              "deviation_m": round(float(default) - float(e["ngf"]), 2), "facts": e["facts"], "text_ngf": e.get("text_ngf"),
                              "object": e.get("object"), "status": "applied (reference ground of the station scale)"})
        return float(e["ngf"]), (f"written ground ({_fr(float(e['ngf']))}, {e.get('object') or 'figure'}; {', '.join(e['facts'])}; "
                                 f"{e.get('text_ngf') or 'NGF'})")

    unique_st = sorted(set(sts.station_id))
    sp_, lp_ = ground_of(unique_st[0], ground_ref(underground)) if len(unique_st) == 1 else (ground_ref(underground), None)
    ech_hub = Scale(f"common to hub {m.hub}", sp_, pts_hub, h, h_id, m.hub, lib_ground=lp_)
    # common scale or per station
    reasons = []
    for L, p in pts_hub.items():
        if p["deviation"] > DEVIATION_PLATFORMS_MAX:
            reasons.append(f"level {L:g}: platforms of {', '.join(p['lines'])} ({', '.join(p['stations'])}) {p['deviation']:.1f} m apart")
    if ech_hub.discarded:
        reasons.append("non-monotonic fixed points at hub scale: " + ", ".join(f"level {L:g} ({'/'.join(p['lines'])}, {p['z']:.1f} m)" for L, p in ech_hub.discarded))
    scales = {}
    unique = sts.station_id.nunique() == 1
    if reasons and not unique:
        for s in sorted(set(sts.station_id)):
            cl = [k for k in underground if m.nodes[k]["st"] == s]
            pf = pts_st[s]
            if pf:
                ss_, ls_ = ground_of(s, ground_ref(cl) if cl else float(np.median(sts[sts.station_id == s].ground)))
                scales[s] = Scale(f"of station {s}", ss_, pf, h, h_id, m.hub, lib_ground=ls_)
            else:
                scales[s] = ech_hub
        mode = "per station"
    else:
        for s in sorted(set(sts.station_id)):
            scales[s] = ech_hub
        mode = "common to the hub" if not reasons else "common (a single station; fixed points sorted)"
    m.scales, m.ech_hub, m.mode_scale, m.reasons_scale, m.h_id = scales, ech_hub, mode, reasons, h_id
    for e in written_grounds():      # written ground of a station whose scale is common to several stations: stated, not applied
        if e["hub"] == m.hub and e["id"] not in {x["id"] for x in m.written_grounds}:
            m.written_grounds.append({"id": e["id"], "station": e["station"], "ngf": float(e["ngf"]), "facts": e["facts"],
                                  "status": "not applied: scale common to several stations (or station outside the hub)"})
    for t in m.written_floor_levels:      # a non-monotonic written point is discarded by the scale: stated, never forced
        if t["status"].startswith("applied"):
            ech_ = scales.get(t["station"], ech_hub)
            if not (ech_.fixed.get(float(t["level"])) or {}).get("written"):
                t["status"] = "discarded by the scale (fixed points non-monotonic with the ground and the platforms): not applied"
    # floors: components of the flat edges outside the surface
    uf = {}

    def find(x):
        while uf.setdefault(x, x) != x:
            uf[x] = uf[uf[x]]
            x = uf[x]
        return x

    for k in m.nodes:
        find(k)
    for a in m.arcs:
        if a["link_kind"] in ("in_space", "flat") and a["origin"] != "assumed" and m.nodes[a["u"]]["L"] != 0 and m.nodes[a["v"]]["L"] != 0:
            uf[find(a["u"])] = find(a["v"])
    groups = defaultdict(list)
    for k in sorted(m.nodes, key=str):
        groups[find(k)].append(k)
    m.lbl, m.st_node, m.floors, m.deviations_platforms = {}, {}, [], []
    for root in sorted(groups, key=str):
        members = groups[root]
        Lm = Counter(m.nodes[k]["L"] for k in members).most_common()
        L = sorted(Lm, key=lambda t: (-t[1], t[0]))[0][0]
        st = Counter(m.nodes[k]["st"] for k in members).most_common(1)[0][0]
        for k in members:
            m.st_node[k] = st
        ech = scales.get(st, ech_hub)
        if L == 0:
            for k in members:
                n = m.nodes[k]
                osm = n.get("osm")
                if osm in m.access_z:
                    m.lbl[k] = Lbl(m.access_z[osm], "interpolated", 0.5, None, "ign_rge_alti", "surface entrance: elevation from the IGN DEM (model point)")
                else:
                    s = float(altitude(np.array([n["x"]]), np.array([n["y"]]))[0])
                    m.lbl[k] = Lbl(s if np.isfinite(s) else ech.ground, "interpolated", 0.5, None, "ign_rge_alti", "surface: elevation from the IGN DEM at the point")
            continue
        centers = [m.nodes[k]["space"] for k in members if m.nodes[k]["link_kind"] == "center"]
        qs = [m.spaces[e] for e in centers if m.spaces[e]["platform"]]
        # split level: sub-level of the platform connected on the flat, otherwise of the nearest platform in plan
        keys_L = sorted((k for k, p in ech.all.items() if p["L_osm"] == L), reverse=True)
        L_osm, ambiguous = L, None
        if len(keys_L) > 1:
            ks = Counter(m.platform_under[q["fid"]] for q in qs if q["fid"] in m.platform_under and m.platform_under[q["fid"]] in keys_L)
            ks_ = sorted(ks.items(), key=lambda t: (-t[1], -t[0]))
            if ks_ and (len(ks_) == 1 or ks_[0][1] > ks_[1][1]):
                L = ks_[0][0]
                comment = f"attached to sub-level {L:g} by the platform on the same level"
            else:       # no platform on the same level, or same-level platforms of two sub-levels tied: distance in plan
                pts_g = shapely.MultiPoint([(m.nodes[k]["x"], m.nodes[k]["y"]) for k in members])
                dist = []
                for kk in keys_L:
                    gq = [shapely.force_2d(g) for g in platforms[platforms.id.isin(ech.all[kk]["platforms"])].geometry]
                    dist.append((min(pts_g.distance(g) for g in gq) if gq else 1e9, kk))
                dist.sort()
                if dist[0][0] >= 1e9 or (dist[1][0] - dist[0][0]) < max(5.0, 0.1 * dist[0][0]):
                    L = keys_L[0]
                    ambiguous = abs(ech.all[keys_L[0]]["z"] - ech.all[keys_L[1]]["z"]) / 2
                    comment = (f"level {L_osm:g} split; floor with no connected platform, equidistant from the platforms of the sub-levels "
                               f"({dist[0][0]:.0f} and {dist[1][0]:.0f} m): kept at the upper sub-level")
                else:
                    L = dist[0][1]
                    comment = f"level {L_osm:g} split; attached to sub-level {L:g} of the nearest platform in plan ({dist[0][0]:.0f} m)"
            for k in members:
                m.nodes[k]["L_osm"] = L_osm
                m.nodes[k]["L"] = L
            diag["planchers_sous_niveaux"].append((m.hub, st, L_osm, L, ambiguous is not None))
        # floor of a level without a platform, just above a split level, clearly closer in plan to the platforms of a
        # low sub-level than to those of the upper one: it overhangs them (Saint-Lazare: hall above the M14 platforms, written
        # agy_ap_0224). It takes « sub-level platforms + height of one level » (typical value) if it is below the scale.
        above_under = None
        if len(keys_L) <= 1 and not qs and L < 0:
            keys_bottom = sorted((k for k, p in ech.all.items() if p["L_osm"] == L - 1.0), reverse=True)
            if len(keys_bottom) > 1:
                pts_g = shapely.MultiPoint([(m.nodes[k]["x"], m.nodes[k]["y"]) for k in members])
                dist = []
                for kk in keys_bottom:
                    gq = [shapely.force_2d(g) for g in platforms[platforms.id.isin(ech.all[kk]["platforms"])].geometry]
                    dist.append((min(pts_g.distance(g) for g in gq) if gq else 1e9, kk))
                dist.sort()
                # overhang: within 20 m in plan of the low sub-level platforms, and at least 30 m further from the upper platforms
                if dist[0][1] != keys_bottom[0] and dist[0][0] <= OVERHANG_MAX and (dist[1][0] - dist[0][0]) >= OVERHANG_MARGIN:
                    above_under = (dist[0][1], dist[0][0], dist[1][0])
        base = ech.z(L)
        if above_under is not None:
            kk, d0, d1 = above_under
            pt_ = ech.all[kk]
            z_s = float(pt_["z"]) + h
            written_ = [e for e in WRITTEN_OVERHANGS if e["hub"] == m.hub and e["station"] == st and float(e["level"]) == L
                      and e["lines"] in pt_["lines"]]
            if z_s < base.z and not written_:     # same configuration without a written source: candidate reported, nothing moves
                diag["planchers_au_dessus_sous_niveau_candidats"].append((m.hub, st, L, kk, round(base.z, 2), round(z_s, 2)))
            elif z_s < base.z:
                diag["planchers_au_dessus_sous_niveau"].append((m.hub, st, L, kk, round(base.z - z_s, 2)))
                base = Lbl(z_s, "heuristic", float(pt_["s"]) + 0.5 * h, pt_.get("anc"), source_of(m.hub),
                            f"OSM level {L:g} above sub-level {kk:g} (platforms {'/'.join(pt_['lines'])}, {float(pt_['z']):.1f} m) "
                            f"to which it is closest in plan ({d0:.0f} m, against {d1:.0f} m for the upper platforms): platforms + "
                            f"height of one level ({_fr(h)} m, typical value {m.h_id}); the scale gave {base.z:.1f} m; "
                            f"written overhang: {written_[0]['source']}")
        if len(keys_L) > 1:
            base = Lbl(base.z, "heuristic" if ambiguous is not None else base.m, base.s + (ambiguous or 0.0), base.a, base.src,
                        base.r + " ; " + comment)
        rule_pl = "scale"
        if len(keys_L) > 1 and qs:
            # split level: only the platforms of the selected sub-level give the floor elevation (never the median of
            # platforms of two lines more than 4 m apart, which would be the elevation of neither)
            qs_L = [q for q in qs if m.platform_under.get(q["fid"]) == L]
            if len(qs_L) < len(qs):
                base = Lbl(base.z, base.m, base.s, base.a, base.src,
                            base.r + f"; same-level platforms of another sub-level ignored ({', '.join(sorted(q['fid'] for q in qs if q not in qs_L))})")
            qs = qs_L
        if qs:
            zq = float(np.median([q["zquai"] for q in qs]))
            hi, lo = ech.z(L + 1.0).z if L + 1.0 < 0 else ech.ground, ech.z(L - 1.0).z
            if lo + 0.3 < zq < hi - 0.3:
                q0 = sorted(qs, key=lambda q: q["fid"])[0]
                sq = max(float(q["rquai"].sigma) for q in qs)
                anc = ";".join(sorted({q["rquai"].anchor_z for q in qs if isinstance(q["rquai"].anchor_z, str)})) or None
                deviation = abs(zq - base.z)
                base = Lbl(zq, "floor_level_converted", 0.5 * h + sq, anc, source_of(m.hub),
                            f"floor on the same level (level {L:g}) as platform {q0['fid']}: platform elevation re-read from the model "
                            f"(the scale gave {base.z:.1f} m)")
                rule_pl = "platform"
                if deviation > 0.5:
                    m.deviations_platforms.append({"level": L, "station": st, "platforms": [q["fid"] for q in qs], "z_quai": zq,
                                           "z_echelle": ech.z(L).z, "kept": "platform"})
            else:
                m.deviations_platforms.append({"level": L, "station": st, "platforms": [q["fid"] for q in qs], "z_quai": zq,
                                       "z_echelle": base.z, "kept": "scale (platform outside the neighbouring levels)"})
                base = Lbl(base.z, base.m, base.s, base.a, base.src,
                            base.r + f"; the same-level platform {sorted(q['fid'] for q in qs)[0]} is at {zq:.1f} m in the model, "
                                     "outside the neighbouring levels: deviation flagged, platform not moved")
        # cover: floor at least 3 m below the lowest terrain of the group
        xy = np.array([[m.nodes[k]["x"], m.nodes[k]["y"]] for k in members])
        for k in members:
            e = m.spaces.get(m.nodes[k].get("space")) if m.nodes[k]["link_kind"] == "center" else None
            if e is not None:
                c = shapely.get_coordinates(e["geom"].simplify(2.0))
                xy = np.vstack([xy, c])
        s = altitude(xy[:, 0], xy[:, 1])
        s = s[np.isfinite(s)]
        if len(s):
            zmax = float(s.min()) - (float(table()["pieton_salle_billets_hauteur_sous_plafond"]["min"]) + COVER) - max(0.0, -L - 0.5)
            if base.z > zmax and (ech.fixed.get(L) or {}).get("written"):
                # level fitted to a written height difference: the cover rule (typical value) does not lower it; flagged
                for t in m.written_floor_levels:
                    if float(t["level"]) == L and t["station"] == st:
                        t["notes"].append(f"floor {base.z:.2f} m above the typical cover ({zmax:.2f} m, lowest terrain "
                                          f"{float(s.min()):.2f} m): kept at the written value, flagged")
            elif base.z > zmax and rule_pl != "platform":
                # without going below the lower half-level of the scale (level order), as long as the floor stays below the terrain
                floor_bottom = ech.z(L - 0.5).z + 0.1
                if zmax < floor_bottom <= float(s.min()) - 0.6:
                    zmax = floor_bottom
                diag["planchers_abaisses_sous_le_relief"].append((m.hub, L, round(base.z - zmax, 2)))
                base = Lbl(zmax, _worst(base.m, "interpolated"), base.s + (base.z - zmax), base.a, base.src,
                            base.r + f"; lowered by {base.z - zmax:.1f} m to stay below the lowest terrain of the floor (3 m, plus 0.5 m per half-level beyond -0.5)")
        m.floors.append({"L": L, "station": st, "z": base.z, "rule": rule_pl, "n": len(members)})
        for k in members:
            n = m.nodes[k]
            e = m.spaces.get(n.get("space")) if n["link_kind"] == "center" else None
            if e is not None and e["platform"]:
                r = e["rquai"]
                m.lbl[k] = Lbl(e["zquai"], r.method, float(r.sigma), r.anchor_z if isinstance(r.anchor_z, str) else None,
                                 "model", f"altitude of platform {e['fid']} re-read from the model")
                continue
            m.lbl[k] = Lbl(base.z, base.m, base.s, base.a, base.src, base.r)


# ------------------------------------------------------------------------------------------------ sorties
def heights(m, esp_in, zesp, ground):
    slab = float(table()["pieton_dalle_epaisseur"]["min"])
    h_min = float(table()["pieton_salle_billets_hauteur_sous_plafond"]["min"])
    out, notes = {}, {}
    geoms = [m.spaces[e]["geom"] for e in esp_in]
    tree = shapely.STRtree(geoms) if geoms else None
    for i, e in enumerate(esp_in):
        E = m.spaces[e]
        z = zesp[e].z
        h = G("pieton_salle_billets_hauteur_sous_plafond")
        src = "gauge pieton_salle_billets_hauteur_sous_plafond"
        bounds = []
        c = E["geom"].representative_point()
        s = float(ground(c.x, c.y)[0])
        if np.isfinite(s):
            bounds.append((s - z - 1.0, "terrain minus 1 m of cover"))
        for j in tree.query(E["geom"]):
            j = int(j)
            if j == i or m.spaces[esp_in[j]]["platform"]:
                continue
            zj = zesp[esp_in[j]].z
            if zj > z + 0.5 and E["geom"].intersection(geoms[j]).area > 1.0:
                bounds.append((zj - z - slab, f"floor of {m.spaces[esp_in[j]]['fid']}"))
        if bounds:
            b, what = min(bounds)
            if b < h:
                h, src = b, src + f", bounded by {what}"
        if h < h_min:
            notes[E["fid"]] = (round(h, 2), src)
            h = h_min
        out[e] = round(float(h), 2)
    return out, notes


def exits(m: ModelHub, platform_ids):
    from pipeline.adapters.terrain import altitude
    hub = m.hub
    SRC = source_of(hub)
    pre = f"poles:{hub}:"
    F = lambda fid: fid if fid in platform_ids else pre + fid.replace("clh:", "")
    feats, zrows, info_flights, long_arc = [], [], {}, {}

    def ground(x, y):
        return altitude(np.atleast_1d(np.asarray(x, dtype=float)), np.atleast_1d(np.asarray(y, dtype=float)))

    def zl(et, fid, i):
        return et.line(F(fid), i)

    def feat(fid, typ, geom, larg, top, lvl, st, sup, meth, sig, display_name, origin, category="underground", **extra):
        d = {"id": F(fid), "layer": "pedestrian", "type": typ, "geometry": geom, "width": larg, "height": top,
             "floor_level": lvl, "station": st, "line": None, "ref_track": None, "entity": m.ent.get(fid[4:]) if fid.startswith("osm:") else None,
             "source_id": SRC, "assumed": bool(sup), "elevated": False, "method": meth, "sigma": float(sig), "category": category,
             "service": None, "display_name": display_name, "origin": origin, "treads": None, "height_tread": None, "angle": None,
             "fact_id": None, "hub": hub, "level_osm": lvl}
        d.update(extra)
        feats.append(d)

    esp_in = sorted({m.nodes[k]["space"] for k in m.nodes if m.nodes[k]["link_kind"] == "center"})
    zesp = {e: m.lbl[("c",) + e[1:]] for e in esp_in}
    st_esp = {e: m.st_node[("c",) + e[1:]] for e in esp_in}
    hts, notes_h = heights(m, esp_in, zesp, ground)
    for e in esp_in:
        E = m.spaces[e]
        if E["platform"]:
            continue
        et = zesp[e]
        feat(E["fid"], "hall", shapely.force_3d(E["geom"], et.z), None, hts[e], m.nodes[("c",) + e[1:]]["L"], st_esp[e], False, et.m, et.s,
             E["display_name"], "osm", level_osm=E["L"])
        zrows.append(zl(et, E["fid"], -1))

    for fid in sorted(m.lines):
        d = m.lines[fid]
        if d["type"] == "elevator":
            stops = [k for k in d["keys"] if k in m.nodes]
            if len(stops) < 2:
                continue
            eh, eb = m.lbl[stops[0]], m.lbl[stops[-1]]
            if eh.z < eb.z:
                eh, eb = eb, eh
            g3 = shapely.LineString([(d["x"] + 0.01, d["y"], eh.z), (d["x"], d["y"], eb.z)])
            elevation = G("pieton_ascenseur_gaine_cote")
            feat(fid, "elevator", g3, elevation, elevation, min(m.nodes[k]["L"] for k in stops), m.st_node[stops[-1]], False,
                 _worst(eh.m, eb.m, "interpolated"), max(eh.s, eb.s), d["display_name"], "osm")
            zrows += [zl(eh, fid, 0), zl(eb, fid, 1)]
            continue
        if "surface_lien" in d:
            ka, kb = d["surface_lien"]
            ea, eb = m.lbl[ka], m.lbl[kb]
            c3 = [(m.nodes[ka]["x"], m.nodes[ka]["y"], ea.z), (m.nodes[kb]["x"], m.nodes[kb]["y"], eb.z)]
            feat(fid, "corridor", shapely.LineString(c3), G("pieton_couloir_largeur"), None, 0.0, m.st_node[ka], False, "interpolated", 0.5,
                 d["display_name"], "osm_contiguity", category="surface")
            r = "surface: IGN DEM altitude; link inferred from proximity (15 m)"
            zrows += [zl(Lbl(ea.z, "interpolated", 0.5, None, "ign_rge_alti", r), fid, 0), zl(Lbl(eb.z, "interpolated", 0.5, None, "ign_rge_alti", r), fid, 1)]
            long_arc[fid] = _long3(c3)
            continue
        if "raccord" in d:
            k, q, key = d["raccord"]
            e0 = m.lbl[k]
            sig = max(2.0, e0.s)
            c3 = [(m.nodes[k]["x"], m.nodes[k]["y"], e0.z), (q[0], q[1], e0.z)]
            if _long3(c3) < 0.05:
                c3[1] = (q[0] + 0.05, q[1], e0.z)
            feat(fid, "corridor", shapely.LineString(c3), G("pieton_couloir_largeur"), G("pieton_couloir_hauteur_sous_plafond"),
                 m.nodes[k]["L"], m.st_node[k], True, "heuristic", sig, d["display_name"], "assumed")
            r = (f"assumed join (< {JOIN_MAX:g} m, not drawn in OSM) between a link end and platform {m.spaces[key]['fid']} "
                 f"on the same level; elevation of the end ({e0.z:.1f} m)")
            zrows += [(F(fid), i, round(e0.z, 3), "heuristic", sig, e0.a, SRC, r) for i in range(2)]
            long_arc[fid] = _long3(c3)
            continue
        if d["slope"]:
            kh, kb = d["top"], d["bottom"]
            xy = d["xy"]
            eh, eb = m.lbl[kh], m.lbl[kb]
            if eh.z < eb.z - 0.05:
                m.diag["volees_inversees"].append((hub, fid, round(eh.z, 2), round(eb.z, 2)))
                kh, kb, eh, eb, xy = kb, kh, eb, eh, xy[::-1]
            mec = d["type"] == "escalator"
            if d["type"] == "corridor":
                c = xy
                cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
                c3 = np.column_stack([c, eh.z - (cum / cum[-1]) * (eh.z - eb.z)])
                L3, inf = _long3(c3), {"angle": math.degrees(math.atan2(eh.z - eb.z, cum[-1])), "adjustment": None,
                                       "angle_osm": math.degrees(math.atan2(eh.z - eb.z, cum[-1]))}
            else:
                c3, L3, inf = flight(xy, eh.z, eb.z, mec, d.get("treads_osm"))
            dz = eh.z - eb.z
            meth, sig = _worst(eh.m, eb.m, "interpolated"), max(eh.s, eb.s)
            sup = d["type"] != "corridor" and inf.get("angle_osm", 0) > SLOPE_SUSPECT
            if sup:
                sig = float(math.hypot(sig, dz / 2))
                m.diag["volees_trop_raides_supposees"].append((hub, fid, round(inf["angle_osm"], 1), round(dz, 1)))
            info_flights[F(fid)] = dict(inf, type=d["type"], dz=dz, assumed=sup, hub=hub)
            long_arc[fid] = L3
            lv = d.get("lv") or (None,)
            if d["type"] == "corridor":
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.6 <= d["largeur_osm"] <= 24 else G("pieton_couloir_largeur")
            elif mec:
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 0.8 <= d["largeur_osm"] <= 12 else 1.0
            else:
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.0 <= d["largeur_osm"] <= 12 else G("pieton_escalier_salle_quai_largeur")
            display_name = d["display_name"] or ("trottoir roulant" if d.get("conv") and d["type"] == "corridor" else None)
            feat(fid, d["type"], shapely.LineString(c3), larg, G("pieton_couloir_hauteur_sous_plafond"),
                 min(m.nodes[kh]["L"], m.nodes[kb]["L"]), m.st_node[kb],
                 sup, meth, sig, display_name, "assumed" if sup else "osm", level_osm=lv[0],
                 treads=inf.get("treads"), height_tread=inf.get("height_tread"), angle=inf.get("angle"))
            n = len(c3)
            for i in range(n):
                note = P._with_note
                if i == 0:
                    et = note(eh, d, inf)
                elif i == n - 1:
                    et = note(eb, d, inf)
                else:
                    et = Lbl(c3[i, 2], _worst("interpolated", meth), sig, None, SRC, "interpolated along the flight between its two landings")
                if sup:
                    et = Lbl(et.z, _worst(et.m, "heuristic"), sig, et.a, SRC,
                              et.r + f"; OSM path too short for the height difference ({inf['angle_osm']:.0f} degrees): flight lengthened, assumed")
                if et.src in ("model",):
                    et = Lbl(et.z, et.m, et.s, et.a, SRC, et.r)
                zrows.append(zl(et, fid, i))
            continue
        # level walkway
        L = d["lv"][0]
        c = d["xy"]
        keys = [("n", i, L) for i in d["ids"]]
        known = [k for k in keys if k in m.lbl]
        if not known:
            continue
        no_level = d.get("no_level", False)
        if L == 0:
            zs = ground(c[:, 0], c[:, 1])
            ets = [m.lbl[k] if k in m.lbl else Lbl(z, "interpolated", 0.5, None, "ign_rge_alti", "surface: elevation from the IGN DEM at the point")
                   for k, z in zip(keys, zs)]
            category, top = "surface", None
        else:
            e0 = m.lbl[known[0]]
            ets = [m.lbl.get(k, e0) for k in keys]
            category, top = "underground", G("pieton_couloir_hauteur_sous_plafond")
            if no_level:
                ets = [Lbl(e.z, _worst(e.m, "heuristic"), e.s + 1.0, e.a, SRC,
                            e.r + "; way without level: OSM layer taken as a storey hint") for e in ets]
        larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.6 <= d["largeur_osm"] <= 24 else G("pieton_couloir_largeur")
        c3 = np.column_stack([c, [e.z for e in ets]])
        meth = _worst(*[e.m for e in ets])
        feat(fid, "corridor", shapely.LineString(c3), larg, top, m.nodes[known[0]]["L"], m.st_node[known[0]], False, meth,
             max(e.s for e in ets), d["display_name"] or ("trottoir roulant" if d.get("conv") else None), "osm", category=category, level_osm=L)
        for i, e in enumerate(ets):
            if e.src == "model":
                e = Lbl(e.z, e.m, e.s, e.a, SRC, e.r)
            zrows.append(zl(e, fid, i))

    # nodes
    names, nodes = {}, []
    num_osm = Counter(k[1] for k in m.nodes if k[0] == "n")
    letters = {"way": "w", "relation": "r", "node": "n"}
    for k in sorted(m.nodes, key=str):
        n = m.nodes[k]
        et = m.lbl[k]
        typ, fid_n, line, sup = "junction", None, None, False
        if k[0] == "c":
            E = m.spaces[n["space"]]
            nest = f"{pre}centre:{k[1]}:{k[2]}"
            fid_n = F(E["fid"])
            if E["platform"]:
                typ, line = ("platform_rer" if E["rquai"].layer == "rer" else "platform_metro"), E["rquai"].line
            else:
                typ = "landing"
        elif k[0] == "n":
            if k[1] in m.access_ids:
                nest = f"{pre}{m.access_ids[k[1]]}" + ("" if num_osm[k[1]] == 1 else f"@{k[2]:g}")
                typ, fid_n = "access", m.access_ids[k[1]]
            else:
                nest = f"{pre}osm:node:{k[1]}" if num_osm[k[1]] == 1 and k[1] not in m.access_ids else f"{pre}osm:node:{k[1]}@{k[2]:g}"
        elif k[0] == "p":
            nest = f"{pre}tremie:{k[1]}@{k[2]:g}"
        elif k[0] == "j":
            nest = f"{pre}contiguite:{letters[k[1]]}{k[2]}:{letters[k[3]]}{k[4]}"
        elif k[0] == "a":
            nest, typ, fid_n = f"{pre}osm:{k[1]}:{k[2]}@{k[3]:g}", "landing", F(f"osm:{k[1]}:{k[2]}")
        else:
            raise ValueError(k)
        names[k] = nest
        nodes.append({"id": nest, "graph": "pedestrian", "type": typ, "x": n["x"], "y": n["y"], "z": round(et.z, 3),
                      "line": line, "station": m.st_node[k], "feature_id": fid_n, "assumed": sup,
                      "floor_level": n["L"], "method": et.m, "sigma": et.s, "hub": hub})
    edges, rank = [], Counter()
    for a in sorted(m.arcs, key=lambda a: (a["fid"], str(a["u"]), str(a["v"]))):
        nu, nv = m.nodes[a["u"]], m.nodes[a["v"]]
        zu, zv = m.z(a["u"]), m.z(a["v"])
        d3 = math.sqrt((nu["x"] - nv["x"]) ** 2 + (nu["y"] - nv["y"]) ** 2 + (zu - zv) ** 2)
        if a["link_kind"] == "flight":
            L = long_arc.get(a["fid"], d3)
        elif a["link_kind"] == "flat":
            L = math.hypot(a["long2d"], zu - zv)
        elif a["link_kind"] == "elevator":
            L = abs(zu - zv)
        else:
            L = d3
        rank[a["fid"]] += 1
        edges.append({"id": f"{F(a['fid'])}#{rank[a['fid']]}", "graph": "pedestrian", "u": names[a["u"]], "v": names[a["v"]],
                      "type": a["type"], "line": None, "station": m.st_node[a["u"]], "ref_track": None, "feature_id": F(a["fid"]),
                      "length": round(float(L), 3), "assumed": a["origin"] == "assumed", "origin": a["origin"],
                      "link_kind": a["link_kind"], "hub": hub})
    # a linear model platform (way railway=platform also tagged highway) serves as a graph edge but is not re-exported:
    # it already exists in the canonical model (its edges keep its identifier as feature_id)
    if any(d["id"] in platform_ids for d in feats):
        m.diag["quais_lineaires_non_reexportes"] += sorted({d["id"] for d in feats if d["id"] in platform_ids})
        feats = [d for d in feats if d["id"] not in platform_ids]
        zrows = [r for r in zrows if r[0] not in platform_ids]
    return feats, zrows, nodes, edges, info_flights, notes_h


# ------------------------------------------------------------------------------------------------ run
# ------------------------------------------------------------------------------------------------ interchanges
# Interchanges between distinct stations of the same hub, attested by a sentence of a Wikipédia (fr) article in the
# local cache (data/raw/wikipedia/fr/). The keyword is searched in the page on every run: without it, no evidence.
WRITTEN_CORRESP = [
    ("gare_du_nord", "magenta", ("gare_du_nord", "paris_gare_du_nord"), "Gare de Magenta", "correspondance avec la gare du Nord"),
    ("gare_du_nord", "la_chapelle", ("gare_du_nord", "paris_gare_du_nord", "magenta"), "La Chapelle (métro de Paris)", "couloir de correspondance"),
    ("gare_du_nord", "gare_du_nord", ("paris_gare_du_nord", "magenta", "la_chapelle"), "Gare du Nord (métro de Paris)", "Magenta"),
    ("saint_michel_notre_dame", "cluny_la_sorbonne", ("saint_michel_notre_dame", "saint_michel"), "Cluny - La Sorbonne (métro de Paris)", "Saint-Michel"),
    ("saint_michel_notre_dame", "saint_michel", ("saint_michel_notre_dame", "cluny_la_sorbonne"), "Saint-Michel (métro de Paris)", "Cluny"),
    ("saint_lazare_auber_opera", "havre_caumartin", ("auber", "haussmann_saint_lazare"), "Havre - Caumartin (métro de Paris)", "Auber"),
    ("saint_lazare_auber_opera", "auber", ("haussmann_saint_lazare",), "Gare d'Auber", "Haussmann"),
    ("saint_lazare_auber_opera", "opera", ("auber", "havre_caumartin", "haussmann_saint_lazare", "saint_lazare"), "Opéra (métro de Paris)", "Auber"),
    ("saint_lazare_auber_opera", "saint_lazare", ("haussmann_saint_lazare",), "Saint-Lazare (métro de Paris)", "Haussmann"),
    ("saint_lazare_auber_opera", "saint_augustin", ("saint_lazare",), "Saint-Augustin (métro de Paris)", "Saint-Lazare"),
]
# Interchanges documented by public texts (night campaign, D-021): written ends (side), length, width,
# level. The PATH remains assumed; the table gives existence and places the ends. No value without a source fact.
CORRESP_DOC = ROOT / "data/interim/hubs/documented_connections.yaml"
FOLDERS_FACTS = (ROOT / "data/interim/documentalist", ROOT / "data/interim/document-reader")
DEVIATION_LENGTH_DOC = 0.30    # relative deviation path / written length beyond which the report flags it
JOIN_DOC_MIN = 2.0        # m: below this, the stated end (side) is merged with the nearest node
_R2 = math.sqrt(0.5)
DIRECTIONS = {"east": (1.0, 0.0), "west": (-1.0, 0.0), "north": (0.0, 1.0), "south": (0.0, -1.0), "north-east": (_R2, _R2),
              "north-west": (-_R2, _R2), "south-east": (_R2, -_R2), "south-west": (-_R2, -_R2)}
_DOC = {}


def known_facts():
    """Identifiers of the extracted facts (Documentalists and Readers)."""
    ids = set()
    for dos in FOLDERS_FACTS:
        for fp in sorted(dos.glob("*.jsonl")):
            for line in fp.read_text(errors="ignore").splitlines():
                try:
                    ids.add(json.loads(line).get("id"))
                except (json.JSONDecodeError, AttributeError):
                    continue
    ids.discard(None)
    return ids


def documented_connections():
    """Versioned table of written corridors; each entry must cite at least one existing fact (otherwise error)."""
    if "list" not in _DOC:
        lst = (yaml.safe_load(CORRESP_DOC.read_text()) or {}).get("connections", []) if CORRESP_DOC.exists() else []
        known = known_facts() if lst else set()
        for d in lst:
            missing = [f for f in d.get("facts") or [] if f not in known]
            assert d.get("facts") and not missing, f"documented interchange {d.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(d), f"documented interchange {d.get('id')}")
            for tip in ("from", "to"):
                assert d[tip].get("elevation") in (None, *DIRECTIONS), f"{d['id']}: unknown side {d[tip].get('elevation')}"
        _DOC["list"] = lst
    return _DOC["list"]


# Halls named by public texts and missing from OSM (data/interim/hubs/documented_halls.yaml): existence, name,
# written date and dimensions; position (exit of the same name, side and order along the reference platforms), orientation,
# typical footprint and level ASSUMED. No diagram copied or measured.
HALLS_DOC = ROOT / "data/interim/hubs/documented_halls.yaml"


def documented_halls():
    """Versioned table of documented halls; every cited fact must exist (otherwise error)."""
    if "halls" not in _DOC:
        lst = (yaml.safe_load(HALLS_DOC.read_text()) or {}).get("halls", []) if HALLS_DOC.exists() else []
        known = known_facts() if lst else set()
        for s in lst:
            cited = list(s.get("facts") or []) + [f for b in ("position", "floor_level", "dimensions") for f in (s.get(b) or {}).get("facts") or []]
            missing = [f for f in cited if f not in known]
            assert s.get("facts") and not missing, f"documented hall {s.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(s), f"documented hall {s.get('id')}")
            assert s["position"]["placement"] in ("long", "at_beyond", "footprint_platforms"), s["id"]
        _DOC["halls"] = lst
    return _DOC["halls"]


# User contributions read by Antigravity and checked by the Verifier (D-031): only the retained facts
# (« verifie »: corrections applied; « accepte_par_echantillon »: links and layouts, sample with 1.6 %
# error) may be cited by the hub tables. Each object citing one carries its source, its page, a quote
# of at most 12 words and the reading note (reports/verification/apports_agy.md).
CONTRIBUTIONS_AGY = ROOT / "data/interim/document-reader/apports_agy_retenus.jsonl"
PREFIX_AGY = "agy_ap_"
WORDS_QUOTE = 12
READINGS_AGY = {"verified": "read by Antigravity, verified", "accepted_by_sample": "read by Antigravity, accepted by sample"}
# Second batch (D-031): facts read by Opus (five readers, 33 documents), retained by the Verifier
# (reports/verification/apports_opus.md: 3 disagreements removed, corrections applied, sample with 1.9 % error).
CONTRIBUTIONS_OPUS = ROOT / "data/interim/document-reader/apports_opus_retenus.jsonl"
PREFIX_OPUS = "opus_"
# Third batch (D-031): 78 new facts read by Claude (API), second reader of the Antigravity documents, all retained
# one by one by the Verifier (reports/verification/apports_claude.md).
CONTRIBUTIONS_CLAUDE = ROOT / "data/interim/document-reader/apports_claude_retenus.jsonl"
PREFIX_CLAUDE = "cl_ap_"
# contribution batches: identifier prefix -> (file of retained facts, reader named in the note)
BATCHES_CONTRIBUTIONS = {PREFIX_AGY: (CONTRIBUTIONS_AGY, "Antigravity"), PREFIX_OPUS: (CONTRIBUTIONS_OPUS, "Opus"),
                PREFIX_CLAUDE: (CONTRIBUTIONS_CLAUDE, "Claude (API)")}


def _batch(f):
    return next((p for p in BATCHES_CONTRIBUTIONS if isinstance(f, str) and f.startswith(p)), None)


def contributions_batch(prefix):
    """Retained facts of a contribution batch: id -> fact."""
    key = "apports:" + prefix
    if key not in _DOC:
        _DOC[key] = {}
        fp = BATCHES_CONTRIBUTIONS[prefix][0]
        if fp.exists():
            for line in fp.read_text().splitlines():
                if line.strip():
                    f = json.loads(line)
                    _DOC[key][f["id"]] = f
    return _DOC[key]


def agy_contributions():
    """Retained facts of the contributions read by Antigravity: id -> fact."""
    return contributions_batch(PREFIX_AGY)


def contribution(f):
    """Retained fact of a contribution batch (Antigravity or Opus), or None."""
    p = _batch(f)
    return contributions_batch(p).get(f) if p else None


def verify_contributions(facts, ctx):
    """A fact from a contribution batch (Antigravity, Opus) is cited only if it was retained by the Verifier (otherwise error)."""
    outside = [f for f in facts or [] if _batch(f) and contribution(f) is None]
    assert not outside, f"{ctx}: contribution facts not retained by the Verifier {outside}"


def _facts_of(obj):
    """Identifiers of facts cited anywhere in a table entry (nested `facts` lists included)."""
    if isinstance(obj, dict):
        return [x for k, v in obj.items() for x in (_facts_of(v) if k != "facts" else (v or []))]
    if isinstance(obj, list):
        return [x for v in obj for x in _facts_of(v)]
    return []


def short_quote(c, n=WORDS_QUOTE):
    """Quote of at most `n` words (rights: D-020, D-031)."""
    words = str(c or "").split()
    return " ".join(words[:n]) + ("…" if len(words) > n else "")


def provenance_contributions(facts):
    """For each cited contribution fact (read by Antigravity or by Opus): source, page, short quote and reading note."""
    out, seen = [], set()
    for f in facts or []:
        x = contribution(f)
        if not x or f in seen:
            continue
        seen.add(f)
        reader = BATCHES_CONTRIBUTIONS[_batch(f)][1]
        reading = {"verified": "verified", "accepted_by_sample": "accepted by sample"}.get(x.get("status"), str(x.get("status")))
        out.append({"fact": f, "source_id": x["source_id"], "page": x.get("page"), "quote": short_quote(x.get("quote")),
                    "reading": f"read by {reader}, {reading}"})
    return out


def mention_contributions(facts):
    """Short text added to the record of an object that cites contributions read by Antigravity (empty otherwise)."""
    pv = provenance_contributions(facts)
    if not pv:
        return ""
    return " ; apports : " + " ; ".join(f"« {p['quote']} » ({p['source_id']}, p. {p['page']}, {p['fact']}, {p['reading']})" for p in pv)


ANNOT_DOC = ROOT / "data/interim/hubs/documented_annotations.yaml"


def documented_annotations():
    """Versioned table of annotations of OSM objects by texts; every cited fact must exist (otherwise error)."""
    if "annot" not in _DOC:
        lst = (yaml.safe_load(ANNOT_DOC.read_text()) or {}).get("annotations", []) if ANNOT_DOC.exists() else []
        known = known_facts() if lst else set()
        for a in lst:
            cited = list(a.get("facts") or []) + [f for k in ("checks_dz", "checks_ngf") for c in a.get(k) or [] for f in c.get("facts") or []]
            missing = [f for f in cited if f not in known]
            assert a.get("facts") and not missing, f"documented annotation {a.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(a), f"documented annotation {a.get('id')}")
            assert a.get("objects"), f"documented annotation {a.get('id')}: no OSM object"
        _DOC["annot"] = lst
    return _DOC["annot"]


def z_reference(m, platforms, ln, by_id, r, seen=None):
    """Model elevation of a written check end: {osm (+ sommet)} hub object, {salle_doc} placed documented hall,
    {sol} reference ground of the scale, {quai_id} specific platform, {quai, station} platforms of a line. Returns (z, label,
    assumed platform)."""
    pre = f"poles:{m.hub}:"
    seen = seen or {}
    if r.get("hall_doc"):
        r = dict(r, osm=f"doc:hall:{r['hall_doc']}")
    if r.get("osm"):
        ds = seen.get(r["osm"]) or by_id.get(pre + r["osm"], [])
        if not ds:
            return None, f"object {r['osm']} missing", False
        zz = np.concatenate([shapely.get_coordinates(d["geometry"], include_z=True)[:, 2] for d in ds])
        if r.get("vertex"):      # top of a flight (staircase) rather than its foot
            return float(np.max(zz)), f"top of {r['osm']} (model)", False
        return float(np.min(zz)), f"{'foot' if ds[0]['type'] in ('stair', 'escalator') else 'floor'} of {r['osm']} (model)", False
    if r.get("ground"):        # reference ground of the station's level scale (level 0)
        ech_ = m.scales.get(r["ground"]) or m.ech_hub
        return float(ech_.ground), f"reference ground of the scale ({r['ground']}, IGN terrain)", False
    if r.get("platform_id"):    # specific model platform (written direction)
        q = platforms[platforms.id == r["platform_id"]]
        if not len(q):
            return None, f"platform {r['platform_id']} missing from the model", False
        s_ = assumed_platform(q)
        return float(np.median(q.zq)), f"{'assumed ' if s_ else ''}platform {r['platform_id']} of the model", s_
    q = platforms_line(platforms, ln, r.get("station"), r["platform"]) if len(platforms) else platforms
    if not len(q):
        return None, f"no {r['platform']} platform in the model", False
    s_ = assumed_platform(q)
    return float(np.median(q.zq)), f"{'assumed ' if s_ else ''}platform {r['platform']} of the model ({len(q)} platform(s))", s_


def annotate_doc(m, feats, platforms):
    """Annotates the hub's OSM objects described by a text (written name if missing, short text, « written / assumed »,
    facts). Nothing is added or moved. Checks: written height differences (two elevations of the same figure) compared with
    those of the model, written length compared with that of the object; reported, never imposed."""
    hub, pre = m.hub, f"poles:{m.hub}:"
    ln = effective_lines(platforms) if len(platforms) else {}
    by_id = defaultdict(list)
    for d in feats:
        by_id[d["id"]].append(d)
    tracked = []
    for a in documented_annotations():
        if a["hub"] != hub:
            continue
        t = {"id": a["id"], "objects": a["objects"], "annotated_objects": 0, "missing": [], "checks": [], "checks_ngf": [], "lengths": [],
             "matching": a.get("matching"), "disagreements": a.get("disagreements") or [], "source_ids": a.get("source_ids") or [],
             "facts": a["facts"], "note": a.get("note"), "contributions": provenance_contributions(_facts_of(a))}
        tracked.append(t)
        part = f"written: {' ; '.join(a.get('written') or ['existence'])}; assumed: {' ; '.join(a.get('assumed') or ['matching with the OSM object'])}"
        text = f"{a['text']} ({a.get('caption_source') or ', '.join(a.get('source_ids') or [])})" + mention_contributions(_facts_of(a))
        seen = {}
        for o in a["objects"]:
            ds = by_id.get(pre + o, []) + [d for k, v in by_id.items() if k.startswith(pre + o + ":") for d in v]
            if not ds:
                t["missing"].append(o)
                continue
            seen[o] = ds
            for d in ds:
                if not d.get("display_name") or d["display_name"] != d["display_name"]:
                    if a.get("display_name"):
                        d["display_name"] = a["display_name"]
                d.update(doc_id=a["id"], doc_text=text, doc_part=part,
                         fact_id=";".join(x for x in [d.get("fact_id") if isinstance(d.get("fact_id"), str) else None] + list(a["facts"]) if x),
                         written_length=a.get("written_length_m"), written_width=a.get("written_width_m"))
                t["annotated_objects"] += 1
            ref = a.get("written_length_m") or (a.get("length_equipment_m") or {}).get("value")
            if ref:
                def long_(g_):      # line: 3D length; area: long side of the minimum rectangle (model measurement)
                    if g_.geom_type == "Polygon":
                        rr_ = shapely.get_coordinates(shapely.minimum_rotated_rectangle(shapely.force_2d(g_)))
                        return float(max(np.hypot(*(rr_[1] - rr_[0])), np.hypot(*(rr_[2] - rr_[1]))))
                    return _long3(shapely.get_coordinates(g_, include_z=True))
                L = sum(long_(d["geometry"]) for d in ds)
                poly_ = all(d["geometry"].geom_type == "Polygon" for d in ds)
                ref_o = float(a.get("written_length_m") or ref) if poly_ else float((a.get("length_equipment_m") or {}).get("value") or ref)
                if L > 0:
                    t["lengths"].append({"object": o, "length_object_m": round(L, 1), "written_length_m": ref_o,
                                           "measured": "long side of the minimum rectangle of the OSM area" if poly_ else "length of the OSM path",
                                           "nature": "corridor" if (poly_ or not a.get("length_equipment_m")) and a.get("written_length_m") else "equipment (lower bound)",
                                           "deviation": round((L - ref_o) / ref_o, 3)})

        def z_of(r):
            return z_reference(m, platforms, ln, by_id, r, seen)
        for c in a.get("checks_dz") or []:
            (zh, lh, sh), (zb, lb, sb) = z_of(c["top"]), z_of(c["bottom"])
            dzm = (zh - zb) if zh is not None and zb is not None else None
            t["checks"].append({"top": lh, "bottom": lb, "written_dz": float(c["dz"]), "dz_model": round(dzm, 2) if dzm is not None else None,
                                   "deviation_m": round(dzm - float(c["dz"]), 2) if dzm is not None else None, "facts": c.get("facts") or [],
                                   "text": c.get("text"), "corrected": False, "assumed_platform": bool(sh or sb)})
        for c in a.get("checks_ngf") or []:
            z_, l_, s_ = z_of(c["object"])
            t["checks_ngf"].append({**check_ngf(z_, l_, c), "assumed_platform": bool(s_)})
    return tracked


# Written checks at hub level (data/interim/hubs/written_checks.yaml): written height difference or depth (value,
# bound or range), written vertical order, named level (storey numbering whose storey 0 is written as the street). The
# model is COMPARED, never corrected: no platform, no rail, no floor moves (D-031: integration of contributions).
CHECKS_DOC = ROOT / "data/interim/hubs/written_checks.yaml"
THRESHOLD_DISAGREEMENT = 1.0       # m: deviation (outside bound or range) beyond which the check is listed as a disagreement


def written_checks_table():
    """Versioned table of written checks; every cited fact must exist (otherwise error)."""
    if "checks" not in _DOC:
        lst = (yaml.safe_load(CHECKS_DOC.read_text()) or {}).get("checks", []) if CHECKS_DOC.exists() else []
        known = known_facts() if lst else set()
        for c in lst:
            missing = [f for f in c.get("facts") or [] if f not in known]
            assert c.get("facts") and not missing, f"written check {c.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(c), f"written check {c.get('id')}")
            assert c["type"] in ("dz", "order", "floor_level"), c["id"]
            if c.get("elevations"):      # difference of two elevations of the same figure: computed, never copied
                assert c["type"] == "dz" and c.get("dz") is None and set(c["elevations"]) <= set(c["facts"]), c["id"]
                dz_of_elevations(c)
        _DOC["checks"] = lst
    return _DOC["checks"]


def _fact_by_id(f):
    """Fact from a contribution batch, otherwise from a facts file of the Documentalists and Readers (None if missing)."""
    x = contribution(f)
    if x is not None:
        return x
    if "faits_tous" not in _DOC:
        _DOC["faits_tous"] = {}
        for dos in FOLDERS_FACTS:
            for fp in sorted(dos.glob("*.jsonl")):
                for line in fp.read_text(errors="ignore").splitlines():
                    try:
                        y = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(y, dict) and y.get("id"):
                        _DOC["faits_tous"].setdefault(y["id"], y)
    return _DOC["faits_tous"].get(f)


def dz_of_elevations(c):
    """Height difference written as the DIFFERENCE of two elevations (`cotes: [haut, bas]`) from the same document and the same page (figure).
    The only way to use an elevation whose datum is not written (« m (repère non écrit) »): never converted to NGF,
    never taken as an elevation. Error if the two elevations do not come from the same document and the same page."""
    h, b = (_fact_by_id(x) for x in c["elevations"])
    assert h is not None and b is not None, f"{c.get('id')}: elevation missing {c['elevations']}"
    assert h["source_id"] == b["source_id"] and h.get("page") == b.get("page"), (
        f"{c.get('id')}: elevations from two documents or two pages ({h['source_id']} p. {h.get('page')}, {b['source_id']} p. {b.get('page')})")
    return round(float(h["value"]) - float(b["value"]), 3)


def written_deviation(dzm, dz=None, dz_min=None, dz_max=None):
    """Model - written deviation: from the written value, or from the crossed bound (range); 0 within the range; None without a model."""
    if dzm is None:
        return None
    if dz is not None:
        return round(float(dzm) - float(dz), 2)
    if dz_min is not None and dzm < float(dz_min):
        return round(float(dzm) - float(dz_min), 2)
    if dz_max is not None and dzm > float(dz_max):
        return round(float(dzm) - float(dz_max), 2)
    return 0.0


def _level_of(by_id, pre, r, platforms, ln=None):
    """OSM level of a check end (hub object or platform), to compare a written numbering."""
    if r.get("osm"):
        ds = by_id.get(pre + r["osm"], [])
        lv = [d.get("level_osm") for d in ds if d.get("level_osm") is not None and d.get("level_osm") == d.get("level_osm")]
        return float(lv[0]) if lv else None
    if r.get("platform_id") and len(platforms):
        q = platforms[platforms.id == r["platform_id"]]
        return float(q.floor_level.iloc[0]) if len(q) and q.floor_level.iloc[0] == q.floor_level.iloc[0] else None
    if r.get("platform") and len(platforms):
        lv = platforms_line(platforms, ln or {}, r.get("station"), r["platform"]).floor_level.dropna()
        return float(lv.median()) if len(lv) else None
    if r.get("ground"):
        return 0.0
    return None


def written_check(m, feats, platforms):
    """Written checks of the hub: model height difference between two ends compared with the written value, bound or range;
    written order (top above bottom); named level (OSM level and model elevation of the object, mean height per
    level from the street). Reported, never imposed."""
    pre = f"poles:{m.hub}:"
    ln = effective_lines(platforms) if len(platforms) else {}
    by_id = defaultdict(list)
    for d in feats:
        by_id[d["id"]].append(d)
    out = []
    for c in written_checks_table():
        if c["hub"] != m.hub:
            continue
        t = {"id": c["id"], "type": c["type"], "facts": c["facts"], "text": c["text"], "note": c.get("note"),
             "matching": c.get("matching"), "contributions": provenance_contributions(_facts_of(c)), "corrected": False}
        if c["type"] in ("dz", "order"):
            (zh, lh, sh), (zb, lb, sb) = z_reference(m, platforms, ln, by_id, c["top"]), z_reference(m, platforms, ln, by_id, c["bottom"])
            dzm = round(zh - zb, 2) if zh is not None and zb is not None else None
            t.update(top=lh, bottom=lb, dz_model=dzm, assumed_platform=bool(sh or sb))
            if c["type"] == "dz":
                dz_ = dz_of_elevations(c) if c.get("elevations") else c.get("dz")
                e = written_deviation(dzm, dz_, c.get("dz_min"), c.get("dz_max"))
                t.update(written_dz=dz_, elevations=c.get("elevations"), dz_min=c.get("dz_min"), dz_max=c.get("dz_max"), written_sigma=c.get("sigma"),
                         deviation_m=e, disagreement=(e is not None and abs(e) > THRESHOLD_DISAGREEMENT))
            else:
                t.update(held=(dzm > 0) if dzm is not None else None, disagreement=(dzm is not None and dzm <= 0))
        else:
            z, l_, s_ = z_reference(m, platforms, ln, by_id, c["object"])
            t.update(group=c["group"], written_floor_level=c["written_floor_level"], object=l_, z_model=round(z, 2) if z is not None else None,
                     level_osm=_level_of(by_id, pre, c["object"], platforms, ln), zero=c.get("zero"), assumed_platform=bool(s_), disagreement=False)
        out.append(t)
    # named levels of the same group: street (0) as origin, mean height per level and order of the model elevations
    for g in sorted({t["group"] for t in out if t["type"] == "floor_level"}):
        ns = sorted([t for t in out if t["type"] == "floor_level" and t["group"] == g and t["z_model"] is not None],
                    key=lambda t: -t["written_floor_level"])
        z0 = next((t["z_model"] for t in ns if t["written_floor_level"] == 0), None)
        for k, t in enumerate(ns):
            if z0 is not None and t["written_floor_level"] != 0:
                t["under_street_m"] = round(z0 - t["z_model"], 2)
                t["height_by_floor_level_m"] = round((z0 - t["z_model"]) / -t["written_floor_level"], 2)
            if k and t["z_model"] >= ns[k - 1]["z_model"]:
                t["disagreement"] = True
                t["note_ordre"] = (f"written level {t['written_floor_level']} below level {ns[k - 1]['written_floor_level']}, but the model puts it "
                                   f"at {t['z_model']:.2f} m against {ns[k - 1]['z_model']:.2f} m")
    return out


def check_ngf(z_model, caption, c):
    """Check of a model elevation against a written NGF elevation (or one taken as NGF by a written cross-check, stated
    in `text`): deviation = model - written, reported, never corrected."""
    return {"object": caption, "z_written": float(c["ngf"]), "z_model": round(z_model, 2) if z_model is not None else None,
            "deviation_m": round(z_model - float(c["ngf"]), 2) if z_model is not None else None,
            "facts": c.get("facts") or [], "text": c.get("text"), "corrected": False}


# WRITTEN vertical links missing from OSM (data/interim/hubs/vertical_links_written.yaml): a lift or an
# escalator named by a document, drawn assumed (position chosen and stated: in the middle of the cited platform, or in line
# with the named OSM entrance; height difference taken from the model, never written). No node or edge: the drawing does not change
# the pedestrian graph (the join would remain assumed on both sides). Refused, reason stated, if an end is an assumed platform (D-029.3:
# nothing rests on a typical platform), if the position or an end is missing, or if the model height difference is zero.
LINKS_V_DOC = ROOT / "data/interim/hubs/vertical_links_written.yaml"
TYPES_LINK_V = ("elevator", "escalator")


def vertical_links_table():
    """Versioned table of written vertical links; every cited fact must exist (otherwise error)."""
    if "liaisons_v" not in _DOC:
        lst = (yaml.safe_load(LINKS_V_DOC.read_text()) or {}).get("links", []) if LINKS_V_DOC.exists() else []
        known = known_facts() if lst else set()
        for e in lst:
            missing = [f for f in e.get("facts") or [] if f not in known]
            assert e.get("facts") and not missing, f"written vertical link {e.get('id')}: missing facts {missing or '(aucun)'}"
            verify_contributions(_facts_of(e), f"written vertical link {e.get('id')}")
            assert e["type"] in TYPES_LINK_V and (e.get("refusal") or e.get("position")), e["id"]
        _DOC["liaisons_v"] = lst
    return _DOC["liaisons_v"]


def vertical_links(m, feats, zrows, platforms, canon):
    """Draws the hub's written vertical links (assumed); returns the tracking (drawn or refused, reason)."""
    pre, out = f"poles:{m.hub}:", []
    ln = effective_lines(platforms) if len(platforms) else {}
    by_id = defaultdict(list)
    for d in feats:
        by_id[d["id"]].append(d)
    cx = np.array([shapely.get_coordinates(shapely.force_2d(d["geometry"].centroid))[0] for d in feats]) if feats else np.zeros((0, 2))
    center = cx.mean(axis=0) if len(cx) else None
    for e in vertical_links_table():
        if e["hub"] != m.hub:
            continue
        t = {"id": e["id"], "type": e["type"], "facts": e["facts"], "text": e["text"], "contributions": provenance_contributions(_facts_of(e)),
             "position": None, "top": None, "bottom": None, "dz_model": None, "feature_id": None, "status": None, "corrected": False,
             "written_stops": e.get("written_stops")}
        out.append(t)
        if e.get("refusal"):
            t["status"] = f"refused: {e['refusal']}"
            continue
        bottom = e["bottom"]
        # bottom: platform (never assumed), hub object, or level of the station scale (assumed landing)
        if bottom.get("level") is not None:
            ech_ = m.scales.get(bottom["station"]) or m.ech_hub
            zb, lb, sb = float(ech_.z(float(bottom["level"])).z), f"level {float(bottom['level']):g} of the scale of {bottom['station']} (model)", False
        else:
            zb, lb, sb = z_reference(m, platforms, ln, by_id, bottom)
        if sb:
            t["status"] = ("refused: the bottom is an assumed platform (D-029.3: no link rests on a typical platform, "
                           "whose position and elevation are a rule)")
            continue
        if zb is None:
            t["status"] = f"refused: bottom missing from the model ({lb})"
            continue
        # position in plan
        pos = e["position"]
        if pos.get("platform_middle"):
            q = platforms[platforms.id == pos["platform_middle"]]
            if not len(q) or assumed_platform(q):
                t["status"] = f"refused: platform {pos['platform_middle']} missing or assumed (D-029.3)"
                continue
            xy = np.asarray(shapely.force_2d(q.geometry.iloc[0]).representative_point().coords[0])
            t["position"] = f"in the middle of platform {pos['platform_middle']} (written: « milieu du quai »; interior point of the OSM platform)"
        elif pos.get("access"):
            ref = None
            if bottom.get("platform_id") or bottom.get("platform"):
                qb = platforms[platforms.id == bottom["platform_id"]] if bottom.get("platform_id") else platforms_line(platforms, ln, bottom.get("station"), bottom["platform"])
                ref = np.asarray(shapely.union_all([shapely.force_2d(g) for g in qb.geometry]).centroid.coords[0]) if len(qb) else None
            ref = ref if ref is not None else center
            acc = access_named(canon, pos["access"], tuple(ref)) if ref is not None else []
            if not acc:
                t["status"] = f"refused: entrance « {pos['access']} » missing from the model"
                continue
            a = min(acc, key=lambda r_: r_.geometry.distance(shapely.Point(tuple(ref))))
            xy = np.array([a.geometry.x, a.geometry.y])
            t["position"] = (f"in line with OSM entrance {a.id} « {a.display_name} » (the closest to the bottom among {len(acc)} entrances with this name)")
        else:
            t["status"] = "refused: position not written"
            continue
        zh = float(np.asarray(altitude(np.array([xy[0]]), np.array([xy[1]])), float)[0]) if e["top"].get("ground_at_point") else None
        lh = "rue au point (relief IGN)"
        if zh is None or not np.isfinite(zh):
            zh, lh, _ = z_reference(m, platforms, ln, by_id, e["top"])
        if zh is None:
            t["status"] = f"refused: top missing from the model ({lh})"
            continue
        dz = zh - zb
        t.update(top=lh, bottom=lb, dz_model=round(dz, 2))
        if dz <= 0.5:
            t["status"] = f"refused: model height difference zero or negative ({dz:.2f} m)"
            continue
        fid = f"{pre}supp:{e['type']}:liaison_ecrite:{e['id']}"
        if e["type"] == "elevator":
            c3 = [(float(xy[0]), float(xy[1]), zh), (float(xy[0]) - 0.01, float(xy[1]), zb)]
            pos_txt, ang = "gaine verticale au point dit", None
        else:
            slope = math.radians(G("pieton_escalier_mecanique_pente"))
            to = np.asarray(center if center is not None else xy + np.array([1.0, 0.0])) - xy
            u = to / (np.hypot(*to) or 1.0)
            Lp = dz / math.tan(slope)
            c3 = [(float(xy[0]), float(xy[1]), zh), (float(xy[0] + u[0] * Lp), float(xy[1] + u[1] * Lp), zb)]
            pos_txt, ang = f"head at the stated point, descending towards the hub centre ({_cardinal(*u)}), typical slope", round(math.degrees(slope), 1)
        sig = 1.0 + (0.5 if e["type"] == "escalator" else 0.0)
        part = (f"written: {e['written']}; assumed: position ({t['position']}), {pos_txt}, height difference taken from the model "
                f"({lh} - {lb} = {dz:.2f} m, not a written value)")
        feats.append({"id": fid, "layer": "pedestrian", "type": e["type"], "geometry": shapely.LineString(c3),
                      "width": G("pieton_escalier_salle_quai_largeur") if e["type"] == "escalator" else 2.0,
                      "height": 2.0 if e["type"] == "elevator" else G("pieton_couloir_hauteur_sous_plafond"), "floor_level": None,
                      "station": e.get("station"), "line": None, "ref_track": None, "entity": None, "source_id": ";".join(e.get("source_ids") or []),
                      "assumed": True, "elevated": False, "method": "heuristic", "sigma": sig, "category": "underground", "service": None,
                      "display_name": e.get("display_name") or e["text"][:80], "origin": "written link missing from OSM: existence written, position and height difference assumed",
                      "treads": None, "height_tread": None, "angle": ang, "fact_id": ";".join(e["facts"]), "hub": m.hub,
                      "level_osm": None, "doc_id": e["id"], "doc_text": e["text"] + mention_contributions(_facts_of(e)), "doc_part": part,
                      "written_length": None, "written_width": None})
        note = f"written vertical link « {e['id']} »: {part}"
        zrows += [(fid, i, round(c3[i][2], 3), "heuristic", sig, None, ";".join(e.get("source_ids") or []), note) for i in range(2)]
        t.update(feature_id=fid, status="drawn (assumed: position and height difference)")
    return out


def report_vertical_links(w, res):
    """Section « written vertical links »: drawn (assumed) or refused, with the reason."""
    tab = vertical_links_table()
    if not tab:
        return
    w("## Written vertical links missing from OSM\n")
    w(f"Versioned table `{LINKS_V_DOC.relative_to(ROOT)}`: {len(tab)} lifts or escalators named by a "
      "document and missing from OSM. Assumed drawing (stated position, model height difference), without node or edge; refused if an end is an "
      "assumed platform (D-029.3).\n")
    w("| link | hub | type | position | bottom | model height difference | status |")
    w("|---|---|---|---|---|---|---|")
    seen = {t["id"]: (p, t) for p, d in res.items() for t in getattr(d["m"], "vertical_links", [])}
    for e in tab:
        p, t = seen.get(e["id"], (e["hub"], None))
        if not t:
            w(f"| {e['id']} | {p} | {e['type']} | — | — | — | hub not exported |")
            continue
        w(f"| {e['id']} | {p} | {e['type']} | {t['position'] or '—'} | {t['bottom'] or '—'} | "
          f"{_fr(t['dz_model']) + ' m' if t['dz_model'] is not None else '—'} | {t['status']} |")
    w("")


def _norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


CARDINAL = {"north": (0.0, 1.0), "south": (0.0, -1.0), "east": (1.0, 0.0), "west": (-1.0, 0.0)}


def access_named(canon, spec, near_of, radius=400.0):
    """Model exits (pedestrian entrances) whose name contains spec['nom'] (and starts with spec['numero'] if given),
    within `radius` m of the point `near_of`."""
    a = canon[(canon["type"] == "access") & (canon.layer == "pedestrian")]
    a = a[a.geometry.distance(shapely.Point(near_of)) < radius]
    key = _norm(spec["display_name"])
    ok = []
    for r in a.itertuples():
        nm = _norm(getattr(r, "display_name", "") or "")
        if key in nm and (spec.get("number") is None or nm.split(" ")[0] == str(spec["number"])):
            ok.append(r)
    return ok


def _cardinal(vx, vy):
    ang = math.degrees(math.atan2(vy, vx)) % 360
    return ["east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east"][int(((ang + 22.5) % 360) // 45)]


RELATIVE_LIB_PLATFORM = ("written offset (difference of two elevations from the same section) added to the elevation of the model platforms: "
                    "inferred value, not an elevation")
RELATIVE_LIB_ASSUMED_PLATFORM = ("written offset added to the elevation of an assumed platform (typical platform, D-029): position and elevation of the platform "
                            "are a rule, not data; inferred value, not an elevation")


def floor_under_ground(ground, ps, h):
    """Floor of a hall at a written depth below the ground. By default the depth is that of a high datum (vault) and
    the floor is that datum minus the ceiling height `h` (typical, assumed); with `repere: plancher`, the written
    depth is that of the floor itself (foot of an escalator with a written height difference below the pavement)."""
    zr = float(ground) - float(ps["value"])
    return zr if ps.get("datum") == "floor" else zr - float(h)


LIB_WRITTEN_NGF = "NGF elevation written in a document (elevation read from a document); position in plan assumed"


def halls_doc(m, sids, canon, feats, zrows, nodes, diag):
    """Places the hub's documented halls: polygon at floor level (assumed), `hall` node of the pedestrian graph. Returns the tracking
    (one entry per hall: placed or not, abscissa along the reference strip, side, check of the written order)."""
    hub, pre = m.hub, f"poles:{m.hub}:"
    tracked, places = [], []
    for s in documented_halls():
        if s["hub"] != hub:
            continue
        P_ = s["position"]
        t = {"id": s["id"], "display_name": s["display_name"], "facts": s["facts"], "source_ids": s["source_ids"], "status": None,
             "abscissa_m": None, "elevation_band": None, "check_order": None, "written_order": P_.get("order"), "notes": [],
             "contributions": provenance_contributions(_facts_of(s))}
        tracked.append(t)
        if s["station"] not in sids:
            t["status"] = "station outside the hub: not placed"
            continue
        if s.get("place") is False:
            # entry kept for what is written; not drawn: no link would be accepted to it (reason stated)
            t["status"] = f"not placed: {s['rationale']}"
            continue
        qs = canon[(canon.station == P_["platforms"]["station"]) & (canon["type"] == "platform")
                   & canon.line.map(lambda v: _sert(v, [P_["platforms"]["line"]]))]
        if not len(qs):
            t["status"] = "no reference platform in the model: not placed"
            continue
        band = shapely.union_all([shapely.force_2d(g_) for g_ in qs.geometry])
        rr = shapely.get_coordinates(shapely.minimum_rotated_rectangle(band))
        c1, c2 = rr[1] - rr[0], rr[2] - rr[1]
        u = c1 if np.hypot(*c1) >= np.hypot(*c2) else c2
        u = u / np.hypot(*u)
        if u[0] < 0 or (abs(u[0]) < 1e-9 and u[1] < 0):      # axis oriented east (abscissas increasing eastwards)
            u = -u
        nrm = np.array([-u[1], u[0]])
        c0 = np.asarray(band.centroid.coords[0])
        xy = shapely.get_coordinates(band)
        sb, tb = (xy - c0) @ u, (xy - c0) @ nrm
        dims = s["dimensions"]
        if P_["placement"] == "footprint_platforms":
            # hall in the same vault as the platforms (written): footprint in plan = rectangle of the model platforms, or part
            # of its length (anchor centre / west / east, given length), given width or that of the strip
            Lb_, Wb_ = float(sb.max() - sb.min()), float(tb.max() - tb.min())
            W = float(dims["width_m"]) if dims.get("width_m") else Wb_
            if dims.get("length_m"):
                L = float(dims["length_m"])
            elif dims.get("surface_m2"):     # written area, shape not written: length = area / width (assumed)
                L = float(dims["surface_m2"]) / W
            else:
                L = Lb_
            anc_ = P_.get("anchor", "center")
            n_exit = None
            if anc_ == "access":
                # centred lengthwise in line with a named model exit (written in words: « au droit de la rue … »)
                ac = access_named(canon, P_["access"], c0)
                if not ac:
                    t["status"] = f"exit « {P_['access']['display_name']} » missing from the model: not placed"
                    continue
                pa = np.median(np.array([r.geometry.coords[0][:2] for r in ac]), axis=0)
                sc = float((pa - c0) @ u)
                n_exit = f"sortie {P_['access'].get('number', '')} {P_['access']['display_name']}".replace("  ", " ").strip()
            else:
                sc = {"center": (sb.min() + sb.max()) / 2, "west": sb.min() + L / 2, "east": sb.max() - L / 2}[anc_]
            tc = (tb.min() + tb.max()) / 2
            elevation, sa = 1.0, sc
        else:
            if P_.get("access"):
                ac = access_named(canon, P_["access"], c0)
                if not ac:
                    t["status"] = f"exit « {P_['access']['display_name']} » missing from the model: not placed"
                    continue
                pa = np.median(np.array([r.geometry.coords[0][:2] for r in ac]), axis=0)
            else:
                # no model exit (`to`: cardinal direction, assumed): distant point in that direction
                pa = c0 + 1000.0 * np.array(CARDINAL[P_["to"]])
            sa, ta = float((pa - c0) @ u), float((pa - c0) @ nrm)
            if not P_.get("access"):
                # direction only: abscissa brought back onto the strip, at the end closest to that direction
                sa = float(np.clip(sa, sb.min() + float(s["dimensions"]["length_m"]) / 2, sb.max() - float(s["dimensions"]["length_m"]) / 2))
            if P_.get("at_right_of"):
                # position written in words « au-dessus de la station de la ligne X »: abscissa where the strip axis crosses
                # the tracks of that line in the model (side of the strip: `to`); nothing is measured on a plan
                lx = P_["at_right_of"]["line"]
                vx = canon[(canon["type"] == "track") & canon.station.isin(sids) & canon.line.map(lambda v: _sert(v, [lx]))]
                axis = shapely.LineString([tuple(c0 - 500.0 * u), tuple(c0 + 500.0 * u)])
                ix = shapely.get_coordinates(shapely.union_all([shapely.force_2d(g_) for g_ in vx.geometry]).intersection(axis)) if len(vx) else np.zeros((0, 2))
                if not len(ix):
                    t["status"] = f"no {lx} track of the model crosses the strip: not placed"
                    continue
                sa = float(np.median((ix - c0) @ u))
                t["notes"].append(f"in line with the crossing of the model {lx} tracks with the axis of the {P_['platforms']['line']} platforms (written in words; exact position assumed)")
            L, W = float(dims["length_m"]), float(dims["width_m"])
            elevation = 1.0 if ta >= 0 else -1.0
            n_exit = None
        if P_["placement"] == "footprint_platforms":
            pass
        elif P_["placement"] == "long":
            sc = sa
            tc = elevation * ((tb.max() if elevation > 0 else -tb.min()) + W / 2)
        else:
            tip_ = sb.max() if sa >= (sb.min() + sb.max()) / 2 else sb.min()
            sc = tip_ + (L / 2 if tip_ == sb.max() else -L / 2)
            tc = 0.0
        ctr = c0 + sc * u + tc * nrm
        corners = [ctr + a_ * L / 2 * u + b_ * W / 2 * nrm for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lvl_ = s["floor_level"]
        if lvl_.get("relative_platform"):
            # level written relative to the platform (offset of two elevations from the same figure): model platform + offset
            rq = lvl_["relative_platform"]
            # specific platform (`platform`: model identifier) when the text names the direction: height difference of an escalator
            # ending at this platform (negative dz: space below the platform)
            qr_ = qs[qs.id == rq["platform"]] if rq.get("platform") else qs
            if not len(qr_):
                t["status"] = f"platform {rq['platform']} missing from the model: not placed"
                continue
            zq_ = [float(shapely.get_coordinates(g_, include_z=True)[0, 2]) for g_ in qr_.geometry]
            sq_ = float(np.max(qr_.sigma.astype(float))) if "sigma" in qr_ else 1.0
            zf = float(np.median(zq_)) + float(rq["dz"])
            sig = sq_ + float(rq.get("sigma_deviation", 0.5))
            level = float(lvl_["level"]) if lvl_.get("level") is not None else None
            meth = "floor_level_converted"
            sup_q_ = assumed_platform(qr_)
            and_r = (f"{'assumed ' if sup_q_ else ''}platform {P_['platforms']['line']}{' ' + rq['platform'] if rq.get('platform') else ''} of the model ({float(np.median(zq_)):.2f} m) "
                    f"{'+' if float(rq['dz']) >= 0 else '-'} {_fr(abs(float(rq['dz'])))} m written ({rq['method']})")
        elif lvl_.get("written_ngf"):
            # WRITTEN NGF elevation of the space (project document): elevation read from a document, taken as is
            ng_ = lvl_["written_ngf"]
            zf = float(ng_["value"])
            sig = float(ng_.get("sigma", 0.5))
            level = float(lvl_["level"]) if lvl_.get("level") is not None else None
            meth = "elevation_document"
            and_r = f"written elevation +{_fr(zf)} NGF ({ng_.get('object') or 'floor'}, {', '.join(lvl_.get('facts') or [])})"
        elif lvl_.get("depth_under_ground"):
            # written depth of a datum (vault) below the ground: IGN ground at the centre - depth; floor = datum - typical ceiling
            # height (gauge): inferred value, heuristic method
            ps = lvl_["depth_under_ground"]
            ground_ = float(np.asarray(altitude(np.array([float(ctr[0])]), np.array([float(ctr[1])])), float)[0])
            h_ = float(s["height_m"]["value"]) if s.get("height_m") else G(s.get("height") or "pieton_salle_billets_hauteur_sous_plafond")
            zr_ = ground_ - float(ps["value"])
            zf = floor_under_ground(ground_, ps, h_)
            sig = float(ps.get("sigma", 1.0)) + 1.0
            level = float(lvl_["level"]) if lvl_.get("level") is not None else None
            meth = "heuristic"
            and_r = (f"{ps['object']} written at {_fr(float(ps['value']))} m below the ground: IGN ground at the centre ({ground_:.2f} m) - "
                    f"{_fr(float(ps['value']))} m = {zr_:.2f} m ; "
                    + ("floor at this depth (written)" if ps.get("datum") == "floor" else
                       f"floor = {ps['object']} - {_fr(h_)} m of typical ceiling height (assumed)")
                    + (f"; check: written NGF elevation {_fr(float(ps['written_ngf']))}, deviation {zr_ - float(ps['written_ngf']):+.2f} m (not corrected)"
                       if ps.get("written_ngf") is not None else ""))
        else:
            ech = m.scales.get(s["station"]) or m.ech_hub
            level = float(lvl_["level"])
            et = ech.z(level)
            zf = float(et.z)
            sig = max(float(et.s), 1.0) + 1.0
            meth = "heuristic"
            and_r = f"elevation of this level: {et.r}"
        poly = shapely.Polygon([(float(p[0]), float(p[1]), zf) for p in corners])
        fid = f"{pre}doc:hall:{s['id']}"
        dim_txt = f"{_fr(round(L, 1))} m x {_fr(round(W, 1))} m"
        if P_["placement"] != "footprint_platforms":
            n_exit = (f"sortie {P_['access'].get('number', '')} {P_['access']['display_name']}".replace("  ", " ") if P_.get("access")
                        else f"crossing of the {P_['at_right_of']['line']} tracks ({P_['to']} side)" if P_.get("at_right_of")
                        else f"direction {P_['to']} (assumed: no exit in the model)")
        pos_txt = {"long": lambda: f"adjoining the strip of the {P_['platforms']['line']} platforms on the {_cardinal(*(elevation * nrm))} side, in line with the {n_exit}",
                   "at_beyond": lambda: f"beyond the {_cardinal(*(u if sc > 0 else -u))} end of the {P_['platforms']['line']} platforms, on their axis, on the side of the {n_exit}",
                   "footprint_platforms": lambda: (f"{P_.get('relation', 'above the platforms, in the same vault (written)')}; strip of the model {P_['platforms']['line']} platforms; "
                                             + (f"centred lengthwise in line with the {n_exit}" if P_.get("anchor") == "access" else f"partie {P_.get('anchor', 'center')}"))}[P_["placement"]]()
        # position not written (`position.assumed`): the footprint taken on the platform strip is an assumption, stated as such
        sup_pos = bool(P_.get("assumed"))
        written = ["existence", "name", "date"] + ([f"dimensions {dim_txt}"] if dims["written"] else []) \
            + ([f"footprint in plan: that of the platforms (in the same vault)"] if P_["placement"] == "footprint_platforms" and not P_.get("relation") and not sup_pos else []) \
            + ([f"position : {P_['relation']}"] if P_["placement"] == "footprint_platforms" and P_.get("relation") and not sup_pos else []) \
            + ([f"surface {int(dims['surface_m2']):,} m²".replace(",", " ")] if dims.get("surface_m2") else []) \
            + ([(f"level: {_fr(float(lvl_['relative_platform']['dz']))} m above the platforms" if float(lvl_['relative_platform']['dz']) >= 0 else
                 f"level: {_fr(-float(lvl_['relative_platform']['dz']))} m below platform {lvl_['relative_platform'].get('platform') or P_['platforms']['line']} (written height difference)")]
               if lvl_.get("relative_platform") else []) \
            + ([f"level: {lvl_['depth_under_ground']['object']} at {_fr(float(lvl_['depth_under_ground']['value']))} m below the ground"]
               if lvl_.get("depth_under_ground") else []) \
            + ([f"level: elevation +{_fr(float(lvl_['written_ngf']['value']))} NGF"] if lvl_.get("written_ngf") else [])
        assumed = ([f"position ({pos_txt})", "orientation (long side parallel to the platforms)"] if P_["placement"] != "footprint_platforms" or sup_pos
                   else [f"exact shape (rectangle of the model platforms){'' if not (dims.get('length_m') or dims.get('surface_m2')) else ', place along the hall'}"]
                   + ([f"lengthwise position (centred in line with the {n_exit})", "width (that of the model platform strip)"]
                      if P_.get("anchor") == "access" else [])) \
            + ([] if dims["written"] else [f"footprint {dim_txt} ({dims['rule']})"]) \
            + ([] if lvl_.get("relative_platform") or lvl_.get("written_ngf") else
               [("reference ground: IGN terrain at the centre of the assumed hall (the text writes the depth below the pavement)"
                 if lvl_["depth_under_ground"].get("datum") == "floor" else
                 f"floor (written {lvl_['depth_under_ground']['object']} - typical ceiling height)")] if lvl_.get("depth_under_ground") else
               [f"level (level {level:g}: {lvl_['reason']})"])
        part = f"written: {', '.join(written)}; assumed: {' ; '.join(assumed)}"
        text = (f"{s['display_name']}: existence written ({s.get('caption_source') or ', '.join(s['source_ids'])}); {'; '.join(s.get('dates') or [])}"
                 + (f" ; {dims['text']}" if dims.get("text") else
                    f" ; dimensions : {dims['rule']}" if dims.get("rule") else "; no written dimension")) + mention_contributions(_facts_of(s))
        src = ";".join(s["source_ids"])
        all_facts = list(dict.fromkeys(list(s["facts"]) + list(dims.get("facts") or []) + list(P_["facts"]) + list(s["floor_level"].get("facts") or [])))
        feats.append({"id": fid, "layer": "pedestrian", "type": "hall", "geometry": poly, "width": None,
                      "height": float(s["height_m"]["value"]) if s.get("height_m") else G(s.get("height") or "pieton_salle_billets_hauteur_sous_plafond"),
                      "floor_level": level,
                      "station": s["station"], "line": None, "ref_track": None, "entity": s.get("entity"), "source_id": src,
                      "assumed": True, "elevated": False, "method": meth, "sigma": sig, "category": "underground",
                      "service": None, "display_name": s["display_name"], "origin": "hall documented by a text; " + part.split("; assumed: ")[0],
                      "treads": None, "height_tread": None, "angle": None, "fact_id": ";".join(all_facts), "hub": hub,
                      "level_osm": None, "doc_id": s["id"], "doc_text": text, "doc_part": part,
                      # displayed label of the method: a written offset added to the platform is neither an OSM level nor an elevation
                      "method_caption": ((RELATIVE_LIB_ASSUMED_PLATFORM if sup_q_ else RELATIVE_LIB_PLATFORM) if lvl_.get("relative_platform")
                                          else LIB_WRITTEN_NGF if lvl_.get("written_ngf") else None),
                      "written_length": float(dims["length_m"]) if dims["written"] else None,
                      "written_width": float(dims["width_m"]) if dims["written"] else None})
        zrows.append((fid, -1, round(zf, 3), meth, sig, (";".join(lvl_.get("facts") or []) if meth == "elevation_document" else None), src,
                      f"documented hall « {s['id']} »: floor " + (f"at the written NGF elevation ({lvl_['reason']}); " if lvl_.get("written_ngf") else
                                                                      f"inferred from a written depth ({lvl_['reason']}); " if lvl_.get("depth_under_ground")
                                                                      else f"at assumed level {level:g} ({lvl_['reason']}); " if meth == "heuristic"
                                                                      else f"written relative to the platform ({lvl_['reason']}); ") + and_r))
        nest = fid
        nodes.append({"id": nest, "graph": "pedestrian", "type": "hall", "x": float(ctr[0]), "y": float(ctr[1]), "z": round(zf, 3),
                      "line": None, "station": s["station"], "feature_id": fid, "assumed": True, "floor_level": level,
                      "method": meth, "sigma": sig, "hub": hub})
        # model tracks under the hall footprint with less than the clearance (rail -> crown + slab): flagged, nothing moved
        try:
            v_ = canon[(canon["type"] == "track") & canon.station.isin(sids)]
            for r_ in v_[v_.geometry.map(lambda g_: shapely.force_2d(g_).intersects(shapely.force_2d(poly)))].itertuples():
                zr_ = float(np.median(shapely.get_coordinates(r_.geometry, include_z=True)[:, 2]))
                if -GUARD_UNDER_RAIL < zf - zr_ < GUARD_ON_RAIL:
                    t["notes"].append(f"floor {zf - zr_:+.1f} m relative to the rail of track {r_.id} ({r_.line}) under its footprint: "
                                      f"less than the clearance ({GUARD_ON_RAIL:g} m), assumed position or level to be reviewed")
        except Exception as ex:      # informative check only
            t["notes"].append(f"check of the tracks under the hall not done ({ex})")
        t.update(status=("placed (written NGF elevation; position and footprint assumed)" if lvl_.get("written_ngf") else
                         "placed (floor written below the ground; position and footprint assumed)"
                         if (lvl_.get("depth_under_ground") or {}).get("datum") == "floor" else
                         ("placed (level written relative to an assumed platform; position and footprint assumed)" if sup_q_ else
                          "placed (level written relative to a platform; position and footprint assumed)")
                         if P_["placement"] != "footprint_platforms" and lvl_.get("relative_platform") else
                         "placed (position, footprint and level assumed)" if P_["placement"] != "footprint_platforms" or (sup_pos and not lvl_.get("relative_platform")) else
                         "placed (level written relative to a platform; position and shape assumed)" if sup_pos else
                         ("placed (platform footprint and relative level written; exact shape assumed)" if lvl_.get("relative_platform") else
                          "placed (above the platforms, written; lengthwise position, shape and floor assumed)")), written_assumed=part, abscissa_m=round(sc, 1), elevation_band=_cardinal(*(elevation * nrm)),
                 placement=P_["placement"], exit=n_exit, dimensions=dim_txt, written_dimensions=bool(dims["written"]),
                 level=level, z_floor=round(zf, 2), id_object=fid, center=[round(float(ctr[0]), 1), round(float(ctr[1]), 1)])
        if P_["placement"] == "at_beyond":
            t["notes"].append(f"hall on the strip axis; side {t['elevation_band']} = side of the exit")
        places.append((P_.get("order"), sc, t))
        m.halls_geom[nest] = poly
    # check of the written order along the strip (never forced)
    o = sorted([p for p in places if p[0] is not None], key=lambda p: p[0])
    ab = [p[1] for p in o]
    ok = ab == sorted(ab) or ab == sorted(ab, reverse=True)
    for _, _, t in o:
        t["check_order"] = "respected" if ok else "NOT respected (positions kept, to be reviewed)"
    elevations = {t["elevation_band"] for _, _, t in places if t["elevation_band"] and t.get("placement") != "footprint_platforms"}
    if len(elevations) > 1:
        for _, _, t in places:
            t["notes"].append("halls placed on different sides of the strip: to be reviewed")
    return tracked


def text_doc(d):
    """Short text for the record: what is written, and by whom."""
    parts = []
    def several(key, display_name):   # written values in disagreement: all are cited, the median is written nowhere
        vs = d.get(key.replace("_m", "s_m"))
        if vs:
            return f"{display_name} written: {' or '.join(_fr(v) for v in vs)} m depending on the source (median used: {_fr(d[key])} m)"
        return f"{display_name} written: {_fr(d[key])} m"
    if d.get("written_length_m") is not None:
        parts.append(several("written_length_m", "length"))
    eq = d.get("length_equipment_m")
    if eq:
        parts.append(f"{eq['object'].split(' (')[0]} : {_fr(eq['value'])} m" + (f" ({_fr(eq['min'])} to {_fr(eq['max'])} m depending on the source)"
                                                                               if eq.get("min") != eq.get("max") else ""))
    if d.get("written_width_m") is not None:
        parts.append(several("written_width_m", "width"))
    if (d.get("written_floor_level") or {}).get("application"):
        parts.append("written level")
    if d.get("written_height_differences_m"):
        parts.append("written height difference of the escalators: " + ", ".join(f"{_fr(x['value'])} m" for x in d["written_height_differences_m"]))
    if d.get("existence") == "inferred":
        parts.append("inferred link (not written): " + str(d.get("deduction") or ""))
    if d["state"] != "existing":
        parts.append({"projected": "values of a project", "nonexistent": "corridor stated as non-existent"}.get(d["state"], d["state"]))
    return ("; ".join(parts or ["existence written"]) + f" ({d.get('caption_source') or ', '.join(d['source_ids'])})"
            + mention_contributions(_facts_of(d)))


def _fr(v):
    return (f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)).replace(".", ",")


LONG_LINK = 300.0
LINK_MAX = 300.0         # m: beyond this, an assumed link is not drawn (« refusées » list)
TRIALS_PAIRS = 200          # node pairs tried in increasing distance before refusing a link
FREE_JUNCTION = 60.0
# Vertical clearance of an assumed path that crosses a track in plan (minimum gauge values, cautious: only a
# clear conflict is refused): above, rail -> crown of a single-track tunnel + slab; below, corridor + slab + 0.5 m
# of track bed.
GUARD_ON_RAIL = float(table()["metro_tunnel_cmp_1v_hauteur_rail_cle"]["min"]) + float(table()["pieton_dalle_epaisseur"]["min"])
GUARD_UNDER_RAIL = (float(table()["pieton_couloir_hauteur_sous_plafond"]["min"]) + float(table()["pieton_dalle_epaisseur"]["min"]) + 0.5)
_TRACKS = {}


def traverses_a_floor_level(seg, ignore=(), all_=False):
    """Model tracks (metro, RER) cut in plan by the 3D segment `seg` whose rail is too close in elevation:
    list of (track id, line, segment - rail offset). `ignore`: (x, y) points laid on a track by construction (support
    of a line without an OSM platform, on its rail); a crossing within 1 m of such a point is not one."""
    if "tree" not in _TRACKS:
        c = gpd.read_parquet(CANON / "features.parquet", columns=["id", "type", "layer", "line", "geometry"])
        v = c[(c["type"] == "track") & c.layer.isin(["metro", "rer"])]
        _TRACKS.update(geoms=v.geometry.values, ids=v.id.values, lines=v.line.values,
                      tree=shapely.STRtree(shapely.force_2d(v.geometry.values)))
    (x0, y0, z0), (x1, y1, z1) = seg[0], seg[-1]
    l2 = shapely.LineString([(x0, y0), (x1, y1)])
    if l2.length < 0.01:
        return []
    out = []
    for j in _TRACKS["tree"].query(l2, predicate="intersects"):
        vg = _TRACKS["geoms"][j]
        for p in shapely.get_parts(l2.intersection(shapely.force_2d(vg))):
            if p.is_empty:
                continue
            p = p if p.geom_type == "Point" else p.representative_point()
            if any(math.hypot(p.x - ix, p.y - iy) < 1.0 for ix, iy in ignore):
                continue
            t = l2.project(p) / l2.length
            zc = z0 + t * (z1 - z0)
            vz = shapely.get_coordinates(vg, include_z=True)
            zv = float(vz[int(np.argmin(np.hypot(vz[:, 0] - p.x, vz[:, 1] - p.y))), 2])
            gap = zc - zv
            if all_ or -GUARD_UNDER_RAIL < gap < GUARD_ON_RAIL:
                out.append((str(_TRACKS["ids"][j]), str(_TRACKS["lines"][j]), round(gap, 1)))
                break
    return out


def passage_admitted(crossings, passage):
    """WRITTEN order of the passage of a documented interchange (`passage: {au_dessus_de: ligne}`): each crossing in plan
    of a track of that line must pass above with the clearance (rail -> crown + slab). `crossings`: (track, line, path
    - rail offset) of all crossings. Tracks of the other lines keep the common rule (traversees_a_niveau)."""
    ln = (passage or {}).get("above")
    under = (passage or {}).get("at_below_of")
    # `at_below_of` (written order « passe sous la ligne »): each crossing of a track of that line passes underneath with the
    # clearance (corridor + slab + track bed)
    if under and not all(gap <= -GUARD_UNDER_RAIL for _, l_, gap in crossings if under in str(l_).split(";")):
        return False
    if not ln:
        return True
    return all(gap >= GUARD_ON_RAIL for _, l_, gap in crossings if ln in str(l_).split(";"))


def _lines_apur(txt):
    out = set()
    for x in re.split(r"[,;\s]+", str(txt or "")):
        if x.isdigit():
            out.add(f"M{x}")
        elif x in ("A", "B", "C", "D", "E"):
            out.add(f"RER {x}")
    return out


def evidence_connection(hub, sids, canon):
    """(line, station) -> evidence; and function evidence(line a, stations a, line b, stations b) -> (source_id, text) or None."""
    lst = canon[canon.station.isin(sids) & canon.layer.isin(["metro", "rer"]) & canon["type"].isin(["platform", "track"])]
    by_station = defaultdict(set)
    for s_, l_ in zip(lst.station, lst.line):
        by_station[s_] |= {x for x in str(l_).split(";") if x}
    apur = {}
    try:
        j = pd.read_parquet(ROOT / "data/interim/station_join.parquet")
        for s_, l_, nm in zip(j.station_id, j.lines_ref, j.display_name):
            if s_ in sids and isinstance(l_, str):
                apur[s_] = (_lines_apur(l_), nm)
    except FileNotFoundError:
        pass
    written = []
    for pl, sa, sbs, title, key in WRITTEN_CORRESP:
        if pl != hub:
            continue
        fp = ROOT / "data/raw/wikipedia/fr" / f"{title}.html"
        ok = fp.exists() and key.lower() in re.sub(r"<[^>]+>", " ", fp.read_text(errors="ignore")).lower()
        written.append((sa, set(sbs), title, key, ok))

    def evidence(la, sa, lb, sb):
        for s_ in sorted(sa & sb):
            if la == lb and la in by_station[s_]:
                return ("regle:correspondance_supposee", f"two platforms of the {la} in the same station {s_}: passage between platforms assumed")
            if la in by_station[s_] and lb in by_station[s_]:
                return ("regle:correspondance_supposee", f"same station {s_} served by {la} and {lb} (canonical model)")
        # Apur: station s_ (which itself serves x) also announces y; if s_ already serves y, the mention refers to its
        # own y platform, which must then be in the other component
        for x, sx, y, sy in ((la, sa, lb, sb), (lb, sb, la, sa)):
            if x == y:
                continue
            for s_ in sorted(sx):
                ls, nm = apur.get(s_, (set(), None))
                if x in by_station[s_] and y in ls and (y not in by_station[s_] or s_ in sy):
                    return ("apur_station_transport", f"Apur reference: station « {nm} » ({s_}, {x}) announced as an interchange with {y}")
        for a, bs, title, key, ok in written:
            if ok and ((a in sa and bs & sb) or (a in sb and bs & sa)):
                return ("wikipedia_fr", f"Wikipédia (fr), article « {title} »: written interchange (keyword « {key} » re-read in the cache)")
        # table of documented interchanges (public texts): existence written even without Apur or Wikipédia
        for d in documented_connections():
            if d["hub"] != hub or d["state"] == "nonexistent":
                continue
            A, B = d["from"], d["to"]
            if not (A.get("lines") and B.get("lines")):     # hall or exit end: not evidence between two lines
                continue
            for x, sx, y, sy in ((la, sa, lb, sb), (lb, sb, la, sa)):
                if x in A["lines"] and A["station"] in sx and y in B["lines"] and B["station"] in sy:
                    return (";".join(d["source_ids"]), f"documented interchange « {d['id']} »: {text_doc(d)}")
        return None
    return by_station, evidence


def _lb(Bt):
    """Label of a documented interchange end: lines, or hall, or exit."""
    if Bt.get("hall"):
        names = {s["id"]: s["display_name"] for s in documented_halls()}
        return [names.get(Bt["hall"], Bt["hall"])]
    if Bt.get("access"):
        return [f"sortie {Bt['access'].get('number', '')} {Bt['access']['display_name']}".replace("  ", " ")]
    if Bt.get("osm"):
        return [Bt.get("display_name") or Bt["osm"]]
    return list(Bt.get("lines") or [])


def _sert(v, lines):
    return bool({x for x in str(v).split(";") if x} & set(lines))


def connections_doc(m, sids, canon, N, g, lines_node, comps, nodes, feats, zrows, edges, links, refusal, tracks, diag):
    """Corridors of the documented interchange table: drawn BEFORE the generic assumed links, between the
    right ends (stated side, otherwise nearest nodes), at the written level when it is written. The path remains assumed; the
    guards (maximum length, track cut at the same level) apply; if the documented path does not fit, it falls back on
    less constrained variants (without level, then without side) and, last, on the generic loop."""
    hub, pre = m.hub, f"poles:{m.hub}:"
    tracked = []
    slope = math.radians(G("pieton_escalier_fixe_pente"))
    hm = G("pieton_marche_hauteur")
    larg, top = G("pieton_couloir_largeur"), G("pieton_couloir_hauteur_sous_plafond")
    a_traced_doc = False
    for d in documented_connections():
        if d["hub"] != hub:
            continue
        A, B = d["from"], d["to"]
        s = {"id": d["id"], "state": d["state"], "from": A, "to": B, "written_length_m": d.get("written_length_m"),
             "length_equipment_m": d.get("length_equipment_m"), "written_width_m": d.get("written_width_m"),
             "written_floor_level": (d.get("written_floor_level") or {}).get("text"), "source_ids": d["source_ids"], "facts": d["facts"],
             "caption_source": d.get("caption_source"), "disagreements": d.get("disagreements") or [], "dates": d.get("dates") or [],
             "status": None, "trace": None, "notes": [], "contributions": provenance_contributions(_facts_of(d))}
        tracked.append(s)
        if not d.get("draw", True) or d["state"] == "nonexistent":
            s["status"] = "not drawn (annotation entry)" if d["state"] != "nonexistent" else "corridor stated as non-existent: nothing drawn"
            continue
        if A["station"] not in sids or B["station"] not in sids:
            s["status"] = "station outside the hub: not drawn"
            continue
        if any(not (Bt.get("hall") or Bt.get("access") or Bt.get("lines") or Bt.get("osm")) for Bt in (A, B)):
            s["status"] = "end without a model object: not drawn"
            continue
        special = any(Bt.get("hall") or Bt.get("access") or Bt.get("osm") for Bt in (A, B)) or bool(d.get("distinct"))

        def tip(Bt):
            if Bt.get("osm", "").startswith("osm:node:"):      # OSM node of the graph (foot of staircase, landing): this node
                return [k for k in N if k == f"{pre}{Bt['osm']}"]
            if Bt.get("osm"):      # space described by OSM (hall, area): its central node
                key = Bt["osm"].replace("osm:", "")
                return [k for k in N if k == f"{pre}centre:{key}"]
            if Bt.get("hall"):
                k = f"{pre}doc:hall:{Bt['hall']}"
                return [k] if k in N else []
            if Bt.get("access"):
                ref = np.median(np.array([(N[k]["x"], N[k]["y"]) for k in lines_node]), axis=0) if lines_node else \
                    np.array([float(np.median([n["x"] for n in nodes])), float(np.median([n["y"] for n in nodes]))])
                ac = access_named(canon, Bt["access"], ref)
                ids = {r.id for r in ac}
                S = [k for k in N if N[k]["type"] == "access" and N[k].get("feature_id") in ids]
                if S:
                    return S
                for r in ac:      # exit described by OSM but missing from the hub graph: ground node, at its OSM position
                    x_, y_ = r.geometry.coords[0][:2]
                    nest = f"{pre}doc:acces:{r.id}"
                    zs = float(altitude(x_, y_))
                    N[nest] = {"id": nest, "graph": "pedestrian", "type": "access", "x": x_, "y": y_, "z": round(zs, 3), "line": None,
                              "station": Bt["station"], "feature_id": r.id, "assumed": False, "floor_level": 0.0,
                              "method": "interpolated", "sigma": 0.5, "hub": hub}
                    nodes.append(N[nest])
                    g.add_node(nest)
                    S.append(nest)
                return S
            S = [k for k, ls in lines_node.items() if N[k]["station"] == Bt["station"] and ls & set(Bt["lines"])]
            if Bt.get("platform_id"):      # specific platform (written direction): only the nodes of this model platform
                S = [k for k in S if N[k].get("feature_id") == Bt["platform_id"]]
                q = canon[canon.id == Bt["platform_id"]]
                if S or not len(q):
                    return S
                # model platform missing from the graph (hub reconstructed from texts): support on this platform, at its elevation
                r = q.iloc[0]
                l = Bt["lines"][0]
                nest = f"{pre}supp:appui:{r.id.replace('osm:', '').replace(':', '_')}"
                if nest not in N:
                    pt = r.geometry.interpolate(0.5, normalized=True) if r.geometry.geom_type == "LineString" else r.geometry.representative_point()
                    z = float(shapely.get_coordinates(r.geometry, include_z=True)[0, 2])
                    N[nest] = {"id": nest, "graph": "pedestrian", "type": "platform_rer" if l.startswith("RER") else "platform_metro", "x": pt.x,
                              "y": pt.y, "z": round(z, 3), "line": l, "station": Bt["station"], "feature_id": r.id, "assumed": True,
                              "floor_level": float(r.floor_level) if r.floor_level == r.floor_level and r.floor_level is not None else None,
                              "method": "heuristic", "sigma": float(r.sigma), "hub": hub}
                    nodes.append(N[nest])
                    g.add_node(nest)
                    lines_node[nest] = {l}
                    diag["appuis_lignes_absentes"].append((l, Bt["station"], "platform", r.id, round(z, 1)))
                return [nest]
            if S:
                return S
            for l in Bt["lines"]:      # line present elsewhere in the hub but not at this station: assumed support
                for link_kind in ("platform", "track"):
                    q = canon[(canon.station == Bt["station"]) & (canon["type"] == link_kind) & canon.line.map(lambda v: _sert(v, [l]))]
                    if len(q):
                        break
                else:
                    continue
                r = q.iloc[0]
                nest = f"{pre}supp:appui:{l.replace(' ', '_')}:{Bt['station']}"
                if nest not in N:
                    pt = (r.geometry.interpolate(0.5, normalized=True) if r.geometry.geom_type == "LineString"
                          else r.geometry.representative_point())
                    z = float(np.median(shapely.get_coordinates(r.geometry, include_z=True)[:, 2])) + (1.0 if link_kind == "track" else 0.0)
                    N[nest] = {"id": nest, "graph": "pedestrian", "type": "platform_rer" if l.startswith("RER") else "platform_metro", "x": pt.x,
                              "y": pt.y, "z": round(z, 3), "line": l, "station": Bt["station"],
                              "feature_id": r.id if link_kind == "platform" else None, "assumed": True,
                              "floor_level": float(r.floor_level) if r.floor_level == r.floor_level and r.floor_level is not None else None,
                              "method": "heuristic", "sigma": float(r.sigma) + (0.5 if link_kind == "track" else 0.0), "hub": hub}
                    nodes.append(N[nest])
                    g.add_node(nest)
                    lines_node[nest] = {l}
                    diag["appuis_lignes_absentes"].append((l, Bt["station"], link_kind, r.id, round(z, 1)))
                S.append(nest)
            return S

        SA, SB = tip(A), tip(B)
        if not SA or not SB:
            s["status"] = "no platform, track, placed hall or model exit for one of the ends: not drawn"
            continue
        # platform « proche » (same side as the hall at the other end) or « oppose » (opposite, on the other side of the tracks)
        pt_platform = {}
        for Bt, S_, Ot, SO in ((A, SA, B, SB), (B, SB, A, SA)):
            if Bt.get("platform_id") and Ot.get("hall"):
                # specific platform: arrival at the platform edge closest to the hall, join along the platform
                gq_ = canon[canon.id == Bt["platform_id"]].geometry
                if len(gq_):
                    q_ = shapely.ops.nearest_points(shapely.force_2d(gq_.iloc[0]), shapely.Point(N[SO[0]]["x"], N[SO[0]]["y"]))[0]
                    pt_platform[id(Bt)] = (q_.x, q_.y)
                    s["notes"].append(f"specific platform {Bt['platform_id']} (written direction); arrival at the edge closest to the hall")
                continue
            if Bt.get("platform") and Ot.get("hall"):
                cx, cy = N[SO[0]]["x"], N[SO[0]]["y"]
                fq = {}
                for k in S_:
                    fid_ = N[k].get("feature_id")
                    if fid_ is None:
                        continue
                    gq = canon[canon.id == fid_].geometry
                    if len(gq):
                        fq[fid_] = float(gq.iloc[0].distance(shapely.Point(cx, cy)))
                if len(fq) >= 2:
                    taken = (min if Bt["platform"] == "close" else max)(fq, key=fq.get)
                    S_[:] = [k for k in S_ if N[k].get("feature_id") == taken]
                    s["notes"].append(f"platform « {Bt['platform']} » of the hall: {taken}")
                    gq = shapely.force_2d(canon[canon.id == taken].geometry.iloc[0])
                    q_ = shapely.ops.nearest_points(gq, shapely.Point(cx, cy))[0]
                    pt_platform[id(Bt)] = (q_.x, q_.y)     # arrival at the platform edge closest to the hall, join along the platform
                else:
                    s["notes"].append(f"platform « {Bt['platform']} » not distinguished (a single platform of the line in the graph)")
        CA = set().union(*[nx.node_connected_component(g, k) for k in SA])
        CB = set().union(*[nx.node_connected_component(g, k) for k in SB])
        if CA & CB and not special:
            s["status"] = ("already connected by OSM: no path added" if not a_traced_doc else
                           "already connected (OSM or documented corridor drawn before): no path added")
            continue

        def cands(C, Bt):
            if Bt.get("hall"):      # the corridor starts from the hall itself, never from another node of its component
                return [f"{pre}doc:hall:{Bt['hall']}"]
            if Bt.get("osm", "").startswith("osm:node:"):
                return [f"{pre}{Bt['osm']}"]
            if Bt.get("osm"):
                return [f"{pre}centre:{Bt['osm'].replace('osm:', '')}"]
            ks = [k for k in C if not str(N[k]["type"]).startswith("access")]
            ks_st = [k for k in ks if N[k]["station"] == Bt["station"]]
            return ks_st or ks

        KA_comp, KB_comp = cands(CA, A), cands(CB, B)

        def point_elevation(Bt):
            if not Bt.get("elevation"):
                return None
            q = canon[(canon.station == Bt["station"]) & (canon["type"] == "platform") & canon.line.map(lambda v: _sert(v, Bt["lines"]))]
            if not len(q):
                s["notes"].append(f"side « {Bt['elevation']} » of {Bt['station']} not applied: no model platform")
                return None
            xy = np.vstack([shapely.get_coordinates(g_) for g_ in q.geometry])
            ux, uy = DIRECTIONS[Bt["elevation"]]
            i = int(np.argmax(xy[:, 0] * ux + xy[:, 1] * uy))
            return (float(xy[i, 0]), float(xy[i, 1]))

        PA0, PB0 = point_elevation(A) or pt_platform.get(id(A)), point_elevation(B) or pt_platform.get(id(B))

        def nearest(ks, p):
            return min(ks, key=lambda k: (N[k]["x"] - p[0]) ** 2 + (N[k]["y"] - p[1]) ** 2)

        def choose(PA, PB, mode):
            # end without a stated side: first the platform nodes of the named lines (the corridor ends at these lines), then
            # the whole component; end with a side: node of the component nearest to the stated end (join along the platform)
            KA_c = (SA if mode == "platforms" and not PA else KA_comp)
            KB_c = (SB if mode == "platforms" and not PB else KB_comp)
            if PA and PB:
                return nearest(KA_c, PA), nearest(KB_c, PB)
            if PA:
                return nearest(KA_c, PA), nearest(KB_c, PA)
            if PB:
                return nearest(KA_c, PB), nearest(KB_c, PB)
            xa = np.array([(N[k]["x"], N[k]["y"]) for k in KA_c])
            xb = np.array([(N[k]["x"], N[k]["y"]) for k in KB_c])
            d2 = ((xa[:, None, :] - xb[None, :, :]) ** 2).sum(-1)
            ia, ib = np.unravel_index(int(np.argmin(d2)), d2.shape)
            return KA_c[ia], KB_c[ib]

        # written level applicable without datum conversion
        app = (d.get("written_floor_level") or {}).get("application")
        if not app and d.get("assumed_floor_level"):     # level not written: assumed level, stated as assumed
            app = {"type": "level_suppose", **d["assumed_floor_level"]}

        def floor_level(ka, kb, PA, PB):
            za, zb = float(N[ka]["z"]), float(N[kb]["z"])
            if not app:
                return None, None
            if app["type"] == "level_suppose":
                ech = m.scales.get(N[ka]["station"]) or m.ech_hub
                et_ = ech.z(float(app["level"]))
                return float(et_.z), f"assumed level: level {float(app['level']):g} ({app['reason']}); {et_.r}"
            if app["type"] == "relative_platform":
                zq = [float(N[k]["z"]) for k, ls in lines_node.items()
                      if N[k]["station"] == app["station"] and app["line"] in ls and str(N[k]["type"]).startswith("platform")
                      and (not app.get("platform") or N[k].get("feature_id") == app["platform"])]
                if not zq:
                    return None, "written level not applied: no reference platform"
                dz_ = float(app["dz"])
                sup_ = any(N[k].get("feature_id") in m.assumed_platforms for k, ls in lines_node.items()
                           if N[k]["station"] == app["station"] and app["line"] in ls and str(N[k]["type"]).startswith("platform"))
                return float(np.median(zq)) + dz_, (f"written level: {'assumed ' if sup_ else ''}platform {app['line']}{' ' + app['platform'] if app.get('platform') else ''} of {app['station']} "
                                                    f"{'+' if dz_ >= 0 else '-'} {_fr(abs(dz_))} m ({app['method']})")
            if app["type"] == "depth_under_ground":
                pa, pb = PA or (N[ka]["x"], N[ka]["y"]), PB or (N[kb]["x"], N[kb]["y"])
                ground = float(np.asarray(altitude(np.array([(pa[0] + pb[0]) / 2]), np.array([(pa[1] + pb[1]) / 2])), float)[0])
                return ground - float(app["value"]), f"written level: {_fr(float(app['value']))} m below the ground (IGN ground at the middle)"
            if app["type"] == "plain_foot":
                if abs(za - zb) < 0.5:
                    return za, "written level: same level"
                return None, (f"same level written, but the model platforms are {abs(za - zb):.1f} m apart: "
                              "level not applied (deviation flagged, path not distorted)")
            return None, None

        def path_in_hall(ka, kb, PB, zc):
            """« Descent first » (start end = documented hall, level not written): flight within the hall footprint,
            along its long axis, foot on the arrival side; then landing at the arrival level up to the end (join
            along the platform if needed). Location, direction and slope of the flight assumed. None if the hall is too short."""
            pg = m.halls_geom.get(ka)
            if pg is None or zc is not None:
                return None
            na, nb = N[ka], N[kb]
            za, zb = float(na["z"]), float(nb["z"])
            if abs(za - zb) < 0.5:
                return None
            rr = shapely.get_coordinates(shapely.minimum_rotated_rectangle(shapely.force_2d(pg)))
            e1, e2 = rr[1] - rr[0], rr[2] - rr[1]
            ax_ = e1 if np.hypot(*e1) >= np.hypot(*e2) else e2
            Lr = float(np.hypot(*ax_))
            u_ = ax_ / Lr
            target = np.array(PB if PB else (nb["x"], nb["y"]), float)
            ctr_ = np.asarray(shapely.force_2d(pg).centroid.coords[0], float)
            if float((target - ctr_) @ u_) < 0:
                u_ = -u_
            Ls = abs(za - zb) / math.tan(slope)
            if Ls + 2.0 > Lr:
                return None
            # foot of the flight in line with the arrival (projected onto the long axis), the flight staying within the hall
            t_ = min(max(float((target - ctr_) @ u_), Ls - Lr / 2 + 1.0), Lr / 2 - 1.0)
            F_ = ctr_ + u_ * t_
            S_ = F_ - u_ * Ls
            pts = [(float(S_[0]), float(S_[1]), za), (float(F_[0]), float(F_[1]), zb)]
            rac = set()
            if PB and math.hypot(PB[0] - nb["x"], PB[1] - nb["y"]) > JOIN_DOC_MIN:
                rac.add(len(pts))
                pts += [(PB[0], PB[1], zb), (nb["x"], nb["y"], zb)]
            else:
                pts.append((nb["x"], nb["y"], zb))
            if math.hypot(pts[2][0] - F_[0], pts[2][1] - F_[1]) > LINK_MAX:
                return None
            return pts, rac

        def path(ka, kb, PA, PB, zc, sens=1.0, at_departure=False):
            """3D polyline: node A -> (stated end A) -> flight to the level -> landing at the level -> flight -> (stated end B) -> node B.
            Returns (points, indices of the joins along the platform) or None if there is not enough room."""
            if at_departure == "dans_salle":
                return path_in_hall(ka, kb, PB, zc)
            na, nb = dict(N[ka]), dict(N[kb])
            # a hall is a node placed at its centre: the corridor starts from the edge of the hall closest to the other end
            for n_, o_ in ((na, nb), (nb, na)):
                pg = m.halls_geom.get(n_["id"])
                if pg is not None:
                    q = pg.exterior.interpolate(pg.exterior.project(shapely.Point(o_["x"], o_["y"])))
                    n_["x"], n_["y"] = q.x, q.y
            za, zb = float(na["z"]), float(nb["z"])
            default = zc is None
            zc = max(za, zb) if zc is None else zc
            pts, rac = [(na["x"], na["y"], za)], set()
            if PA and math.hypot(PA[0] - na["x"], PA[1] - na["y"]) > JOIN_DOC_MIN:
                pts.append((PA[0], PA[1], za))
                rac.add(0)
            end = [(nb["x"], nb["y"], zb)]
            if PB and math.hypot(PB[0] - nb["x"], PB[1] - nb["y"]) > JOIN_DOC_MIN:
                end = [(PB[0], PB[1], zb), (nb["x"], nb["y"], zb)]
            c0, t0 = pts[-1], end[0]
            D = math.hypot(t0[0] - c0[0], t0[1] - c0[1])
            La = abs(za - zc) / math.tan(slope) if abs(za - zc) >= 0.5 else 0.0
            Lb = abs(zb - zc) / math.tan(slope) if abs(zb - zc) >= 0.5 else 0.0
            if D > LINK_MAX:
                return None
            if La + Lb + 1.0 > D or (at_departure and default):
                tip_lvl = not default and (abs(zc - za) < 0.5 or abs(zc - zb) < 0.5) and not at_departure
                if (not default and not tip_lvl) or D < 0.01:
                    return None
                if tip_lvl:
                    # written level equal to that of an end (landing = start or arrival) but plan too short for the flight:
                    # perpendicular bend, flight of gauge length on the side of the other end (assumed location)
                    ux, uy = (t0[0] - c0[0]) / D, (t0[1] - c0[1]) / D
                    Ls = abs(za - zb) / math.tan(slope)
                    if abs(zc - za) < 0.5:
                        P = (t0[0] - sens * uy * Ls, t0[1] + sens * ux * Ls, za)
                    else:
                        P = (c0[0] - sens * uy * Ls, c0[1] + sens * ux * Ls, zb)
                    pts.append(P)
                    n0 = len(pts)
                    pts += end
                    if len(end) == 2:
                        rac.add(n0)
                    return pts, rac
                # plan too short for the flight (level not written): perpendicular bend, flight of gauge length (same
                # rule as the generic links). Variants (hall or exit ends only): bend on the other side
                # (`sens` -1), flight at the start then corridor at the arrival level (`at_departure`).
                ux, uy = (t0[0] - c0[0]) / D, (t0[1] - c0[1]) / D
                Ls = abs(za - zb) / math.tan(slope)
                if at_departure:
                    P = (c0[0] - sens * uy * Ls, c0[1] + sens * ux * Ls, zb)
                elif za >= zb:
                    P = (t0[0] - sens * uy * Ls, t0[1] + sens * ux * Ls, za)
                else:
                    P = (c0[0] - sens * uy * Ls, c0[1] + sens * ux * Ls, zb)
                pts.append(P)
                n0 = len(pts)
                pts += end
                if len(end) == 2:
                    rac.add(n0)
                return pts, rac
            ux, uy = (t0[0] - c0[0]) / D, (t0[1] - c0[1]) / D
            if La:
                pts.append((c0[0] + ux * La, c0[1] + uy * La, zc))
            zpal = zc if La else za
            if not La and not default and Lb and abs(za - zc) > 1e-6 \
                    and math.degrees(math.atan2(abs(za - zc), max(D - Lb, 0.01))) <= 5.0:
                # written level within 0.5 m of the start end (no flight): the landing holds the written level, the offset is
                # a gentle slope of the corridor (<= 5°), so that the flight at the arrival end keeps its written height difference
                # (République L9 after D-030: landing at platform - 4,16 m 0,08 m from the hall, exit flight at 4,08 m)
                zpal = zc
            if Lb:
                pts.append((t0[0] - ux * Lb, t0[1] - uy * Lb, zpal))
            n0 = len(pts)
            pts += end
            if len(end) == 2:
                rac.add(n0)
            return pts, rac

        trials = []
        variants = ((1.0, False), (-1.0, False), (1.0, True), (-1.0, True)) if special else ((1.0, False),)
        # `tips_strict`: the text names both platforms (written direction); no other node of their component is tried
        modes = ("platforms",) if d.get("tips_strict") else ("platforms", "component")
        for PA, PB, with_lvl in ((PA0, PB0, True), (PA0, PB0, False), (None, None, True), (None, None, False)):
            for mode in modes:
                for sens, at_dep in variants:
                    if (PA, PB, with_lvl, mode, sens, at_dep) in trials or (with_lvl and not app):
                        continue
                    trials.append((PA, PB, with_lvl, mode, sens, at_dep))
        if A.get("hall") and not app:
            # as a last resort: « descent first » within the footprint of the start hall (level not written only)
            for PA, PB in ((PA0, PB0), (None, None)):
                for mode in ("platforms", "component"):
                    if (PA, PB, False, mode, 1.0, "dans_salle") not in trials:
                        trials.append((PA, PB, False, mode, 1.0, "dans_salle"))
        kept, rationales = None, []
        for PA, PB, with_lvl, mode, sens, at_dep in trials:
            ka, kb = choose(PA, PB, mode)
            zc, note_lvl = floor_level(ka, kb, PA, PB) if with_lvl else (None, None)
            if with_lvl and zc is None:
                rationales.append(note_lvl or "level not applicable")
                continue
            ch = path(ka, kb, PA, PB, zc, sens, at_dep)
            if ch is None:
                rationales.append(f"{'with' if PA or PB else 'no'} side, {'with' if with_lvl else 'no'} level, ends {mode}: "
                              f"not enough room or more than {LINK_MAX:g} m")
                continue
            pts, rac = ch
            on_track = [(N[k_]["x"], N[k_]["y"]) for k_ in (ka, kb) if ":supp:appui:" in k_ and N[k_].get("feature_id") is None]
            cf = [c for i in range(len(pts) - 1) for c in traverses_a_floor_level([pts[i], pts[i + 1]], on_track)]
            if not cf and d.get("passage"):
                tc_ = [c for i in range(len(pts) - 1) for c in traverses_a_floor_level([pts[i], pts[i + 1]], on_track, all_=True)]
                if not passage_admitted(tc_, d["passage"]):
                    rationales.append(f"{'with' if PA or PB else 'no'} side, {'with' if with_lvl else 'no'} level, ends {mode}: would pass under "
                                  f"track {d['passage']['above']} (written order: above)")
                    continue
            if cf:
                rationales.append(f"{'with' if PA or PB else 'no'} side, {'with' if with_lvl else 'no'} level, ends {mode}: would cut at the same level track "
                              + ", ".join(f"{v_} ({l_}, {gap:+.1f} m)" for v_, l_, gap in cf[:2]))
                continue
            kept = (ka, kb, PA, PB, with_lvl, zc, note_lvl, pts, rac)
            if at_dep == "dans_salle":
                s["notes"].append("descent first: flight within the hall footprint (long axis, foot on the platform side), "
                                  "then landing at platform level; location, direction and slope of the flight assumed")
            break
        if kept is None:
            s["status"] = "documented path refused by the guards; the generic loop may connect these lines (evidence: the table)"
            s["notes"] += list(dict.fromkeys(rationales))
            refusal.append({"lines_a": _lb(A), "lines_b": _lb(B), "distance_m": None, "height_difference_m": None,
                          "source_id": ";".join(d["source_ids"]), "evidence": f"documented interchange « {d['id']} »",
                          "rationale": " ; ".join(rationales)})
            diag["refused_links"].append((hub, "/".join(_lb(A)), "/".join(_lb(B)), " ; ".join(rationales)))
            continue
        ka, kb, PA, PB, with_lvl, zc, note_lvl, pts, rac = kept
        if d.get("length_imposed") and d.get("written_length_m"):
            pts, rac = impose_length(d, pts, rac, s["notes"], [(N[k_]["x"], N[k_]["y"]) for k_ in (ka, kb)
                                                                  if ":supp:appui:" in k_ and N[k_].get("feature_id") is None])
        if note_lvl:
            s["notes"].append(note_lvl)
        for mt in dict.fromkeys(rationales):
            s["notes"].append("variant discarded: " + mt)
        a_traced_doc = True
        pts, rac, i_em, cpl = split_flight(d, pts, rac, s["notes"])
        # splitting: landing (slope <= 5°) = corridor, otherwise staircase; a junction node between two objects
        segs = []
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            dp = math.hypot(q[0] - p[0], q[1] - p[1])
            typ = "stair" if math.degrees(math.atan2(abs(q[2] - p[2]), max(dp, 0.01))) > 5.0 else "corridor"
            if i == i_em:
                typ = "escalator"      # part of the flight with a written height difference (escalator, fixed complement separate)
            segs.append((typ, i))
        groups = []
        for typ, i in segs:
            if groups and groups[-1][0] == typ and (i in rac) == groups[-1][2]:
                groups[-1][1].append(i + 1)
            else:
                groups.append([typ, [i, i + 1], i in rac])
        # flight with a written height difference (escalator ending at the platform, `written_flight`): the flight on the stated end's side
        ves = {}
        vol = [j_ for j_, (t_, _, r_) in enumerate(groups) if t_ == "stair" and not r_]
        j_em = [j_ for j_, (t_, ix_, _) in enumerate(groups) if t_ == "escalator" and i_em is not None and i_em in ix_[:-1]]
        j_cpl = None
        for ve in (d.get("written_flights") or ([d["written_flight"]] if d.get("written_flight") else [])):
            if j_em and ve.get("complement"):
                j_ = j_em[0]
                j_cpl = j_ + 1 if ve.get("tip", "vers") == "vers" else j_ - 1
            elif not vol:
                s["notes"].append("flight with written height difference not drawn: no flight on this side")
                continue
            else:
                j_ = vol[-1] if ve.get("tip", "vers") == "vers" else vol[0]
            dz_ve = abs(pts[groups[j_][1][0]][2] - pts[groups[j_][1][-1]][2])
            ves[j_] = (ve, dz_ve)
            s["notes"].append(f"flight with written height difference {_fr(float(ve['height_difference_m']))} m ({ve.get('object') or ve.get('type', 'escalator')}"
                              f"{', design' if ve.get('state') == 'projected' else ''}): {dz_ve:.2f} m on the path"
                              + ("" if abs(dz_ve - float(ve["height_difference_m"])) < 0.05 else
                                 f" (deviation {dz_ve - float(ve['height_difference_m']):+.2f} m: reported, not corrected"
                                 + (f" ; {ve['check']}" if ve.get("check") else "") + ")"))
        inferred = d.get("existence") == "inferred"
        lvl_sup = with_lvl and app and app["type"] == "level_suppose"
        written = ["existence"] if not inferred else ["both ends"]
        if PA and A.get("elevation"):
            written.append(f"end {A['elevation']} ({A['station']})")
        if PB and B.get("elevation"):
            written.append(f"end {B['elevation']} ({B['station']})")
        if d.get("written_length_m") is not None:
            written.append(f"length {_fr(d['written_length_m'])} m")
        if d.get("length_equipment_m"):
            written.append(f"length of the {d['length_equipment_m']['object'].split(' (')[0]} {_fr(d['length_equipment_m']['value'])} m")
        if d.get("written_width_m") is not None:
            written.append(f"width {_fr(d['written_width_m'])} m")
        if with_lvl and not lvl_sup:
            written.append("floor_level")
        for x in d.get("written_height_differences_m") or []:
            written.append(f"equipment height difference {_fr(x['value'])} m (not imposed)")
        part = (f"written: {', '.join(written)}; assumed: "
                + (f"the link itself ({d.get('deduction')}), " if inferred else "")
                + "path in plan, joins to the platforms, location and slope of the flights"
                + (" (flight placed within the hall footprint, descent first)" if any("descent first" in x for x in s["notes"]) else "")
                + ("" if with_lvl and not lvl_sup else (f", elevation of the landing (assumed level {float(app['level']):g})" if lvl_sup else ", elevation of the landing")))
        evidence = (f"assumed path; {', '.join(written[1:]) or ('existence' if not inferred else 'link inferred from both ends')} according to "
                  f"{d.get('caption_source') or ', '.join(d['source_ids'])}")
        sig = max(float(N[ka]["sigma"] or 0), float(N[kb]["sigma"] or 0)) + 2.0
        src = ";".join(d["source_ids"])
        lab = f"doc:{d['id']}"
        rule = (f"documented interchange « {d['id']} » ({text_doc(d)}); assumed path between {ka} and {kb}"
                 + (f" ; {note_lvl}" if note_lvl and with_lvl else "") + (" ; " + " ; ".join(s["notes"]) if s["notes"] else ""))
        ids, prev, long_tot, long_corridor = [], ka, 0.0, 0.0

        def lvl_z(z_):
            # a landing or a corridor carries the level of the end whose elevation it shares: that of the start hall
            # if it is at its height, that of the arrival (platforms or space reached) if it is at the arrival height
            za_, zb_ = float(N[ka]["z"]), float(N[kb]["z"])
            return N[kb].get("floor_level") if abs(z_ - zb_) < abs(z_ - za_) else N[ka].get("floor_level")

        for j, (typ, idx, is_rac) in enumerate(groups):
            c3 = [pts[i] for i in idx]
            ve, dz_ve = ves.get(j, (None, None))
            if ve and ve.get("state") != "projected":
                typ = ve.get("type", "escalator")
            fid = f"{pre}supp:{typ}:{lab}:{j + 1}"
            if j == len(groups) - 1:
                v = kb
            else:
                v = f"{pre}supp:jonction:{lab}:{j + 1}"
                N[v] = {"id": v, "graph": "pedestrian", "type": "junction", "x": c3[-1][0], "y": c3[-1][1], "z": round(c3[-1][2], 3),
                        "line": None, "station": N[ka]["station"], "feature_id": None, "assumed": True, "floor_level": lvl_z(c3[-1][2]),
                        "method": "heuristic", "sigma": sig, "hub": hub}
                nodes.append(N[v])
                g.add_node(v)
            Lp = sum(math.hypot(c3[i + 1][0] - c3[i][0], c3[i + 1][1] - c3[i][1]) for i in range(len(c3) - 1))
            long_tot += Lp
            if not is_rac:
                long_corridor += Lp
            L3 = _long3(c3)
            dz_ = c3[0][2] - c3[-1][2]
            crossed = int(len(shapely.get_coordinates(shapely.LineString([c[:2] for c in c3]).intersection(tracks)))) if tracks is not None else 0
            lvl = (lvl_z(sum(c[2] for c in c3) / len(c3)) if typ == "corridor"
                   else min(x for x in (N[ka].get("floor_level"), N[kb].get("floor_level"), 0.0) if x is not None))
            lw = d.get("written_width_m") if (typ == "corridor" and not is_rac and d.get("written_width_m") is not None) else None
            part_j, name_j, facts_j = part, None, d["facts"]
            if ve and ve.get("state") == "projected":
                part_j = (f"written: link; {ve.get('object') or 'escalator'} of {_fr(float(ve['height_difference_m']))} m PROJECTED "
                          f"(not drawn as existing); assumed: fixed flight, location, slope, height difference on the path {dz_ve:.2f} m; link: {part}")
                facts_j = list(dict.fromkeys(list(ve.get("facts") or []) + list(d["facts"])))
            elif ve:
                deviation_ = "" if abs(dz_ve - float(ve["height_difference_m"])) < 0.05 else f" (on the path {_fr(round(dz_ve, 2))} m: deviation reported)"
                part_j = (f"written: height difference {_fr(float(ve['height_difference_m']))} m{deviation_} ({ve.get('object') or 'escalator'}), ends; "
                          f"assumed: start ({ve.get('departure') or 'not written'}), location, slope (gauge); "
                          f"liaison : {part}")
                name_j = f"escalator of {_fr(float(ve['height_difference_m']))} m ({'/'.join(_lb(A))} - {'/'.join(_lb(B))})"
                facts_j = list(dict.fromkeys(list(ve.get("facts") or []) + list(d["facts"])))
            elif j == j_cpl and cpl:
                part_j = (f"written: fixed staircase of {cpl['treads']} steps ({cpl.get('text') or 'remainder of the written flight'}); "
                          f"assumed: typical step height ({_fr(hm)} m), location, slope; link: {part}")
                name_j = f"fixed staircase of {cpl['treads']} steps ({'/'.join(_lb(A))} - {'/'.join(_lb(B))})"
                facts_j = list(dict.fromkeys(list(cpl.get("facts") or []) + list(d["facts"])))
            feats.append({"id": fid, "layer": "pedestrian", "type": typ, "geometry": shapely.LineString(c3),
                          "width": float(lw) if lw is not None else (larg if typ == "corridor" else G("pieton_escalier_salle_quai_largeur")),
                          "height": top, "floor_level": lvl, "station": N[ka]["station"], "line": None, "ref_track": None, "entity": None,
                          "source_id": src, "assumed": True, "elevated": False, "method": "heuristic", "sigma": sig, "category": "underground",
                          "service": None, "display_name": name_j or (f"{d['gallery']} ({'/'.join(_lb(A))} - {'/'.join(_lb(B))})"
                                                   if d.get("gallery") and typ == "corridor" and not is_rac else
                                                   f"documented interchange {'/'.join(_lb(A))} - {'/'.join(_lb(B))}")
                          + (" (join along the platform)" if is_rac else ""),
                          "origin": f"documented interchange ({d['id']}), assumed path",
                          "treads": int(round(abs(dz_) / hm)) if typ == "stair" else None,
                          "height_tread": hm if typ == "stair" else None,
                          "angle": round(math.degrees(math.atan2(abs(dz_), max(0.01, Lp))), 1) if typ in ("stair", "escalator") else None,
                          "fact_id": ";".join(facts_j), "hub": hub, "level_osm": None,
                          "doc_id": d["id"], "doc_text": text_doc(d), "doc_part": part_j,
                          "written_length": d.get("written_length_m"), "written_width": d.get("written_width_m")})
            note = rule + (f"; crosses {crossed} track(s) in plan: passage over or under assumed" if crossed else "")
            zrows += [(fid, i, round(c3[i][2], 3), "heuristic", sig, None, src, note) for i in range(len(c3))]
            edges.append({"id": f"{fid}#1", "graph": "pedestrian", "u": prev, "v": v, "type": typ, "line": None, "station": N[ka]["station"],
                          "ref_track": None, "feature_id": fid, "length": round(L3, 3), "assumed": True, "origin": "assumed",
                          "link_kind": "flat" if typ == "corridor" else "slope", "hub": hub})
            g.add_edge(prev, v)
            ids.append(fid)
            prev = v
        esc = d.get("stairs_extremity")
        if esc:
            ids += stairs_extremity(d, esc, groups, pts, ka, kb, N, g, nodes, feats, zrows, edges, pre, hub, src, sig, rule, A, B)
        ref = d.get("written_length_m")
        eq = (d.get("length_equipment_m") or {}).get("value")
        deviation = None
        if ref:
            deviation = (long_corridor - ref) / ref
        elif eq and long_corridor < eq:
            deviation = (long_corridor - eq) / eq      # lower bound: only a path shorter than the equipment is a deviation
        dd = math.hypot(N[ka]["x"] - N[kb]["x"], N[ka]["y"] - N[kb]["y"])
        lia = {"lines_a": _lb(A), "lines_b": _lb(B), "length_plan_m": round(long_tot, 1),
               "length_corridor_m": round(long_corridor, 1), "distance_m": round(dd, 1),
               "height_difference_m": round(float(N[ka]["z"]) - float(N[kb]["z"]), 1), "source_id": src, "evidence": evidence,
               "existence": "assumed", "doc_id": d["id"], "doc_part": part, "written_length_m": ref,
               "length_equipment_m": eq, "written_width_m": d.get("written_width_m"),
               "deviation_length": round(deviation, 3) if deviation is not None else None,
               "flagged_deviation": deviation is not None and abs(deviation) > DEVIATION_LENGTH_DOC, "ids": ids,
               "long": dd > LONG_LINK, "free_junction": False, "stations": [N[ka]["station"], N[kb]["station"]]}
        links.append(lia)
        s["status"] = "drawn (assumed) according to the table"
        s["trace"] = {k: lia[k] for k in ("length_plan_m", "length_corridor_m", "distance_m", "height_difference_m", "deviation_length",
                                          "flagged_deviation", "ids")}
        s["trace"].update(elevation_a=bool(PA), elevation_b=bool(PB), floor_level=bool(with_lvl), z_landing=round(zc, 2) if with_lvl else None)
    return tracked


def split_flight(d, pts, rac, notes):
    """Flight with a written height difference followed by a fixed staircase with a written number of steps (`written_flight.complement`): the flight
    on the stated end's side is cut in two, the escalator with the written height difference on the landing side, the fixed staircase (the rest)
    on the end side. Returns (points, joins, index of the escalator segment or None, complement or None).
    If the drawn flight is lower than the written height difference, nothing is cut (the deviation is reported by the flight)."""
    ve = d.get("written_flight") or {}
    cpl = ve.get("complement")
    if not cpl or ve.get("state") == "projected":
        return pts, rac, None, None
    steep = [i for i in range(len(pts) - 1) if i not in rac
              and math.degrees(math.atan2(abs(pts[i + 1][2] - pts[i][2]), max(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]), 0.01))) > 5.0]
    if not steep:
        notes.append("complement of the written flight not drawn: no flight")
        return pts, rac, None, None
    to = ve.get("tip", "vers") == "vers"
    i = steep[-1] if to else steep[0]
    p, q = (pts[i], pts[i + 1]) if to else (pts[i + 1], pts[i])      # p on the landing side, q on the end side
    dzt, dze = abs(q[2] - p[2]), float(ve["height_difference_m"])
    if dzt <= dze + 0.05:
        notes.append(f"complement of {cpl['treads']} steps not drawn: the drawn flight ({dzt:.2f} m) does not exceed the written height difference")
        return pts, rac, None, None
    t = dze / dzt
    r = tuple(p[k] + t * (q[k] - p[k]) for k in range(3))
    notes.append(f"flight cut: escalator of {_fr(dze)} m written on the landing side, then fixed staircase of {cpl['treads']} steps "
                 f"({dzt - dze:.2f} m on the path); cut point assumed")
    pts = pts[:i + 1] + [r] + pts[i + 1:]
    rac = {j if j <= i else j + 1 for j in rac}
    return pts, rac, (i if to else i + 1), cpl


def impose_length(d, pts, rac, notes, ignore=()):
    """WRITTEN length of the corridor imposed (`length_imposed`): if the path (excluding joins along the platforms) is shorter,
    the longest landing gets a bend in plan (apex on the perpendicular bisector), so that the length in plan reaches the
    written value. The actual route not being written, the shape of the detour is assumed (stated as such). The guards (tracks
    cut at the same level) apply; if neither side fits, the path is kept and the deviation reported."""
    Lw = float(d["written_length_m"])
    seg = lambda i: math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
    Lc = sum(seg(i) for i in range(len(pts) - 1) if i not in rac)
    if Lc >= Lw - 0.5:
        if Lc > Lw * (1 + DEVIATION_LENGTH_DOC):
            notes.append(f"written length {_fr(Lw)} m not imposed: the path is already {Lc:.1f} m (longer, not shortened)")
        return pts, rac
    landings = [i for i in range(len(pts) - 1) if i not in rac and abs(pts[i + 1][2] - pts[i][2]) < 0.01 and seg(i) > 1.0]
    if not landings:
        notes.append(f"written length {_fr(Lw)} m not imposed: no landing to place a detour on")
        return pts, rac
    k = max(landings, key=seg)
    D = seg(k)
    h = math.sqrt(max(((D + Lw - Lc) / 2) ** 2 - (D / 2) ** 2, 0.0))
    (x0, y0, z0), (x1, y1, _) = pts[k], pts[k + 1]
    ux, uy = (x1 - x0) / D, (y1 - y0) / D
    for sens in (1.0, -1.0):
        apex = ((x0 + x1) / 2 - sens * uy * h, (y0 + y1) / 2 + sens * ux * h, z0)
        cf = [c for a, b in ((pts[k], apex), (apex, pts[k + 1])) for c in traverses_a_floor_level([a, b], ignore)]
        if cf:
            continue
        notes.append(f"written length {_fr(Lw)} m imposed: detour of {h:.1f} m in the middle of the landing (direct path {Lc:.1f} m); "
                     "shape of the detour assumed, the actual route is not written")
        return pts[:k + 1] + [apex] + pts[k + 1:], {i if i < k else i + 1 for i in rac}
    notes.append(f"written length {_fr(Lw)} m not imposed: the detour would cut a track at the same level (direct path {Lc:.1f} m)")
    return pts, rac


def stairs_extremity(d, esc, groups, pts, ka, kb, N, g, nodes, feats, zrows, edges, pre, hub, src, sig, rule, A, B):
    """Escalators with a WRITTEN height difference at the end of the landing of a documented corridor (side `esc['bout']`): side by side,
    in the extension of the landing, length in plan = height difference / tan(gauge slope). Position, slope and direction of the
    extension assumed; the height difference is that of the text (the top is capped at the IGN ground if it exceeded it)."""
    slope = math.radians(G("pieton_escalier_mecanique_pente"))
    pal = [(j, idx) for j, (typ, idx, is_rac) in enumerate(groups) if typ == "corridor" and not is_rac]
    if not pal:
        return []
    j, idx = pal[-1] if esc.get("tip", "vers") == "vers" else pal[0]
    i0, i1 = (idx[-2], idx[-1]) if esc.get("tip", "vers") == "vers" else (idx[1], idx[0])
    p, q = pts[i0], pts[i1]
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    base = f"{pre}supp:jonction:doc:{d['id']}:{j + 1}"
    if base not in N:      # end of the landing without a node (last group): arrival node of the corridor
        base = kb if esc.get("tip", "vers") == "vers" else ka
    larg = G("pieton_escalier_salle_quai_largeur")
    out = []
    n_el = len(esc["elements"])
    for k, el in enumerate(esc["elements"]):
        off = (k - (n_el - 1) / 2) * (larg + 1.0)
        x0, y0, z0 = q[0] - uy * off, q[1] + ux * off, q[2]
        dz = float(el["height_difference_m"]) * (1 if esc.get("sens", "rising") == "rising" else -1)
        Lp = abs(dz) / math.tan(slope)
        c3 = [(x0, y0, z0), (x0 + ux * Lp, y0 + uy * Lp, z0 + dz)]
        fid = f"{pre}supp:escalator:doc:{d['id']}:extremite:{k + 1}"
        top = f"{fid}:haut"
        N[top] = {"id": top, "graph": "pedestrian", "type": "junction", "x": c3[1][0], "y": c3[1][1], "z": round(c3[1][2], 3), "line": None,
                  "station": N[kb]["station"], "feature_id": None, "assumed": True, "floor_level": None, "method": "heuristic",
                  "sigma": sig, "hub": hub}
        nodes.append(N[top])
        g.add_node(top)
        part = (f"written: height difference {_fr(float(el['height_difference_m']))} m ({esc.get('sens', 'rising')}), number of escalators ({n_el}); "
                f"assumed: position at the end of the gallery, side by side, direction of the extension, slope (gauge), start at gallery level")
        feats.append({"id": fid, "layer": "pedestrian", "type": "escalator", "geometry": shapely.LineString(c3), "width": larg,
                      "height": G("pieton_couloir_hauteur_sous_plafond"), "floor_level": None, "station": N[kb]["station"], "line": None,
                      "ref_track": None, "entity": None, "source_id": src, "assumed": True, "elevated": False, "method": "heuristic",
                      "sigma": sig, "category": "underground", "service": None,
                      "display_name": f"escalator of {_fr(float(el['height_difference_m']))} m ({'/'.join(_lb(A))} - {'/'.join(_lb(B))})",
                      "origin": f"documented interchange ({d['id']}), written height difference, assumed position", "treads": None,
                      "height_tread": None, "angle": round(math.degrees(slope), 1), "fact_id": ";".join(el.get("facts") or esc["facts"]),
                      "hub": hub, "level_osm": None, "doc_id": d["id"], "doc_text": esc.get("text") or text_doc(d), "doc_part": part,
                      "written_length": None, "written_width": None})
        note = rule + f"; escalator with a written height difference of {_fr(float(el['height_difference_m']))} m, position assumed at the end of the landing"
        zrows += [(fid, i, round(c3[i][2], 3), "heuristic", sig, None, src, note) for i in range(2)]
        edges.append({"id": f"{fid}#1", "graph": "pedestrian", "u": base, "v": top, "type": "escalator", "line": None,
                      "station": N[kb]["station"], "ref_track": None, "feature_id": fid, "length": round(_long3(c3), 3), "assumed": True,
                      "origin": "assumed", "link_kind": "slope", "hub": hub})
        g.add_edge(base, top)
        out.append(fid)
    return out


def repair_connections(m, sids, canon, platforms, feats, zrows, nodes, edges, diag):
    """Connects with an assumed path the pedestrian components carrying lines with an attested interchange."""
    hub, pre = m.hub, f"poles:{m.hub}:"
    by_station, evidence = evidence_connection(hub, sids, canon)
    ln = effective_lines(platforms) if len(platforms) else {}
    lines_hub = sorted({l for v in by_station.values() for l in v})
    N = {n["id"]: n for n in nodes}
    g = nx.Graph()
    g.add_nodes_from(N)
    g.add_edges_from((e["u"], e["v"]) for e in edges)
    # lines carried by the platform nodes
    lines_node = {}
    for n in nodes:
        if str(n["type"]).startswith("platform") and n.get("feature_id"):
            fl = ln.get(n["feature_id"], n.get("line"))
            lines_node[n["id"]] = {x for x in str(fl).split(";") if x}
    present = set().union(*lines_node.values()) if lines_node else set()
    # lines missing from the graph: support point on the model platform, otherwise on the track (rail + 1.0 m)
    addition_nodes = []
    for l in lines_hub:
        if l in present:
            continue
        ref = np.array([(N[k]["x"], N[k]["y"]) for k in lines_node]) if lines_node else None
        choice = []
        for s_ in sorted(st for st, ls in by_station.items() if l in ls):
            for link_kind in ("platform", "track"):
                q = canon[(canon.station == s_) & canon.line.map(lambda v: _sert(v, [l])) & (canon["type"] == link_kind)]
                if len(q):
                    dmin = min(float(np.min(np.hypot(ref[:, 0] - g_.centroid.x, ref[:, 1] - g_.centroid.y))) for g_ in q.geometry) \
                        if ref is not None else 0.0
                    choice.append((link_kind != "platform", dmin, s_, link_kind, q))
                    break
        # station closest to the platforms already connected; model platform preferred to the track at a comparable distance (50 m)
        choice.sort(key=lambda t: (t[1] + (50.0 if t[0] else 0.0)))
        for _, _, s_, link_kind, q in choice[:1]:
            r = q.iloc[int(np.argmin([float(np.min(np.hypot(ref[:, 0] - g_.centroid.x, ref[:, 1] - g_.centroid.y))) for g_ in q.geometry]))] \
                if ref is not None else q.iloc[0]
            pt = (r.geometry.interpolate(0.5, normalized=True) if r.geometry.geom_type == "LineString"
                  else r.geometry.representative_point())
            zc = shapely.get_coordinates(r.geometry, include_z=True)[:, 2]
            z = float(np.median(zc)) + (1.0 if link_kind == "track" else 0.0)
            nest = f"{pre}supp:appui:{l.replace(' ', '_')}:{s_}"
            n = {"id": nest, "graph": "pedestrian", "type": "platform_rer" if l.startswith("RER") else "platform_metro", "x": pt.x, "y": pt.y,
                 "z": round(z, 3), "line": l, "station": s_, "feature_id": r.id if link_kind == "platform" else None, "assumed": True,
                 "floor_level": float(r.floor_level) if r.floor_level == r.floor_level and r.floor_level is not None else None,
                 "method": "heuristic", "sigma": float(r.sigma) + (0.5 if link_kind == "track" else 0.0), "hub": hub}
            N[nest] = n
            g.add_node(nest)
            lines_node[nest] = {l}
            addition_nodes.append(n)
            diag["appuis_lignes_absentes"].append((l, s_, link_kind, r.id, round(z, 1)))
            break
    nodes += addition_nodes

    def comps():
        out = []
        for c in nx.connected_components(g):
            ls = set()
            sts_ = set()
            for k in c:
                if k in lines_node:
                    ls |= lines_node[k]
                    sts_.add(N[k]["station"])
            if ls:
                out.append((c, ls, sts_))
        return out

    before = [sorted(ls) for _, ls, _ in comps()]
    links = []
    tracks = canon[canon.station.isin(sids) & (canon["type"] == "track")].geometry.map(shapely.force_2d)
    tracks = shapely.unary_union(list(tracks)) if len(tracks) else None
    larg, top = G("pieton_couloir_largeur"), G("pieton_couloir_hauteur_sous_plafond")
    slope = math.radians(G("pieton_escalier_fixe_pente"))
    hm = G("pieton_marche_hauteur")
    attested_non = []
    seen_labs = Counter()
    rejected, refusal = set(), []
    doc_tracked = connections_doc(m, sids, canon, N, g, lines_node, comps, nodes, feats, zrows, edges, links, refusal,
                                    tracks, diag)
    while True:
        cs = comps()
        if len(cs) < 2:
            break
        cand = []
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                pv = None
                for la in sorted(cs[i][1]):
                    for lb in sorted(cs[j][1]):
                        sa = {N[k]["station"] for k in cs[i][0] if k in lines_node and la in lines_node[k]}
                        sb = {N[k]["station"] for k in cs[j][0] if k in lines_node and lb in lines_node[k]}
                        pv = evidence(la, sa | set(), lb, sb)
                        if pv:
                            break
                    if pv:
                        break
                A = sorted(cs[i][0], key=str)      # sorted: a component is a set, whose order changes with the hash seed
                B = sorted(cs[j][0], key=str)
                xa = np.array([(N[k]["x"], N[k]["y"]) for k in A])
                xb = np.array([(N[k]["x"], N[k]["y"]) for k in B])
                d2 = ((xa[:, None, :] - xb[None, :, :]) ** 2).sum(-1)
                ia, ib = np.unravel_index(int(np.argmin(d2)), d2.shape)
                dd = float(math.sqrt(d2[ia, ib]))
                key = frozenset((frozenset(A), frozenset(B)))
                if pv and key not in rejected:
                    cand.append((dd, A, B, d2, pv, sorted(cs[i][1]), sorted(cs[j][1]), key))
                elif not pv:
                    attested_non.append((sorted(cs[i][1]), sorted(cs[j][1]), round(dd)))
        if not cand:
            break
        dd0, A, B, d2, pv, la0, lb0, key = min(cand, key=lambda t: t[0])

        def geometry(ka, kb, la, lb):
            na, nb = N[ka], N[kb]
            if na["z"] < nb["z"]:
                ka, kb, na, nb, la, lb = kb, ka, nb, na, lb, la
            dd = math.hypot(na["x"] - nb["x"], na["y"] - nb["y"])
            dz = na["z"] - nb["z"]
            Ls = abs(dz) / math.tan(slope) if abs(dz) >= 0.5 else 0.0
            ax, ay, bx, by = na["x"], na["y"], nb["x"], nb["y"]
            if Ls == 0.0:
                P = None
            elif dd > Ls + 1.0:
                t = (dd - Ls) / dd
                P = (ax + t * (bx - ax), ay + t * (by - ay))
            else:      # plan too short for the flight: perpendicular bend, flight of gauge length
                ux, uy = ((bx - ax) / dd, (by - ay) / dd) if dd > 0.01 else (1.0, 0.0)
                P = (bx - uy * Ls, by + ux * Ls)
            segs = ([[(ax, ay, na["z"]), (bx, by, nb["z"])]] if P is None else
                    [[(ax, ay, na["z"]), (P[0], P[1], na["z"])], [(P[0], P[1], na["z"]), (bx, by, nb["z"])]])
            return ka, kb, na, nb, la, lb, dd, dz, P, segs

        # safeguards (rule of this batch, applied to all hubs): no assumed link longer than LINK_MAX m, nor any
        # path that would cut a model track at the same level (neither clearly above nor clearly below the rail); the
        # node pairs of the two components are tried in increasing distance (at most TRIALS_PAIRS), the first pair
        # without conflict is kept (it is the closest in the usual case, unchanged). Pairs at the same plan distance
        # (one OSM node split into several levels) are tried by increasing height difference, so that the path
        # invents the least stair, then in node-id order: the result no longer depends on the hash seed.
        order = pair_order(d2, [N[k]["z"] for k in A], [N[k]["z"] for k in B])[:TRIALS_PAIRS]
        choice, first = None, None
        for flat in order:
            ia, ib = np.unravel_index(int(flat), d2.shape)
            gm = geometry(A[ia], B[ib], la0, lb0)
            if gm[6] > LINK_MAX:
                rationale = f"more than {LINK_MAX:g} m in plan ({gm[6]:.0f} m): shortest path not credible, not drawn"
            else:
                on_track = [(N[k_]["x"], N[k_]["y"]) for k_ in (gm[0], gm[1]) if ":supp:appui:" in k_ and N[k_].get("feature_id") is None]
                cf = [c for sg in gm[9] for c in traverses_a_floor_level(sg, on_track)]
                rationale = None if not cf else (
                    "would cut at the same level track " + ", ".join(f"{v_} ({l_}, {gap:+.1f} m relative to the rail)" for v_, l_, gap in cf[:3])
                    + f": passage over or under unknown, not drawn (clearance: {GUARD_UNDER_RAIL:g} m below the rail, "
                    f"{GUARD_ON_RAIL:g} m au-dessus)")
            if first is None:
                first = (gm, rationale)
            if rationale is None:
                choice = gm
                break
            if gm[6] > LINK_MAX:
                break
        if choice is None:
            gm, rationale = first
            rejected.add(key)
            refusal.append({"lines_a": gm[4], "lines_b": gm[5], "distance_m": round(gm[6], 1), "height_difference_m": round(gm[7], 1),
                          "source_id": pv[0], "evidence": pv[1], "rationale": rationale + (f"; none of the {len(order)} closest "
                                                                                 "node pairs fits" if len(order) > 1 else "")})
            diag["refused_links"].append((hub, "/".join(gm[4]), "/".join(gm[5]), rationale))
            continue
        ka, kb, na, nb, la, lb, dd, dz, P, segs = choice
        shifted = dd > dd0 + 0.05
        attested_non = []
        lab = f"{'-'.join(x.replace(' ', '') for x in la)}_{'-'.join(x.replace(' ', '') for x in lb)}"
        seen_labs[lab] += 1
        if seen_labs[lab] > 1:      # second link between the same sets of lines (e.g. two passages between platforms)
            lab = f"{lab}_{seen_labs[lab]}"
        src, text = pv
        sig = max(float(na["sigma"] or 0), float(nb["sigma"] or 0)) + 2.0
        orig = f"attested interchange ({src}), assumed path"
        rule = (f"interchange {'/'.join(la)} - {'/'.join(lb)} attested: {text}; path missing from OSM, assumed along the shortest line "
                 f"between the closest nodes of the two components ({dd:.0f} m in plan, {dz:.1f} m height difference)"
                 + (f"; closest pair ({dd0:.0f} m) discarded because it would cut a track at the same level" if shifted else ""))
        free = g.degree(ka) <= 1 and g.degree(kb) <= 1 and dd < FREE_JUNCTION
        new = []
        if P is None:
            new.append(("corridor", segs[0], ka, kb))
        else:
            pid = f"{pre}supp:jonction:{lab}"
            N[pid] = {"id": pid, "graph": "pedestrian", "type": "junction", "x": P[0], "y": P[1], "z": round(na["z"], 3), "line": None,
                      "station": na["station"], "feature_id": None, "assumed": True, "floor_level": na.get("floor_level"),
                      "method": "heuristic", "sigma": sig, "hub": hub}
            nodes.append(N[pid])
            g.add_node(pid)
            new.append(("corridor", segs[0], ka, pid))
            new.append(("stair", segs[1], pid, kb))
        long_tot = 0.0
        for typ, c3, u, v in new:
            fid = f"{pre}supp:{typ}:{lab}"
            L3 = _long3(c3)
            if L3 < 0.05:
                c3[1] = (c3[1][0] + 0.05, c3[1][1], c3[1][2])
                L3 = _long3(c3)
            long_tot += math.hypot(c3[1][0] - c3[0][0], c3[1][1] - c3[0][1])
            dz_ = c3[0][2] - c3[1][2]
            crossed = int(len(shapely.get_coordinates(shapely.LineString([c[:2] for c in c3]).intersection(tracks)))) if tracks is not None else 0
            note = rule + (f"; crosses {crossed} track(s) in plan: passage over or under assumed" if crossed else "") + \
                (f"; link longer than {LONG_LINK:g} m: to be checked" if dd > LONG_LINK else "") + \
                ("; join of two free ends" if free else "")
            lvl = na.get("floor_level") if typ == "corridor" else min(x for x in (na.get("floor_level"), nb.get("floor_level"), 0.0) if x is not None)
            feats.append({"id": fid, "layer": "pedestrian", "type": typ, "geometry": shapely.LineString(c3), "width":
                          larg if typ == "corridor" else G("pieton_escalier_salle_quai_largeur"), "height": top, "floor_level": lvl,
                          "station": na["station"], "line": None, "ref_track": None, "entity": None, "source_id": src, "assumed": True,
                          "elevated": False, "method": "heuristic", "sigma": sig, "category": "underground", "service": None,
                          "display_name": f"assumed interchange {'/'.join(la)} - {'/'.join(lb)}", "origin": orig,
                          "treads": int(round(abs(dz_) / hm)) if typ == "stair" else None,
                          "height_tread": hm if typ == "stair" else None,
                          "angle": round(math.degrees(math.atan2(abs(dz_), max(0.01, math.hypot(c3[1][0] - c3[0][0], c3[1][1] - c3[0][1])))), 1)
                          if typ == "stair" else None, "fact_id": None, "hub": hub, "level_osm": None})
            zrows += [(fid, i, round(c3[i][2], 3), "heuristic", sig, None, src, note) for i in range(2)]
            edges.append({"id": f"{fid}#1", "graph": "pedestrian", "u": u, "v": v, "type": typ, "line": None, "station": na["station"],
                          "ref_track": None, "feature_id": fid, "length": round(L3, 3), "assumed": True, "origin": "assumed",
                          "link_kind": "flat" if typ == "corridor" else "slope", "hub": hub})
            g.add_edge(u, v)
        links.append({"lines_a": la, "lines_b": lb, "length_plan_m": round(long_tot, 1), "distance_m": round(dd, 1),
                         "height_difference_m": round(dz, 1), "source_id": src, "evidence": text, "ids": [f"{pre}supp:{t}:{lab}" for t, *_ in new],
                         "long": dd > LONG_LINK, "free_junction": free, "stations": [na["station"], nb["station"]]})
    # a text says that a corridor does not exist: the assumed link that would directly connect these two stations is kept
    # (no deletion) but annotated, and flagged in the report
    for d in doc_tracked:
        if d["state"] != "nonexistent":
            continue
        pair = {d["from"]["station"], d["to"]["station"]}
        for l_ in links:
            if set(l_.get("stations") or []) == pair and not l_.get("doc_id"):
                l_["contredite_par"] = d["id"]
                d["status"] = f"assumed link {l_['ids'][0]} kept but contradicted by the text (corridor stated as non-existent)"
                for f_ in feats:
                    if f_["id"] in l_["ids"]:
                        f_["doc_text"] = f"a text says there is no direct corridor here ({d.get('caption_source')})"
    after = [sorted(ls) for _, ls, _ in comps()]
    m.connections = {"lines": lines_hub, "before": before, "after": after, "links": links,
                         "attested_non": attested_non, "refusees": refusal, "documentees": doc_tracked}



def cap_at_ground(feats, zrows, nodes, diag):
    """No vertex of an underground object above the IGN ground directly over it (terrain at the point, not the hub percentile):
    a staircase or entrance head that emerges arrives exactly at the ground. Hall floor: capped as a block
    (at the lowest ground of its outline) to stay flat."""
    zr = {(r[0], r[1]): i for i, r in enumerate(zrows)}
    for d in feats:
        g = d["geometry"]
        c = shapely.get_coordinates(g, include_z=True)
        rel = np.asarray(altitude(c[:, 0], c[:, 1]), float)
        if np.isnan(rel).all():
            continue
        rel = np.where(np.isnan(rel), np.nanmax(rel), rel)
        cap = np.full(len(c), np.min(rel)) if g.geom_type == "Polygon" else rel
        exc = c[:, 2] - cap
        if exc.max() <= 0.0:
            continue
        nz = np.minimum(c[:, 2], cap)
        if g.geom_type == "Polygon":
            d["geometry"] = shapely.force_3d(shapely.force_2d(g), float(nz.min()))
        else:
            d["geometry"] = shapely.LineString(np.column_stack([c[:, 0], c[:, 1], nz]))
        diag["plafonnes_au_sol"].append((d["id"], d["type"], round(float(exc.max()), 2)))
        for i in range(len(c)):
            if exc[min(i, len(exc) - 1)] > 0 and (d["id"], i) in zr:
                j = zr[(d["id"], i)]
                r = list(zrows[j])
                r[2] = round(float(nz[i] if i < len(nz) else nz.min()), 3)
                r[7] = (r[7] or "") + f"; capped at the local IGN ground ({exc[i]:.2f} m above): the head emerges at the ground"
                zrows[j] = tuple(r)
    for n in nodes:
        rz = float(altitude(n["x"], n["y"]))
        if rz == rz and n["z"] > rz:
            n["z"] = round(rz, 3)


def supports_floor_levels(platforms, canon, o_all, sids, anc):
    """Support points of the levels: model platforms, plus the model tracks whose OSM way carries a negative level,
    for the lines of a station that have no platform at a negative level (platform missing or wrongly assigned in OSM)."""
    a = platforms.assign(link_kind="platform")[["id", "station", "line", "floor_level", "zq", "sigma", "method", "anchor_z", "geometry", "link_kind"]]
    v = canon[(canon["type"] == "track") & canon.station.isin(sids) & canon.layer.isin(["rer", "metro"])].copy()
    if not len(v):
        return a
    v["floor_level"] = pd.to_numeric(v.floor_level, errors="coerce")
    v = v[v.floor_level < 0]
    v = v[v.floor_level.notna() & ~v.line.astype(str).str.contains(";")]
    # a track gives support only if its level is carried by no platform of the same line in the station
    with_ = {(s_, l_, float(n_)) for s_, ls, n_ in zip(platforms.station, platforms.line, platforms.floor_level) if n_ == n_ for l_ in str(ls).split(";")}
    v = v[[(s_, l_, float(n_)) not in with_ for s_, l_, n_ in zip(v.station, v.line, v.floor_level)]]
    if not len(v):
        return a
    v["zq"] = [float(np.median(shapely.get_coordinates(g, include_z=True)[:, 2])) + 1.0 for g in v.geometry]
    v["sigma"] = v.sigma.astype(float) + 0.5
    v["anchor_z"] = [anc.get(i) for i in v.id]
    v["link_kind"] = "track"
    return pd.concat([a, v[a.columns]], ignore_index=True)


def build_hub(r, o_all, canon, anc, st_all, diag):
    hub = r.hub
    sids = _list(r.station_ids)
    sts = st_all[st_all.station_id.isin(sids)].copy()
    o = o_all[o_all.hub == hub]
    platforms = canon[(canon["type"] == "platform") & canon.station.isin(sids) & canon.layer.isin(["rer", "metro"])].copy()
    platforms["zq"] = [float(shapely.get_coordinates(g, include_z=True)[0, 2]) for g in platforms.geometry]
    platforms["anchor_z"] = [anc.get(i) for i in platforms.id]
    # D-029.3: assumed typical platforms do not carry the hub structure (graph, level scale, attachment of
    # components, quality): the hub is built as if it had none. They only serve the fitted levels, halls and
    # checks that cite them, and say so (« assumed platform »).
    platforms_all = platforms
    platforms = platforms[[not assumed_platform(platforms[platforms.id == i]) for i in platforms.id]] if len(platforms) else platforms
    b = shapely.box(*o.total_bounds).buffer(200)
    access = canon[(canon["type"] == "access") & (canon.layer == "pedestrian") & canon.id.str.startswith("osm:node:")]
    access = access[access.geometry.intersects(b)]
    access_ids = {int(i.split(":")[-1]) for i in access.id}
    o = preprocess(o, access_ids, diag)
    no_level = {int(i) for i, lv, lev in zip(o.osm_id, o.lv, o.level) if not floor_levels(lev)}
    m = ModelHub(hub, o, platforms, access, sts, diag)
    m.platforms_all = platforms_all
    m.assumed_platforms = set(platforms_all.id) - set(platforms.id)
    vsout = canon[(canon["type"] == "track") & canon.station.isin(sids) & canon.layer.isin(["rer", "metro"])
                  & canon.category.isin(["underground", "covered", "trench"])]
    m.lines_underground_tracks = sorted({l for v in vsout.line for l in str(v).split(";") if l})
    if not len(platforms):
        vs = canon[(canon["type"] == "track") & canon.station.isin(sids) & canon.layer.isin(["rer", "metro"])]
        if len(vs):
            m.tracks_without_platform = shapely.union_all([shapely.force_2d(g) for g in vs.geometry])
    m.build_spaces()
    m.build_lines()
    for d in m.lines.values():
        if d.get("osm_id") in no_level and not d["slope"]:
            d["no_level"] = True
    m.build_stairwells()
    m.attach()
    m.build_elevators()
    m.connect_surface()
    m.all_spaces()
    m.join_platforms()
    m.prune_surface()
    m.isolated_discard()
    supports = supports_floor_levels(platforms, canon, o_all, sids, anc)
    altitudes(m, supports, sts, r.group, diag)
    feats, zrows, nodes, edges, iv, notes_h = exits(m, set(platforms.id))
    # existence rule, judged BEFORE any repair: assumed links never create an interior on their own
    m.existence = existence(feats)
    m.existence["reconstructed"] = False
    if not m.existence["exported"] and reconstitution_texts(hub):
        # D-026 (addendum of 2026-12-14): interior reconstructed from texts (space at a written level and written links
        # to the platforms); all added objects are assumed for position and path
        m.existence.update(exported=True, reconstructed=True, halls_written_floor_level=reconstitution_texts(hub))
    m.halls_geom, m.halls_doc = {}, []
    if m.existence["exported"]:
        # halls named by texts (after the existence rule: they never create an interior on their own)
        m.halls_doc = halls_doc(m, sids, canon, feats, zrows, nodes, diag)
        # links (generic and documented): supported on the OSM platforms and the tracks, not on the assumed platforms (D-029.3)
        canon_without_sup = canon[~canon.id.isin(m.assumed_platforms)] if m.assumed_platforms else canon
        repair_connections(m, sids, canon_without_sup, platforms, feats, zrows, nodes, edges, diag)
        floor_levels_outside_scale(m, feats, nodes)
        # OSM objects described by texts: annotated, neither added nor moved
        m.annotations = annotate_doc(m, feats, platforms_all)
        # written checks of the hub (height differences, depths, orders, named levels): reported, never imposed
        m.written_checks = written_check(m, feats, platforms_all)
        # written vertical links missing from OSM: drawn as assumed, or refused (reason stated)
        m.vertical_links = vertical_links(m, feats, zrows, platforms_all, canon)
    else:
        m.connections = {"lines": [], "before": [], "after": [], "links": [], "attested_non": []}
    cap_at_ground(feats, zrows, nodes, diag)
    m.quality = quality_hub(m, feats, nodes, edges, platforms) if m.existence["exported"] else None
    if m.quality:
        m.quality["altitudes_by_method"] = parts_altitudes(feats, zrows)
        m.quality["sentence_altitudes"] = sentence_altitudes(m.quality["altitudes_by_method"])
    return m, platforms, sts, feats, zrows, nodes, edges, iv, notes_h


_WRITTEN_DEVIATION = re.compile(r"[+-] \d+(,\d+)? m written")


def parts_altitudes(feats, zrows):
    """Number of hub objects by the nature of their elevation (for the record): elevation written in a document, height written
    relative to a model platform, typical value, assumed path placed between the spaces it connects, OSM storeys."""
    rules = defaultdict(list)
    for r in zrows:
        rules[r[0]].append(str(r[7] or ""))
    out = {"elevation_document": 0, "relative_platform": 0, "relative_assumed_platform": 0, "storeys_osm": 0, "value_type": 0, "assumed_linked": 0}
    for d in feats:
        if d.get("method") == "elevation_document":
            k = "elevation_document"
        elif d.get("method_caption") == RELATIVE_LIB_ASSUMED_PLATFORM or (rules[d["id"]] and all(
                _WRITTEN_DEVIATION.search(x) and "assumed platform" in x and "spread between" not in x for x in rules[d["id"]])):
            k = "relative_assumed_platform"
        elif d.get("method_caption") == RELATIVE_LIB_PLATFORM or (rules[d["id"]] and all(
                _WRITTEN_DEVIATION.search(x) and "spread between" not in x for x in rules[d["id"]])):
            k = "relative_platform"
        elif d.get("assumed") and d.get("type") != "hall":
            k = "assumed_linked"
        elif d.get("method") == "heuristic":
            k = "value_type"
        elif d.get("assumed"):
            k = "assumed_linked"
        else:
            k = "storeys_osm"
        out[k] += 1
    return out


def sentence_altitudes(c):
    """Sentence of the record on the nature of the elevations, according to what the hub really contains. The generic sentence (OSM
    storeys) is output only if ALL objects have their elevation from the OSM storeys; a single assumed path, a typical value, a
    written height or elevation is enough for the detailed sentence (coordinator's observation at Stalingrad, 2026-12-14)."""
    end = "not measured elevations (uncertainty from a few metres to more than 15 m, see the tooltip)."
    if not (c["elevation_document"] or c["relative_platform"] or c.get("relative_assumed_platform") or c["value_type"] or c["assumed_linked"]):
        return f"Elevations inferred from the OpenStreetMap storeys, fitted to the ground and the platforms: {end}"
    pieces = []
    if c["elevation_document"]:
        pieces.append(f"{c['elevation_document']} at an NGF elevation written in a document (elevation read, position assumed)")
    if c["relative_platform"]:
        pieces.append(f"{c['relative_platform']} at a height written relative to a model platform (inferred value)")
    if c.get("relative_assumed_platform"):
        pieces.append(f"{c['relative_assumed_platform']} at a height written relative to an assumed platform (typical platform, position and elevation assumed)")
    if c["storeys_osm"]:
        pieces.append(f"{c['storeys_osm']} inferred from the OpenStreetMap storeys, fitted to the ground and the platforms")
    if c["assumed_linked"]:
        pieces.append(f"{c['assumed_linked']} assumed paths placed between the spaces they connect")
    if c["value_type"]:
        pieces.append(f"{c['value_type']} at a typical value (typical storey or height)")
    return "Object elevations: " + " ; ".join(pieces) + f". These are written or inferred values, {end}"


def floor_levels_outside_scale(m, feats, nodes):
    """An OSM level discarded from the scale (non-monotonic fixed point: OSM numbers this platform below another while its
    anchored elevation is above) is not a level of the hub. An ASSUMED link drawn from this platform inherited
    this number: it is removed (unknown level), the elevation remains that of the platform. Objects described by OSM keep their
    level."""
    removed = defaultdict(set)
    for s, ech in m.scales.items():
        removed[s] = {float(L) for L, _ in ech.discarded}
    n = 0
    for d in list(feats) + list(nodes):
        lvl = d.get("floor_level")
        if d.get("assumed") and ":supp:" in str(d.get("id")) and lvl is not None and lvl == lvl \
                and float(lvl) in removed.get(d.get("station"), ()):
            d["floor_level"] = None
            n += 1
    m.floor_levels_removed = n


# ------------------------------------------------------------------------------------------------ existence and quality
# Existence rule (proposed for DECISIONS): a hub has an exported interior only if OpenStreetMap describes at least
# THRESHOLD_OBJECTS_OSM underground passenger objects there (hall, corridor, staircase, escalator or lift drawn from an
# OSM object, whose level is below the surface), counted before any repair of the interchanges. Below that (entrances and platforms
# only, or an isolated staircase), nothing is exported: no typical interior, no assumed passage.
THRESHOLD_OBJECTS_OSM = 3
TYPES_INTERIOR = {"hall", "corridor", "stair", "escalator", "elevator"}
# Quality: « complet » if at least THRESHOLD_COMPLETE underground OSM objects, at most ASSUMED_PART_COMPLETE assumed objects
# and all lines of the hub with an underground platform have a platform connected to the surface in the graph; « fragments » if the
# assumed objects are the majority (> ASSUMED_PART_FRAGMENTS, in number or in metres), if no component emerges at the
# surface, or if none of the lines with an underground platform has a platform connected to the surface; otherwise « accès et liaisons seulement ».
THRESHOLD_COMPLETE = 20
ASSUMED_PART_COMPLETE = 0.25
ASSUMED_PART_FRAGMENTS = 0.5


def _underground_osm(d):
    return (d["type"] in TYPES_INTERIOR and ":osm:" in d["id"] and d.get("floor_level") is not None
            and d["floor_level"] == d["floor_level"] and float(d["floor_level"]) < 0)


QUALITY_RECONSTRUCTED = "reconstructed"
# Rank of each quality in the hub report: every quality produced by the export must appear in it.
ORDER_QUALITIES = {"complete": 0, "access_links_only": 1, QUALITY_RECONSTRUCTED: 2, "fragments": 3}


def reconstitution_texts(hub):
    """Documented halls of the hub whose LEVEL is written (written NGF elevation, or height written relative to a model
    platform) and which have a written link (interchange table, to be drawn, not projected) to a platform: these are what
    allow an interior « reconstitué d'après des textes » when OSM describes none (D-026, addendum of 2026-12-14).
    A hall alone, without a written level or a written link to the platforms, is not enough."""
    written = {s["id"] for s in documented_halls() if s["hub"] == hub
               and (s["floor_level"].get("written_ngf") or s["floor_level"].get("relative_platform"))}
    lie = set()
    for d in documented_connections():
        if d["hub"] != hub or not d.get("draw", True) or d["state"] != "existing":
            continue
        for a_, b_ in ((d["from"], d["to"]), (d["to"], d["from"])):
            if a_.get("hall") in written and b_.get("lines"):
                lie.add(a_["hall"])
    return sorted(lie)


def existence(feats):
    n = sum(1 for d in feats if _underground_osm(d))
    by_type = Counter(d["type"] for d in feats if _underground_osm(d))
    return {"objects_underground_osm": n, "by_type": dict(by_type), "exported": n >= THRESHOLD_OBJECTS_OSM}


def quality_hub(m, feats, nodes, edges, platforms):
    L3 = lambda g: _long3(shapely.get_coordinates(g, include_z=True))
    n_tot = len(feats)
    n_sup = sum(1 for d in feats if d["assumed"])
    lg = [(L3(d["geometry"]), d["assumed"]) for d in feats if d["type"] != "hall"]
    m_tot = sum(x for x, _ in lg)
    m_sup = sum(x for x, s_ in lg if s_)
    g = nx.Graph()
    g.add_nodes_from(n["id"] for n in nodes)
    g.add_edges_from((e["u"], e["v"]) for e in edges)
    N = {n["id"]: n for n in nodes}
    ln = effective_lines(platforms) if len(platforms) else {}
    lines_hub = sorted({l for v in platforms.line for l in str(v).split(";") if l})
    # required lines: those with an underground platform in the model (a surface or elevated platform is not a node of the
    # underground graph; its underground passage is judged by where it emerges at the surface)
    qs_ = platforms[platforms.category.isin(["underground", "covered", "trench"])] if "category" in platforms else platforms
    required = sorted({l for v in qs_.line for l in str(v).split(";") if l})
    comps = [c for c in nx.connected_components(g) if len(c) >= 2]
    reached_surface = False
    linked, reached = set(), set()
    for c in comps:
        ls = set()
        for k in c:
            n = N[k]
            if str(n["type"]).startswith("platform"):
                fl = ln.get(n.get("feature_id"), n.get("line"))
                ls |= {x for x in str(fl).split(";") if x and x != "None"}
        reached |= ls
        surf = any(N[k]["type"] == "access" or (N[k].get("floor_level") is not None and N[k]["floor_level"] == N[k]["floor_level"] and N[k]["floor_level"] >= 0)
                   for k in c)
        if surf:
            linked |= ls
            reached_surface = True
    p_obj = n_sup / max(n_tot, 1)
    p_m = m_sup / m_tot if m_tot > 0 else 0.0
    n_osm = m.existence["objects_underground_osm"]
    # underground lines without any platform in the model: they cannot be reached (no platform node), they
    # prevent « complet » without making the station « fragments »
    all_ = sorted(set(required) | set(getattr(m, "lines_underground_tracks", [])))
    if m.existence.get("reconstructed"):
        q = QUALITY_RECONSTRUCTED
    elif (p_obj > ASSUMED_PART_FRAGMENTS or p_m > ASSUMED_PART_FRAGMENTS or not reached_surface
            or (required and not (set(required) & linked))):
        q = "fragments"
    elif n_osm >= THRESHOLD_COMPLETE and p_obj <= ASSUMED_PART_COMPLETE and set(all_) <= linked:
        q = "complete"
    else:
        q = "access_links_only"
    # origin of the assumed objects: attested by a text (documented hall or link, assumed path) or generic
    ids_doc = {d.get("doc_id") for d in feats if d["assumed"] and d.get("doc_id")}
    n_doc = sum(1 for d in feats if d["assumed"] and d.get("doc_id"))
    # cited texts, in two lists: objects ADDED from texts (halls, links; position and path assumed)
    # and OpenStreetMap objects ANNOTATED by texts (OSM path); the record does not confuse them
    libs = {x["id"]: (x.get("caption_source") or ", ".join(x.get("source_ids") or []))
            for x in list(documented_halls()) + list(documented_connections())}
    libs_a = {x["id"]: (x.get("caption_source") or ", ".join(x.get("source_ids") or [])) for x in documented_annotations()}
    ids_f = {d.get("doc_id") for d in feats if d.get("doc_id")}
    texts = sorted({libs[i] for i in ids_f if i in libs and libs[i] and i not in libs_a})
    texts_annot = sorted({libs_a[i] for i in ids_f if i in libs_a and libs_a[i]})
    return {"quality": q, "objects": n_tot, "assumed": n_sup, "assumed_documented": n_doc, "assumed_generic": n_sup - n_doc,
            "texts": texts, "texts_annotations": texts_annot, "assumed_part_objects": round(p_obj, 3),
            "meters": round(m_tot, 1), "assumed_meters": round(m_sup, 1), "assumed_part_meters": round(p_m, 3),
            "components": len(comps), "lines": lines_hub, "lines_underground_platform": required, "underground_lines": all_, "reached_lines": sorted(reached),
            "linked_lines_surface": sorted(linked), "objects_underground_osm": n_osm}


def build(write=True):
    emp, o, canon, anc, st_all, duplicates = common_load()
    # map entrances enriched by the open contributions (IDFM, Plan de voirie de Paris); without extracts: nothing (as before)
    INFO["contributed_accesses"] = contributed_accesses.process(canon, write=write)
    print("entrances (contributions):", contributed_accesses.lines_report(INFO["contributed_accesses"])[0][2:110], "...")
    allf, allz, alln, alle, ivs = [], [], [], [], {}
    res, no = {}, {}
    t0 = time.time()
    for r in emp.itertuples():
        diag = defaultdict(list)
        m, platforms, sts, feats, zrows, nodes, edges, iv, notes_h = build_hub(r, o, canon, anc, st_all, diag)
        n_obj = int((o.hub == r.hub).sum())
        if not m.existence["exported"]:
            no[r.hub] = dict(emp=r, n_obj=n_obj, existence=m.existence, n_platforms=len(platforms),
                                n_sout=int(((o.hub == r.hub) & o.lv.map(lambda lv: any(l < 0 for l in lv))).sum()))
            continue
        res[r.hub] = dict(m=m, platforms=platforms, sts=sts, n_f=len(feats), diag=diag, notes_h=notes_h, emp=r,
                           feats=feats, nodes=nodes, edges=edges, iv=iv, n_obj=n_obj)
        allf += feats; allz += zrows; alln += nodes; alle += edges; ivs.update(iv)
        if r.hub in NAMES:
            print(f"{r.hub}: {len(feats)} objects, {len(nodes)} nodes, {len(edges)} edges; scale {m.mode_scale}; {m.quality['quality']}")
    INFO["no"] = no
    print(f"{len(res)} hubs exported, {len(no)} without interior ({time.time() - t0:.0f} s)")
    f = gpd.GeoDataFrame(allf, geometry="geometry", crs=schema.EPSG)
    z = pd.DataFrame(allz, columns=schema.Z_COLS)
    n = pd.DataFrame(alln)
    e = pd.DataFrame(alle)
    platform_ids = set(canon[canon["type"] == "platform"].id)
    assert f.id.is_unique, f.id[f.id.duplicated()].tolist()[:5]
    assert set(f.id) <= set(z.feature_id)
    assert set(e.feature_id.dropna()) <= (set(f.id) | platform_ids), sorted(set(e.feature_id) - set(f.id) - platform_ids)[:5]
    assert set(e.u) | set(e.v) <= set(n.id)
    assert n.id.is_unique and e.id.is_unique
    assert shapely.has_z(f.geometry.values).all() and np.isfinite(shapely.get_coordinates(f.geometry.values, include_z=True)).all()
    assert f.method.isin(schema.METHODS).all() and (f.sigma > 0).all() and z.method.isin(schema.METHODS).all()
    # no « cite » elevation; « cote_document » only for a written NGF elevation of a documented space, with its fact
    assert not z.method.isin(["cited"]).any() and not f.method.isin(["cited"]).any()
    assert (z[z.method == "elevation_document"].anchor.fillna("") != "").all()
    assert f[f.method == "elevation_document"].doc_id.notna().all()
    assert ((z.source_id.fillna("") != "") | (z.rule.fillna("") != "")).all()
    assert not (n.station == schema.PILOT).any() and not (f.station == schema.PILOT).any()
    assert set(f.station) <= set(st_all.station_id)
    # no vertex above the local IGN ground, across the twelve hubs
    cc = shapely.get_coordinates(f.geometry.values, include_z=True)
    rel = np.asarray(altitude(cc[:, 0], cc[:, 1]), float)
    dep = cc[:, 2] - rel
    assert not (dep > 0.01).any(), f"vertices above the IGN ground: {int((dep > 0.01).sum())} (max {np.nanmax(dep):.2f} m)"
    # sigma of the floors: at most half the distance between the ground and the lowest platform of the hub
    for p, d in res.items():
        fp = f[(f.hub == p) & f["type"].isin(["hall", "corridor"])]
        zq = [p_["z"] for e_ in set(d["m"].scales.values()) for p_ in e_.fixed.values()]
        ground_p = float(np.median([e_.ground for e_ in set(d["m"].scales.values())]))
        lim = (ground_p - min(zq)) / 2 if zq else None
        d["sigma_planchers"] = {"max": float(fp.sigma.max()) if len(fp) else None, "limit": lim,
                                "at_beyond": fp[fp.sigma > lim][["id", "type", "floor_level", "sigma", "method"]].to_dict("records") if lim and len(fp) else []}
    ctl = {}
    for p, d in res.items():
        fp = f[f.hub == p]
        ctl[p] = {}
        for s, fs in fp.groupby("station"):
            for k, v in P.internal_checks(fs.drop(columns=["hub"]), None, None).items():
                ctl[p].setdefault(k, []).extend(v)
    if write:
        PARTS.mkdir(parents=True, exist_ok=True)
        f.drop(columns=["hub"]).to_parquet(PARTS / "features_hubs.parquet")
        z.to_parquet(PARTS / "z_hubs.parquet")
        n.drop(columns=["hub"]).to_parquet(PARTS / "nodes_hubs.parquet")
        e.drop(columns=["hub"]).to_parquet(PARTS / "edges_hubs.parquet")
        write_hubs_json(res, f)
        write_sources(res)
        report(res, f, z, n, e, ctl, ivs, duplicates)
    print(f"hubs: {len(f)} objects ({f['type'].value_counts().to_dict()}), {len(z)} elevations, {len(n)} nodes, {len(e)} edges")
    return res, f, z, n, e, ctl


def write_hubs_json(res, f):
    """One entry per exported hub (and only those). Historical fields unchanged; `quality` is « complet »,
    « accès et liaisons seulement » or « fragments » according to the rule of qualite_pole; `quality_detail` gives the measurements."""
    out = []
    for p, d in res.items():
        r = d["emp"]
        sts = d["sts"]
        lon, lat = TO_WGS.transform(float(sts.x.mean()), float(sts.y.mean()))
        sids = _list(r.station_ids)
        fp = f[f.hub == p]
        m = d["m"]
        cor = getattr(m, "connections", {})
        out.append({
            "id": p, "display_name": name_of(p),
            "station_id": sids[0], "station_ids": sids, "lines": _list(r.lines),
            "center": [round(lon, 6), round(lat, 6)], "footprint_south_west_north_east": _list(r.bbox_south_west_north_east),
            "objects_osm": d["n_obj"], "objects_models": int(len(fp)),
            "types": {k: int(v) for k, v in fp["type"].value_counts().items()},
            "quality": m.quality["quality"],
            "quality_detail": {k: v for k, v in m.quality.items() if k != "quality"},
            "large_hub": p in NAMES,
            "group_audit": r.group, "scale_floor_levels": m.mode_scale, "source_id": source_of(p),
            "prefix_ids": f"poles:{p}:",
            "split_floor_levels": [{"station": st_, "level_osm": L_, "decision": k_, "detail": t_}
                                  for st_, L_, k_, t_ in getattr(m, "journal_floor_levels", []) if L_ is not None],
            # known orders (KNOWN_ORDERS) checked against the fixed points of the scale: respected or contradicted, never imposed
            "known_orders": [{"decision": k_, "detail": t_} for st_, L_, k_, t_ in getattr(m, "journal_floor_levels", [])
                              if L_ is None and str(k_).startswith("order_")],
            "assumed_links": cor.get("links", []),
            "refused_links": _unique_refusal(cor.get("refusees", [])),
            "documented_connections": cor.get("documentees", []),
            "documented_halls": getattr(m, "halls_doc", []),
            "documented_annotations": getattr(m, "annotations", []),
            "written_checks": getattr(m, "written_checks", []),
            "vertical_links_written": getattr(m, "vertical_links", []),
            "written_floor_levels": getattr(m, "written_floor_levels", []),
            "written_grounds": getattr(m, "written_grounds", []),
            "lines_by_component_before": cor.get("before", []),
            "lines_by_component_after": cor.get("after", []),
            "isolated_components": getattr(m, "isolated", []),
        })
    OUTPUT_HUBS.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HUBS.write_text(json.dumps({"generated_by": "pipeline.export.hub_interiors", "hubs": out}, ensure_ascii=False, indent=1) + "\n")


def _unique_refusal(refusal):
    """One refused link per pair of line sets (the refusal repeats as the components grow)."""
    seen, out = set(), []
    for x in refusal:
        k = (tuple(x["lines_a"]), tuple(x["lines_b"]))
        if k in seen or k[::-1] in seen:
            continue
        seen.add(k)
        out.append(x)
    return out


def write_sources(res):
    """One source per raw OSM actually read by an exported hub (sha256 and date re-read from the .meta.json, otherwise recomputed)."""
    by_raw = defaultdict(list)
    for p in res:
        by_raw[RAW_HUB.get(p, f"data/raw/osm/poles_{p}.json")].append(p)
    out = []
    for raw_rel, hubs in by_raw.items():
        raw = ROOT / raw_rel
        stem = Path(raw_rel).stem
        meta = raw.with_name(stem + ".meta.json")
        meta = raw.with_name(raw.name + ".meta.json") if not meta.exists() else meta
        mt = json.loads(meta.read_text()) if meta.exists() else {}
        sha = mt.get("sha256") or (hashlib.sha256(raw.read_bytes()).hexdigest() if raw.exists() else None)
        only = len(hubs) == 1 and stem == f"poles_{hubs[0]}"
        title = (f"OSM: interiors of the hub {name_of(hubs[0])} (indoor, level, corridors, staircases, lifts, platforms, entrances)" if only
                 else f"OSM: interiors of the stations of batch {stem.replace('poles_', '')} ({', '.join(name_of(x) for x in hubs)})")
        out.append({
            "id": f"osm_{stem}", "title": title,
            "url": mt.get("url", "https://overpass-api.de/api/interpreter"), "format": "Overpass JSON",
            "license": "ODbL 1.0 (© les contributeurs d'OpenStreetMap)", "republishable": "yes",
            "date": mt.get("date_download"), "sha256": sha, "access": "ok", "access_state": "ok",
            "state_osm": mt.get("osm_base"), "file": raw_rel, "query": str(Path(raw_rel).with_suffix(".overpassql")),
            "layer": "pedestrian", "hubs": hubs,
            "note": ("Raw file extracted by pipeline.adapters.osm_hubs (" + ("one query per hub" if only else "one query per batch of stations")
                     + ", cache), read without modification. Geometry of halls, corridors, staircases and lifts exported by "
                     "pipeline.export.hub_interiors; elevations inferred from the OSM levels and the model platforms (never measured)."),
        })
    NEW_SOURCES.parent.mkdir(parents=True, exist_ok=True)
    NEW_SOURCES.write_text("# New sources of the poles_interieurs batch (raw OSM of the hubs). Does not modify SOURCES.yaml.\n"
                            + yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=120))


# ------------------------------------------------------------------------------------------------ rapport
def other_report(w, other, no, f, n, e, ctl):
    """Stations outside the twelve large hubs: one row per exported hub, then the list of hubs without an interior."""
    w("## Other stations: summary\n")
    w("One row per hub (one station, or a few interchange stations grouped by the extraction). Columns: underground OSM objects "
      "counted for the existence rule; exported objects by type (halls / corridors / staircases / escalators / "
      "lifts); assumed share in objects and in metres (linear objects); graph components of at least 2 nodes; lines with a platform "
      "connected to the surface out of the hub's underground lines; assumed links drawn / refused.\n")
    w("| hub | name | quality | underground OSM objects | hal/cor/sta/esc/lif | assumed (objects) | assumed (m) | components | platforms connected to the surface | links drawn / refused |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    order = ORDER_QUALITIES
    for p, d in sorted(other.items(), key=lambda t: (order[t[1]["m"].quality["quality"]], -t[1]["m"].quality["objects_underground_osm"], t[0])):
        q = d["m"].quality
        cnt = f[f.hub == p]["type"].value_counts()
        all_ = q["underground_lines"]
        rel = [l for l in q["linked_lines_surface"]]
        cor = getattr(d["m"], "connections", {})
        w(f"| {p} | {name_of(p)} | {q['quality']} | {q['objects_underground_osm']} | "
          f"{cnt.get('hall', 0)}/{cnt.get('corridor', 0)}/{cnt.get('stair', 0)}/{cnt.get('escalator', 0)}/{cnt.get('elevator', 0)} | "
          f"{q['assumed']} ({q['assumed_part_objects']:.0%}) | {q['assumed_meters']:.0f} ({q['assumed_part_meters']:.0%}) | {q['components']} | "
          f"{', '.join(rel) or '–'} / {', '.join(all_) or 'aucune (surface)'} | "
          f"{len(cor.get('links', []))} / {len(_unique_refusal(cor.get('refusees', [])))} |")
    w("")
    lz = [(p, x) for p, d in other.items() for x in getattr(d["m"], "connections", {}).get("links", [])]
    if lz:
        w(f"Assumed links drawn outside the large hubs: {len(lz)}, {sum(x['length_plan_m'] for _, x in lz):.0f} m in plan; "
          f"evidence: {', '.join(f'{k} {v}' for k, v in Counter(x['source_id'] for _, x in lz).most_common())}; the longest: "
          + "; ".join(f"{p} {'/'.join(x['lines_a'])} - {'/'.join(x['lines_b'])} {x['distance_m']:.0f} m"
                      for p, x in sorted(lz, key=lambda t: -t[1]["distance_m"])[:6]) + ".\n")
    rf = [(p, x) for p, d in other.items() for x in _unique_refusal(getattr(d["m"], "connections", {}).get("refusees", []))]
    if rf:
        w(f"Attested links refused outside the large hubs: {len(rf)} ("
          f"{sum(1 for _, x in rf if x['rationale'].startswith('would cut'))} would cut a track at the same level, "
          f"{sum(1 for _, x in rf if x['rationale'].startswith('plus de'))} too long): "
          + "; ".join(f"{p} {'/'.join(x['lines_a'])} - {'/'.join(x['lines_b'])}" for p, x in sorted(rf, key=lambda t: t[0])) + ".\n")
    cx = [(p, k, v) for p in sorted(other) for k, v in sorted(ctl.get(p, {}).items()) if v]
    w("Internal checks (pilot rules, per station; flagged, non-blocking) outside the large hubs: "
      + ("; ".join(f"{p} : {k} {len(v)}" for p, k, v in cx) if cx else "no deviation") + ".\n")
    w("## Hubs extracted without an exported interior\n")
    w(f"{len(no)} hubs: OSM does not describe at least {THRESHOLD_OBJECTS_OSM} usable underground passenger objects there (often: entrances "
      "and platforms only, surface or elevated station, or a few objects at a negative level without a link). In parentheses, the objects "
      "kept underground, when there are any.\n")
    w(", ".join(f"{p}" + (f" ({d['existence']['objects_underground_osm']})" if d["existence"]["objects_underground_osm"] else "")
                for p, d in sorted(no.items())) + ".\n")


def report_halls(w, res):
    """Section « documented halls »: written existence, what is assumed, checks (order, tracks under the hall)."""
    tab = documented_halls()
    if not tab:
        return
    w("## Halls documented by texts\n")
    w(f"Versioned table `{HALLS_DOC.relative_to(ROOT)}`: {len(tab)} halls named by public texts and missing from OSM. "
      "Existence, name, date (and dimensions or level relative to the platform when they are written): documented. Position, orientation, "
      "typical footprint and level: assumed unless stated, labelled in `doc_part` (« written: …; assumed: … »), object `assumed`. "
      "The position comes only from facts written or observed in words (exit of the same name, side and order along the platforms); "
      "no diagram copied or measured. The halls are added after the existence rule (they do not create an interior).\n")
    w("| hall | hub | status | footprint | floor (m) | written order | notes |")
    w("|---|---|---|---|---|---|---|")
    seen = {t["id"]: (p, t) for p, d in res.items() for t in getattr(d["m"], "halls_doc", [])}
    for s in tab:
        p, t = seen.get(s["id"], (s["hub"], None))
        if not t:
            w(f"| {s['id']} | {p} | hub not exported | — | — | — | — |")
            continue
        z_ = f"{t['z_floor']:.2f}" if t.get("z_floor") is not None else "—"
        w(f"| {s['id']} | {p} | {t['status']} | {t.get('dimensions') or '—'}{' (written)' if t.get('written_dimensions') else ''} | {z_} | "
          f"{t.get('check_order') or '—'} | {' ; '.join(t.get('notes') or []) or '—'} |")
    w("")


def report_annotations(w, res):
    """Section « documented annotations »: OSM objects described by texts, height and length checks."""
    tab = documented_annotations()
    if not tab:
        return
    w("## OSM objects annotated by texts\n")
    w(f"Versioned table `{ANNOT_DOC.relative_to(ROOT)}`: {len(tab)} entries. The objects are drawn by OSM: they receive the written "
      "name (if they have none), the short text, the « written / assumed » heading and the facts; nothing is added or moved. The "
      "match between the OSM object and the object of the text is assumed unless stated. Written heights (offset of two elevations of the "
      "same figure, written staircase height difference) and written lengths are CHECKS: deviation reported, never corrected.\n")
    w("| annotation | hub | annotated objects | height check (written / model / deviation, m) | written elevation (written / model / deviation, m) | length (object / written, m) |")
    w("|---|---|---|---|---|---|")
    seen = {t["id"]: (p, t) for p, d in res.items() for t in getattr(d["m"], "annotations", [])}
    for a in tab:
        p, t = seen.get(a["id"], (a["hub"], None))
        if not t:
            w(f"| {a['id']} | {p} | hub not exported | — | — | — |")
            continue
        ctl = "<br>".join(f"{c['top']} - {c['bottom']} : {_fr(c['written_dz'])} / "
                          + (f"{c['dz_model']:.2f} / {c['deviation_m']:+.2f}" if c["dz_model"] is not None else "—") for c in t["checks"]) or "—"
        lg = "<br>".join(f"{l['object']} ({l['measured']}) : {l['length_object_m']:.0f} / {_fr(l['written_length_m'])} ({l['deviation']:+.0%})"
                         for l in t["lengths"]) or "—"
        ngf = "<br>".join(f"{c['object']} : {_fr(c['z_written'])} / " + (f"{c['z_model']:.2f} / {c['deviation_m']:+.2f}" if c["z_model"] is not None else "—")
                          for c in t.get("checks_ngf") or []) or "—"
        w(f"| {a['id']} | {p} | {t['annotated_objects']}{' (absents : ' + ', '.join(t['missing']) + ')' if t['missing'] else ''} | {ctl} | {ngf} | {lg} |")
    w("")
    for a in tab:
        if a.get("disagreements") or a.get("note"):
            w(f"- {a['id']} : " + " ; ".join([f"disagreement kept: {x}" for x in a.get("disagreements") or []] + ([a["note"]] if a.get("note") else [])))
    w("")


def report_written_checks(w, res):
    """Section « written checks »: height differences, depths, orders and named levels compared with the model (never imposed)."""
    tab = written_checks_table()
    if not tab:
        return
    w("## Written checks (height differences, depths, orders, named levels)\n")
    w(f"Versioned table `{CHECKS_DOC.relative_to(ROOT)}`: {len(tab)} checks. Deviation = model - written (0 within a range or "
      f"beyond a bound that is met); disagreement beyond {_fr(THRESHOLD_DISAGREEMENT)} m, or order not met. Nothing is corrected.\n")
    w("| check | hub | type | ends or object | written | model | deviation / verdict |")
    w("|---|---|---|---|---|---|---|")
    seen = {t["id"]: (p, t) for p, d in res.items() for t in getattr(d["m"], "written_checks", [])}
    for c in tab:
        p, t = seen.get(c["id"], (c["hub"], None))
        if not t:
            w(f"| {c['id']} | {p} | {c['type']} | hub not exported | — | — | — |")
            continue
        if t["type"] == "dz":
            ecr = (_fr(t["written_dz"]) if t["written_dz"] is not None else
                   f"{_fr(t['dz_min']) if t['dz_min'] is not None else '…'} to {_fr(t['dz_max']) if t['dz_max'] is not None else '…'}")
            mod = f"{t['dz_model']:.2f}" if t["dz_model"] is not None else "—"
            ver = (f"{t['deviation_m']:+.2f}" + (" **disagreement**" if t["disagreement"] else "")) if t["deviation_m"] is not None else "not checked"
            w(f"| {c['id']} | {p} | height difference | {t['top']} - {t['bottom']} | {ecr} | {mod} | {ver} |")
        elif t["type"] == "order":
            mod = f"{t['dz_model']:+.2f}" if t["dz_model"] is not None else "—"
            ver = "not checked" if t["held"] is None else ("held" if t["held"] else "**NOT held**")
            w(f"| {c['id']} | {p} | order | {t['top']} above {t['bottom']} | above | {mod} | {ver} |")
        else:
            mod = (f"{t['z_model']:.2f} m, level OSM {_fr(t['level_osm']) if t['level_osm'] is not None else '—'}"
                   + (f", {_fr(t['under_street_m'])} m below the street, {_fr(t['height_by_floor_level_m'])} m per level" if t.get("under_street_m") is not None else ""))
            w(f"| {c['id']} | {p} | niveau ({t['group']}) | {t['object']} | {t['written_floor_level']} | {mod} | "
              + ("**" + t["note_ordre"] + "**" if t.get("note_ordre") else "reported") + " |")
    w("")


def documented_report(w, res):
    """Section « documented interchanges »: per corridor, what is written, what is drawn, the deviation."""
    tab = documented_connections()
    w("## Documented interchanges\n")
    w(f"Versioned table `{CORRESP_DOC.relative_to(ROOT)}`: {len(tab)} corridors described by public texts (night campaign, "
      "D-021; copyrighted documents: facts only, no plan copied, no value measured on a drawing). Each entry cites "
      "its source facts (checked at load time). These corridors are drawn BEFORE the generic links: the table suffices as "
      "evidence of existence, the stated end (« bout est de la salle ») places the start at the corresponding end of the model platform "
      "(assumed join along the platform), the level is set only if it is written without datum conversion (offset of two elevations of the "
      "same figure, depth below the ground, same level). The path in plan remains assumed (`assumed` true, `existence` « supposé », "
      "`evidence` « assumed path; … according to … »); the guards (300 m, track cut at the same level) apply, with fallback on less constrained "
      "variants. The drawn length is never adjusted: a deviation of more than "
      f"{DEVIATION_LENGTH_DOC:.0%} from the written length is flagged (the length of a piece of equipment, moving walkways, is only a lower "
      "bound). Attributes carried by the objects: `doc_id`, `doc_text`, `doc_part` (what comes from the text, what is assumed), "
      "`written_length`, `written_width`; the written width replaces the gauge on the corridor landing.\n")
    w("| corridor | hub | written | state | status | path: corridor / total in plan (m) | deviation |")
    w("|---|---|---|---|---|---|---|")
    seen = {}
    for p, d in res.items():
        for s in getattr(d["m"], "connections", {}).get("documentees", []):
            seen[s["id"]] = (p, s)
    flagged = []
    for t in tab:
        p, s = seen.get(t["id"], (t["hub"], None))
        written = text_doc(t)
        if (t.get("written_floor_level") or {}).get("text") and t["written_floor_level"]["text"] != "none":
            written += f" ; niveau : {t['written_floor_level']['text']}"
        status = s["status"] if s else ("pilot (pipeline/export/pilote_interieur.py): not modified" if t["hub"] == "pilot"
                                        else "hub not exported")
        tr = (s or {}).get("trace")
        lt = f"{tr['length_corridor_m']:.0f} / {tr['length_plan_m']:.0f}" if tr else "—"
        ec = "—"
        if tr and tr["deviation_length"] is not None:
            ec = f"{tr['deviation_length']:+.0%}" + (" FLAGGED" if tr["flagged_deviation"] else "")
            if tr["flagged_deviation"]:
                flagged.append((t["id"], tr, t))
        w(f"| {t['id']} | {p} | {written} | {t['state']} | {status} | {lt} | {ec} |")
    w("")
    for t in tab:
        p, s = seen.get(t["id"], (t["hub"], None))
        lines = []
        if s and s.get("trace"):
            tr = s["trace"]
            lines.append(f"stated end applied: start {'yes' if tr['elevation_a'] else 'no'}, arrival {'yes' if tr['elevation_b'] else 'no'}; "
                          f"written level applied: {'yes (landing at ' + format(tr['z_landing'], '.1f') + ' m)' if tr['floor_level'] else 'no'}; "
                          f"objects {', '.join(tr['ids'])}")
        lines += (s or {}).get("notes", [])
        lines += [f"disagreement kept: {x}" for x in t.get("disagreements") or []]
        if t.get("note"):
            lines.append(t["note"])
        if lines:
            w(f"- {t['id']} : " + " ; ".join(lines))
    w("")
    if flagged:
        w("Length deviations of more than " f"{DEVIATION_LENGTH_DOC:.0%} (path not distorted): " + " ; ".join(
            f"{i}: path {tr['length_corridor_m']:.0f} m for "
            + (f"{_fr(t['written_length_m'])} m written" if t.get("written_length_m") is not None else
               f"{_fr(t['length_equipment_m']['value'])} m of equipment written (lower bound)")
            + f" ({tr['deviation_length']:+.0%})" for i, tr, t in flagged) + ".\n")
    contradicted = [(p, l_) for p, d in res.items() for l_ in getattr(d["m"], "connections", {}).get("links", []) if l_.get("contredite_par")]
    if contradicted:
        w("Assumed links kept but contradicted by a text: " + " ; ".join(
            f"{p} {l_['ids'][0]} ({l_['contredite_par']})" for p, l_ in contradicted) + ".\n")


def report(res, f, z, n, e, ctl, ivs, duplicates):
    L3 = lambda g: _long3(shapely.get_coordinates(g, include_z=True))
    o = []
    w = o.append
    large = {p: d for p, d in res.items() if p in NAMES}
    other = {p: d for p, d in res.items() if p not in NAMES}
    no = INFO.get("no", {})
    cq = Counter(d["m"].quality["quality"] for d in res.values())
    w("# Interiors of the hubs and stations (outside the pilot)\n")
    w("Produced by `uv run python -m pipeline.export.hub_interiors` (reproducible; the platform elevations are re-read from "
      "`data/canonical/` on every run). Geometry source: OpenStreetMap (ODbL), `osm_poles_<hub>` for the twelve large "
      "hubs extracted one by one, `osm_poles_lot_<nn>` for the stations extracted in batches. "
      f"Objects present in several footprints: {duplicates}, kept once (hub whose footprint contains them, then nearest "
      "station, distance taken to the station point or to its model platforms). Objects already modelled by the Châtelet-Les Halles pilot, "
      "removed from the hubs (the pilot keeps priority): "
      + (", ".join(f"{k} {v}" for k, v in sorted(INFO.get("removed_pilot", {}).items(), key=lambda t: -t[1])) or "none") + ".\n")
    w(f"**{len(res)} hubs or stations have an exported interior** ({len(large)} large hubs, {len(other)} others): "
      + ", ".join(f"{cq.get(k, 0)} « {k} »" for k in ("complete", "access_links_only", "fragments"))
      + f"; {len(no)} extracted hubs have no interior (existence rule below). Exported objects: {len(f)} "
      f"({', '.join(f'{k} {v}' for k, v in f['type'].value_counts().items())}), of which {int(f.assumed.sum())} assumed.\n")
    w("## Existence rule and quality\n")
    w(f"- **Existence**: a hub has an exported interior (and an entry in `hubs.json`) only if OSM describes at least "
      f"{THRESHOLD_OBJECTS_OSM} underground passenger objects there (hall, corridor, staircase, escalator or lift from an OSM object, with a "
      "level below the surface), counted after the filters and BEFORE any interchange repair. Below that, nothing is exported: "
      "no typical interior, no passage between platforms, no assumed link. The repairs apply only to the retained hubs.")
    w(f"- **Quality**: « complet » if at least {THRESHOLD_COMPLETE} underground OSM objects, at most {ASSUMED_PART_COMPLETE:.0%} of "
      "assumed objects and all underground lines of the hub have a platform connected to the surface in the graph (an underground line without any "
      "platform in the model prevents « complet »); « fragments » if the assumed objects are the majority (more than "
      f"{ASSUMED_PART_FRAGMENTS:.0%} in number or in metres), if no component emerges at the surface, or if no line with an underground "
      "platform has a platform connected to the surface; otherwise « accès et liaisons seulement ». For a surface station (no underground "
      "line), « complet » means: underground passage described and connected to the surface.")
    w(f"- **Safeguards for assumed links** (all hubs): no link longer than {LINK_MAX:g} m in plan; no path that "
      f"would cut a model track in plan less than {GUARD_UNDER_RAIL:g} m below the rail or {GUARD_ON_RAIL:g} m above it (it is not known "
      f"whether it passes over or under): the {TRIALS_PAIRS} closest node pairs of the two components are tried in "
      "increasing distance, the first without conflict is kept, otherwise the link is refused and listed.")
    w(f"- **Station without a platform in the model**: an underground component without a transport tag is kept if it passes within "
      f"{NEAR_TRACKS_WITHOUT_PLATFORM:g} m in plan of the station's tracks (otherwise it would be discarded as a car park or neighbouring basement).\n")
    w("## Method and labels\n")
    w("- Underground only: objects with `level` < 0; at the surface, only the upper ends of links that go down, the entrances and "
      f"the level 0 paths shorter than {LONG_MAX_SURFACE:g} m that touch them. Aberrant levels (> 5 or < -10) ignored; "
      "fractional levels are mezzanines (interpolated floors).")
    w("- `level` is a storey index. Scale: fixed points = IGN ground (level 0, 10th percentile of the terrain above the underground nodes) "
      "and model platforms (median of the platforms of a level); non-monotonic points discarded (maximum-weight monotonic subset, "
      f"at least {DEVIATION_MIN_BY_FLOOR_LEVEL:g} m per level); even spacing between fixed points; below the lowest, typical storey "
      "height (`pieton_osm_level_hauteur_grand_pole` 5,0 m, or `_metro` 4,2 m for a metro-only hub). Scale per station as soon as two "
      f"platforms of the same level diverge by more than {DEVIATION_PLATFORMS_MAX:g} m or the fixed points of the hub are not monotonic.")
    w("- Labels: floor inferred from a level = `floor_level_converted`, sigma = half storey height + sigma of the supporting platform (+ half of "
      "the offset between platforms of the same level); below the last platform or without a platform = `heuristic`; way without level placed by its `layer` = "
      "`heuristic` (sigma + 1 m); surface = IGN DEM labelled `interpolated` (no `cited` or `elevation_document` value in this part). "
      "A floor on the same level as a platform takes the platform elevation if it stays between the neighbouring levels of the scale; otherwise it keeps "
      "the scale and the deviation is listed. No platform is moved.")
    w(f"- Flights: pilot geometry (escalators brought between 27 and 35°, fixed staircases lengthened beyond 35°, steps of "
      f"14 to 18 cm); if the OSM path exceeds {SLOPE_SUSPECT:g}° for the inferred height difference, the flight is `assumed` and its sigma "
      "widened by half the height difference. Heights: halls 3,0 m (gauge), bounded by the terrain minus 1 m and by the floor of a space "
      "above (minimum 2,5 m); corridors 2,5 m × 3,0 m unless OSM `width`.")
    w(f"- Graph: nodes at the ends and junctions, corridor / staircase / escalator / lift edges; contiguous spaces of the same level connected "
      f"(OSM contiguity, as in the pilot). No invented interchange: only a join of less than {JOIN_MAX:g} m between a free "
      "staircase or lift end and the platform of the same level is added, `assumed`.\n")
    w("## Summary of the twelve large hubs\n")
    w("| hub | quality | halls | corridors | staircases | escalators | lifts | assumed (objects) | assumed (m) | scale | components (≥ 2 nodes) | lines connected to each other |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    det = []
    for p, d in large.items():
        fp = f[f.hub == p]
        lin = fp[fp["type"] != "hall"]
        lg = np.array([L3(g) for g in lin.geometry]) if len(lin) else np.array([])
        sup_n = int(fp.assumed.sum())
        sup_m = float(lg[lin.assumed.to_numpy()].sum()) if len(lin) else 0.0
        ep = e[e.hub == p]
        np_ = n[n.hub == p]
        g = nx.Graph()
        g.add_nodes_from(np_.id)
        g.add_edges_from(zip(ep.u, ep.v))
        comps = [c for c in nx.connected_components(g) if len(c) >= 2]
        q = np_[np_["type"].isin(["platform_rer", "platform_metro"])]
        ln_comp = []
        for c in sorted(comps, key=len, reverse=True):
            ls = sorted({l for v in q[q.id.isin(c)].line.dropna() for l in str(v).split(";")})
            ac = int(np_[np_.id.isin(c) & (np_["type"] == "access")].feature_id.nunique())
            surf = int(np_[np_.id.isin(c) & (np_.floor_level == 0)].shape[0])
            if ls:
                ln_comp.append((ls, ac, len(c), surf))
        best = max(ln_comp, key=lambda t: len(t[0]))[0] if ln_comp else []
        cnt = fp["type"].value_counts()
        w(f"| {p} | {d['m'].quality['quality']} | "
          f"{cnt.get('hall', 0)} | {cnt.get('corridor', 0)} | {cnt.get('stair', 0)} | {cnt.get('escalator', 0)} | "
          f"{cnt.get('elevator', 0)} | {sup_n} ({sup_n / max(len(fp), 1):.1%}) | {sup_m:.0f} ({sup_m / max(lg.sum(), 1):.1%}) | "
          f"{d['m'].mode_scale} | {len(comps)} | {', '.join(best) or '–'} |")
        det.append((p, d, fp, ln_comp, comps, np_))
    w("")
    for p, d, fp, ln_comp, comps, np_ in det:
        m = d["m"]
        w(f"## {p} ({name_of(p)})\n")
        w(f"Stations: {', '.join(_list(d['emp'].station_ids))}; audit group: {d['emp'].group}. OSM objects of the hub: {d['n_obj']}; "
          f"exported objects: {len(fp)} ({', '.join(f'{k} {v}' for k, v in fp['type'].value_counts().sort_index().items())}); "
          f"nodes {len(np_)}, edges {int((e.hub == p).sum())}.\n")
        w(f"**Level scale: {m.mode_scale}.** " + (("Raisons : " + " ; ".join(m.reasons_scale) + ".") if m.reasons_scale else
                                                             "Platforms of the same level consistent and fixed points monotonic.") + "\n")
        views = []
        for s, ech in sorted(m.scales.items(), key=lambda t: t[0]):
            if any(ech is v for v in views):
                continue
            views.append(ech)
            names_st = [k for k, v in m.scales.items() if v is ech]
            w(f"Scale {ech.display_name} (stations {', '.join(names_st)}): reference ground {ech.ground:.1f} m; fixed points: "
              + (", ".join(f"level {L:g} = {p_['z']:.1f} m ({'/'.join(p_['lines'])}, platform sigma {p_['s']:.1f}{', deviation ' + format(p_['deviation'], '.1f') + ' m' if p_['deviation'] > 0.05 else ''})"
                           for L, p_ in sorted(ech.fixed.items(), reverse=True)) or "no platform at a negative level")
              + ("; discarded (non-monotonic): " + ", ".join(f"level {L:g} ({'/'.join(p_['lines'])}, {p_['z']:.1f} m)" for L, p_ in ech.discarded) if ech.discarded else "")
              + ".\n")
            lv = sorted({k for k in fp.floor_level.dropna().unique() if k < 0}, reverse=True)
            if lv:
                w("| level | elevation (m) | depth below the ref. ground (m) | method | sigma (m) |\n|---|---|---|---|---|")
                for L in lv:
                    et = ech.z(float(L))
                    w(f"| {L:g} | {et.z:.1f} | {ech.ground - et.z:.1f} | {et.m} | {et.s:.1f} |")
                w("")
        if m.deviations_platforms:
            w("Floors on the same level as a platform: " + "; ".join(
                f"level {x['level']:g} ({x['station']}) platform(s) {', '.join(x['platforms'][:2])}{'…' if len(x['platforms']) > 2 else ''} at {x['z_quai']:.1f} m, "
                f"scale {x['z_echelle']:.1f} m, kept: {x['kept']}" for x in m.deviations_platforms[:8]) + ("…" if len(m.deviations_platforms) > 8 else "") + ".\n")
        in_comp = set().union(*comps) if comps else set()
        isolated = int((np_["type"] == "landing").sum()) - int(np_[(np_["type"] == "landing")].id.isin(in_comp).sum())
        w(f"Graph: {len(comps)} components of at least 2 nodes, plus {isolated} isolated spaces (volume exported, no "
          "passage drawn to them).")
        for ls, ac, nn, surf in ln_comp[:6]:
            w(f"- component of {nn} nodes: platforms {', '.join(ls)}; {ac} entrances (model entrances); {surf} surface outlets (level 0 nodes).")
        lines_hub = sorted({l for v in d["platforms"].line for l in str(v).split(";")})
        reached = sorted({l for ls, *_ in ln_comp for l in ls})
        gap = [l for l in lines_hub if l not in reached]
        if gap:
            w(f"- lines without a platform connected to the graph: {', '.join(gap)} (platform without an OSM polygon with a level, or without a link reaching it).")
        if len(ln_comp) > 1:
            w("- interchanges not drawn in OSM between components: left disconnected (no invented link).")
        dg = d["diag"]
        w("")
        w("Pitfalls and deviations: " + "; ".join(x for x in [
            f"{len(dg['escaliers_niveaux_raccordes'])} staircases with a single or missing level completed by the connected paths" if dg["escaliers_niveaux_raccordes"] else "",
            f"{len(dg['escaliers_acces_deduits'])} entrance staircases without a level (one end on an underground corridor, the other on the street or an entrance) placed between that level and the surface" if dg["escaliers_acces_deduits"] else "",
            f"{len(dg['escaliers_un_seul_niveau_non_deduit']) } staircases with a single level that cannot be inferred, discarded" if dg["escaliers_un_seul_niveau_non_deduit"] else "",
            f"{len(dg['ascenseurs_niveaux_raccordes'])} lifts completed by the connected paths" if dg["ascenseurs_niveaux_raccordes"] else "",
            f"{len(dg['ascenseurs_sans_niveaux']) + len(dg['ascenseurs_non_rattaches'])} lifts without two usable stops" if dg["ascenseurs_sans_niveaux"] or dg["ascenseurs_non_rattaches"] else "",
            f"{len(dg['levels_aberrants'])} objects with an aberrant level (values ignored)" if dg["levels_aberrants"] else "",
            f"{len(dg['surface_ecartes'])} surface paths discarded" if dg["surface_ecartes"] else "",
            f"{len(dg['volees_inversees'])} flights whose OSM direction contradicts the elevations (reversed)" if dg["volees_inversees"] else "",
            f"{len(dg['volees_trop_raides_supposees'])} flights too steep for their path, assumed" if dg["volees_trop_raides_supposees"] else "",
            f"{len(dg['planchers_abaisses_sous_le_relief'])} floors lowered to stay below the terrain" if dg["planchers_abaisses_sous_le_relief"] else "",
            (f"{len(dg['planchers_au_dessus_sous_niveau'])} floors placed above a low sub-level (written overhang): "
             + ", ".join(f"level {x[2]:g} ({x[1]}) lowered by {x[4]:.2f} m onto sub-level {x[3]:g}" for x in dg["planchers_au_dessus_sous_niveau"]))
            if dg["planchers_au_dessus_sous_niveau"] else "",
            (f"{len(dg['planchers_au_dessus_sous_niveau_candidats'])} floors overhanging a low sub-level without a written source (not moved): "
             + ", ".join(f"level {x[2]:g} ({x[1]}) {x[4]:.2f} m, serait {x[5]:.2f} m" for x in dg["planchers_au_dessus_sous_niveau_candidats"]))
            if dg["planchers_au_dessus_sous_niveau_candidats"] else "",
            f"{len(m.joins)} assumed joins to a platform (< {JOIN_MAX:g} m)" if m.joins else "",
            f"{len(d['notes_h'])} halls whose bounded height fell below 2,5 m (brought back to 2,5 m: levels too close together)" if d["notes_h"] else "",
            f"{len(dg['bout_libre'])} link ends without an arrival space" if dg["bout_libre"] else "",
        ] if x) + ".\n")
        c = ctl.get(p, {})
        if c:
            w("Internal checks (pilot rules, per station): " + "; ".join(f"{k} {len(v)}" for k, v in sorted(c.items())) + ".\n")
    other_report(w, other, no, f, n, e, ctl)
    w("## Split storeys (sub-levels)\n")
    w("In a station, the platforms of the same `level` are grouped by line (effective line for a shared platform: the one whose "
      "single-line platforms in the station have the closest model elevation). Groups more than 4 m apart split the level: the "
      "high group keeps the level, each lower group becomes sub-level L - 0,25 k, with its platforms as fixed point; the original "
      "OSM level stays in the `level_osm` column. Floors attach to the sub-level of the platform connected on the flat, otherwise to the "
      "nearest platform in plan; at equal distance, upper sub-level, `heuristic`, sigma widened by half the difference. A group whose line "
      "is placed by OSM at another level (platform or track) is not split: the platform is discarded from the fixed points of that level (line wrongly "
      "assigned by the model). A line without a platform at a negative level is supported on the model tracks of the same level (rail + 1,0 m).\n")
    w("Known orders (safeguard, never an elevation): " + "; ".join(f"{o_['hub']} : {o_['below']} below {o_['above']} ({o_['source']})" for o_ in KNOWN_ORDERS) + ".\n")
    for p, d in large.items():
        for st_, L_, k_, t_ in getattr(d["m"], "journal_floor_levels", []):
            w(f"- {p} : {t_}")
    w("")
    w("## Capping at the ground, floor sigmas, isolated components\n")
    w("No object vertex is above the IGN ground directly over it (terrain interpolated at the point; assertion on all exported hubs). A staircase "
      "head that emerges is brought back to the ground; a hall is capped as a block at the lowest ground of its outline.\n")
    w("| hub | capped vertices (objects) | max excess before (m) | max floor sigma (m) | limit = (ground - lowest platform) / 2 (m) | floors beyond |")
    w("|---|---|---|---|---|---|")
    for p, d in large.items():
        pl = d["diag"]["plafonnes_au_sol"]
        sp = d.get("sigma_planchers", {})
        w(f"| {p} | {len(pl)} | {max((x[2] for x in pl), default=0):.2f} | {sp.get('max') or 0:.1f} | "
          f"{(sp.get('limit') or 0):.1f} | {len(sp.get('at_beyond', []))} |")
    w("")
    for p, d in large.items():
        sp = d.get("sigma_planchers", {})
        if sp.get("at_beyond"):
            nv = sorted({x["floor_level"] for x in sp["at_beyond"]})
            w(f"- {p}: {len(sp['at_beyond'])} floors beyond the limit, levels {', '.join(f'{x:g}' for x in nv if x == x)}; sigma of a "
              "floor = half storey height (2,5 m, position of the floor relative to the platform) + sigma of the fixed-point platform + half offset of the "
              "platforms of the level (+ widenings for same level, interpolation or heuristic below the last fixed point). No mixing "
              "of lines at the origin; at a shallow hub, this sum exceeds half the depth: the limit cannot be met without a "
              "measured elevation of the platforms.")
    w("")
    w("Components without a platform: discarded if none of their objects carries a public transport tag (`railway`, `public_transport`, "
      "`station`, `subway`, `train`, `network`…), kept otherwise. General rule, no identifier.\n")
    for p, d in large.items():
        for i_ in getattr(d["m"], "isolated", []):
            if i_["nodes"] < 5 and i_["decision"].startswith("kept"):
                continue
            w(f"- {p}: {i_['decision']}; {i_['nodes']} nodes, {i_['objects']} OSM objects, centre {i_['center']} (L93); names: "
              f"{', '.join(i_['names']) or 'none'}; levels {', '.join(i_['levels']) or 'none'}; transport tags: "
              f"{', '.join(i_['transport']) or 'none'} ; other: {', '.join(i_['other_tags'])}")
    w("")
    w("## Repaired interchanges\n")
    w("Evidence of existence required before any path: (a) same model station serving both lines (`regle:correspondance_supposee`); "
      "(b) Apur reference (`apur_station_transport`): a station that itself serves one of the lines is announced there with the other; "
      "(c) sentence of a cached Wikipédia article (`wikipedia_fr`, keyword re-read on every run). No cartometro fact or topology "
      "exists for these hubs (only `clh.json` in `data/interim/topologist/`). The components are connected along the shortest line "
      "(closest nodes in plan), starting with the closest attested pair; assumed flat corridor then assumed staircase "
      "with gauge slope (30°, step 0,16 m), perpendicular bend if the plan is too short. Ids `poles:<hub>:supp:`; "
      "`assumed` true, `heuristic`, sigma = largest sigma of the two ends + 2 m. A line missing from the OSM graph is supported on the "
      "model platform of the nearest station, otherwise on its track (rail + 1,0 m). The crossing of a track in plan is flagged "
      "(passage over or under assumed), not avoided.\n")
    w("| hub | lines per component before | after | links added | length in plan (m) |")
    w("|---|---|---|---|---|")
    for p, d in large.items():
        c_ = getattr(d["m"], "connections", {})
        lz = c_.get("links", [])
        w(f"| {p} | {' ; '.join('/'.join(x) for x in c_.get('before', []))} | {' ; '.join('/'.join(x) for x in c_.get('after', []))} | "
          f"{len(lz)} | {sum(x['length_plan_m'] for x in lz):.0f} |")
    w("")
    for p, d in large.items():
        c_ = getattr(d["m"], "connections", {})
        for x in c_.get("links", []):
            w(f"- {p}: {'/'.join(x['lines_a'])} - {'/'.join(x['lines_b'])}: {x['distance_m']:.0f} m in plan between components, "
              f"height difference {x['height_difference_m']:.1f} m; evidence: {x['evidence']}" + ("; MORE THAN 300 M, to be checked" if x["long"] else ""))
        for x in _unique_refusal(c_.get("refusees", [])):
            w(f"- {p}: attested link NOT drawn {'/'.join(x['lines_a'])} - {'/'.join(x['lines_b'])}: {x['rationale']}")
        for a_, b_, dd_ in c_.get("attested_non", []):
            w(f"- {p}: probable interchange not attested in the project sources: {'/'.join(a_)} - {'/'.join(b_)} ({dd_} m)")
        if len(c_.get("after", [])) > 1:
            w(f"- {p}: lines left in separate components for lack of written evidence: "
              + " ; ".join("/".join(x) for x in c_["after"]))
        for l_, s_, g_, id_, z_ in d["diag"]["appuis_lignes_absentes"]:
            w(f"- {p}: line {l_} missing from the OSM graph, supported on the model {g_} {id_} ({s_}, {z_:.1f} m)")
    w("")
    documented_report(w, res)
    report_halls(w, res)
    report_annotations(w, res)
    report_written_checks(w, res)
    report_vertical_links(w, res)
    ced = INFO.get("cedes_par_grands", {})
    if ced:
        w("## Effect of deduplication on the twelve large hubs\n")
        w("Passenger objects (corridors, staircases, lifts, spaces) listed in the footprint of a large hub but attached to a neighbouring "
          "station now extracted, which is closer (station point or platform): " + "; ".join(
              f"{a} -> {b} : {v}" for (a, b), v in sorted(ced.items(), key=lambda t: -t[1])) + ". These objects are modelled in the "
          "hub of the neighbouring station if it passes the existence rule, otherwise nowhere.\n")
    w("## Entrances: open contributions (IDFM, Plan de voirie de Paris)\n")
    w("Module `pipeline/export/contributed_accesses.py`, called here; details and manual check: "
      "`reports/modeleur-interieurs/contributed_accesses.md`. The entrances remain objects of the network part (OSM); their added "
      "attributes and their shape are in `data/interim/hubs/access_contributions.parquet`, applied by `pipeline.export.tiles`, and the "
      "added entrances in `data/interim/parts/features_access_idfm.parquet` (without node or edge).")
    for l in contributed_accesses.lines_report(INFO.get("contributed_accesses") or {"present": False}):
        w(l)
    w("- Attribution : " + " ; ".join(contributed_accesses.ATTRIBUTIONS) + ".\n")
    w("## Limites\n")
    w("- Floor elevations are conversions of `level` supported on the model platforms, themselves often `heuristic` or "
      "`floor_level_converted` with sigmas of several metres: the shape (what is above what, where the corridors are) is reliable, the elevation is not.")
    w("- Where the model places platforms of the same level at very different elevations, the level is split (see above); the "
      "flights between distant sub-levels often become too steep for their OSM path and are then marked as assumed.")
    w("- Hall heights and widths: gauges, never measured. `indoor=room` spaces (shops, premises) are not exported.")
    w("- Interchanges missing from OSM: drawn only if attested (see above), path assumed along the shortest line; no published "
      "interchange time was used as a check (none is available and verified).")
    w("- Attachment of an object present in several footprints: to the nearest (station point or model platform), object by "
      "object; a continuous OSM network can thus be shared between two neighbouring hubs. Doubtful case: the underpass « sortie "
      "Château-Landon » (under the tracks of the gare de l'Est) now goes to the chateau_landon hub (nearest station) and no "
      "longer to gare_du_nord.")
    w("- Nothing is taken from the axonometric drawings or from cartometro. No inaccessible source: everything comes from the raw files already on disk.")
    REPORT.write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    build()
