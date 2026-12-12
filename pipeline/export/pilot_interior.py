"""« Pilot interior » part: passenger spaces of the Châtelet-Les Halles hub (volumes and pedestrian graph).

    uv run python -m pipeline.export.pilot_interior

Inputs: data/interim/osm/pilot_objects.parquet (OSM indoor), data/canonical/features.parquet (RER and
metro platforms, entrances: altitudes re-read on each run), IGN terrain, gauges, facts (data/interim/facts/,
data/interim/documentalist/poles_faits.jsonl), Verifier verdicts (reports/verification/), ENTITES.yaml.
Outputs: data/interim/parts/{features,z,nodes,edges}_pilote.parquet, data/interim/constraints.parquet,
reports/interior-modeler/clh.md.

Method (details and ambiguity choices in the report):
  1. Spaces: OSM polygons `indoor=area|corridor` (or pedestrian areas, or platforms) on a single negative level. One space = one
     « centre » node (hall, quai_rer, quai_metro, landing). The platforms already exist in the model: they are
     not redrawn, their altitude is re-read.
  2. Links: OSM ways `highway=steps` (stairs, or escalator if `conveying`), level walkways,
     lifts. One end of a link is attached to the space of the same level that contains it (0.75 m tolerance).
     Two spaces of the same level that touch are connected (OSM contiguity, counted separately).
  3. Altitudes: table of the hub's levels (section clh_3e0e p. 27: R0 to S4; level -5 = RER platforms of the model),
     fractional levels interpolated. A floor level with a metro platform outside the Forum zone
     takes the altitude of that platform. The surface takes the IGN terrain.
  4. Flights: an escalator is brought between 27 and 35 degrees (inclined part centred on the way if it
     is too long, extended around its middle if it is too short); a fixed staircase that is too steep is
     extended in the same way; its number of steps gives steps of 14 to 18 cm.
  5. What OSM does not give (platforms of lines 7 and 11, outside the fine extraction) is connected by an assumed
     corridor and staircase, under the street, from the nearest OSM corridor; the link is known from a
     text, the route is assumed.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
import yaml
from shapely import affinity
from shapely.ops import substring

from pipeline import schema
from pipeline.gauges import G, rule, table

ROOT = Path(__file__).resolve().parents[2]
OSM = ROOT / "data/interim/osm"
PARTS = ROOT / "data/interim/parts"
CANON = ROOT / "data/canonical"
REPORT = ROOT / "reports/interior-modeler/clh.md"
STATION = schema.PILOT

# ------------------------------------------------------------------------------------------------ parameters
# Level table: section of the Marguerite de Navarre entrance (clh_3e0e p. 27). Datum not written on the section
# (probably NGF): sigma 0.5 m.
FLOOR_LEVELS_DOC = {0: (35.5, "clh_3e0e_p27_1"), -1: (31.1, "clh_3e0e_p27_2"), -2: (27.0, "clh_3e0e_p27_3"),
               -3: (21.5, "clh_3e0e_p27_4"), -4: (17.6, "clh_3e0e_p27_5")}
SOURCE_SECTION = "clh_3e0e"
SIGMA_DOC = 0.5
SIGMA_FLOOR_LEVEL_FORUM = 0.8      # elevation of the section extended to the rest of the Forum by the OSM `level`
SIGMA_FLOOR_LEVEL_CHATELET = 1.5   # same table, 150-400 m from the section (Châtelet stations)
Y_ZONE = 6862455.0            # to the north: Forum and RER station (documented table); to the south: Châtelet stations
HALL = ("relation", 13878511)
ACCESS_NAVARRE = (5321652781, 9554596034, 9554596035)
RADIUS_NAVARRE = 30.0          # m: the elevations of the section apply « au droit de la place Marguerite de Navarre »
TOL = 0.75                    # m: attachment of one end of a link to a space
WIDE_TOL = 3.0
TOL_ASC = 3.0
TOL_LVL = 0.3                 # `level` deviation tolerated for an attachment
ANGLE_MIN, ANGLE_MAX, ANGLE_TYPE = 27.0, 35.0, 30.0
TREAD_MIN, TREAD_MAX, TREAD_TYPE = 0.14, 0.18, 0.16
COVER_MIN = 0.5          # m of cover above the ceiling of a space close to the surface
LONG_MAX_SURFACE = 30.0       # m: beyond this, a level-0 walkway is street, not an entrance
DISCARDED_FACTS_OF_OFFICE = {"clh_8e95_p15_5", "clh_8e95_p15_6", "clh_8e95_p15_7", "clh_8e95_p15_8"}  # fictitious signage
# Links known from a text only (platforms outside the fine OSM extraction): line -> (facts, source)
LINKS_TEXT = {
    "M7": (["clh_3e0e_p9_5", "clh_concertation2007_p1_20"], "clh_3e0e"),
    "M11": (["clh_3e0e_p9_5", "clh_concertation2007_p1_20"], "clh_3e0e"),
}
LINK_TEXT_DEFAULT = (["web_wikipedia_fr_gare_clh_web_18"], "web_wikipedia_fr_gare_clh")
RANK = {m: k for k, m in enumerate(schema.METHODS)}


# ------------------------------------------------------------------------------------------------ utilitaires
def floor_levels(s) -> tuple:
    if s is None or s != s:
        return ()
    out = []
    for x in str(s).replace(",", ";").split(";"):
        try:
            out.append(float(x))
        except ValueError:
            pass
    return tuple(sorted(set(out)))


def _num(s):
    try:
        return float(str(s).replace(",", ".").split()[0])
    except (ValueError, IndexError, AttributeError):
        return None


def _worst(*ms):
    return max(ms, key=lambda m: RANK[m])


class Lbl:
    """Labelled altitude: value, method, sigma, anchor, source, rule."""
    __slots__ = ("z", "m", "s", "a", "src", "r")

    def __init__(self, z, m, s, a, src, r):
        self.z, self.m, self.s, self.a, self.src, self.r = float(z), m, float(s), a, src, r

    def line(self, fid, idx):
        return (fid, idx, round(self.z, 3), self.m, round(self.s, 3), self.a, self.src, self.r)


def valid_facts() -> dict:
    """Facts from the readers and the documentalist, minus those the Verifier judges in disagreement."""
    rejected = set(DISCARDED_FACTS_OF_OFFICE)
    for f in sorted((ROOT / "reports/verification").glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except json.JSONDecodeError:
            continue
        for x in d if isinstance(d, list) else []:
            if isinstance(x, dict) and str(x.get("verdict", "")).lower().startswith("disagreement"):
                rejected.add(x.get("id"))
    facts = {}
    files = sorted((ROOT / "data/interim/facts").glob("*.jsonl")) + [ROOT / "data/interim/documentalist/poles_faits.jsonl"]
    for f in files:
        if not f.exists():
            continue
        for l in f.read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                facts[d["id"]] = d
    return {k: v for k, v in facts.items() if k not in rejected}, rejected


def entities_osm() -> dict:
    e = yaml.safe_load((ROOT / "ENTITIES.yaml").read_text())["entities"]
    out = {}
    for x in e:
        for ref in x.get("osm") or []:
            out[str(ref).replace("/", ":")] = x["id"]
    return out


# ------------------------------------------------------------------------------------------------ chargement
def load():
    o = gpd.read_parquet(OSM / "pilot_objects.parquet")
    o = o[o.geometry.notna()].copy()
    o["lv"] = o.level.map(floor_levels)
    o["t"] = o.tags.map(lambda s: json.loads(s) if isinstance(s, str) else {})
    fc = CANON / "features.parquet"
    canon = gpd.read_parquet(fc if fc.exists() else PARTS / "features_network.parquet")
    platforms = canon[(canon["type"] == "platform") & (canon.station == STATION) & canon.layer.isin(["rer", "metro"])]
    access = canon[(canon["type"] == "access") & (canon.layer == "pedestrian")]
    # anchor of each platform (published depth or elevation its altitude comes from), for the floors that inherit it
    fz = ROOT / "data/canonical/z_values.parquet"
    anc = {}
    if fz.exists():
        zc = pd.read_parquet(fz, columns=["feature_id", "anchor"])
        zc = zc[zc.feature_id.isin(set(platforms.id)) & (zc.anchor.fillna("") != "")]
        anc = zc.groupby("feature_id").anchor.first().to_dict()
    platforms = platforms.assign(anchor_z=[anc.get(i) for i in platforms.id])
    return o, platforms, access


# ------------------------------------------------------------------------------------------------ model
class Model:
    def __init__(self):
        self.o, self.platforms, self.access = load()
        self.facts, self.rejected = valid_facts()
        self.ent = entities_osm()
        self.nodes = {}          # key -> dict(x, y, L, kind, ...)
        self.arcs = []            # dict(u, v, type, genre, fid, ...)
        self.spaces = {}         # key ('s', type, id) -> dict
        self.lines = {}          # fid -> dict (linear feature: staircase, corridor, lift)
        self.stairwells = {}         # fid -> OSM staircase polygon (stairs=yes) spanning several levels
        self.diag = defaultdict(list)
        self.access_ids = {int(i.split(":")[-1]): i for i in self.access.id}
        self.access_z = {int(r.id.split(":")[-1]): float(r.geometry.z) for r in self.access.itertuples()}

    # -------------------------------------------------------------------------------------------- espaces
    def build_spaces(self):
        o = self.o
        zq = {r.id: (float(shapely.get_coordinates(r.geometry, include_z=True)[0, 2]), r) for r in self.platforms.itertuples()}
        for r in o[o.osm_type.isin(["way", "relation"])].sort_values(["osm_type", "osm_id"]).itertuples():
            g = r.geometry
            if g.geom_type not in ("Polygon", "MultiPolygon") or not r.lv:
                continue
            if r.t.get("stairs") == "yes":
                if r.lv[-1] - r.lv[0] > 0.35 and r.lv[-1] <= 0:
                    self.stairwells[f"osm:{r.osm_type}:{r.osm_id}"] = {"geom": g if g.is_valid else g.buffer(0), "lv": r.lv,
                                                                    "t": r.t, "osm_id": int(r.osm_id)}
                continue
            if r.lv[-1] - r.lv[0] > 0.35:
                continue
            L = round(float(np.mean(r.lv)), 2)
            fid = f"osm:{r.osm_type}:{r.osm_id}"
            platform = fid in zq
            if not platform and not (r.indoor in ("area", "corridor") or r.highway == "pedestrian"
                                 or r.railway == "platform" or r.public_transport == "platform"):
                continue
            if L > -0.4:
                continue
            if not g.is_valid:
                g = g.buffer(0)
            c = g.centroid
            if not g.contains(c):
                c = g.representative_point()
            key = ("s", r.osm_type, int(r.osm_id))
            self.spaces[key] = {
                "key": key, "fid": fid, "geom": g, "L": L, "indoor": r.indoor, "x": c.x, "y": c.y,
                "display_name": r.name if isinstance(r.name, str) else None, "platform": platform,
                "zquai": zq[fid][0] if platform else None, "rquai": zq[fid][1] if platform else None,
                "zone": "forum" if c.y >= Y_ZONE else "chatelet", "aire": g.area}
        keys = sorted(self.spaces)
        self._esp_keys = keys
        self._esp_tree = shapely.STRtree([self.spaces[k]["geom"] for k in keys])

    def spaces_a(self, pt, L, tol):
        """Spaces of level L (within TOL_LVL; L=None: all) less than tol from the geometry, from nearest to farthest."""
        out = []
        for i in self._esp_tree.query(pt.buffer(tol)):
            e = self.spaces[self._esp_keys[int(i)]]
            if L is not None and abs(e["L"] - L) > TOL_LVL:
                continue
            d = e["geom"].distance(pt)
            if d <= tol:
                out.append((round(d, 3), abs(e["L"] - L) if L is not None else 0.0, e["aire"], e["key"]))
        out.sort()
        return [x[3] for x in out if x[0] <= out[0][0] + 0.3]

    # -------------------------------------------------------------------------------------------- liaisons
    def build_lines(self):
        o = self.o
        w = o[(o.osm_type == "way") & o.highway.isin(["steps", "footway", "corridor", "path", "pedestrian"])
              & (o.geometry.geom_type == "LineString")].sort_values("osm_id")
        cand = []
        inferred = set()
        for r in w.itertuples():
            lv = r.lv
            if r.highway == "steps" and len(lv) < 2:
                lv2 = self._inferred_floor_levels(r)
                if lv2:
                    lv = lv2
                    self.diag["escaliers_niveaux_deduits"].append(int(r.osm_id))
                    inferred.add(int(r.osm_id))
            if not lv:
                lay = _num(r.layer)
                if (r.indoor == "yes" or r.tunnel == "yes") and lay is not None and lay < 0 and r.highway != "steps":
                    lv = (lay,)
                else:
                    if r.highway == "steps":
                        self.diag["escaliers_sans_niveau"].append(int(r.osm_id))
                    continue
            if lv[-1] > 0:
                continue
            ids = [int(i) for i in r.node_ids]
            xy = shapely.get_coordinates(r.geometry)
            if len(ids) != len(xy):
                continue
            slope = len(lv) >= 2
            if r.highway == "steps" and not slope:
                self.diag["escaliers_un_seul_niveau"].append(int(r.osm_id))
                continue
            if not slope and lv[0] == 0 and r.geometry.length > LONG_MAX_SURFACE:
                continue
            cand.append((r, lv, ids, xy, slope))
        # keys of the level walkways (to orient the flights)
        usage = Counter()
        for r, lv, ids, xy, slope in cand:
            if not slope:
                for i in ids:
                    usage[("n", i, lv[0])] += 1
        self._usage_flat = usage

        def anchorable(i, p, L):
            if ("n", i, L) in usage:
                return 1.0
            if L == 0:
                return 1.0 if i in self.access_ids else 0.4
            return 1.0 if self.spaces_a(shapely.Point(p), L, TOL) else 0.0

        for r, lv, ids, xy, slope in cand:
            fid = f"osm:way:{r.osm_id}"
            conv = isinstance(r.conveying, str) and r.conveying != "no"
            if r.highway == "steps":
                typ = "escalator" if conv else "stair"
            else:
                typ = "corridor"
            d = {"fid": fid, "type": typ, "osm_id": int(r.osm_id), "ids": ids, "xy": xy, "lv": lv, "slope": slope,
                 "conv": conv, "display_name": r.name if isinstance(r.name, str) else None, "t": r.t,
                 "largeur_osm": _num(r.t.get("width")), "treads_osm": _num(r.step_count),
                 "niveaux_deduits": int(r.osm_id) in inferred}
            if slope:
                lo, hi = lv[0], lv[-1]
                # direction: incline=up -> the first node is at the bottom
                s_top_of = anchorable(ids[0], xy[0], hi) + anchorable(ids[-1], xy[-1], lo)   # first node at the top
                s_top_f = anchorable(ids[-1], xy[-1], hi) + anchorable(ids[0], xy[0], lo)   # last node at the top
                inc = r.inclined if isinstance(r.inclined, str) else None
                if inc == "up":
                    top_end = not (s_top_of >= 1.5 and s_top_f < 0.5)
                elif inc == "down":
                    top_end = (s_top_f >= 1.5 and s_top_of < 0.5)
                else:
                    top_end = s_top_f > s_top_of
                    if s_top_f == s_top_of:
                        self.diag["sens_indetermine"].append(int(r.osm_id))
                if (inc == "up" and not top_end) or (inc == "down" and top_end):
                    self.diag["sens_incline_contredit"].append(int(r.osm_id))
                if top_end:
                    ids, xy = ids[::-1], xy[::-1]
                d.update(ids=ids, xy=xy, top=("n", ids[0], hi), bottom=("n", ids[-1], lo))
            self.lines[fid] = d
        # nodes and edges
        tally = Counter()
        for d in self.lines.values():
            if d["slope"]:
                tally[d["top"]] += 1; tally[d["bottom"]] += 1
            else:
                L = d["lv"][0]
                for k, i in enumerate(d["ids"]):
                    tally[("n", i, L)] += 2 if k in (0, len(d["ids"]) - 1) else 1
        for fid in sorted(self.lines):
            d = self.lines[fid]
            if d["slope"]:
                for key, p in ((d["top"], d["xy"][0]), (d["bottom"], d["xy"][-1])):
                    self._node_osm(key, p)
                self.arcs.append({"u": d["top"], "v": d["bottom"], "type": d["type"], "link_kind": "flight", "fid": fid,
                                  "origin": "osm"})
            else:
                L = d["lv"][0]
                guard = [k for k, i in enumerate(d["ids"])
                         if k in (0, len(d["ids"]) - 1) or tally[("n", i, L)] >= 2 or i in self.access_ids]
                cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d["xy"], axis=0).T))])
                for a, b in zip(guard[:-1], guard[1:]):
                    ka, kb = ("n", d["ids"][a], L), ("n", d["ids"][b], L)
                    self._node_osm(ka, d["xy"][a]); self._node_osm(kb, d["xy"][b])
                    if ka != kb:
                        self.arcs.append({"u": ka, "v": kb, "type": "corridor", "link_kind": "flat", "fid": fid,
                                          "origin": "osm", "long2d": float(cum[b] - cum[a])})

    def _inferred_floor_levels(self, r):
        """OSM staircase without a usable `level`: levels of the stairwell that contains it, otherwise of the spaces at its two ends."""
        g = r.geometry
        mil = g.interpolate(0.5, normalized=True)
        for fid in sorted(self.stairwells):
            t = self.stairwells[fid]
            if t["geom"].distance(mil) <= 0.5:
                return (t["lv"][0], t["lv"][-1])
        c = shapely.get_coordinates(g)
        a = self.spaces_a(shapely.Point(c[0]), None, TOL)
        b = self.spaces_a(shapely.Point(c[-1]), None, TOL)
        if a and b:
            la, lb = self.spaces[a[0]]["L"], self.spaces[b[0]]["L"]
            if abs(la - lb) > 0.35:
                return tuple(sorted((la, lb)))
        return ()

    def build_stairwells(self):
        """OSM staircase polygons (stairs=yes) without a `steps` way inside: flight drawn along the major axis."""
        flights = [shapely.LineString(d["xy"]).interpolate(0.5, normalized=True) for d in self.lines.values() if d["slope"]]
        tree = shapely.STRtree(flights) if flights else None
        for fid in sorted(self.stairwells):
            t = self.stairwells[fid]
            P = t["geom"]
            if tree is not None and any(P.distance(flights[int(i)]) <= 0.5 for i in tree.query(P.buffer(0.5))):
                continue
            lo, hi = t["lv"][0], t["lv"][-1]
            e_hi = self.spaces_a(P, hi, TOL) if hi != 0 else []
            e_lo = self.spaces_a(P, lo, TOL)
            if not e_lo or (not e_hi and hi != 0):
                self.diag["tremies_non_rattachees"].append(t["osm_id"])
                continue
            rect = P.minimum_rotated_rectangle
            if rect.geom_type != "Polygon":
                continue
            c = np.array(rect.exterior.coords)[:4]
            m = [(c[i] + c[(i + 1) % 4]) / 2 for i in range(4)]
            A, B = (m[0], m[2]) if np.hypot(*(m[0] - m[2])) >= np.hypot(*(m[1] - m[3])) else (m[1], m[3])

            def contact(es):
                if not es:
                    return None
                u = shapely.unary_union([self.spaces[k]["geom"] for k in es]).buffer(TOL)
                li = P.boundary.intersection(u)
                return None if li.is_empty else np.array([li.centroid.x, li.centroid.y])

            ch, cl = contact(e_hi), contact(e_lo)
            d = lambda p, q: float(np.hypot(*(p - q)))
            if ch is not None and cl is not None:
                top_A = d(A, ch) + d(B, cl) <= d(B, ch) + d(A, cl)
            elif cl is not None:
                top_A = d(B, cl) <= d(A, cl)
            else:
                top_A = True
            top, bot = (A, B) if top_A else (B, A)
            if d(top, bot) < 1.0:
                continue
            conv = str(t["t"].get("conveying", "no")) != "no"
            self.lines[fid] = {"fid": fid, "type": "escalator" if conv else "stair", "osm_id": t["osm_id"],
                                "ids": [], "xy": np.array([top, bot]), "lv": (lo, hi), "slope": True, "conv": conv,
                                "display_name": None, "t": t["t"], "largeur_osm": None, "treads_osm": _num(t["t"].get("step_count")),
                                "niveaux_deduits": False, "tremie": True,
                                "top": ("p", t["osm_id"], hi), "bottom": ("p", t["osm_id"], lo)}
            for key, p in ((self.lines[fid]["top"], top), (self.lines[fid]["bottom"], bot)):
                self.nodes[key] = {"x": float(p[0]), "y": float(p[1]), "L": key[2], "link_kind": "osm", "osm": None}
            self.arcs.append({"u": self.lines[fid]["top"], "v": self.lines[fid]["bottom"], "type": self.lines[fid]["type"],
                              "link_kind": "flight", "fid": fid, "origin": "osm"})

    def _node_osm(self, key, p):
        if key not in self.nodes:
            self.nodes[key] = {"x": float(p[0]), "y": float(p[1]), "L": key[2], "link_kind": "osm", "osm": key[1]}

    def _center(self, key):
        k = ("c",) + key[1:]
        if k not in self.nodes:
            e = self.spaces[key]
            self.nodes[k] = {"x": e["x"], "y": e["y"], "L": e["L"], "link_kind": "center", "space": key}
        return k

    def attach(self):
        """Link ends -> space of the same level; contiguous spaces of the same level."""
        for key in sorted(k for k in self.nodes if k[0] in ("n", "p")):
            n = self.nodes[key]
            if n["L"] == 0:
                continue
            pt = shapely.Point(n["x"], n["y"])
            es = self.spaces_a(pt, n["L"], TOL if key[0] == "n" else TOL + 0.5)
            deg = sum(1 for a in self.arcs if a["u"] == key or a["v"] == key)
            if not es and deg <= 1:
                es = self.spaces_a(pt, n["L"], WIDE_TOL)[:1]
                if es:
                    self.diag["rattachement_large"].append(key[1])
            if not es and deg <= 1:
                self.diag["bout_libre"].append((key[1], key[2]))
            for e in es:
                self.arcs.append({"u": key, "v": self._center(e), "type": "corridor", "link_kind": "in_space",
                                  "fid": self.spaces[e]["fid"], "origin": "osm"})
        # contiguity
        keys = self._esp_keys
        for i, ka in enumerate(keys):
            a = self.spaces[ka]
            for j in self._esp_tree.query(a["geom"].buffer(0.3)):
                j = int(j)
                if j <= i:
                    continue
                b = self.spaces[keys[j]]
                if abs(a["L"] - b["L"]) > 0.05:
                    continue
                inter = a["geom"].intersection(b["geom"])
                if inter.area > 2.0:
                    p = inter.representative_point()
                else:
                    li = a["geom"].boundary.intersection(b["geom"].buffer(0.25))
                    if li.is_empty or li.length < 1.5:
                        continue
                    parts = [g for g in getattr(li, "geoms", [li]) if g.geom_type == "LineString"]
                    if not parts:
                        continue
                    seg = max(parts, key=lambda g: g.length)
                    p = seg.interpolate(0.5, normalized=True)
                kj = ("j", ka[1], ka[2], keys[j][1], keys[j][2])
                self.nodes[kj] = {"x": p.x, "y": p.y, "L": a["L"], "link_kind": "contiguite"}
                for k in (ka, keys[j]):
                    self.arcs.append({"u": kj, "v": self._center(k), "type": "corridor", "link_kind": "in_space",
                                      "fid": self.spaces[k]["fid"], "origin": "osm_contiguity"})

    def build_elevators(self):
        o = self.o
        el = o[(o.highway == "elevator")].sort_values(["osm_type", "osm_id"])
        for r in el.itertuples():
            lv = [l for l in r.lv if l <= 0]
            if len(lv) < 2:
                self.diag["ascenseurs_sans_niveaux"].append(f"{r.osm_type}/{r.osm_id}")
                continue
            p = r.geometry if r.geometry.geom_type == "Point" else r.geometry.centroid
            fid = f"osm:{r.osm_type}:{r.osm_id}"
            if r.osm_type == "node" and int(r.osm_id) in self.access_ids:
                fid += ":ascenseur"          # the node is also a numbered entrance, already in the model under this identifier
            stops = []
            for L in sorted(lv, reverse=True):
                if L == 0:
                    stops.append((L, None))
                    continue
                es = self.spaces_a(r.geometry, L, TOL_ASC)
                if es:
                    stops.append((L, es[0]))
            if len(stops) < 2:
                self.diag["ascenseurs_non_rattaches"].append(f"{r.osm_type}/{r.osm_id}")
                continue
            self.lines[fid] = {"fid": fid, "type": "elevator", "osm_id": int(r.osm_id), "x": p.x, "y": p.y,
                                "stops": stops, "display_name": r.name if isinstance(r.name, str) else None, "t": r.t,
                                "slope": False, "osm_type": r.osm_type}
            prec, keys = None, []
            for L, e in stops:
                # a lift drawn as a node shares its graph nodes with the walkways that end at it
                k = ("n", int(r.osm_id), float(L)) if r.osm_type == "node" else ("a", r.osm_type, int(r.osm_id), L)
                keys.append(k)
                if k not in self.nodes:
                    self.nodes[k] = {"x": p.x, "y": p.y, "L": float(L), "link_kind": "osm" if k[0] == "n" else "elevator",
                                      "osm": int(r.osm_id) if r.osm_type == "node" else None}
                if e is not None and not any(a["u"] == k and a["v"] == ("c",) + e[1:] for a in self.arcs):
                    self.arcs.append({"u": k, "v": self._center(e), "type": "corridor", "link_kind": "in_space",
                                      "fid": self.spaces[e]["fid"], "origin": "osm"})
                if prec is not None:
                    self.arcs.append({"u": prec, "v": k, "type": "elevator", "link_kind": "elevator", "fid": fid,
                                      "origin": "osm"})
                prec = k
            self.lines[fid]["keys"] = keys

    def connect_surface(self):
        """Level-0 stops of lifts: attached to the nearest surface node (15 m), entrances first."""
        hauts = sorted((d["keys"][0] for d in self.lines.values() if d["type"] == "elevator" and d["keys"][0][-1] == 0), key=str)
        surf = [(k, n) for k, n in sorted(self.nodes.items(), key=lambda t: str(t[0]))
                if k[0] == "n" and n["L"] == 0 and k not in hauts]
        for k in hauts:
            n = self.nodes[k]
            if k[0] == "n" and k[1] in self.access_ids:      # the lift is itself a numbered entrance
                continue
            if sum(1 for a in self.arcs if (a["u"] == k or a["v"] == k) and a["link_kind"] != "elevator"):
                continue                                    # already connected by a level-0 walkway
            best = None
            for ks, s in surf:
                d = math.hypot(s["x"] - n["x"], s["y"] - n["y"])
                if d <= 15.0:
                    key_sorting = (0 if ks[1] in self.access_ids else 1, round(d, 2), ks[1])
                    if best is None or key_sorting < best[0]:
                        best = (key_sorting, ks)
            if best is None:
                # numbered entrance outside the graph less than 15 m away
                for i, fid in sorted(self.access_ids.items()):
                    g = self.access[self.access.id == fid].geometry.iloc[0]
                    d = math.hypot(g.x - n["x"], g.y - n["y"])
                    if d <= 15.0 and (best is None or d < best[0]):
                        best = (d, ("n", i, 0.0), g)
                if best is None:
                    continue
                self._node_osm(best[1], (best[2].x, best[2].y))
            fid = f"clh:surface:node:{k[1]}" if k[0] == "n" else f"clh:surface:{k[1]}:{k[2]}"
            self.lines[fid] = {"fid": fid, "type": "corridor", "slope": False, "surface_lien": (k, best[1]),
                                "display_name": "surface tie of the lift", "t": {}}
            self.arcs.append({"u": k, "v": best[1], "type": "corridor", "link_kind": "tie_surface", "fid": fid,
                              "origin": "osm_contiguity"})

    # -------------------------------------------------------------------------------------------- graphe
    def graph(self):
        g = nx.Graph()
        g.add_nodes_from(self.nodes)
        for a in self.arcs:
            g.add_edge(a["u"], a["v"])
        return g

    def restrict(self):
        """Keeps the component of the interchange hall; connects the metro platforms left outside it with an assumed route."""
        hall = ("c",) + HALL
        if hall not in self.nodes:
            self._center(("s",) + HALL)
        comp = nx.node_connected_component(self.graph(), hall)
        esp_by_fid = {e["fid"]: k for k, e in self.spaces.items()}
        inside, outside = [], []
        for r in self.platforms.sort_values("id").itertuples():
            k = esp_by_fid.get(r.id)
            (inside if k is not None and ("c",) + k[1:] in comp else outside).append(r)
        self._assumed_draw(comp, inside, outside)
        comp = nx.node_connected_component(self.graph(), hall)
        self.diag["espaces_hors_composante"] = sorted(self.spaces[n["space"]]["fid"] for k, n in self.nodes.items()
                                                      if k not in comp and n["link_kind"] == "center")
        self.diag["liaisons_hors_composante"] = sorted({a["fid"] for a in self.arcs if a["u"] not in comp
                                                        and a["link_kind"] in ("flight", "flat", "elevator")})
        self.nodes = {k: n for k, n in self.nodes.items() if k in comp}
        self.arcs = [a for a in self.arcs if a["u"] in comp and a["v"] in comp]
        fids = {a["fid"] for a in self.arcs}
        self.lines = {f: d for f, d in self.lines.items() if f in fids}

    def _assumed_draw(self, comp, inside, outside):
        """Metro platforms outside the component: assumed corridor then stairs from the nearest connected space."""
        self.assumed = []
        tokens = lambda r: set(str(r.line).split(";")) if isinstance(r.line, str) else set()
        linked = set().union(*[tokens(r) for r in inside]) if inside else set()
        by_line = defaultdict(list)
        for r in outside:
            g2 = shapely.force_2d(r.geometry)
            if any(tokens(q) & tokens(r) and g2.distance(shapely.force_2d(q.geometry)) <= 15.0 for q in inside):
                self.diag["quais_doublons_d_un_quai_relie"].append(r.id)     # platform edge drawn next to the polygon
                continue
            lab = ";".join(sorted(tokens(r) - linked)) or ";".join(sorted(tokens(r))) or "?"
            by_line[lab].append(r)
        if not by_line:
            return
        esp = [self.spaces[self.nodes[k]["space"]] for k in sorted(comp, key=str)
               if self.nodes[k]["link_kind"] == "center" and not self.spaces[self.nodes[k]["space"]]["platform"]]
        streets = _GraphStreets()
        for lab in sorted(by_line):
            rs = sorted(by_line[lab], key=lambda r: r.id)
            pts = []
            for r in rs:
                g2 = shapely.force_2d(r.geometry)
                pts.append(g2.interpolate(0.5, normalized=True) if g2.geom_type == "LineString" else
                           (g2.centroid if g2.contains(g2.centroid) else g2.representative_point()))
            target = shapely.MultiPoint(pts)
            e0 = min(esp, key=lambda e: (round(e["geom"].distance(target), 1), e["fid"]))
            if e0["geom"].distance(target) > 400.0:
                self.diag["quais_non_relies"].append(lab)
                continue
            k_a = int(np.argmin([e0["geom"].distance(q) for q in pts]))
            dep = shapely.ops.nearest_points(e0["geom"], pts[k_a])[0]
            facts, src = LINKS_TEXT.get(lab, LINK_TEXT_DEFAULT)
            facts = [f for f in facts if f in self.facts]
            kx, ky = ("x", lab), ("y", lab)
            self.nodes[kx] = {"x": dep.x, "y": dep.y, "L": e0["L"], "link_kind": "depart_suppose"}
            self.arcs.append({"u": kx, "v": self._center(e0["key"]), "type": "corridor", "link_kind": "in_space",
                              "fid": e0["fid"], "origin": "osm"})
            trace, mode = streets.path((dep.x, dep.y), (pts[k_a].x, pts[k_a].y))
            self.assumed.append({"line": lab, "platforms": rs, "pts": pts, "close": k_a, "space": e0, "facts": facts,
                                  "source": src, "trace": trace, "mode": mode, "kx": kx, "ky": ky})
            self.nodes[ky] = {"x": pts[k_a].x, "y": pts[k_a].y, "L": e0["L"], "link_kind": "palier_suppose"}   # moved later
            fc = f"clh:couloir_suppose:{lab}"
            self.lines[fc] = {"fid": fc, "type": "corridor", "slope": False, "assumed": self.assumed[-1], "t": {},
                               "display_name": f"assumed corridor towards the {lab} platforms"}
            self.arcs.append({"u": kx, "v": ky, "type": "corridor", "link_kind": "flat", "fid": fc, "origin": "assumed"})
            for r, q in zip(rs, pts):
                kq = ("q", r.id)
                self.nodes[kq] = {"x": q.x, "y": q.y, "L": None, "link_kind": "quai_hors", "rquai": r, "lab": lab}
                fe = f"clh:escalier_suppose:{lab}:{r.id.split(':')[-1]}"
                self.lines[fe] = {"fid": fe, "type": "stair", "slope": True, "assumed": self.assumed[-1], "t": {},
                                   "top": ky, "bottom": kq, "xy": None, "conv": False, "largeur_osm": None,
                                   "treads_osm": None, "display_name": f"assumed staircase towards the {lab} platform", "niveaux_deduits": False}
                self.arcs.append({"u": ky, "v": kq, "type": "stair", "link_kind": "flight", "fid": fe, "origin": "assumed"})

    # -------------------------------------------------------------------------------------------- altitudes
    def table_floor_levels(self):
        """level -> (z, method, sigma, anchor, source, rule) for the Forum zone; -5 = RER platforms of the model."""
        qr = self.platforms[self.platforms.layer == "rer"]
        zq = np.array([shapely.get_coordinates(g, include_z=True)[0, 2] for g in qr.geometry])
        self.z_platforms_rer = float(np.median(zq))
        self.sig_platforms_rer = float(np.median(qr.sigma)) if len(qr) else 2.0
        self.meth_platforms_rer = _worst(*qr.method.tolist()) if len(qr) else "heuristic"
        pts = {float(L): v[0] for L, v in FLOOR_LEVELS_DOC.items()}
        pts[-5.0] = self.z_platforms_rer
        self._pts = dict(sorted(pts.items()))

    def z_table(self, L, zone, ground=None):
        """Altitude of a floor of level L from the table (linear interpolation between integer levels)."""
        sig_lvl = SIGMA_FLOOR_LEVEL_FORUM if zone == "forum" else SIGMA_FLOOR_LEVEL_CHATELET
        Ls = sorted(self._pts)
        if L >= 0:
            z = ground if ground is not None and np.isfinite(ground) else self._pts[0.0]
            return Lbl(z, "cited", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude")
        if L in self._pts and L != -5.0:
            z, fact = FLOOR_LEVELS_DOC[int(L)]
            return Lbl(z, "floor_level_converted", sig_lvl, fact, f"osm+{SOURCE_SECTION}",
                        f"OSM level {L:g} converted by the level table (section {SOURCE_SECTION} p. 27: {z:g} m)")
        if L <= -5.0:
            z = self._pts[-5.0] - (-5.0 - L) * G("pieton_osm_level_hauteur_grand_pole")
            return Lbl(z, self.meth_platforms_rer if L == -5.0 else "heuristic",
                        float(np.hypot(self.sig_platforms_rer, 0.3)) if L == -5.0 else 3.0, None, "osm",
                        "OSM level -5: altitude of the RER platforms re-read from the model (median of the 4 platforms)" if L == -5.0 else
                        f"below the RER platforms: {rule('pieton_osm_level_hauteur_grand_pole')}")
        a = max(x for x in Ls if x <= L)
        b = min(x for x in Ls if x >= L)
        za = self._pts[a]
        zb = (ground if ground is not None and np.isfinite(ground) and b == 0.0 else self._pts[b])
        t = (L - a) / (b - a)
        z = za + t * (zb - za)
        r = f"OSM level {L:g} interpolated between levels {a:g} ({za:.1f} m) and {b:g} ({zb:.1f} m) of the table"
        if b == 0.0:
            # a covered space below the surface keeps its minimum height and a cover: altitude ceiling
            zmax = zb - (float(table()["pieton_salle_billets_hauteur_sous_plafond"]["min"]) + COVER_MIN)
            if z > zmax:
                z, r = zmax, r + f"; capped at {COVER_MIN + float(table()['pieton_salle_billets_hauteur_sous_plafond']['min']):g} m below the surface (minimum height and cover)"
        return Lbl(z, "interpolated", max(1.0, sig_lvl), None, f"osm+{SOURCE_SECTION}", r)

    def altitudes(self):
        from pipeline.adapters.terrain import altitude
        self.table_floor_levels()
        # floors: components of the flat edges (within a space, contiguity, level walkway)
        uf = {}

        def find(x):
            while uf.setdefault(x, x) != x:
                uf[x] = uf[uf[x]]
                x = uf[x]
            return x

        for k in self.nodes:
            find(k)
        for a in self.arcs:
            if a["link_kind"] in ("in_space", "flat") and self.nodes[a["u"]]["L"] != 0 and self.nodes[a["v"]]["L"] != 0:
                uf[find(a["u"])] = find(a["v"])
        groups = defaultdict(list)
        for k in sorted(self.nodes, key=str):
            groups[find(k)].append(k)
        navarre = [self.access[self.access.id == self.access_ids[i]].geometry.iloc[0] for i in ACCESS_NAVARRE if i in self.access_ids]
        self.lbl = {}
        self.disagreements_platforms = []
        self.floors = []
        for root in sorted(groups, key=str):
            members = groups[root]
            if len(members) == 1 and self.nodes[members[0]]["link_kind"] == "quai_hors":
                r = self.nodes[members[0]]["rquai"]
                self.lbl[members[0]] = Lbl(shapely.get_coordinates(r.geometry, include_z=True)[0, 2], r.method,
                                             float(r.sigma), None, "osm", f"altitude of platform {r.id} re-read from the model")
                continue
            Lm = Counter(self.nodes[k]["L"] for k in members).most_common()
            L = sorted(Lm, key=lambda t: (-t[1], t[0]))[0][0]
            centers = [self.nodes[k]["space"] for k in members if self.nodes[k]["link_kind"] == "center"]
            platforms = [self.spaces[e] for e in centers if self.spaces[e]["platform"]]
            ys = [self.nodes[k]["y"] for k in members]
            zone = "forum" if (max(ys) >= Y_ZONE) else "chatelet"
            if L == 0:
                for k in members:
                    n = self.nodes[k]
                    osm = n.get("osm")
                    if osm in self.access_z:
                        self.lbl[k] = Lbl(self.access_z[osm], "cited", 0.5, None, "ign_rge_alti",
                                            "surface entrance: IGN DEM altitude")
                    else:
                        s = float(altitude(np.array([n["x"]]), np.array([n["y"]]))[0])
                        self.lbl[k] = self.z_table(0.0, zone, s)
                continue
            base = self.z_table(L, zone)
            rer = [q for q in platforms if q["rquai"].layer == "rer"]
            metro = [q for q in platforms if q["rquai"].layer == "metro"]
            if metro and zone == "chatelet" and not rer:
                zq = float(np.median([q["zquai"] for q in metro]))
                q0 = sorted(metro, key=lambda q: q["fid"])[0]
                deviation = abs(zq - base.z)
                base = Lbl(zq, q0["rquai"].method, float(np.hypot(max(q["rquai"].sigma for q in metro), 0.3)), q0["rquai"].anchor_z,
                            "osm", f"floor level with platform {q0['fid']} (OSM contiguity): platform altitude re-read from the model"
                                   f"; the level table gave {base.z:.1f} m")
                self.floors.append({"L": L, "zone": zone, "z": zq, "rule": "platform_metro", "ecart_table": deviation,
                                       "platforms": [q["fid"] for q in metro]})
            elif rer:
                zq = float(np.median([q["zquai"] for q in rer]))
                q0 = sorted(rer, key=lambda q: q["fid"])[0]
                base = Lbl(zq, q0["rquai"].method, float(np.hypot(max(q["rquai"].sigma for q in rer), 0.3)), q0["rquai"].anchor_z, "osm",
                            f"floor of platform {q0['fid']}: altitude re-read from the model")
                self.floors.append({"L": L, "zone": zone, "z": zq, "rule": "platform_rer", "ecart_table": 0.0,
                                       "platforms": [q["fid"] for q in rer]})
            else:
                self.floors.append({"L": L, "zone": zone, "z": base.z, "rule": "table", "ecart_table": 0.0, "platforms": []})
            for k in members:
                n = self.nodes[k]
                e = self.spaces.get(n.get("space")) if n["link_kind"] == "center" else None
                if e is not None and e["platform"]:
                    r = e["rquai"]
                    self.lbl[k] = Lbl(e["zquai"], r.method, float(r.sigma), None, "osm",
                                        f"altitude of platform {e['fid']} re-read from the model")
                    if abs(e["zquai"] - base.z) > 0.05 and not (L == -5.0 and r.layer == "rer"):
                        self.disagreements_platforms.append({"platform": e["fid"], "line": r.line, "level": L, "z_quai": e["zquai"],
                                                      "sigma_quai": float(r.sigma), "z_floor": base.z,
                                                      "sigma_plancher": base.s, "methode_plancher": base.m})
                    continue
                et = Lbl(base.z, base.m, base.s, base.a, base.src, base.r)
                # elevation read on the section: floor of the interchange hall, landings of the Marguerite de Navarre entrance
                if base.m == "floor_level_converted" and zone == "forum" and int(L) == L and int(L) in FLOOR_LEVELS_DOC:
                    on_hall = (e is not None and e["key"][1:] == HALL)
                    near = any(math.hypot(n["x"] - g.x, n["y"] - g.y) <= RADIUS_NAVARRE for g in navarre)
                    if on_hall or (e is None and L == -4.0 and self._in_hall(n)) or near:
                        z, fact = FLOOR_LEVELS_DOC[int(L)]
                        et = Lbl(z, "elevation_document", SIGMA_DOC, fact, SOURCE_SECTION,
                                  f"elevation read on section {SOURCE_SECTION} p. 27 ({'floor of the salle d’échanges' if L == -4 else 'Marguerite de Navarre entrance'})")
                self.lbl[k] = et

    def _in_hall(self, n):
        e = self.spaces.get(("s",) + HALL)
        return e is not None and e["geom"].distance(shapely.Point(n["x"], n["y"])) <= TOL

    def z(self, k):
        return self.lbl[k].z


class _GraphStreets:
    """Shortest path under the street network (Ville de Paris street sections) between two points."""

    def __init__(self):
        self.g = None
        f = ROOT / "data/interim/roads/spans.parquet"
        if not f.exists():
            return
        v = gpd.read_parquet(f, columns=["geometry"])
        v = v[v.geometry.intersects(shapely.box(651500, 6861800, 652600, 6862900))]
        g = nx.Graph()
        for geom in v.geometry:
            for part in getattr(geom, "geoms", [geom]):
                c = shapely.get_coordinates(part)
                a, b = tuple(np.round(c[0], 1)), tuple(np.round(c[-1], 1))
                if a != b:
                    g.add_edge(a, b, w=float(part.length), c=c)
        self.g = g
        self.pts = np.array(sorted(g.nodes)) if len(g) else None

    def path(self, p, q):
        """(route, mode): along street centrelines if the detour stays under 1.6 times the direct distance, otherwise straight."""
        right = np.array([p, q], dtype=float)
        if self.g is None or self.pts is None:
            return right, "straight line (no street centreline)"
        d = float(np.hypot(*(right[1] - right[0])))

        def close(pt):
            k = int(np.argmin(np.hypot(self.pts[:, 0] - pt[0], self.pts[:, 1] - pt[1])))
            return tuple(self.pts[k])

        a, b = close(p), close(q)
        try:
            ch = nx.shortest_path(self.g, a, b, weight="w")
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return right, "straight (no path in the street network)"
        coords = [np.array(p, dtype=float)[None, :]]
        for u, v in zip(ch[:-1], ch[1:]):
            c = self.g[u][v]["c"]
            if tuple(np.round(c[0], 1)) != u:
                c = c[::-1]
            coords.append(c)
        coords.append(np.array(q, dtype=float)[None, :])
        c = np.vstack(coords)
        c = c[np.concatenate([[True], np.hypot(*np.diff(c, axis=0).T) > 0.05])]
        L = float(np.hypot(*np.diff(c, axis=0).T).sum())
        if len(c) >= 2 and L <= 1.6 * d:
            return c, "shortest path along street centrelines"
        return right, f"straight under public space (along street centrelines: {L:.0f} m for {d:.0f} m as the crow flies)"


# ------------------------------------------------------------------------------------------------ geometry
def flight(xy, z_top, z_bottom, mechanical, treads_osm=None):
    """Flight from z_haut (first point) to z_bas (last point) on the xy plan route.

    Returns (3D coordinates, real length, info). An escalator is brought between 27 and 35 degrees:
    route too long -> inclined part at 30 degrees, centred, flat landings at both ends (counted in the length);
    route too short -> extended around its middle up to 35 degrees. A fixed staircase that is too steep is extended
    in the same way; if too gentle, it is kept as is (flights separated by landings).
    """
    line = shapely.LineString(xy)
    Lh = line.length
    dz = z_top - z_bottom
    info = {"angle_osm": math.degrees(math.atan2(dz, Lh)) if Lh > 0 else 90.0, "adjustment": None, "flat": 0.0}
    if dz > 0.05 and Lh > 0:
        if info["angle_osm"] > ANGLE_MAX:
            f = (dz / math.tan(math.radians(ANGLE_MAX))) / Lh
            mil = line.interpolate(0.5, normalized=True)
            line = affinity.scale(line, xfact=f, yfact=f, origin=(mil.x, mil.y))
            info["adjustment"] = "allonge"
        elif info["angle_osm"] < ANGLE_MIN and mechanical:
            Li = dz / math.tan(math.radians(ANGLE_TYPE))
            line = substring(line, (Lh - Li) / 2, (Lh + Li) / 2)
            info["adjustment"] = "landings"
            info["flat"] = Lh - Li
    c = shapely.get_coordinates(line)
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    t = cum / cum[-1] if cum[-1] > 0 else np.linspace(0, 1, len(c))
    z = z_top - t * dz
    c3 = np.column_stack([c, z])
    L3 = float(np.sqrt((np.diff(c3, axis=0) ** 2).sum(1)).sum()) + info["flat"]
    info["angle"] = math.degrees(math.atan2(abs(dz), cum[-1])) if cum[-1] > 0 else 90.0
    if not mechanical:
        n = None
        if dz > 0:
            if treads_osm and treads_osm >= 1 and TREAD_MIN <= dz / treads_osm <= TREAD_MAX:
                n, info["marches_source"] = int(treads_osm), "osm"
            else:
                n = max(1, int(round(dz / TREAD_TYPE)))
                if dz / n > TREAD_MAX:
                    n = int(math.ceil(dz / TREAD_MAX - 1e-9))
                elif dz / n < TREAD_MIN:
                    n = max(1, int(math.floor(dz / TREAD_MIN + 1e-9)))
                info["marches_source"] = "computation"
        info["treads"] = n
        info["height_tread"] = dz / n if n else None
    return c3, L3, info


def _long3(c):
    c = np.asarray(c, dtype=float)
    return float(np.sqrt((np.diff(c, axis=0) ** 2).sum(1)).sum())


def exits(m: Model):
    """Features, altitudes, nodes, edges."""
    from pipeline.adapters.terrain import altitude
    feats, zrows, info_flights = [], [], {}
    long_arc = {}      # fid -> real length (flights, links)
    geom_line = {}

    def ground(x, y):
        return altitude(np.atleast_1d(np.asarray(x, dtype=float)), np.atleast_1d(np.asarray(y, dtype=float)))

    def feat(fid, typ, geom, larg, top, lvl, ent, src, sup, meth, sig, display_name, origin, category="underground", **extra):
        d = {"id": fid, "layer": "pedestrian", "type": typ, "geometry": geom, "width": larg, "height": top,
             "floor_level": lvl, "station": STATION, "line": None, "ref_track": None, "entity": ent, "source_id": src,
             "assumed": bool(sup), "elevated": False, "method": meth, "sigma": float(sig), "category": category, "service": None,
             "display_name": display_name, "origin": origin, "treads": None, "height_tread": None, "angle": None, "fact_id": None}
        d.update(extra)
        feats.append(d)

    # ---- assumed landings: position on the route, at the flight length of the nearest platform
    for s in m.assumed:
        z0 = m.z(s["kx"])
        zq = m.z(("q", s["platforms"][s["close"]].id))
        run = abs(z0 - zq) / math.tan(math.radians(ANGLE_TYPE))
        tr = shapely.LineString(s["trace"])
        if abs(z0 - zq) < 0.3 or tr.length <= run + 2.0:
            corridor = None if tr.length <= run + 2.0 else tr
            P = shapely.Point(s["trace"][0]) if corridor is None else shapely.Point(s["trace"][-1])
        else:
            corridor = substring(tr, 0, tr.length - run)
            P = shapely.Point(corridor.coords[-1])
        s["corridor"], s["P"] = corridor, P
        m.nodes[s["ky"]].update(x=P.x, y=P.y)

    # ---- espaces
    esp_in = sorted({m.nodes[k]["space"] for k in m.nodes if m.nodes[k]["link_kind"] == "center"})
    zesp = {e: m.lbl[("c",) + e[1:]] for e in esp_in}
    heights, notes_h = heights_spaces(m, esp_in, zesp, ground)
    for e in esp_in:
        E = m.spaces[e]
        if E["platform"]:
            continue
        et = zesp[e]
        g3 = shapely.force_3d(E["geom"], et.z)
        feat(E["fid"], "hall", g3, None, heights[e], E["L"], m.ent.get(E["fid"][4:]), "osm", False, et.m, et.s,
             E["display_name"], "osm", fact_id=et.a)
        zrows.append(et.line(E["fid"], -1))

    # ---- liaisons
    for fid in sorted(m.lines):
        d = m.lines[fid]
        sup = d.get("assumed")
        if d["type"] == "elevator":
            stops = [k for k in d["keys"] if k in m.nodes]
            eh, eb = m.lbl[stops[0]], m.lbl[stops[-1]]
            # near-vertical line (1 cm offset in plan: a strictly vertical line is degenerate in 2D)
            g3 = shapely.LineString([(d["x"] + 0.01, d["y"], eh.z), (d["x"], d["y"], eb.z)])
            elevation = G("pieton_ascenseur_gaine_cote")
            feat(fid, "elevator", g3, elevation, elevation, min(L for L, _ in d["stops"]), m.ent.get(fid[4:]), "osm", False,
                 _worst(eh.m, eb.m), max(eh.s, eb.s), d["display_name"], "osm")
            zrows += [eh.line(fid, 0), eb.line(fid, 1)]
            continue
        if "surface_lien" in d:
            ka, kb = d["surface_lien"]
            ea, eb = m.lbl[ka], m.lbl[kb]
            c3 = [(m.nodes[ka]["x"], m.nodes[ka]["y"], ea.z), (m.nodes[kb]["x"], m.nodes[kb]["y"], eb.z)]
            feat(fid, "corridor", shapely.LineString(c3), G("pieton_couloir_largeur"), None, 0.0, None, "osm", False, "cited", 0.5,
                 d["display_name"], "osm_contiguity", category="surface")
            zrows += [Lbl(ea.z, "cited", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude; link inferred from proximity (15 m)").line(fid, 0),
                      Lbl(eb.z, "cited", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude; link inferred from proximity (15 m)").line(fid, 1)]
            long_arc[fid] = _long3(c3)
            continue
        if sup is not None and not d["slope"]:
            # assumed corridor: flat, at the level of the starting space
            e0 = m.lbl[sup["kx"]]
            if sup["corridor"] is None:
                long_arc[fid] = 0.0
                continue
            c = shapely.get_coordinates(sup["corridor"])
            zs = ground(c[:, 0], c[:, 1])
            sig = max(2.0, e0.s)
            r = (f"link known from a text ({', '.join(sup['facts']) or sup['source']}); assumed route, {sup['mode']}; "
                 f"altitude of the starting floor ({e0.z:.1f} m, {sup['space']['fid']})")
            g3 = shapely.LineString(np.column_stack([c, np.full(len(c), e0.z)]))
            feat(fid, "corridor", g3, G("pieton_couloir_largeur"), G("pieton_couloir_hauteur_sous_plafond"), sup["space"]["L"],
                 None, sup["source"], True, "heuristic", sig, d["display_name"], "assumed",
                 fact_id=";".join(sup["facts"]) or None)
            for i in range(len(c)):
                zrows.append((fid, i, round(e0.z, 3), "heuristic", sig, None, sup["source"], r))
            long_arc[fid] = _long3(g3.coords)
            m.diag["couverture_min_couloir_suppose"].append(round(float(np.nanmin(zs) - e0.z - G("pieton_couloir_hauteur_sous_plafond")), 1))
            continue
        if d["slope"]:
            kh, kb = d["top"], d["bottom"]
            if sup is not None:
                d["xy"] = np.array([[m.nodes[kh]["x"], m.nodes[kh]["y"]], [m.nodes[kb]["x"], m.nodes[kb]["y"]]])
            xy = d["xy"]
            eh, eb = m.lbl[kh], m.lbl[kb]
            inverse = eh.z < eb.z - 0.05
            if inverse:
                if sup is None:
                    m.diag["volees_inversees"].append((fid, round(eh.z, 2), round(eb.z, 2)))
                kh, kb, eh, eb, xy = kb, kh, eb, eh, xy[::-1]
            mec = d["type"] == "escalator"
            if d["type"] == "corridor":          # ramp or inclined moving walkway: uniform slope
                c = xy
                cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
                c3 = np.column_stack([c, eh.z - (cum / cum[-1]) * (eh.z - eb.z)])
                L3, inf = _long3(c3), {"angle": math.degrees(math.atan2(eh.z - eb.z, cum[-1])), "adjustment": None}
            else:
                c3, L3, inf = flight(xy, eh.z, eb.z, mec, d.get("treads_osm"))
            info_flights[fid] = dict(inf, type=d["type"], dz=eh.z - eb.z, assumed=sup is not None)
            long_arc[fid] = L3
            meth, sig = _worst(eh.m, eb.m), max(eh.s, eb.s)
            lv = d.get("lv") or (None,)
            if d["type"] == "corridor":
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.6 <= d["largeur_osm"] <= 24 else G("pieton_couloir_largeur")
                top = G("pieton_couloir_hauteur_sous_plafond")
            elif mec:
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 0.8 <= d["largeur_osm"] <= 12 else 1.0
                top = G("pieton_couloir_hauteur_sous_plafond")
            else:
                larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.0 <= d["largeur_osm"] <= 12 else G("pieton_escalier_salle_quai_largeur")
                top = G("pieton_couloir_hauteur_sous_plafond")
            display_name = d["display_name"]
            if d.get("conv") and d["type"] == "corridor":
                display_name = display_name or "trottoir roulant"
            category = "underground"
            if sup is not None:
                sig = max(2.0, sig)
                meth = "heuristic"
            feat(fid, d["type"], shapely.LineString(c3), larg, top, lv[0], m.ent.get(fid[4:]),
                 sup["source"] if sup is not None else "osm", sup is not None, meth, sig, display_name,
                 "assumed" if sup is not None else "osm", category=category,
                 treads=inf.get("treads"), height_tread=inf.get("height_tread"), angle=inf.get("angle"),
                 fact_id=(";".join(sup["facts"]) or None) if sup is not None else None)
            n = len(c3)
            for i in range(n):
                if sup is not None:
                    zrows.append((fid, i, round(float(c3[i, 2]), 3), "heuristic", sig, None, sup["source"],
                                  f"assumed staircase (link known from a text: {', '.join(sup['facts']) or sup['source']}) between the assumed corridor and the model platform"))
                elif i == 0:
                    zrows.append(_with_note(eh, d, inf).line(fid, 0))
                elif i == n - 1:
                    zrows.append(_with_note(eb, d, inf).line(fid, i))
                else:
                    zrows.append(Lbl(c3[i, 2], _worst("interpolated", meth), sig, None, "osm",
                                      "interpolated along the flight between its two landings").line(fid, i))
            continue
        # level walkway
        L = d["lv"][0]
        c = d["xy"]
        keys = [("n", i, L) for i in d["ids"]]
        known = [k for k in keys if k in m.lbl]
        if not known:
            continue
        if L == 0:
            zs = ground(c[:, 0], c[:, 1])
            ets = [m.lbl[k] if k in m.lbl else Lbl(z, "cited", 0.5, None, "ign_rge_alti", "surface: IGN DEM altitude")
                   for k, z in zip(keys, zs)]
            category, top = "surface", None
        else:
            e0 = m.lbl[known[0]]
            ets = [m.lbl.get(k, e0) for k in keys]
            category, top = "underground", G("pieton_couloir_hauteur_sous_plafond")
        larg = d.get("largeur_osm") if d.get("largeur_osm") and 1.6 <= d["largeur_osm"] <= 24 else G("pieton_couloir_largeur")
        c3 = np.column_stack([c, [e.z for e in ets]])
        meth = _worst(*[e.m for e in ets])
        feat(fid, "corridor", shapely.LineString(c3), larg, top, L, m.ent.get(fid[4:]), "osm", False, meth,
             max(e.s for e in ets), d["display_name"] or ("trottoir roulant" if d.get("conv") else None), "osm", category=category)
        for i, e in enumerate(ets):
            zrows.append(e.line(fid, i))
        geom_line[fid] = c3

    # ---- nodes
    names = {}
    num_osm = Counter(k[1] for k in m.nodes if k[0] == "n")
    letters = {"way": "w", "relation": "r", "node": "n"}
    nodes = []
    for k in sorted(m.nodes, key=str):
        n = m.nodes[k]
        et = m.lbl[k]
        typ, fid_n, line, sup = "junction", None, None, False
        if k[0] == "c":
            E = m.spaces[n["space"]]
            nest = f"clh:centre:{k[1]}:{k[2]}"
            fid_n = E["fid"]
            if E["platform"]:
                typ, line = ("platform_rer" if E["rquai"].layer == "rer" else "platform_metro"), E["rquai"].line
            else:
                typ = "hall" if k[1:] == HALL else "landing"
        elif k[0] == "n":
            if k[2] == 0 and k[1] in m.access_ids:
                nest, typ, fid_n = m.access_ids[k[1]], "access", m.access_ids[k[1]]
            else:
                nest = f"osm:node:{k[1]}" if num_osm[k[1]] == 1 and k[1] not in m.access_ids else f"osm:node:{k[1]}@{k[2]:g}"
        elif k[0] == "p":
            nest = f"clh:tremie:{k[1]}@{k[2]:g}"
        elif k[0] == "j":
            nest = f"clh:contiguite:{letters[k[1]]}{k[2]}:{letters[k[3]]}{k[4]}"
        elif k[0] == "a":
            nest, typ, fid_n = f"osm:{k[1]}:{k[2]}@{k[3]:g}", "landing", f"osm:{k[1]}:{k[2]}"
        elif k[0] == "x":
            nest, sup = f"clh:depart_suppose:{k[1]}", True
        elif k[0] == "y":
            nest, typ, sup = f"clh:palier_suppose:{k[1]}", "landing", True
        elif k[0] == "q":
            r = n["rquai"]
            nest, typ, fid_n, line = f"clh:quai:{r.id[4:]}", "platform_metro", r.id, n["lab"]
        names[k] = nest
        nodes.append({"id": nest, "graph": "pedestrian", "type": typ, "x": n["x"], "y": n["y"], "z": round(et.z, 3),
                      "line": line, "station": STATION, "feature_id": fid_n, "assumed": sup,
                      "floor_level": n["L"], "method": et.m, "sigma": et.s})
    assert len({n["id"] for n in nodes}) == len(nodes), "duplicate node identifiers"

    # ---- arcs
    edges, rank = [], Counter()
    for a in sorted(m.arcs, key=lambda a: (a["fid"], str(a["u"]), str(a["v"]))):
        nu, nv = m.nodes[a["u"]], m.nodes[a["v"]]
        zu, zv = m.z(a["u"]), m.z(a["v"])
        d3 = math.sqrt((nu["x"] - nv["x"]) ** 2 + (nu["y"] - nv["y"]) ** 2 + (zu - zv) ** 2)
        if a["link_kind"] == "flight":
            L = long_arc.get(a["fid"], d3)
        elif a["link_kind"] == "flat":
            L = long_arc[a["fid"]] if a["origin"] == "assumed" else math.hypot(a["long2d"], zu - zv)
        elif a["link_kind"] == "elevator":
            L = abs(zu - zv)
        else:
            L = d3
        rank[a["fid"]] += 1
        edges.append({"id": f"{a['fid']}#{rank[a['fid']]}", "graph": "pedestrian", "u": names[a["u"]], "v": names[a["v"]],
                      "type": a["type"], "line": None, "station": STATION, "ref_track": None, "feature_id": a["fid"],
                      "length": round(float(L), 3), "assumed": a["origin"] == "assumed", "origin": a["origin"],
                      "link_kind": a["link_kind"]})
    return feats, zrows, nodes, edges, info_flights, heights, notes_h


def _with_note(e: Lbl, d, inf):
    notes = []
    if d.get("niveaux_deduits"):
        notes.append("staircase levels inferred from the stairwell or from the spaces at its ends (way without level)")
    if d.get("tremie"):
        notes.append("flight drawn along the major axis of the OSM staircase polygon")
    if inf.get("adjustment") == "allonge":
        notes.append("OSM route extended around its middle to stay within 35 degrees")
    if inf.get("adjustment") == "landings":
        notes.append("inclined part at 30 degrees centred on the OSM route, flat landings at the ends")
    return e if not notes else Lbl(e.z, e.m, e.s, e.a, e.src, e.r + " ; " + " ; ".join(notes))


def heights_spaces(m: Model, esp_in, zesp, ground):
    """Ceiling height of each space: documented value or gauge, bounded by the floor above."""
    slab = table()["pieton_dalle_epaisseur"]["min"]
    h_hall = float(np.median([2.9, 3.1, 3.5]))     # facts: 2,90 m (2004), 3,1 m under beams and 3,5 m under slab (2009)
    h_min = float(table()["pieton_salle_billets_hauteur_sous_plafond"]["min"])
    out, notes = {}, {}
    geoms = [m.spaces[e]["geom"] for e in esp_in]
    tree = shapely.STRtree(geoms)
    for i, e in enumerate(esp_in):
        E = m.spaces[e]
        z = zesp[e].z
        if E["zone"] == "forum" and E["L"] == -4.0:
            h, src = h_hall, "facts (median of 2,90; 3,1; 3,5 m)"
        elif E["zone"] == "forum" and E["L"] <= -2.5:
            h, src = G("pieton_grand_pole_hauteur_sous_plafond"), "gauge pieton_grand_pole_hauteur_sous_plafond"
        else:
            h, src = G("pieton_salle_billets_hauteur_sous_plafond"), "gauge pieton_salle_billets_hauteur_sous_plafond"
        bounds = []
        if E["zone"] == "forum":
            above = [v for L, v in m._pts.items() if L > E["L"] + 0.4 and L < 0]
            if above:
                bounds.append((min(above) - z - slab, "floor of the upper level (table)"))
        c = E["geom"].representative_point()
        s = float(ground(c.x, c.y)[0])
        if np.isfinite(s):
            bounds.append((s - z - 1.0, "terrain minus 1 m of cover"))
        for j in tree.query(E["geom"]):
            j = int(j)
            if j == i:
                continue
            zj = zesp[esp_in[j]].z
            if zj > z + 0.5 and E["geom"].intersection(geoms[j]).area > 1.0:
                if m.spaces[esp_in[j]]["platform"]:
                    # a model platform is not a floor of this part: deviation reported, no bound
                    if zj - z - slab < h:
                        m.diag["quai_du_modele_trop_bas_au_dessus"].append((E["fid"], m.spaces[esp_in[j]]["fid"], round(zj - z, 2)))
                    continue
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


# ------------------------------------------------------------------------------------------------ contraintes
def constraints(m: Model, nodes, edges):
    F = m.facts
    rows = []

    def c(cid, typ, ent, val, unit, sig, meth, src, fact, note):
        if fact is not None and fact not in F:
            return                      # fact missing or judged in disagreement by the Verifier: no constraint
        rows.append({"id": f"clh_int:{cid}", "type": typ, "entities": json.dumps(ent, ensure_ascii=False),
                     "value": None if val is None else float(val), "unit": unit,
                     "sigma": None if sig is None else float(sig), "method": meth, "source_id": src, "fact_id": fact,
                     "note": note})

    ent_lvl = {0: "clh_surface", -1: "clh_niveau_s1", -2: "clh_niveau_s2", -3: "clh_niveau_s3", -4: "clh_salle_echanges"}
    for L, (z, fact) in FLOOR_LEVELS_DOC.items():
        c(f"altitude_niveau:{L}", "altitude_floor_level", [ent_lvl[L]], z, "m NGF", SIGMA_DOC, "elevation_document", SOURCE_SECTION, fact,
          "elevation read on the section of the Marguerite de Navarre entrance; datum not written (probably NGF), sigma raised to 0.5 m")
    c("altitude_quais_rer", "altitude_floor_level", ["clh_niveau_quais_rer"], 12.5, "m NGF", 0.5, "cited", "igedd_ae_clh_2011",
      "igedd_ae_clh_2011_p4_2", f"reference plane not specified; model platforms re-read at {m.z_platforms_rer:.2f} m")
    c("altitude_surface_ae", "altitude_floor_level", ["clh_surface"], 35.0, "m NGF", 0.5, "cited", "igedd_ae_clh_2011",
      "igedd_ae_clh_2011_p4_1", "site surface; the section gives 35,5 place Marguerite de Navarre; the entrances carry the IGN terrain")
    c("altitude_s3_chemetov", "altitude_floor_level", ["clh_niveau_s3"], 21.4, "m NGF", 0.5, "elevation_document",
      "clh_patrimoine_2004_souterrain", "clh_patrimoine_2004_souterrain_p13_14",
      "lower reference level of the Nouveau Forum; attachment to level -3 inferred; cross-checks 21,5 (deviation 0.1 m, below sigma)")
    c("altitude_s2_chemetov", "altitude_floor_level", ["clh_niveau_s2"], 27.2, "m NGF", 0.5, "elevation_document",
      "clh_patrimoine_2004_souterrain", "clh_patrimoine_2004_souterrain_p13_15",
      "upper reference level of the Nouveau Forum; attachment to level -2 inferred; cross-checks 27,0 (deviation 0.2 m, below sigma)")
    for cid, fact, val, ent in (("profondeur_salle_2004", "clh_patrimoine_2004_souterrain_p1_2", 17.5, "clh_salle_echanges"),
                                ("profondeur_salle_polerer", "web_archive_polerer_le_lieu_33_web_1", 17.5, "clh_salle_echanges"),
                                ("profondeur_quais_2004", "clh_patrimoine_2004_souterrain_p1_1", 22.5, "clh_niveau_quais_rer"),
                                ("profondeur_quais_polerer", "web_archive_polerer_le_lieu_33_web_2", 22.5, "clh_niveau_quais_rer")):
        if fact in F:
            c(cid, "depth", [ent], val, "m", 0.5, "cited", F[fact]["source_id"], fact,
              "depth below ground (reference plane not specified); cross-checks the section and the Ae opinion")
    # dimensions of the hall
    e = m.spaces.get(("s",) + HALL)
    if e is not None:
        r = np.array(e["geom"].minimum_rotated_rectangle.exterior.coords)
        elevations = sorted([float(np.hypot(*(r[0] - r[1]))), float(np.hypot(*(r[1] - r[2])))])
        c("salle_longueur_osm", "dimension", ["clh_salle_echanges"], elevations[1], "m", 3.0, "measured_osm", "osm", None,
          "long side of the oriented bounding rectangle of the OSM polygon relation/13878511 (geometry used)")
        c("salle_largeur_osm", "dimension", ["clh_salle_echanges"], elevations[0], "m", 3.0, "measured_osm", "osm", None,
          "short side of the oriented bounding rectangle of the OSM polygon")
        c("salle_surface_osm", "dimension", ["clh_salle_echanges"], e["aire"], "m2", 300.0, "measured_osm", "osm", None,
          "area of the OSM polygon, stairwells deducted")
    for cid, fact, note in (("salle_longueur_2011", "clh_8e95_p5_1", "restored length, projected state 2011"),
                            ("salle_largeur_2011_projet", "clh_8e95_p5_2", "projected width, side gallery included"),
                            ("salle_largeur_2011_existant", "clh_8e95_p5_3", "width before works"),
                            ("salle_hauteur_2004", "clh_patrimoine_2004_souterrain_p1_6", "average ceiling height, original state"),
                            ("salle_hauteur_sous_poutres_2009", "clh_gtt_20090907_cr_p24_5", "under beams"),
                            ("salle_hauteur_sous_dalle_2009", "clh_gtt_20090907_cr_p24_4", "under slab"),
                            ("quais_hauteur_2004", "clh_patrimoine_2004_souterrain_p1_9", "average height of the platform hall"),
                            ("tapis_roulants_longueur", "web_wikipedia_fr_gare_clh_web_9", "moving walkways of the interchange towards Châtelet"),
                            ("m4_m7_distance", "clh_concertation2007_p1_5", "distance between the platforms of Les Halles (line 4) and Châtelet (line 7), presumed walking route")):
        if fact in F:
            f = F[fact]
            c(cid, "dimension", f.get("entities") or [], f.get("value"), f.get("unit"), f.get("sigma"), "cited" if f.get("evidence") == "text" else "elevation_document",
              f["source_id"], fact, note)
    c("salle_hauteur_retenue", "dimension", ["clh_salle_echanges"], float(np.median([2.9, 3.1, 3.5])), "m", 0.6, "median_of_sources",
      "clh_patrimoine_2004_souterrain;clh_gtt_20090907_cr", None,
      "median of 2,90 (2004), 3,1 under beams and 3,5 under slab (2009); sigma widened to the spread (section 5)")
    c("m4_les_halles_niveau_s2", "same_floor_level", ["clh_metro_m4_les_halles", "clh_niveau_s2"], FLOOR_LEVELS_DOC[-2][0], "m NGF", 1.5,
      "floor_level_converted", "clh_patrimoine_2004_souterrain", "clh_patrimoine_2004_souterrain_p1_10",
      "Les Halles station (line 4) « au niveau -2 »; the station spans the height of two levels: wide sigma")
    for d in m.disagreements_platforms:
        c(f"quai_plancher:{d['platform'][4:]}", "same_floor_level", [d["platform"], f"level_osm:{d['level']:g}"], d["z_floor"], "m NGF",
          max(d["sigma_plancher"], 1.0), d["methode_plancher"], f"osm+{SOURCE_SECTION}", None,
          f"OSM platform (level {d['level']:g}) flush with a floor at {d['z_floor']:.1f} m according to the level table; "
          f"the model places the platform at {d['z_quai']:.1f} m (sigma {d['sigma_quai']:.1f}): deviation {d['z_quai'] - d['z_floor']:+.1f} m, to be resolved by the fit")
    # no published and verified transfer time: no temps_parcours constraint (signage in clh_8e95 p. 15 is fictitious)
    df = pd.DataFrame(rows, columns=["id", "type", "entities", "value", "unit", "sigma", "method", "source_id", "fact_id", "note"])
    fc = ROOT / "data/interim/constraints.parquet"
    if fc.exists():
        anc = pd.read_parquet(fc)
        anc = anc[~anc.id.astype(str).str.startswith("clh_int:")]
        if len(anc):
            df = pd.concat([anc, df], ignore_index=True)
    df.to_parquet(fc)
    return df


# ------------------------------------------------------------------------------------------------ internal checks
def internal_checks(f: gpd.GeoDataFrame, nodes, edges):
    """Same rules as pipeline/checks for what concerns this part, plus the rules specific to flights."""
    from pipeline.adapters.terrain import altitude
    t = table()
    out = defaultdict(list)
    for r in f.itertuples():
        c = shapely.get_coordinates(r.geometry, include_z=True)
        if r.type == "escalator":
            Lh = float(np.hypot(*np.diff(c[:, :2], axis=0).T).sum())
            a = math.degrees(math.atan2(abs(c[0, 2] - c[-1, 2]), Lh))
            if not (ANGLE_MIN - 0.01 <= a <= ANGLE_MAX + 0.01):
                out["escalier_mecanique_hors_27_35_degres"].append((r.id, round(a, 1)))
        if r.type == "stair":
            if r.height_tread is None or not (TREAD_MIN - 1e-6 <= r.height_tread <= TREAD_MAX + 1e-6):
                out["marche_hors_14_18_cm"].append((r.id, None if r.height_tread is None else round(r.height_tread, 3)))
        if r.category == "underground":
            s = altitude(c[:, 0], c[:, 1])
            for dx in (-12.0, 12.0):
                for dy in (-12.0, 12.0):
                    a2 = altitude(c[:, 0] + dx, c[:, 1] + dy)
                    s = np.where(np.isfinite(a2), np.maximum(s, a2), s)
            ex = float(np.nanmedian(c[:, 2] - s))
            if ex > 0.5:
                out["au_dessus_du_relief"].append((r.id, round(ex, 2)))
            if r.type == "hall" and np.isfinite(r.height) and float(np.nanmedian(c[:, 2] + r.height - s)) > 0.0:
                out["plafond_au_dessus_du_relief"].append((r.id, round(float(np.nanmedian(c[:, 2] + r.height - s)), 2)))
    bounds = {("corridor", "width"): (0.8 * t["pieton_couloir_largeur"]["min"], 4.0 * t["pieton_couloir_largeur"]["max"]),
              ("corridor", "height"): (t["pieton_couloir_hauteur_sous_plafond"]["min"], t["pieton_grand_pole_hauteur_sous_plafond"]["max"]),
              ("hall", "height"): (t["pieton_salle_billets_hauteur_sous_plafond"]["min"], 1.2 * t["metro_station_l14_hauteur_sous_plafond"]["max"]),
              ("stair", "width"): (1.0, 12.0), ("escalator", "width"): (0.8, 12.0)}
    for (typ, col), (lo, hi) in bounds.items():
        d = f[(f["type"] == typ) & f[col].notna()]
        for r in d[(d[col] < float(lo) - 1e-6) | (d[col] > float(hi) + 1e-6)].itertuples():
            out[f"dimension_{typ}_{col}"].append((r.id, getattr(r, col)))
    # a space does not cross the floor of a space located above it
    sal = f[f["type"] == "hall"].reset_index(drop=True)
    zs = np.array([shapely.get_coordinates(g, include_z=True)[0, 2] for g in sal.geometry])
    g2 = [shapely.force_2d(g) for g in sal.geometry]
    tree = shapely.STRtree(g2)
    for i in range(len(sal)):
        for j in tree.query(g2[i]):
            j = int(j)
            if zs[j] > zs[i] + 0.5 and zs[i] + sal.height[i] > zs[j] + 0.05 and g2[i].intersection(g2[j]).area > 1.0:
                out["espace_traverse_le_plancher_du_dessus"].append((sal.id[i], sal.id[j], round(float(zs[i] + sal.height[i] - zs[j]), 2)))
    # ordered levels (same computation as pipeline.checks.floor_levels_ordered)
    g = f[f["type"].isin(["hall", "corridor"]) & f.floor_level.notna()]
    zm = g.assign(z=[shapely.get_coordinates(x, include_z=True)[:, 2].mean() for x in g.geometry]).groupby("floor_level").z
    lo, hi, mo = zm.min().sort_index(), zm.max().sort_index(), zm.mean().sort_index()
    lvl = lo.index.tolist()
    for a, b in zip(lvl[:-1], lvl[1:]):
        if mo[a] >= mo[b]:
            out["niveaux_non_ordonnes_en_moyenne"].append((a, b, round(float(mo[a]), 2), round(float(mo[b]), 2)))
        elif hi[a] > lo[b] + 0.05:
            out["niveaux_qui_se_recouvrent"].append((a, b, round(float(hi[a]), 2), round(float(lo[b]), 2)))
    return out


# ------------------------------------------------------------------------------------------------ execution
def build(write=True):
    m = Model()
    m.build_spaces()
    m.build_lines()
    m.build_stairwells()
    m.attach()
    m.build_elevators()
    m.connect_surface()
    m.restrict()
    m.altitudes()
    feats, zrows, nodes, edges, info_flights, heights, notes_h = exits(m)
    f = gpd.GeoDataFrame(feats, geometry="geometry", crs=schema.EPSG)
    z = pd.DataFrame(zrows, columns=schema.Z_COLS)
    n = pd.DataFrame(nodes)
    e = pd.DataFrame(edges)
    # schema safeguards
    assert f.id.is_unique, f.id[f.id.duplicated()].tolist()[:5]
    assert set(f.id) <= set(z.feature_id)
    assert set(e.feature_id.dropna()) <= (set(f.id) | set(m.platforms.id)), sorted(set(e.feature_id) - set(f.id) - set(m.platforms.id))[:5]
    assert set(e.u) | set(e.v) <= set(n.id)
    assert shapely.has_z(f.geometry.values).all() and np.isfinite(shapely.get_coordinates(f.geometry.values, include_z=True)).all()
    assert f.method.isin(schema.METHODS).all() and (f.sigma > 0).all() and z.method.isin(schema.METHODS).all()
    assert ((z.source_id.fillna("") != "") | (z.rule.fillna("") != "")).all()
    assert (z[z.method == "elevation_document"].anchor.fillna("") != "").all()
    ctl = internal_checks(f, n, e)
    if write:
        PARTS.mkdir(parents=True, exist_ok=True)
        f.to_parquet(PARTS / "features_pilot.parquet")
        z.to_parquet(PARTS / "z_pilot.parquet")
        n.to_parquet(PARTS / "nodes_pilot.parquet")
        e.to_parquet(PARTS / "edges_pilot.parquet")
        c = constraints(m, n, e)
        report(m, f, z, n, e, c, ctl, info_flights, notes_h)
    print(f"pilot interior: {len(f)} features ({f['type'].value_counts().to_dict()}), {len(z)} altitudes, "
          f"{len(n)} nodes ({n['type'].value_counts().to_dict()}), {len(e)} edges")
    print("internal checks:", {k: len(v) for k, v in ctl.items()} or "no deviation")
    return m, f, z, n, e, ctl, info_flights, notes_h


def report(m, f, z, n, e, c, ctl, info_flights, notes_h):
    """reports/interior-modeler/clh.md: attested / assumed, altitudes, settled disagreements, gaps."""
    L3 = lambda g: _long3(shapely.get_coordinates(g, include_z=True))
    lin = f[f["type"] != "hall"].copy()
    lin["L"] = [L3(g) for g in lin.geometry]
    sal = f[f["type"] == "hall"]
    o = []
    w = o.append
    w("# Interior Modeler: Châtelet-Les Halles hub (batch clh)\n")
    w("Produced by `uv run python -m pipeline.export.pilot_interior` (replayable; no platform altitude value is frozen: "
      f"they are re-read from `data/canonical/features.parquet`). In this run: RER platforms at {m.z_platforms_rer:.2f} m "
      f"({m.meth_platforms_rer}), i.e. {FLOOR_LEVELS_DOC[-4][0] - m.z_platforms_rer:.1f} m below the floor of the interchange hall; "
      "the Ae opinion gives +12,50 NGF (5,1 m).\n")
    w("## 1. What is produced\n")
    w("| Type | Features | Real length (m) | of which assumed (features) | of which assumed (m) |\n|---|---|---|---|---|")
    for typ in ["corridor", "stair", "escalator", "elevator"]:
        d = lin[lin["type"] == typ]
        w(f"| {typ} | {len(d)} | {d.L.sum():.0f} | {int(d.assumed.sum())} | {d[d.assumed].L.sum():.0f} |")
    tot, sup = lin.L.sum(), lin[lin.assumed].L.sum()
    w(f"| all links | {len(lin)} | {tot:.0f} | {int(lin.assumed.sum())} | {sup:.0f} |")
    w(f"\nShare of assumed among drawn links: {lin.assumed.mean():.1%} by count, {sup / tot:.1%} by length. "
      f"Spaces (`hall`, Polygon Z at floor level): {len(sal)}, {sal.geometry.area.sum():.0f} m², all from OSM polygons "
      "(no assumed space).\n")
    se = m.spaces.get(("s",) + HALL)
    if se is not None:
        r = np.array(se["geom"].minimum_rotated_rectangle.exterior.coords)
        elevations = sorted([float(np.hypot(*(r[0] - r[1]))), float(np.hypot(*(r[1] - r[2])))])
        hs = float(sal[sal.id == se["fid"]].height.iloc[0])
        w(f"Interchange hall (`clh_salle_echanges`, OSM relation 13878511, level -4): {se['aire']:.0f} m² with stairwells deducted, oriented bounding "
          f"rectangle {elevations[1]:.1f} × {elevations[0]:.1f} m, floor at {FLOOR_LEVELS_DOC[-4][0]:g} m (cote_document), height {hs:g} m.\n")
    w("Pedestrian graph: " + ", ".join(f"{k} {v}" for k, v in n["type"].value_counts().sort_index().items()) + f" ({len(n)} nodes); {len(e)} edges.\n")
    w("| Edges | Origin | Count | Length (m) |\n|---|---|---|---|")
    lib = {"osm": "attested by an OSM feature", "osm_contiguity": "inferred from the contiguity of two OSM spaces", "assumed": "assumed"}
    for (typ, orig), d in e.groupby(["type", "origin"]):
        w(f"| {typ} | {lib[orig]} | {len(d)} | {d.length.sum():.0f} |")
    w(f"\nShare of assumed in the graph: {e.assumed.mean():.1%} of edges, {e[e.assumed].length.sum() / e.length.sum():.1%} of length; "
      f"passages inferred from contiguity: {(e.origin == 'osm_contiguity').mean():.1%} of edges. A « corridor » edge attested by OSM "
      "is, for the most part, a walkway between the centre of an OSM space and one of its thresholds (end of a staircase, lift): "
      "the space is attested, the straight-line path inside it is an abstraction (`feature_id` = the space).\n")
    hall_id = n[n["type"] == "hall"].id.iloc[0]
    w("What the interchange hall reaches, according to the edges admitted:\n")
    w("| Edges admitted | RER platforms | Surface entrances | Metro lines (platforms reached) |\n|---|---|---|---|")
    for display_name, origs in (("OSM features only", ["osm"]), ("+ OSM contiguities", ["osm", "osm_contiguity"]), ("+ assumed routes", ["osm", "osm_contiguity", "assumed"])):
        g = nx.from_pandas_edgelist(e[e.origin.isin(origs)], "u", "v")
        comp = nx.node_connected_component(g, hall_id) if hall_id in g else {hall_id}
        w(f"| {display_name} | {len(set(n[n['type'] == 'platform_rer'].id) & comp)} | {len(set(n[n['type'] == 'access'].id) & comp)} | "
          f"{', '.join(sorted(set(n[(n['type'] == 'platform_metro') & n.id.isin(comp)].line.dropna())))} |")
    w("\nThe hall is connected to the 4 RER platforms by stairs, escalators and lifts, all present in OSM. "
      "The surface entrances additionally require crossing contiguous OSM spaces of the same level (hall, gallery, S3 landings): "
      "these passages are not OSM features; they are inferred and counted separately (`origine = osm_contiguite`).\n")
    g = nx.from_pandas_edgelist(e, "u", "v", edge_attr="length")
    w("Walking distances (shortest path in the graph):\n")
    targets = [(r.id, f"quai {r.line} ({r.feature_id})") for r in n[n["type"] == "platform_metro"].sort_values(["line", "id"]).itertuples()]
    seen = set()
    for nest, display_name in targets:
        ln = display_name.split(" (")[0]
        if ln in seen or nest not in g:
            continue
        seen.add(ln)
        w(f"- interchange hall (centre) → {display_name}: {nx.shortest_path_length(g, hall_id, nest, weight='length'):.0f} m")
    m4h = n[(n["type"] == "platform_metro") & (n.y > Y_ZONE)].sort_values("id")
    m7 = n[(n["type"] == "platform_metro") & (n.line == "M7")].sort_values("id")
    if len(m4h) and len(m7):
        d47 = min(nx.shortest_path_length(g, a, b, weight="length") for a in m4h.id for b in m7.id)
        w(f"- platforms of Les Halles (line 4) → platforms of Châtelet (line 7): {d47:.0f} m, to compare with « environ 800 m » "
          "(clh_concertation2007_p1_5) and « plus de 700 mètres » (web_archive_polerer_le_lieu_33_web_10). This is not a calibration: "
          "no length was fitted to these values.")
    tr = lin[lin.display_name.fillna("").str.contains("trottoir roulant")]
    if len(tr):
        w(f"- OSM moving walkways towards Châtelet ({', '.join(tr.id)}): {tr.L.sum():.0f} m end to end, against « 153 m » and "
          "« plus de 150 mètres » (web_wikipedia_fr_gare_clh_web_9 and _8).")
    w("\nNo `temps_parcours` constraint: the six documents publish no verified transfer time "
      "(the « 7 min » of clh_8e95 p. 15 come from signage in a computer-generated image).\n")

    w("## 2. Altitudes used\n")
    w("| OSM level | Altitude (m) | Method | Sigma (m) | Evidence |\n|---|---|---|---|---|")
    w("| 0 | IGN terrain at the point (35,1 to 36,1 at the entrances) | cite | 0,5 | DEM; the section gives R0 = 35,5 place Marguerite de Navarre |")
    for L in (-1, -2, -3, -4):
        zL, fact = FLOOR_LEVELS_DOC[L]
        w(f"| {L} (S{-L}) | {zL:g} | niveau_converti; cote_document for the interchange hall and the Marguerite de Navarre entrance | "
          f"{SIGMA_FLOOR_LEVEL_FORUM:g} (Forum), {SIGMA_FLOOR_LEVEL_CHATELET:g} (Châtelet); {SIGMA_DOC:g} as cote_document | {fact} |")
    w(f"| -5 | {m.z_platforms_rer:.2f} (re-read from the model, each platform keeps its own) | {m.meth_platforms_rer} | {np.hypot(m.sig_platforms_rer, 0.3):.1f} | model platforms; +12,50 NGF according to igedd_ae_clh_2011_p4_2 |")
    w("| fractional (-0,5; -0,75; -2,5; -3,5…) | linear interpolation between the two integer levels | interpole | 1,0 to 1,5 | - |")
    w("\n`elevation_document` is carried only by what the section shows: the floor of the interchange hall (S4 = 17,6) and the landings "
      f"of the Marguerite de Navarre entrance (radius of {RADIUS_NAVARRE:g} m around its entrances). Elsewhere, the same elevation is extended by the "
      "OSM `level`: `floor_level_converted`, wider sigma. The NGF datum is not written on the section: sigma 0.5 m rather than 0.2 m.\n")
    w("Altitudes by method (rows of `z_pilot`): " + ", ".join(f"{k} {v}" for k, v in z.method.value_counts().sort_index().items())
      + ". Features by method: " + ", ".join(f"{k} {v}" for k, v in f.method.value_counts().sort_index().items()) + ".\n")
    pq = [p for p in m.floors if p["rule"] == "platform_metro"]
    if pq:
        w("Floors level with a metro platform south of the Forum zone: they take the altitude of the model platform "
          "(instruction: the platforms give the altitude of the lower ends of the links), not that of the table.\n")
        w("| OSM level | Platforms | Platform altitude (m) | Table (m) | Deviation (m) |\n|---|---|---|---|---|")
        for p_ in sorted(pq, key=lambda p_: (p_["L"], p_["platforms"])):
            zt = m.z_table(p_["L"], "chatelet").z
            w(f"| {p_['L']:g} | {', '.join(p_['platforms'])} | {p_['z']:.2f} | {zt:.2f} | {p_['z'] - zt:+.2f} |")
        w("")
    if m.disagreements_platforms:
        w("Metro platforms in the Forum zone: the neighbouring floor keeps the documented table, the platform keeps its model "
          "altitude, and the deviation is written to `data/interim/constraints.parquet` (`same_floor_level`) for the fit:\n")
        for d in m.disagreements_platforms:
            w(f"- {d['platform']} ({d['line']}, level {d['level']:g}): platform at {d['z_quai']:.2f} m (sigma {d['sigma_quai']:.1f}), floor of the same "
              f"level at {d['z_floor']:.1f} m; deviation {d['z_quai'] - d['z_floor']:+.1f} m.")
        w("")
    too_bottom = m.diag.get("quai_du_modele_trop_bas_au_dessus", [])
    if too_bottom:
        w("Visible consequence: " + "; ".join(f"{a} passes {dz:.1f} m below {b}" for a, b, dz in too_bottom)
          + ". The height of these spaces was not trimmed for all that (the platform does not belong to this part).\n")

    w("## 3. Flights and heights\n")
    iv = pd.DataFrame(info_flights).T
    for typ, display_name in (("escalator", "Escalators"), ("stair", "Fixed stairs")):
        d = iv[iv["type"] == typ]
        if not len(d):
            continue
        aj = d.adjustment.fillna("none").value_counts().to_dict()
        w(f"- {display_name}: {len(d)}; OSM route kept as is {aj.get('none', 0)}, inclined part at 30° centred on a route that is too long "
          f"{aj.get('landings', 0)}, route extended around its middle to stay within 35° {aj.get('allonge', 0)}; "
          f"final angle from {d.angle.astype(float).min():.1f}° to {d.angle.astype(float).max():.1f}°; height difference from {d.dz.astype(float).min():.2f} to {d.dz.astype(float).max():.2f} m.")
    esc = f[f["type"] == "stair"]
    if len(esc):
        w(f"- Steps: {int(esc.treads.sum())} in total, height from {esc.height_tread.min() * 100:.1f} to {esc.height_tread.max() * 100:.1f} cm; "
          f"OSM `step_count` used for {int((iv.get('marches_source') == 'osm').sum())} staircases, count computed for the others (height difference / 16 cm).")
    all_ = iv[(iv.adjustment == "allonge") & ~iv.assumed.astype(bool)]
    w(f"- The {len(all_)} extended routes come mostly from the hall-to-platform flights: with platforms re-read at {m.z_platforms_rer:.2f} m the height difference is "
      f"{FLOOR_LEVELS_DOC[-4][0] - m.z_platforms_rer:.1f} m, too much for the length of the OSM ways; at +12,50 NGF (5,1 m) most fit without adjustment.")
    small = iv[(iv.dz.astype(float) < 1.5) & (iv["type"] != "corridor")]
    if len(small):
        w(f"- {len(small)} flights with less than 1.5 m of height difference ({', '.join(sorted(small.index)[:8])}{'…' if len(small) > 8 else ''}): "
          "they connect a floor set on a metro platform and a floor from the table; their small height reveals the deviation between the two, not a real structure.")
    w("- Space heights: Forum S4 3,1 m (facts, see 4); S3 and deep levels of the Forum: gauge `pieton_grand_pole_hauteur_sous_plafond` "
      "bounded by the floor above minus a 0,4 m slab; elsewhere gauge `pieton_salle_billets_hauteur_sous_plafond`; "
      "always bounded by the terrain minus 1 m and by the floor of any space of this part located above.")
    if notes_h:
        w("- Spaces whose bound fell below 2,5 m (height brought back to 2,5 m, to be reviewed): "
          + "; ".join(f"{k} ({v[0]} m, {v[1]})" for k, v in sorted(notes_h.items())) + ".")
    w("- Widths: OSM `width` if it is within the range for the type, otherwise gauge (corridor 3,0 m; staircase 2,75 m; escalator 1,0 m, "
      "customary value outside the table; lift: 2,0 m shaft). No width is measured.\n")

    w("## 4. Settled disagreements (section 5: keep both, median, sigma widened to the spread)\n")
    w("- Ceiling height of the interchange hall: 2,90 m (clh_patrimoine_2004_souterrain_p1_6, original average), 3,1 m under beams "
      "and 3,5 m under slab (clh_gtt_20090907_cr_p24_5 and _p24_4). Median 3,1 m, sigma 0,6 m; all three values are in the constraints. "
      "The 7 to 8 m of the double-height vestibule of the Marguerite de Navarre entrance (clh_8e95_p6_2, clh_gtt_20090907_cr_p18_7) are not "
      "modelled: OSM does not draw this volume.")
    if se is not None:
        w(f"- Dimensions of the hall: 160 m × 68 m projected and 55 m before works (clh_8e95_p5_1 to _p5_3), 250 m × 70 m for the whole level "
          f"(clh_patrimoine_2004_souterrain_p1_4 and _p1_5), 185 m measured on an image (clh_concertation2007_p1_15, confidence 0,35). Geometry used: "
          f"the OSM polygon ({elevations[1]:.1f} × {elevations[0]:.1f} m), within the sigma of the 2011 values (16,5 and 7,3 m); the documented dimensions "
          "remain constraints, not the geometry.")
    w("- S3: 21,5 (section) and 21,40 NGF (clh_patrimoine_2004_souterrain_p13_14); S2: 27,0 and 27,20 NGF (p13_15). Deviations of 0,1 and 0,2 m, "
      "below the 0,5 m sigma: section values kept (pilot instruction), both as constraints.")
    w("- Surface: 35,5 (section), +35 NGF (igedd_ae_clh_2011_p4_1), IGN terrain 35,1 to 36,1 at the entrances. The upper ends of the links take the "
      "terrain at the point (like the entrances already in the model).")
    w("- Hall floor: 17,6 (section); « à 17,5 m de profondeur » (two sources) gives 17,5 to 18,0 depending on the zero: consistent, 17,6 kept.")
    w(f"- RER platforms: +12,50 NGF (Ae), 22,5 m below ground (two sources); the model gives {m.z_platforms_rer:.2f} m in this run. This part "
      "follows the model; the constraint is written for the fit.")
    w("- Equipment of the Marguerite de Navarre entrance (disagreement V3: 4 escalators in total or 4 per flight): OSM draws 4 on the "
      "S4-S3 flight and 4 on the S3-surface flight, with 2 lifts, like the 2011 plan and the project website; this is what is modelled.")
    w("- Berger and Rambuteau S3-S4 extensions (disagreement V4): OSM gives 2 escalators and 1 fixed staircase at each entrance, like "
      "clh_3e0e et clh_276c.")
    w("- Number of the Porte Berger (5 according to the project signage, 2 in OSM): not settled; the entrances keep their OSM identifiers.")
    w(f"- Hub facts discarded: {', '.join(sorted(x for x in m.rejected if x and x.startswith('clh_')))} (Verifier disagreement or "
      f"fictitious signage); {sum(1 for x in m.rejected if x and not x.startswith('clh_'))} other facts in disagreement, outside the hub, are not used either.\n")

    w("## 5. What is assumed\n")
    if m.assumed:
        for s_ in m.assumed:
            ids = [i for i in f.id if i.startswith(f"clh:couloir_suppose:{s_['line']}") or i.startswith(f"clh:escalier_suppose:{s_['line']}:")]
            d = lin[lin.id.isin(ids)]
            w(f"- Platforms {s_['line']} ({', '.join(r.id for r in s_['platforms'])}): outside the fine OSM extraction of the hub. Link known from "
              f"{', '.join(s_['facts']) or s_['source']}; route assumed from {s_['space']['fid']} (level {s_['space']['L']:g}), {s_['mode']}; "
              f"{len(d)} features, {d.L.sum():.0f} m; `assumed` true, heuristic method, sigma at least 2 m. The route may pass under buildings: not checked.")
    else:
        w("- No assumed route.")
    w("- Upward direction of a few staircases without `inclined` and without a clear attachment: "
      f"{len(m.diag.get('sens_indetermine', []))} cas ({', '.join(str(x) for x in m.diag.get('sens_indetermine', []))}) ; "
      f"`inclined` contradicted by the attachments: {len(m.diag.get('sens_incline_contredit', []))}.")
    w(f"- Levels inferred for {len(m.diag.get('escaliers_niveaux_deduits', []))} staircases without `level` (enclosing stairwell or spaces at both ends); "
      f"{sum(1 for d in m.lines.values() if d.get('tremie'))} flights drawn along the major axis of an OSM staircase polygon without a `steps` way.\n")

    w("## 6. Internal checks for this part\n")
    if ctl:
        for k in sorted(ctl):
            w(f"- {k} : {len(ctl[k])} ({'; '.join(str(x) for x in ctl[k][:6])}{'…' if len(ctl[k]) > 6 else ''})")
    else:
        w("- No deviation: escalators between 27 and 35 degrees, steps of 14 to 18 cm, widths and heights within range, nothing above "
          "the terrain, no space through the floor of a space located above, ordered levels.")
    w("- The project checks are run next: `uv run python -m pipeline.export.canonical`, `uv run python -m pipeline.checks`, "
      "`uv run pytest tests/acceptance/test_v0.py -k \"c1 or c2 or c6\" -q`.\n")

    w("## 7. What is missing, doubts, ambiguity choices\n")
    gd = nx.from_pandas_edgelist(e, "u", "v")
    nn = n.set_index("id")
    dead = [i for i, dg in gd.degree() if dg == 1]
    surf = [i for i in dead if nn.type[i] == "junction" and nn.floor_level[i] == 0]
    background = [i for i in dead if nn.type[i] in ("junction", "landing") and nn.floor_level[i] != 0]
    w(f"- {len(surf)} ends of staircases or lifts come out at the surface without a numbered entrance in OSM (Forum doors, street openings); "
      f"{len(background)} links end in a dead end underground (arrival space missing from OSM): {', '.join(sorted(background)[:8])}.")
    w(f"- Outside the hall's component, hence not exported: {len(m.diag.get('espaces_hors_composante', []))} spaces and "
      f"{len(m.diag.get('liaisons_hors_composante', []))} OSM links (Étienne Marcel, Pont Neuf, isolated entrances); "
      f"{len(m.diag.get('escaliers_sans_niveau', []))} OSM staircases without `level` and without an inferable level (mostly surface streets); "
      f"lifts without usable levels: {', '.join(m.diag.get('ascenseurs_sans_niveaux', []) + m.diag.get('ascenseurs_non_rattaches', []))}.")
    w("- Platforms of lines 7 and 11: the fine OSM extraction stops south of the level -1 corridor; mezzanines, real staircases and levels of these "
      "two stations are missing. An Overpass extraction extended to the south (place du Châtelet, quai de Gesvres) would remove the assumption.")
    w("- Châtelet stations: their OSM `level` values are read in the Forum table, 150-400 m from the section (sigma 1.5 m); no documentary elevation "
      "exists for their mezzanines.")
    w("- Possible matches not recorded in `entity` (ENTITES.yaml does not give these OSM features, nothing is settled): way 558799202 "
      "(level -1, OSM description « Grand tapis roulant de la station Châtelet ») for `clh_couloir_tapis_m1_m7`; way 558799205 (level -4, "
      "« Lien entre métro et RER ») and moving walkways 567389721 and 567389722 for `clh_couloir_m4_m7`, `clh_couloir_ferronnerie` or "
      "`clh_tunnel_correspondance_m14`; way 508164294 (level -4, 3 277 m², contiguous with the hall to the west, 159 × 53 m): nature not established, "
      "too large to be the only `clh_galerie_laterale`.")
    w("- The rue de la Ferronnerie lift (existing before works, removed in the project), the safety towers and the firefighter stairs are not "
      "in OSM: not modelled. OSM way 1041199620 (`highway=elevator` with `inclined`, level -4;-3, 20 m from the hall) is modelled as a "
      "vertical S4-S3 lift; if it is an inclined lift, its travel is underestimated.")
    w("- Choices: a walkway through a space passes through its centre (lengths overstated in large spaces, up to twice the direct path); "
      "two OSM spaces of the same level that touch over at least 1.5 m are connected (`indoor=area` has no partition by definition; for "
      "`indoor=corridor` it is an assumption); a link end attaches to the space of the same level less than 0.75 m away (3 m for an isolated end "
      "and for lifts); a level-0 walkway longer than 30 m is treated as street.")
    w("- Inaccessible sources: none new; no new source declared. Nothing is taken from the axonometric drawings or from cartometro.")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    build()
