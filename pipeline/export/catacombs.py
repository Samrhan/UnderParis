"""Catacombs of Paris: PUBLIC VISITOR ROUTE only, layer `catacombs` (distinct from `quarries`).

    uv run python -m pipeline.export.catacombs        (then pipeline.export.canonical, pipeline.checks)

Scope: the municipal ossuary open to the public. Nothing from the network not open to the public is read or drawn (neither
layout nor name): only the three OSM objects of the Cartographer's `route_public` class are accepted (museum, entrance
door, exit), and an object with `private`/`no` access is discarded even if it were among them.

What is WRITTEN (data/interim/catacombs/facts.jsonl, quotes found word for word by the Cartographer):
  - entrance door (1 av. du Colonel-Henri-Rol-Tanguy) and exit (21 bis av. René-Coty): OSM positions (ODbL);
  - 20 m below the surface (round value, × 3 sources, including « 20 m sous l'avenue du Colonel Rol-Tanguy »);
  - 131 steps down (official site; 130 according to paris.fr and Wikipedia), 112 back up;
  - route of 1.5 km (official site, route reopened on 8 April 2026); ossuary of 11 000 m².
What is INFERRED or ASSUMED (and stated as such in each object):
  - altitudes: IGN DEM ground at the point − 20 m (sigma 2 m); step height = 20 m / number of steps (inferred);
  - stair shaft: shape and footprint unknown, drawn as a vertical shaft directly below the OSM door;
  - gallery: layout UNKNOWN (no reusable plan; the visitor plan of the official site is copyrighted, D-020).
    Layout hypothesis, the simplest one: shortest path under the axis of public streets (Filaire and street sections
    of the Ville de Paris), from avenue du Colonel-Henri-Rol-Tanguy (written at the start of the route) to the
    exit. No cached text says that the galleries follow the streets: it is a hypothesis, not a fact. The layout
    is not lengthened towards 1.5 km (no invented detour); the label states the real length and that the layout is
    not known. Cross-section: quarry gallery gauge (approximate);
  - the ossuary (11 000 m²) has no written position: it is not drawn;
  - the gallery 18 m below rue Rémy-Dumoncel (Wikipedia, section on the pre-2017 exit) has neither a position along
    the street nor a 2026 state written: the assumed layout does not pass under this street, the value stays a fact.

Outputs: data/interim/parts/{features,z,nodes,edges}_catacombes.parquet (assembled by pipeline.export.canonical),
data/interim/interior-modeler/catacombs.jsonl (pedestrian graph of the role), data/interim/catacombs/model.json (summary).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from shapely.ops import substring

from pipeline import schema
from pipeline.gauges import G, S, rule, table

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "data/interim/parts"
INTERIM = ROOT / "data/interim/catacombs"
FILE_OSM = INTERIM / "osm_objects.jsonl"
FILE_FACTS = INTERIM / "facts.jsonl"
SPANS = ROOT / "data/interim/roads/spans.parquet"
TRACKS = ROOT / "data/raw/apport_utilisateur/opendata.paris.fr__voie.geojson"
OUTPUT_MODELER = ROOT / "data/interim/interior-modeler/catacombs.jsonl"
SUMMARY = INTERIM / "model.json"

LAYER = "catacombs"
PUBLIC_OSM = {"museum": 493870538, "entrance": 6496084588, "exit": 4816418121}
SRC_OSM = "osm_catacombes_parcours"
SRC_DEM = "ign_rge_alti"
SRC_TRACE = "regle:catacombes_trace_suppose+paris_troncon_voie+apport_paris_voie"
STREET_DEPARTURE = "Avenue du Colonel Henri Rol-Tanguy"
DEPTH, SIGMA_DEPTH = 20.0, 2.0       # facts cat_001 to cat_003: round value, measured object not specified
SIGMA_GROUND = 0.5                                # IGN DEM at the point (project convention for entrances)
WRITTEN_LENGTH = 1500.0                       # facts cat_012, cat_013 (official site, paris.fr, 2026 route)
KEPT_FACT = {"descente": "cat_006", "remontee": "cat_007"}   # official site, page viewed on 2026-12-14
STEP_PROFILE = 10.0                              # m: one vertex every 10 m along the gallery (terrain)
WIDTH_SHAFT_AFFICHAGE = 2.0                  # m: only for the intersection check (width not written)
FREE_HEIGHT_SHAFT = 2.5
INVERT_UNDER_RAIL = 1.0                         # m: envelope of a track = [rail − 1 m, rail + section height]
HEIGHT_DEFAULT = 2.5

TO_L93 = Transformer.from_crs(4326, schema.EPSG, always_xy=True)


# ----------------------------------------------------------------------------------------------- facts and rules
def treads(facts: list[dict]) -> dict:
    """Written numbers of steps, by direction. Two sources in disagreement: all kept, median, sigma widened to
    the deviation; the value retained for the object is the official site's (KEPT_FACT)."""
    out = {}
    for sens, word in (("descente", "descente"), ("remontee", "remont")):
        fs = [f for f in facts if f.get("unit") == "treads" and f.get("value") is not None
              and word in (str(f.get("measured_object") or "") + " " + str(f.get("quantity") or "")).lower()]
        if not fs:
            continue
        vals = [float(f["value"]) for f in fs]
        by_value: dict[int, list[str]] = {}
        for f in fs:
            by_value.setdefault(int(f["value"]), []).append(f["id"])
        ret = next((int(f["value"]) for f in fs if f["id"] == KEPT_FACT[sens]), None)
        if ret is None:
            ret = max(by_value, key=lambda v: len(by_value[v]))
        med = float(np.median(vals))
        out[sens] = {"values": by_value, "facts": sorted(f["id"] for f in fs), "median": med, "kept": ret,
                     "sigma": max(0.5, float(np.ptp(vals)))}
    return out


