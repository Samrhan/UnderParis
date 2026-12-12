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
    """Source identifier of the raw OSM of a hub: `osm_` + file name (`osm_poles_<pôle>` for a hub extracted alone,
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

    def __init__(self, display_name, ground_ref, points, h, h_id, hub):
        self.display_name, self.ground, self.h, self.h_id, self.hub = display_name, float(ground_ref), h, h_id, hub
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
            return Lbl(self.ground, "interpolated", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude")
        fx = dict(self.fixed)
        if L in fx:
            p = fx[L]
            return Lbl(p["z"], "floor_level_converted", h2 + p["s"] + p["deviation"] / 2, p["anc"], src,
                        f"level {L:g}: elevation of the platforms of this level re-read from the model ({', '.join(p['lines'])}; "
                        f"{p['z']:.1f} m{', deviation between platforms ' + format(p['deviation'], '.1f') + ' m' if p['deviation'] > 0.05 else ''}); "
                        f"scale {self.display_name}" + (f" ; {p['note']}" if p.get("note") else ""))
        pts = [(0.0, self.ground, 0.5, None, "sol IGN")] + [(Lf, p["z"], p["s"] + p["deviation"] / 2, p["anc"], f"quais {'/'.join(p['lines'])}")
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
]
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
            if l2 <= elsewhere and not (l2 & l1):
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
            gen = set(f_.link_kind) if "genre" in f_ else {"platform"}
            note = None
            if len(fusion) > 1:
                note = (f"OSM level {L:g} split ({'top' if k == 0 else 'sous-niveau ' + str(k)}): platforms "
                        f"{'/'.join(sorted({ln[i] for i in f_.id}))}")
            if "voie" in gen:
                note = ((note + " ; ") if note else "") + ("supported by the OSM tracks of this level (no platform with a level for the line): "
                                                           "model rail + 1,0 m")
            pt = _point(f_, ln, L, k, note)
            if key in out:      # same key in two stations: concatenation (common scale)
                prev = out[key]
                zs = list(platforms[platforms.id.isin(prev["platforms"] + pt["platforms"])].zq)
                pt = dict(pt, z=float(np.median(zs)), s=max(prev["s"], pt["s"]), deviation=float(np.ptp(zs)),
                          platforms=sorted(set(prev["platforms"] + pt["platforms"])), lines=sorted(set(prev["lines"] + pt["lines"])),
                          stations=sorted(set(prev["stations"] + pt["stations"])), m=_worst(prev["m"], pt["m"]),
                          anc=";".join(x for x in {prev["anc"], pt["anc"]} if x) or None, note=prev["note"] or pt["note"])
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
                journal.append(("*", None, "order_ok" if ok else "ordre_inverse",
                                f"known order {o_['below']} below {o_['above']} ({o_['source']}): "
                                + ("respected by the fixed points" if ok else "CONTRADICTED by the model fixed points, to be reviewed")
                                + f" ({o_['below']} {min(zd):.1f}-{max(zd):.1f} m, {o_['above']} {min(zu):.1f}-{max(zu):.1f} m)"))
    return out, sub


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
    ech_hub = Scale(f"common to hub {m.hub}", ground_ref(underground), pts_hub, h, h_id, m.hub)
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
                scales[s] = Scale(f"of station {s}", ground_ref(cl) if cl else float(np.median(sts[sts.station_id == s].ground)), pf, h, h_id, m.hub)
            else:
                scales[s] = ech_hub
        mode = "per station"
    else:
        for s in sorted(set(sts.station_id)):
            scales[s] = ech_hub
        mode = "common to the hub" if not reasons else "common (a single station; fixed points sorted)"
    m.scales, m.ech_hub, m.mode_scale, m.reasons_scale, m.h_id = scales, ech_hub, mode, reasons, h_id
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
            if ks:
                L = sorted(ks.items(), key=lambda t: (-t[1], -t[0]))[0][0]
                comment = f"attached to sub-level {L:g} by the platform on the same level"
            else:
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
        base = ech.z(L)
        if len(keys_L) > 1:
            base = Lbl(base.z, "heuristic" if ambiguous is not None else base.m, base.s + (ambiguous or 0.0), base.a, base.src,
                        base.r + " ; " + comment)
        rule_pl = "scale"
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
            if base.z > zmax and rule_pl != "platform":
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
LONG_LINK = 300.0
LINK_MAX = 300.0          # m: beyond this, an assumed link is not drawn (« refusées » list)
TRIALS_PAIRS = 200          # node pairs tried in increasing distance before refusing a link
FREE_JUNCTION = 60.0
# Vertical clearance of an assumed path that crosses a track in plan (minimum gauge values, cautious: only a
# clear conflict is refused): above, rail -> crown of a single-track tunnel + slab; below, corridor + slab + 0.5 m
# of track bed.
GUARD_ON_RAIL = float(table()["metro_tunnel_cmp_1v_hauteur_rail_cle"]["min"]) + float(table()["pieton_dalle_epaisseur"]["min"])
GUARD_UNDER_RAIL = (float(table()["pieton_couloir_hauteur_sous_plafond"]["min"]) + float(table()["pieton_dalle_epaisseur"]["min"]) + 0.5)
_TRACKS = {}


def traverses_a_floor_level(seg, ignore=()):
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
            if -GUARD_UNDER_RAIL < gap < GUARD_ON_RAIL:
                out.append((str(_TRACKS["ids"][j]), str(_TRACKS["lines"][j]), round(gap, 1)))
                break
    return out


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
        return None
    return by_station, evidence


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
                q = canon[(canon.station == s_) & (canon.line == l) & (canon["type"] == link_kind)]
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
                A = [k for k in cs[i][0]]
                B = [k for k in cs[j][0]]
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
        # without conflict is kept (it is the closest in the usual case, unchanged)
        order = np.argsort(d2, axis=None)[:TRIALS_PAIRS]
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
                         "long": dd > LONG_LINK, "free_junction": free})
    after = [sorted(ls) for _, ls, _ in comps()]
    m.connections = {"lines": lines_hub, "before": before, "after": after, "links": links,
                         "attested_non": attested_non, "refusees": refusal}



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
    b = shapely.box(*o.total_bounds).buffer(200)
    access = canon[(canon["type"] == "access") & (canon.layer == "pedestrian") & canon.id.str.startswith("osm:node:")]
    access = access[access.geometry.intersects(b)]
    access_ids = {int(i.split(":")[-1]) for i in access.id}
    o = preprocess(o, access_ids, diag)
    no_level = {int(i) for i, lv, lev in zip(o.osm_id, o.lv, o.level) if not floor_levels(lev)}
    m = ModelHub(hub, o, platforms, access, sts, diag)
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
    if m.existence["exporte"]:
        repair_connections(m, sids, canon, platforms, feats, zrows, nodes, edges, diag)
    else:
        m.connections = {"lines": [], "before": [], "after": [], "links": [], "attested_non": []}
    cap_at_ground(feats, zrows, nodes, diag)
    m.quality = quality_hub(m, feats, nodes, edges, platforms) if m.existence["exporte"] else None
    return m, platforms, sts, feats, zrows, nodes, edges, iv, notes_h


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


def existence(feats):
    n = sum(1 for d in feats if _underground_osm(d))
    by_type = Counter(d["type"] for d in feats if _underground_osm(d))
    return {"objects_underground_osm": n, "by_type": dict(by_type), "exporte": n >= THRESHOLD_OBJECTS_OSM}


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
    if (p_obj > ASSUMED_PART_FRAGMENTS or p_m > ASSUMED_PART_FRAGMENTS or not reached_surface
            or (required and not (set(required) & linked))):
        q = "fragments"
    elif n_osm >= THRESHOLD_COMPLETE and p_obj <= ASSUMED_PART_COMPLETE and set(all_) <= linked:
        q = "complete"
    else:
        q = "access_links_only"
    return {"quality": q, "objects": n_tot, "assumed": n_sup, "assumed_part_objects": round(p_obj, 3),
            "meters": round(m_tot, 1), "assumed_meters": round(m_sup, 1), "assumed_part_meters": round(p_m, 3),
            "components": len(comps), "lines": lines_hub, "lines_underground_platform": required, "underground_lines": all_, "reached_lines": sorted(reached),
            "linked_lines_surface": sorted(linked), "objects_underground_osm": n_osm}


def build(write=True):
    emp, o, canon, anc, st_all, duplicates = common_load()
    allf, allz, alln, alle, ivs = [], [], [], [], {}
    res, no = {}, {}
    t0 = time.time()
    for r in emp.itertuples():
        diag = defaultdict(list)
        m, platforms, sts, feats, zrows, nodes, edges, iv, notes_h = build_hub(r, o, canon, anc, st_all, diag)
        n_obj = int((o.hub == r.hub).sum())
        if not m.existence["exporte"]:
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
    assert not z.method.isin(["cited", "elevation_document"]).any() and not f.method.isin(["cited", "elevation_document"]).any()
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
            "assumed_links": cor.get("links", []),
            "refused_links": _unique_refusal(cor.get("refusees", [])),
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
    order = {"complete": 0, "access_links_only": 1, "fragments": 2}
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
          f"{sum(1 for _, x in rf if x['rationale'].startswith('couperait'))} would cut a track at the same level, "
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
      "`data/canonical/` on every run). Geometry source: OpenStreetMap (ODbL), `osm_poles_<pôle>` for the twelve large "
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
    w(f"- **Existence**: a hub has an exported interior (and an entry in `poles.json`) only if OSM describes at least "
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
    w("Known orders (safeguard, never an elevation): " + "; ".join(f"{o_['hub']} : {o_['below']} sous {o_['above']} ({o_['source']})" for o_ in KNOWN_ORDERS) + ".\n")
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
              f"{', '.join(i_['transport']) or 'none'} ; autres : {', '.join(i_['other_tags'])}")
    w("")
    w("## Repaired interchanges\n")
    w("Evidence of existence required before any path: (a) same model station serving both lines (`rule:correspondance_supposee`); "
      "(b) Apur reference (`apur_station_transport`): a station that itself serves one of the lines is announced there with the other; "
      "(c) sentence of a cached Wikipédia article (`wikipedia_fr`, keyword re-read on every run). No cartometro fact or topology "
      "exists for these hubs (only `clh.json` in `data/interim/topologist/`). The components are connected along the shortest line "
      "(closest nodes in plan), starting with the closest attested pair; assumed flat corridor then assumed staircase "
      "with gauge slope (30°, step 0,16 m), perpendicular bend if the plan is too short. Ids `poles:<pôle>:supp:`; "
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
    ced = INFO.get("cedes_par_grands", {})
    if ced:
        w("## Effect of deduplication on the twelve large hubs\n")
        w("Passenger objects (corridors, staircases, lifts, spaces) listed in the footprint of a large hub but attached to a neighbouring "
          "station now extracted, which is closer (station point or platform): " + "; ".join(
              f"{a} -> {b} : {v}" for (a, b), v in sorted(ced.items(), key=lambda t: -t[1])) + ". These objects are modelled in the "
          "hub of the neighbouring station if it passes the existence rule, otherwise nowhere.\n")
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