def height_tread(height_difference: float, n: float) -> float:
    """INFERRED step height: height difference / number of steps (not a measurement)."""
    return round(float(height_difference) / float(n), 4)


def check_tread(h: float) -> bool:
    """True if the inferred height falls within the step range (gauge pieton_marche_hauteur)."""
    g = table()["pieton_marche_hauteur"]
    return float(g["min"]) <= float(h) <= float(g["max"])


def public_points(lines: list[dict]) -> dict:
    """Entrance door, exit and museum among the Cartographer's OSM objects: class `route_public`, known
    identifier (PUBLIC_OSM), non-private access. Everything else is ignored."""
    by_id = {v: k for k, v in PUBLIC_OSM.items()}
    out = {}
    for o in lines:
        if o.get("category") != "route_public" or o.get("osm_type") != "node":
            continue
        if str((o.get("tags") or {}).get("access", "")).lower() in ("private", "no"):
            continue
        key = by_id.get(int(o.get("osm_id", -1)))
        if key is None:
            continue
        lon, lat = o["geometry"]["coordinates"][:2]
        x, y = TO_L93.transform(lon, lat)
        out[key] = {"osm_id": int(o["osm_id"]), "x": float(x), "y": float(y), "tags": o.get("tags") or {}}
    return out


def _address(tags: dict) -> str | None:
    n, r = tags.get("addr:housenumber"), tags.get("addr:street")
    return f"{n} {r}" if n and r else None


# ------------------------------------------------------------------------------------------------ assumed layout
def _key(p) -> tuple:
    return (round(float(p[0]), 1), round(float(p[1]), 1))


def _cut(lines: list, P, display_name=None):
    """Cuts the line closest to P (among those with the given name) at the projection of P."""
    cand = [i for i, (_, n) in enumerate(lines) if display_name is None or n == display_name]
    if not cand:
        raise ValueError(f"no street named {display_name!r} in the street data read")
    i = min(cand, key=lambda k: lines[k][0].distance(P))
    g, n = lines[i]
    s = g.project(P)
    q = g.interpolate(s)
    rest = lines[:i] + lines[i + 1:]
    for part in (substring(g, 0, s), substring(g, s, g.length)):
        if part.geom_type == "LineString" and part.length > 0.01:
            rest.append((part, n))
    return rest, _key(q.coords[0]), float(g.distance(P))


def assumed_trace(streets: gpd.GeoDataFrame, entrance, exit, street_departure: str) -> dict:
    """Shortest path under the axis of public streets, from the entrance door (connected to the street written at the start
    of the route) to the exit door (connected to the nearest street). Straight-line connections. No detour."""
    entrance, exit = shapely.Point(entrance), shapely.Point(exit)
    lines = []
    for g, n in zip(streets.geometry, streets["display_name"]):
        for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
            if part.length > 0.01:
                lines.append((part, n))
    lines, ke, de = _cut(lines, entrance, street_departure)
    lines, ks, ds = _cut(lines, exit)
    gr = nx.Graph()
    for g, n in lines:
        a, b = _key(g.coords[0]), _key(g.coords[-1])
        if a == b:
            continue
        if not gr.has_edge(a, b) or gr.edges[a, b]["w"] > g.length:
            gr.add_edge(a, b, w=g.length, display_name=n, geom=g)
    path = nx.shortest_path(gr, ke, ks, weight="w")
    coords = [tuple(entrance.coords[0])]
    streets_seq: list[list] = []
    for a, b in zip(path[:-1], path[1:]):
        d = gr.edges[a, b]
        c = list(d["geom"].coords)
        if _key(c[0]) != a:
            c = c[::-1]
        coords += [tuple(p[:2]) for p in c]
        if streets_seq and streets_seq[-1][0] == d["display_name"]:
            streets_seq[-1][1] += d["w"]
        else:
            streets_seq.append([d["display_name"], d["w"]])
    coords.append(tuple(exit.coords[0]))
    own = [coords[0]]
    for p in coords[1:]:
        if math.hypot(p[0] - own[-1][0], p[1] - own[-1][1]) > 0.01:
            own.append(p)
    geom = shapely.LineString(own)
    return {"geometry": geom, "streets": [(n, float(w)) for n, w in streets_seq], "length": float(geom.length),
            "joins": (de, ds)}


# ------------------------------------------------------------------------------------------------------- objets
def _written_depth(facts: list[dict]) -> tuple[str, str]:
    """Depth facts at 20 m: (anchor « a+b+c », sources « s1+s2 »)."""
    fs = [f for f in facts if f.get("type") == "depth" and f.get("value") is not None
          and abs(float(f["value"]) - DEPTH) < 1e-6]
    ids = [f["id"] for f in fs]
    srcs = list(dict.fromkeys(str(f["source_id"]) for f in fs if f.get("source_id")))
    return "+".join(ids) or None, "+".join(srcs)


def _fmt(v: float, d: int = 1) -> str:
    return f"{v:.{d}f}".replace(".", ",")


def build_objects(entrance, exit, trace: dict, ground, facts: list[dict], names: dict | None = None):
    """Canonical objects, altitudes, nodes and edges of the pedestrian graph. `sol(x, y)`: ground altitude (arrays)."""
    names = names or {}
    ex, ey = float(entrance[0]), float(entrance[1])
    sx, sy = float(exit[0]), float(exit[1])
    zse, zss = (float(np.asarray(ground(np.array([x]), np.array([y]))).ravel()[0]) for x, y in ((ex, ey), (sx, sy)))
    anc, src_depth = _written_depth(facts)
    src_z_bottom = "+".join(x for x in (src_depth, SRC_DEM) if x)
    m = treads(facts)
    sig_bottom = float(np.hypot(SIGMA_DEPTH, SIGMA_GROUND))
    rule_bottom = (f"written depth: {DEPTH:g} m below the surface (round value, measured object not specified); "
                 "ground: IGN DEM at the point")
    rule_ground = "surface: IGN DEM altitude"
    feats, zrows, nodes, arcs = [], [], [], []

    def feat(**k):
        d = {"width": None, "height": None, "floor_level": None, "station": None, "line": None, "ref_track": None,
             "entity": None, "elevated": False, "service": None, "treads": None, "height_tread": None,
             "fact_id": None, "doc_text": None, "doc_part": None, "method_caption": None, "sens": None,
             "written_length": None, "layer": LAYER}
        d.update(k)
        feats.append(d)
        return d

    # surface entrances (OSM)
    for key, (x, y, zs) in (("entrance", (ex, ey, zse)), ("exit", (sx, sy, zss))):
        fid = f"catacombes:acces:{key}"
        adr = names.get(key)
        feat(id=fid, type="access", geometry=shapely.Point(x, y, zs), floor_level=0.0, entity=f"cat_pavillon_{key}",
             source_id=SRC_OSM, assumed=False, method="cited", sigma=SIGMA_GROUND, category="surface",
             display_name=f"Catacombs: visitor {'entrance' if key == 'entrance' else 'exit'}" + (f" ({adr})" if adr else ""),
             origin="osm", fact_id="cat_017" if key == "entrance" else "cat_018",
             doc_text=("visitor entrance door (OpenStreetMap, ODbL)" if key == "entrance"
                        else "visitor exit (OpenStreetMap, ODbL); the exit has no longer been on rue Rémy-Dumoncel since 2017"))
        zrows.append((fid, -1, zs, "cited", SIGMA_GROUND, None, SRC_DEM, "surface entrance: IGN DEM altitude"))

    # stair shaft: height difference = 20 m written; step height inferred
    other_values = {}
    for sens, (x, y, zs) in (("descente", (ex, ey, zse)), ("remontee", (sx, sy, zss))):
        ms = m.get(sens)
        if ms is None:
            continue
        fid = f"catacombes:escalier:{sens}"
        zb = zs - DEPTH
        h = height_tread(DEPTH, ms["median"])
        other = sorted(v for v in ms["values"] if v != ms["kept"])
        other_values[sens] = other
        written = f"{ms['kept']} steps {'going down' if sens == 'descente' else 'going up'} (official site"
        written += (" ; " + ", ".join(str(v) for v in other) + " according to paris.fr and Wikipedia)") if other else ")"
        doc = (f"{written}; height difference {DEPTH:g} m (written depth, round value, sigma {SIGMA_DEPTH:g} m); "
               f"inferred step height {_fmt(h, 3)} m ({DEPTH:g} m / {_fmt(ms['median'], 1).replace(',0', '')} steps), "
               "not a measurement. Shape and footprint of the shaft unknown: drawn as a vertical shaft directly below the "
               "porte (OpenStreetMap).")
        feat(id=fid, type="stair", geometry=shapely.LineString([(x + 0.01, y, zs), (x, y, zb)]),
             entity=f"cat_escalier_{sens}", source_id=f"{SRC_OSM}+catacombes_site_fr_informations_pratiques",
             assumed=True, method="cited", sigma=sig_bottom, category="underground",
             display_name=f"Catacombs: {'descent' if sens == 'descente' else 'ascent'} staircase ({ms['kept']} steps)",
             origin="fact", treads=int(ms["kept"]), height_tread=h, fact_id="+".join(ms["facts"]),
             doc_text=doc, sens=sens,
             doc_part="written: number of steps, depth 20 m; inferred: step height; assumed: shape of the shaft",
             method_caption="written depth (20 m) below the IGN terrain")
        zrows += [(fid, 0, zs, "cited", SIGMA_GROUND, None, SRC_DEM, rule_ground),
                  (fid, 1, zb, "cited", sig_bottom, anc, src_z_bottom, rule_bottom)]

    # gallery: assumed layout, floor 20 m below the ground of each vertex
    g2 = trace["geometry"].segmentize(STEP_PROFILE)
    xy = shapely.get_coordinates(g2)
    xy[0], xy[-1] = (ex, ey), (sx, sy)
    zz = np.asarray(ground(xy[:, 0], xy[:, 1]), dtype=float) - DEPTH
    fid = "catacombes:galerie:supposee"
    larg, top = G("carrieres_calcaire_galerie_largeur"), G("carrieres_calcaire_galerie_hauteur")
    streets_txt = ", ".join(f"{n} ({round(l)} m)" for n, l in trace["streets"])
    Ld = float(shapely.length(shapely.LineString(xy)))
    doc = (f"Assumed layout, not a survey: shortest path under the axis of public streets, from the entrance door to the "
           f"exit door: {streets_txt}; {round(Ld)} m drawn. The real route is about 1.5 km long (official site, "
           "route reopened on 8 April 2026); real layout not known (no reusable public plan). Hypothesis: "
           "the galleries follow the public streets (no text says so in general; only the start, under avenue "
           "du Colonel-Rol-Tanguy, and a gallery under rue Rémy-Dumoncel are written). Level: 20 m below the ground "
           "(written, round value). The ossuary (11 000 m²) has no written position: it is not drawn.")
    feat(id=fid, type="tunnel", geometry=shapely.LineString(np.column_stack([xy, zz])), width=larg, height=top,
         entity="cat_parcours_public", source_id=SRC_TRACE, assumed=True, method="cited",
         sigma=sig_bottom, category="underground", display_name="Catacombs: gallery of the visitor route (assumed layout)",
         origin="assumed", fact_id=anc, doc_text=doc, written_length=WRITTEN_LENGTH,
         doc_part=("written: depth 20 m, length 1.5 km, entrance and exit; assumed: layout in plan; "
                   f"cross-section: quarry gallery gauge ({rule('carrieres_calcaire_galerie_largeur')}, "
                   f"{rule('carrieres_calcaire_galerie_hauteur')})"),
         method_caption="written depth (20 m) below the IGN terrain, assumed layout")
    rg = (f"{rule_bottom}; assumed layout in plan (shortest path under the axis of public streets), the ground is taken "
          "directly above the assumed layout")
    zrows += [(fid, i, float(z), "cited", sig_bottom, anc, src_z_bottom, rg) for i, z in enumerate(zz)]

    # pedestrian graph: surface -> bottom of shaft -> gallery -> bottom of shaft -> surface
    def node(nest, typ, x, y, z, fidn, sup, meth, sig, lvl):
        nodes.append({"id": nest, "graph": "pedestrian", "type": typ, "x": x, "y": y, "z": z, "line": None,
                       "station": None, "feature_id": fidn, "assumed": sup, "floor_level": lvl, "method": meth, "sigma": sig})
    node("catacombes:n:entree_surface", "access", ex, ey, zse, "catacombes:acces:entree", False, "cited", SIGMA_GROUND, 0.0)
    node("catacombes:n:entree_bas", "landing", ex, ey, zse - DEPTH, "catacombes:escalier:descente", True, "cited", sig_bottom, None)
    node("catacombes:n:sortie_bas", "landing", sx, sy, zss - DEPTH, "catacombes:escalier:remontee", True, "cited", sig_bottom, None)
    node("catacombes:n:sortie_surface", "access", sx, sy, zss, "catacombes:acces:sortie", False, "cited", SIGMA_GROUND, 0.0)

    def arc(u, v, typ, fidf, L, link_kind):
        arcs.append({"id": f"{fidf}#1", "graph": "pedestrian", "u": u, "v": v, "type": typ, "line": None, "station": None,
                     "ref_track": None, "feature_id": fidf, "length": round(L, 3), "assumed": True,
                     "origin": "assumed" if typ == "corridor" else "fact", "link_kind": link_kind})
    arc("catacombes:n:entree_surface", "catacombes:n:entree_bas", "stair", "catacombes:escalier:descente", DEPTH, "flight")
    L3 = float(np.sum(np.sqrt(np.diff(xy[:, 0]) ** 2 + np.diff(xy[:, 1]) ** 2 + np.diff(zz) ** 2)))
    arc("catacombes:n:entree_bas", "catacombes:n:sortie_bas", "corridor", fid, L3, "flat")
    arc("catacombes:n:sortie_bas", "catacombes:n:sortie_surface", "stair", "catacombes:escalier:remontee", DEPTH, "flight")
    return feats, zrows, nodes, arcs


# ------------------------------------------------------------------------------------- intersections (check)
def _samples(geom, step=2.0):
    c = shapely.get_coordinates(geom, include_z=True)
    if len(c) == 1:
        return c
    out = [c[0]]
    for a, b in zip(c[:-1], c[1:]):
        n = max(1, int(math.ceil(float(np.linalg.norm(b - a)) / step)))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return np.array(out)


def _num(v, default):
    try:
        v = float(v)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def neighbors(cat: gpd.GeoDataFrame, other: gpd.GeoDataFrame, margin: float = 0.0) -> list[dict]:
    """Pairs (catacombs object, structure) that overlap in plan (distance < sum of the half-widths + margin),
    with the free vertical gap between their envelopes (negative = the volumes intersect).
    Envelopes: gallery [floor, floor + height]; shaft [z, z + 2.5 m] along the shaft; track [rail − 1 m,
    rail + section height]; other structures [z, z + height]. Surface entrances (points) are ignored."""
    if cat is None or not len(cat) or other is None or not len(other):
        return []
    a = other[~other["type"].isin(["access", "switch"])]
    a = a[a.geometry.notna() & ~a.geometry.is_empty]
    if not len(a):
        return []
    geoms = a.geometry.values
    tree = shapely.STRtree(geoms)
    larg_a = np.array([_num(v, 3.0) for v in a["width"]]) if "width" in a else np.full(len(a), 3.0)
    top_a = np.array([_num(v, HEIGHT_DEFAULT) for v in a["height"]]) if "height" in a else np.full(len(a), HEIGHT_DEFAULT)
    types_a = a["type"].to_numpy()
    ids_a = a["id"].astype(str).to_numpy()
    layers_a = a["layer"].astype(str).to_numpy()
    out = {}
    for r in cat.itertuples(index=False):
        if r.type == "access" or r.geometry is None:
            continue
        w = _num(getattr(r, "width", None), WIDTH_SHAFT_AFFICHAGE)
        h = _num(getattr(r, "height", None), FREE_HEIGHT_SHAFT)
        pts = _samples(r.geometry)
        P = shapely.points(pts[:, 0], pts[:, 1])
        dmax = w / 2 + float(larg_a.max()) / 2 + margin
        ip, ia = tree.query(P, predicate="dwithin", distance=dmax)
        for i, j in zip(ip, ia):
            d = float(shapely.distance(P[i], geoms[j]))
            if d >= w / 2 + larg_a[j] / 2 + margin:
                continue
            g = geoms[j]
            if g.geom_type in ("LineString", "MultiLineString"):
                c3 = shapely.get_coordinates(g, include_z=True)
                if np.ptp(c3[:, 0]) < 0.05 and np.ptp(c3[:, 1]) < 0.05:          # vertical structure (lift)
                    zb, zh = float(c3[:, 2].min()), float(c3[:, 2].max())
                else:
                    zo = float(shapely.get_coordinates(g.interpolate(g.project(P[i])), include_z=True)[0, 2])
                    zb, zh = zo, zo
            else:
                zs_ = shapely.get_coordinates(g, include_z=True)[:, 2]
                zb, zh = float(zs_.min()), float(zs_.max())
            if types_a[j] == "track":
                bottom, top_ = zb - INVERT_UNDER_RAIL, zh + top_a[j]
            else:
                bottom, top_ = zb, zh + top_a[j]
            zc_bottom, zc_top = float(pts[i, 2]), float(pts[i, 2]) + h
            deviation = max(bottom - zc_top, zc_bottom - top_)          # > 0: separate; < 0: intersect
            key = (str(r.id), ids_a[j])
            if key not in out or deviation < out[key]["deviation"]:
                out[key] = {"object": key[0], "other": key[1], "layer": layers_a[j], "type": types_a[j],
                            "distance_plan": round(d, 2), "deviation": round(deviation, 2),
                            "position": "below" if zc_top <= bottom else ("above" if zc_bottom >= top_ else "section"),
                            "z_catacombs": round(zc_bottom, 2), "z_structure": [round(bottom, 2), round(top_, 2)]}
    return sorted(out.values(), key=lambda v: v["deviation"])


def conflicts(cat: gpd.GeoDataFrame, other: gpd.GeoDataFrame) -> list[dict]:
    """Volume intersections between the route and the structures (tracks, platforms, corridors, halls)."""
    return [v for v in neighbors(cat, other) if v["deviation"] < 0]


# ------------------------------------------------------------------------------------------------------ data
def _jsonl(f: Path) -> list[dict]:
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()]


def load() -> dict:
    for f in (FILE_OSM, FILE_FACTS, SPANS, TRACKS):
        if not f.exists():
            raise FileNotFoundError(str(f.relative_to(ROOT)))
    from pipeline.adapters.terrain import altitude
    pts = public_points(_jsonl(FILE_OSM))
    if not {"entrance", "exit"} <= set(pts):
        raise FileNotFoundError("entrance door or exit missing from osm_objets.jsonl")
    facts = _jsonl(FILE_FACTS)
    entrance = np.array([pts["entrance"]["x"], pts["entrance"]["y"]])
    exit = np.array([pts["exit"]["x"], pts["exit"]["y"]])
    t = gpd.read_parquet(SPANS)
    center = shapely.Point((entrance + exit) / 2)
    t = t[(t.c_niveau == 0) & t.intersects(center.buffer(1500))]
    v = gpd.read_file(TRACKS, columns=["n_sq_vo", "l_longmin"], ignore_geometry=True)
    t = t.assign(display_name=t.n_sq_vo.map(dict(zip(v.n_sq_vo, v.l_longmin))))[["display_name", "geometry"]]
    trace = assumed_trace(t, entrance, exit, STREET_DEPARTURE)
    names = {"entrance": _address(pts["entrance"]["tags"]) or _address(pts.get("museum", {}).get("tags", {})),
            "exit": _address(pts["exit"]["tags"])}
    return {"entrance": entrance, "exit": exit, "facts": facts, "trace": trace, "ground": altitude, "names": names,
            "points": pts}


def _structures_network() -> gpd.GeoDataFrame | None:
    fs = [f for f in sorted(PARTS.glob("features_*.parquet")) if f.stem != "features_catacombs"]
    dfs = []
    for f in fs:
        d = gpd.read_parquet(f)
        d = d[d.layer.isin(["metro", "rer", "pedestrian"])]
        if len(d):
            dfs.append(d[["id", "layer", "type", "width", "height", "station", "line", "geometry"]])
    return gpd.GeoDataFrame(pd.concat(dfs, ignore_index=True), geometry="geometry", crs=schema.EPSG) if dfs else None


def build() -> dict:
    d = load()
    feats, zrows, nodes, arcs = build_objects(d["entrance"], d["exit"], d["trace"], d["ground"], d["facts"], d["names"])
    PARTS.mkdir(parents=True, exist_ok=True)
    f = gpd.GeoDataFrame(feats, geometry="geometry", crs=schema.EPSG)
    f.to_parquet(PARTS / "features_catacombs.parquet")
    pd.DataFrame(zrows, columns=schema.Z_COLS).to_parquet(PARTS / "z_catacombs.parquet")
    pd.DataFrame(nodes).to_parquet(PARTS / "nodes_catacombs.parquet")
    pd.DataFrame(arcs).to_parquet(PARTS / "edges_catacombs.parquet")

    # graph of the role (Interior Modeler)
    OUTPUT_MODELER.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for n in nodes:
        lines.append({"kind": "node", "id": n["id"], "type": n["type"],
                       "geometry": {"type": "Point", "coordinates": [round(n["x"], 2), round(n["y"], 2), round(n["z"], 2)]},
                       "floor_level": n["floor_level"], "width": None, "height": None, "from": None, "to": None,
                       "entity": None, "origin": "osm" if n["type"] == "access" else "fact", "fact_id": None,
                       "source_id": SRC_OSM, "note": "altitude: IGN ground" + ("" if n["type"] == "access" else " − 20 m written")})
    by_id = {x["id"]: x for x in feats}
    for a in arcs:
        x = by_id[a["feature_id"]]
        lines.append({"kind": "arc", "id": a["id"], "type": a["type"], "geometry": shapely.geometry.mapping(x["geometry"]),
                       "floor_level": None, "width": x["width"], "height": x["height"], "from": a["u"], "to": a["v"],
                       "entity": x["entity"], "origin": "assumed" if a["type"] == "corridor" else "fact",
                       "fact_id": x["fact_id"], "source_id": x["source_id"], "note": x["doc_text"]})
    OUTPUT_MODELER.write_text("".join(json.dumps(l, ensure_ascii=False, default=float) + "\n" for l in lines))

    # summary: lengths, steps, cross-checks with Denfert-Rochereau
    ouv = _structures_network()
    vs = neighbors(f, ouv, margin=0.0) if ouv is not None else []
    close = neighbors(f, ouv, margin=10.0) if ouv is not None else []
    if ouv is not None:
        info = ouv.drop_duplicates("id").set_index("id")
        for v in close:
            if v["other"] in info.index:
                r = info.loc[v["other"]]
                v["line"] = None if pd.isna(r["line"]) else str(r["line"])
                v["station"] = None if pd.isna(r["station"]) else str(r["station"])
    m = treads(d["facts"])
    gal = next(x for x in feats if x["type"] == "tunnel")
    esc = {x["sens"]: x for x in feats if x["type"] == "stair"}
    summary = {
        "trace": {"streets": [[n, round(l, 1)] for n, l in d["trace"]["streets"]], "joins_m": [round(x, 1) for x in d["trace"]["joins"]],
                  "drawn_length_m": round(float(shapely.length(gal["geometry"])), 1), "written_length_m": WRITTEN_LENGTH,
                  "line_straight_m": round(float(np.hypot(*(d["entrance"] - d["exit"]))), 1)},
        "ground": {"entrance": round(float(shapely.get_coordinates(esc["descente"]["geometry"], include_z=True)[0, 2]), 2),
                "exit": round(float(shapely.get_coordinates(esc["remontee"]["geometry"], include_z=True)[0, 2]), 2)},
        "treads": {s: {"written": {str(k): v for k, v in m[s]["values"].items()}, "kept": m[s]["kept"],
                        "median": m[s]["median"], "inferred_height_m": esc[s]["height_tread"],
                        "in_gauge": check_tread(esc[s]["height_tread"])} for s in m},
        "gallery_z": [round(float(x), 2) for x in (shapely.get_coordinates(gal["geometry"], include_z=True)[:, 2].min(),
                                                    shapely.get_coordinates(gal["geometry"], include_z=True)[:, 2].max())],
        "cross_checks": [v for v in vs if v["deviation"] < 0],
        "neighbors_plan_margin_10m": close,
        "objects": len(feats), "altitudes": len(zrows), "nodes": len(nodes), "arcs": len(arcs),
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=float))
    print(f"catacombs: {len(feats)} objects, {len(zrows)} altitudes, {len(nodes)} nodes, {len(arcs)} edges")
    print(f"  assumed layout {summary['trace']['drawn_length_m']} m (written: {WRITTEN_LENGTH:g} m; straight line "
          f"{summary['trace']['line_straight_m']} m) : " + " ; ".join(f"{n} {l:.0f} m" for n, l in d["trace"]["streets"]))
    for s, b in summary["treads"].items():
        print(f"  {s}: {b['kept']} steps (written {b['written']}), inferred height {b['inferred_height_m']} m, "
              f"gabarit {'ok' if b['in_gauge'] else 'HORS'}")
    print(f"  intersections with the structures: {len(summary['cross_checks'])}; structures within 10 m of overlap in plan: {len(close)}")
    return summary


if __name__ == "__main__":
    build()
