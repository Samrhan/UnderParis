"""« Network » part of the canonical model: tracks, switches, platforms, entrances, rail graph.

Inputs: data/interim/model/ (graph + altitudes), data/interim/osm/ (platforms, entrances).
Outputs: data/interim/parts/{features,z,nodes,edges}_reseau.parquet

An OSM way is split into homogeneous sections (same altitude method, same station) and at topology
nodes (switches, buffer stops, stop positions, junctions): one section = one drawn feature = one graph edge.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
import shapely.ops
from scipy.spatial import cKDTree

from pipeline.publication import files_topologist
from pipeline import schema
from pipeline.gauges import G, key_line, rule
from pipeline.inference.rail_graph import norm

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "data/interim/model"
OSM = ROOT / "data/interim/osm"
PARTS = ROOT / "data/interim/parts"
RANK = {m: k for k, m in enumerate(schema.METHODS)}
HUB_PILOT = {"chatelet", "les_halles", "chatelet_les_halles"}


def nest(i: int) -> str:
    return f"osm:node:{i}" if i > 0 else f"dens:{-i}"


def section(mode: str, category: str, two_tracks: bool, line: str):
    """(width, height) of the structure carrying a track, from the typical cross-sections."""
    if category in ("underground", "trench"):
        if mode == "metro":
            if line.startswith("M14"):
                d = G("metro_tunnel_tbm_l14_diametre_interieur")
                return (d if two_tracks else d / 2, d)
            w = G("metro_tunnel_cmp_2v_ouverture_naissances")
            return (w if two_tracks else w / 2, G("metro_tunnel_cmp_2v_hauteur_interieure_totale"))
        d = G("rer_a_tunnel_2v_diametre_interieur")
        return (d if two_tracks else d / 2, 6.5)
    if category == "elevated":
        w = G("metro_viaduc_largeur_tablier")
        return (w if two_tracks else w / 2, 1.0)
    return (3.0, 0.5)


RADIUS_PLATFORM = 40.0
DEVIATION_AMBIGUOUS = 1.5
RAIL_PLATFORM = {"station": "at the station node of the same line",
             "meme_lignes": "at the nearest node carrying exactly the platform's lines (service track excluded)",
             "regle_d_avant": "at the nearest node of the same line, otherwise of any line"}


def _num(v):
    """First numeric value of an OSM tag (« -2 », « -3;-2 »); None if missing or unreadable."""
    if v is None or (isinstance(v, float) and v != v):
        return None
    try:
        return float(str(v).replace(",", ";").split(";")[0])
    except ValueError:
        return None


def context_platforms(zr, stl, seg, tracks=None):
    """What is needed to attach a platform to a rail: node tree, lines, station nodes, service tracks,
    and the `layer` (segments) and `level` (tracks, if `tracks` is given) of the tracks reaching each node."""
    ids = zr.index.to_numpy()
    pos = {int(i): k for k, i in enumerate(ids)}
    sta = {}
    k0 = {}
    for r in stl.itertuples():
        nds = [int(i) for i in r.nodes if int(i) in pos]
        if not nds or int(r.nodes[0]) not in pos:
            continue
        k0[(r.station_id, r.line)] = pos[int(r.nodes[0])]
        for i in nds:
            sta.setdefault(pos[i], []).append((r.station_id, r.line))
    # a node is a « service » node if every track reaching it carries a service tag
    inc = pd.concat([seg[["u", "service"]].rename(columns={"u": "n"}), seg[["v", "service"]].rename(columns={"v": "n"})])
    all_service = inc.assign(s=inc.service.notna()).groupby("n").s.all()
    service = {pos[int(n)] for n, v in all_service.items() if v and int(n) in pos}
    layers = {"layer": {}, "level": {}}
    lvl = dict(zip(tracks.fid, tracks.level)) if tracks is not None and "level" in tracks else {}
    for r in seg.itertuples():
        vals = (("layer", _num(getattr(r, "layer_num", None))), ("level", _num(lvl.get(getattr(r, "fid", None)))))
        for n in (r.u, r.v):
            if n != n or int(n) not in pos:
                continue
            for t, v in vals:
                if v is not None:
                    layers[t].setdefault(pos[int(n)], set()).add(v)
    xy = zr[["x", "y"]].to_numpy(float)
    return {"tree": cKDTree(xy), "xy": xy, "z": zr.z.to_numpy(float), "lines": zr.line_dom.fillna("").astype(str).to_numpy(),
            "station": sta, "k0": k0, "service": service, "layers": layers}


def attachment_by_layers(geom, ql, layer, level, ctx, k_att):
    """(node, reason) when the platform's tags point to a different track than the old rule; otherwise (None, None).

    The node `k_att` of the old rule disagrees on ALL the tags the platform carries (`layer`, `level`)
    and a node within reach (40 nodes less than 40 m from the platform point, service tracks excluded) agrees on all:
    that one is taken, from a line of the platform first, then the nearest. A tag missing on one side proves
    nothing: no change. With a single tag, the node must belong to a line of the platform (no change of
    line). Bibliothèque François Mitterrand: line 14 platforms (-2/-3) taken on the RER C (-1/-1)."""
    if k_att is None or "layers" not in ctx:
        return None, None
    tags = [(t, v) for t, v in (("layer", _num(layer)), ("level", _num(level))) if v is not None]
    if not tags:
        return None, None
    cz = ctx["layers"]
    if not all(cz[t].get(k_att) and v not in cz[t][k_att] for t, v in tags):
        return None, None
    c = geom.representative_point() if geom.geom_type != "LineString" else geom.interpolate(0.5, normalized=True)
    d, ks = ctx["tree"].query([c.x, c.y], k=40, distance_upper_bound=RADIUS_PLATFORM)
    ks = [int(k) for k, dd in zip(ks, d) if np.isfinite(dd)]
    good = [k for k in ks if k not in ctx["service"] and all(v in cz[t].get(k, ()) for t, v in tags)]
    same = [k for k in good if ql & set(ctx["lines"][k].split(";"))]
    if len(tags) < 2:
        # a single tag: `layer` conventions for platforms vary (platform at -2 on a track at -3); it is not
        # enough to change line, only to change track within a line of the platform
        good = same
    if not good:
        return None, None
    k = (same or good)[0]
    et = " et ".join(f"{t} {v:g}" for t, v in tags)
    return k, (f"platform tags ({et}) disagree with the nearest track ({ctx['lines'][k_att]}), "
               f"agree with track {ctx['lines'][k]}")


def attachment_platform(geom, ql, ctx):
    """Node that attaches the platform (station, layer, class, line, presence): rule from before the altitude fix.

    Same line first among the 40 nodes less than 40 m from the platform point, otherwise the nearest. The fix
    `platform_rail` only changes the rail that gives the altitude; everything else about the platform keeps this attachment."""
    c = geom.representative_point() if geom.geom_type != "LineString" else geom.interpolate(0.5, normalized=True)
    d, ks = ctx["tree"].query([c.x, c.y], k=40, distance_upper_bound=RADIUS_PLATFORM)
    ks = [int(k) for k, dd in zip(ks, d) if np.isfinite(dd)]
    good = [k for k in ks if ql & set(ctx["lines"][k].split(";"))] or ks
    return good[0] if good else None


def _lines_model(ctx):
    if "_lines_model" not in ctx:
        ctx["_lines_model"] = {l for t in ctx["lines"] for l in t.split(";") if l}
    return ctx["_lines_model"]


def _nodes_of(geom, lines, ctx, radius=RADIUS_PLATFORM):
    """Non-service nodes of `lines`, less than `radius` from the geometry, from nearest to farthest."""
    minx, miny, maxx, maxy = geom.bounds
    r = radius + 0.5 * float(np.hypot(maxx - minx, maxy - miny))
    close = ctx["tree"].query_ball_point([(minx + maxx) / 2, (miny + maxy) / 2], r)
    out = []
    for k in close:
        if k in ctx["service"] or not (lines & set(ctx["lines"][k].split(";"))):
            continue
        d = geom.distance(shapely.Point(ctx["xy"][k]))
        if d <= radius:
            out.append((d, k))
    return [k for _, k in sorted(out)]


def _concorde(k, tags, ctx):
    """Does node k carry the platform's written layer and level (tag missing on one side: no disagreement)?"""
    for key in ("layer", "level"):
        v, have = _num(tags.get(key)), ctx["layers"][key].get(k, set())
        if v is not None and have and v not in have:
            return False
    return True


def attachment_final(geom, ql, tags, source, ctx):
    """Rules 0 to 6 (`_attachment_rules`), then rule 7 « ligne_unique »: a platform tagged with several lines
    by a stop area or by proximity (not by a relation), attached to the track of only one of these lines, keeps
    only the lines with a track passing within 40 m of it that agrees with its layer/level (if untagged:
    rail less than 3 m from the platform's rail), provided the chosen track itself agrees. Gare de Lyon: RER D platforms (level -3) tagged RER A;RER D, the RER A at
    level -4; Gare du Nord: RER B and RER D at level -3 along the same platforms, double tag kept."""
    r = _attachment_rules(geom, ql, tags, source, ctx)
    src = source if isinstance(source, str) else ""
    if r is None or r["ecarte"] or len(ql) < 2 or src in ("", "relation"):
        return r
    l_att = r["line"] or ctx["lines"][r["k"]]
    if ";" in l_att or l_att not in ql:
        return r
    tags = tags or {}
    no_tag = _num(tags.get("layer")) is None and _num(tags.get("level")) is None
    if not no_tag and not any(_concorde(k, tags, ctx) for k in [r["k"]] + _nodes_of(geom, {l_att}, ctx)):
        return r                                    # the chosen track does not agree either: nothing settled
    guard, removed = {l_att}, []
    for l in sorted(ql - {l_att}):
        ks = _nodes_of(geom, {l}, ctx)
        ok = any(abs(ctx["z"][k] - ctx["z"][r["k"]]) < DZ_OVERLAP for k in ks) if no_tag else \
            any(_concorde(k, tags, ctx) for k in ks)
        (guard.add(l) if ok else removed.append(l))
    if not removed:
        return r
    rationale = (f"tag {';'.join(sorted(ql))} ({src}): no track {', '.join(removed)} within {RADIUS_PLATFORM:g} m "
             + ("at the level of its rail" if no_tag else "that agrees with its layer/level")
             + f" ; ligne {';'.join(sorted(guard))}")
    return {**r, "rule": r["rule"] or "ligne_unique", "line": ";".join(sorted(guard)),
            "rationale": f"{r['rationale']} ; {rationale}" if r["rationale"] else rationale}


def _attachment_rules(geom, ql, tags, source, ctx):
    """Attachment of a platform: old rule (`attachment_platform`), corrected by four rules. Returns None (no
    track within reach) or {k, ecarte, regle, motif, ligne}: `line` replaces the platform's line tag if it is
    given; `rule` is None when the old rule is kept.
    1. « surface »: `level` >= 0, line taken from proximity alone, underground track (`layer` <= -2): platform of a
       surface track missing from the model, discarded;
    2. « ligne_absente »: platform line from a relation or a stop area, track of another line: node of
       its line less than 40 m from its geometry, otherwise platform discarded;
    3. « ref »: `ref` = number of a model line less than 40 m away, line taken from proximity alone; if the track
       belongs to another line, the platform's `level` must contradict it; the platform's line becomes that of the `ref`;
    4. « couches »: `attachment_by_layers`;
    5. « etiquette »: line taken from proximity alone, platform attached to the track of another line, in a station, and
       no station of the tagged line within 40 m: the platform's line becomes that of its track (Stade de France: RER D
       platforms tagged M14; the M14 passes underneath outside any station);
    6. « hors_station » (tried before 5): line taken from proximity alone, track outside any station, no
       station of that line within 40 m, station of another line within 40 m: platform of that station (Concorde: M8
       platforms tagged M1, the M1 passing above outside any station).
    0. « geometrie » (before everything): no track within 40 m of the platform point: node of its line within 40 m of its geometry."""
    tags = tags or {}
    src = source if isinstance(source, str) else ""
    k_att = attachment_platform(geom, ql, ctx)
    if k_att is None:
        # 0. « geometrie »: platform too wide for its point (Boissy-Saint-Léger): node of its line near its geometry
        lv = _num(tags.get("level"))
        own = _nodes_of(geom, ql, ctx) if ql and (lv is None or lv < 0) else []   # surface platforms: D-029.4
        if not own:
            return None
        return {"k": own[0], "ecarte": False, "rule": "geometry", "line": None,
                "rationale": f"no track within {RADIUS_PLATFORM:g} m of the platform point; track {ctx['lines'][own[0]]} less than "
                         f"{RADIUS_PLATFORM:g} m from its geometry"}
    proximity = src in ("", "proximity")
    lines = lambda k: set(ctx["lines"][k].split(";"))
    cz = ctx.get("layers", {"layer": {}, "level": {}})
    res = {"k": k_att, "ecarte": False, "rule": None, "rationale": None, "line": None}
    lv = _num(tags.get("level"))
    # 1. surface platform taken on an underground track
    lay = cz["layer"].get(k_att)
    if lv is not None and lv >= 0 and src == "proximity" and lay and max(lay) <= -2:
        return {**res, "ecarte": True, "rule": "surface",
                "rationale": f"platform at level {lv:g}, nearest track ({ctx['lines'][k_att]}) at layer {max(lay):g}"}
    # 2. platform line written (relation, stop area) but track of another line
    if ql and not proximity and not (ql & lines(k_att)):
        own = _nodes_of(geom, ql, ctx)
        if not own:
            return {**res, "ecarte": True, "rule": "ligne_absente",
                    "rationale": f"platform line ({';'.join(sorted(ql))}) has no track less than {RADIUS_PLATFORM:g} m away; the "
                             f"nearest: {ctx['lines'][k_att]}"}
        return {**res, "k": own[0], "rule": "ligne_absente",
                "rationale": f"platform line ({';'.join(sorted(ql))}) instead of track {ctx['lines'][k_att]}"}
    # 3. platform referenced for a line
    ref = str(tags.get("ref") or "").strip()
    target = next((l for l in (f"M{ref}", f"RER {ref}") if ref and l in _lines_model(ctx)), None)
    if target and proximity:
        nodes = _nodes_of(geom, {target}, ctx)
        if nodes:
            if target not in lines(k_att):
                lev_att = cz["level"].get(k_att)
                if lv is not None and lev_att and lv not in lev_att:
                    return {**res, "k": nodes[0], "rule": "ref", "line": target,
                            "rationale": f"platform ref {ref} at level {lv:g}, track {ctx['lines'][k_att]} at level "
                                     f"{sorted(lev_att)} : ligne {target}"}
            elif ql != {target}:
                return {**res, "rule": "ref", "line": target,
                        "rationale": f"platform ref {ref} on track {target}, tagged {';'.join(sorted(ql))} by proximity"}
    # 4. layer and level tags
    k_c, rationale_c = attachment_by_layers(geom, ql, tags.get("layer"), tags.get("level"), ctx, k_att)
    if k_c is not None:
        lc = lines(k_c)
        line = ctx["lines"][k_c] if not (ql & lc) and src != "relation" else None
        return {**res, "k": k_c, "rule": "layers", "rationale": rationale_c, "line": line}
    # 6. « hors_station »: line taken from proximity alone, track outside stations, station of another line within reach
    if (ql and src == "proximity" and not ctx["station"].get(k_att)
            and not any(ctx["station"].get(k) for k in _nodes_of(geom, ql, ctx))):
        other = [k for k in _nodes_of(geom, _lines_model(ctx) - ql, ctx) if ctx["station"].get(k)]
        if other:
            k_s = other[0]
            return {**res, "k": k_s, "rule": "hors_station", "line": ctx["lines"][k_s],
                    "rationale": f"line {';'.join(sorted(ql))} taken from proximity alone, track outside any station; "
                             f"station {ctx['lines'][k_s]} less than {RADIUS_PLATFORM:g} m away: platform of that station"}
    # 5. « etiquette »: line taken from proximity alone, absent within reach: that of the track (Stade de France)
    if (ql and src == "proximity" and not (ql & set(ctx["lines"][k_att].split(";"))) and ctx["station"].get(k_att)
            and not any(ctx["station"].get(k) for k in _nodes_of(geom, ql, ctx))):
        return {**res, "rule": "label", "line": ctx["lines"][k_att],
                "rationale": f"line {';'.join(sorted(ql))} taken from proximity alone; platform placed on track "
                         f"{ctx['lines'][k_att]}: line of its track"}
    return res


def platform_rail(geom, ql, ctx):
    """(position of the rail node, rule) for a platform; (None, None) if no node is less than 40 m away.

    1. « station »: nearest station node, of a station of a platform line, less than 40 m from the
       platform geometry (an underground station is flat; a surface station follows the terrain); if the platform carries several lines whose neighbouring stations differ
       by more than 1.5 m, rule 1 does not apply (ambiguous);
    2. « meme_lignes »: nearest node (40 m from the platform point) whose lines are exactly those of the platform,
       service track excluded;
    3. « regle_d_avant »: same line first, nearest on a tie; otherwise any nearby track."""
    c = geom.representative_point() if geom.geom_type != "LineString" else geom.interpolate(0.5, normalized=True)
    # 1. station nodes of the same line near the geometry
    minx, miny, maxx, maxy = geom.bounds
    radius = RADIUS_PLATFORM + 0.5 * float(np.hypot(maxx - minx, maxy - miny))
    close = ctx["tree"].query_ball_point([(minx + maxx) / 2, (miny + maxy) / 2], radius)
    cand = {}
    for k in close:
        for st, l in ctx["station"].get(k, []):
            if l not in ql:
                continue
            d = geom.distance(shapely.Point(ctx["xy"][k]))
            if d <= RADIUS_PLATFORM and d < cand.get((st, l), (np.inf,))[0]:
                cand[(st, l)] = (d, k)          # nearest station node (flat station underground)
    if cand:
        zs = [ctx["z"][k0] for _, k0 in cand.values()]
        # platform of several lines whose neighbouring stations differ by more than 1.5 m: nothing establishes which
        # one carries it; the previous rule is kept
        if max(zs) - min(zs) <= DEVIATION_AMBIGUOUS:
            return min(cand.values())[1], "station"
    d, ks = ctx["tree"].query([c.x, c.y], k=40, distance_upper_bound=RADIUS_PLATFORM)
    ks = [int(k) for k, dd in zip(ks, d) if np.isfinite(dd)]
    if not ks:
        return None, None
    lines = ctx["lines"]
    exact = [k for k in ks if set(lines[k].split(";")) == ql and k not in ctx["service"]]
    if ql and exact:
        return exact[0], "meme_lignes"
    good = [k for k in ks if ql & set(lines[k].split(";"))] or ks
    return good[0], "regle_d_avant"


def placed_platform_osm(q, zr, ctx_q):
    """Attachment and altitude of an OSM platform (core shared by `build` and `platforms_drawn_osm`).

    Returns None (empty geometry), {"ecarte": (id, regle, motif)} or a dict: k_att (attachment node), k (rail
    node), regle_quai, lignes_q, motif_c, g_hq, hq, zq."""
    if q.geometry is None or q.geometry.is_empty:
        return None
    lines_n = ctx_q["lines"]
    ql = set(str(q.lines).split(";")) if isinstance(q.lines, str) else set()
    # attachment (station, layer, class, line, presence): previous rule; altitude: rail_du_quai
    # old rule, corrected by `attachment_final`: surface platform of a missing track discarded; written line
    # of the platform; line ref; layer/level tags (Bibliothèque: line 14 platforms taken on the RER C)
    tags_q = json.loads(q.tags) if isinstance(q.tags, str) else {}
    ra = attachment_final(q.geometry, ql, tags_q, q.lines_source, ctx_q)
    if ra is not None and ra["ecarte"]:
        return {"ecarte": (f"osm:{q.osm_type}:{q.osm_id}", ra["rule"], ra["rationale"])}
    if ra is None:
        return {"ecarte": None}
    k_att = ra["k"]
    lines_q = ra["line"] or (q.lines if isinstance(q.lines, str) else None)
    if ra["rule"] is not None:
        lc = set(lines_n[k_att].split(";"))
        ql = {ra["line"]} if ra["line"] else ((ql & lc) or lc)   # the rail follows the chosen line
    k, rule_platform = platform_rail(q.geometry, ql, ctx_q)
    if k is None:
        k, rule_platform = k_att, "regle_d_avant"
    z = zr.iloc[k]
    g_hq = (("rer_quai_hauteur_a_b" if ("RER A" in lines_n[k] or "RER B" in lines_n[k]) else "rer_quai_hauteur_sncf")
            if z["mode"] == "rer" else "metro_quai_hauteur_au_dessus_rail")
    return {"k_att": k_att, "k": k, "rule_platform": rule_platform, "lines_q": lines_q or lines_n[k_att],
            "rationale_c": ra["rationale"], "g_hq": g_hq, "hq": G(g_hq), "zq": float(z.z + G(g_hq))}


def platforms_drawn_osm(platforms, ctx_q, zr):
    """OSM platforms as the export draws them: [{id, geometry, ligne, z}] (for `assumed_platforms`)."""
    out = []
    for q in platforms.itertuples():
        p = placed_platform_osm(q, zr, ctx_q)
        if p is None or "ecarte" in p:
            continue
        out.append({"id": f"osm:{q.osm_type}:{q.osm_id}", "geometry": shapely.force_3d(q.geometry, p["zq"]),
                    "line": p["lines_q"], "z": p["zq"]})
    return out


# --- D-029: assumed typical platforms ---------------------------------------------------------------------------
LABEL_ASSUMED_PLATFORM = "typical platform, assumed position and layout"
SOURCE_ASSUMED_PLATFORM = "regle:quai_type_suppose"
RADIUS_STATION_PLATFORM = 60.0      # an OSM platform of the line less than 60 m from the station nodes: the station has its platform
DZ_OVERLAP = 3.0         # two platforms stacked in plan less than 3 m apart in altitude: same volume
# D-029.2: layout written in a text; it takes precedence over the typical layout
WRITTEN_LAYOUTS = {
    ("la_motte_picquet_grenelle", "M8"): {
        "layout": "superposes", "fact": "v4_f021",
        "text": "platform towards Balard below the platform towards Créteil (stacked platforms)"},
    ("liege", "M13"): {
        "layout": "decales", "fact": "v4_m13_f007",
        "text": "platforms of the two tracks offset from each other in plan (narrow street)"},
}


def platform_type(line: str) -> dict:
    """Typical dimensions of a platform of the line, with the identifier of each gauge (estimateur/gabarits.yaml).

    nez: distance from the track axis to the platform edge; entraxe: between the axes of the two tracks."""
    l = str(line).split(";")[0].strip()
    if l.startswith("RER"):
        h = "rer_quai_hauteur_a_b" if l in ("RER A", "RER B") else "rer_quai_hauteur_sncf"
        nose = G("rer_gabarit_normal_largeur") / 2
        dataset = G("metro_entraxe_voies") - G("metro_gabarit_materiel_largeur")      # gap between car bodies, taken from the metro
        return {"length": G("rer_quai_longueur"), "g_longueur": "rer_quai_longueur",
                "height": G(h), "g_hauteur": h, "width": G("rer_quai_largeur"), "g_largeur": "rer_quai_largeur",
                "nose": nose, "entraxe": 2 * nose + dataset,
                "g_plan": "rer_gabarit_normal_largeur, car body clearance from metro_entraxe_voies"}
    key = key_line(l)
    g_l = f"metro_quai_longueur_{key}"
    g_w = "metro_station_l14_largeur_quai" if key == "m14" else "metro_quai_largeur"
    e = G("metro_entraxe_voies")
    return {"length": G(g_l), "g_longueur": g_l, "height": G("metro_quai_hauteur_au_dessus_rail"),
            "g_hauteur": "metro_quai_hauteur_au_dessus_rail", "width": G(g_w), "g_largeur": g_w,
            "nose": (G("metro_station_entre_nez_de_quais") - e) / 2, "entraxe": e,
            "g_plan": "metro_station_entre_nez_de_quais, metro_entraxe_voies"}


def _extend(line, ext):
    """Extends a polyline in a straight line by `ext` metres at each of its ends."""
    c = shapely.get_coordinates(line)

    def tip(p, q):
        d = p - q
        return p + d / (float(np.hypot(*d)) or 1.0) * ext
    return shapely.LineString(np.vstack([tip(c[0], c[1]), c, tip(c[-1], c[-2])]))


def _span(line, center, L):
    """Piece of length L of `line`, centred on the curvilinear abscissa `center` (line extended straight beyond
    its ends if needed)."""
    ext = max(0.0, L / 2 - center, center + L / 2 - line.length) + 1.0
    return shapely.ops.substring(_extend(line, ext), center + ext - L / 2, center + ext + L / 2)


def _platform_on(track, center, L, d, W):
    """Platform polygon: section of `track` offset by d (positive = to the left of the track direction), width W."""
    t = _span(track, center, L)
    axis = t.offset_curve(d)
    return axis.buffer(W / 2, cap_style="flat", join_style="mitre")


def _leads(ids, seg, zr, tracks_t):
    """Tracks (non-service) of the station: [(oriented LineString, ordered nodes, one-way, two-track axis)]."""
    import networkx as nx
    sg = seg[seg.u.isin(ids) & seg.v.isin(ids) & seg.service.isna()]
    g = nx.Graph()
    for r in sg.itertuples():
        g.add_edge(int(r.u), int(r.v), fid=r.fid)
    out = []
    for comp in nx.connected_components(g):
        if len(comp) < 2:
            continue
        sub = g.subgraph(comp)
        xy = {n: zr.loc[n, ["x", "y"]].to_numpy(dtype=float) for n in comp}
        c = np.mean(list(xy.values()), axis=0)
        a = max(comp, key=lambda n: float(np.hypot(*(xy[n] - c))))
        b = max(comp, key=lambda n: float(np.hypot(*(xy[n] - xy[a]))))
        path = nx.shortest_path(sub, a, b)
        fids = {d["fid"] for _, _, d in sub.edges(data=True)}
        tags = [json.loads(tracks_t.get(f, {}).get("tags") or "{}") for f in fids]
        sens = bool(tags) and all(t.get("oneway") in ("yes", "1", "-1") for t in tags)
        two = any(t.get("passenger_lines") == "2" or t.get("tracks") == "2" for t in tags)
        # direction of the OSM track: order of the nodes in the way of the first section
        f0 = sub.edges[path[0], path[1]]["fid"]
        nd = list(tracks_t.get(f0, {}).get("nodes", []))
        if path[0] in nd and path[1] in nd and nd.index(path[0]) > nd.index(path[1]):
            path = path[::-1]
        if any(t.get("oneway") == "-1" for t in tags):
            path = path[::-1]
        out.append((shapely.LineString([xy[n] for n in path]), path, sens, two))
    return sorted(out, key=lambda p: -p[0].length)


def _track_of_long_service(line, seg_service, zr):
    """Service track passing 1.5-15 m from the middle of `line` (station track), otherwise None."""
    if seg_service is None or not len(seg_service):
        return None
    m = line.interpolate(0.5, normalized=True)
    x0, y0 = m.x, m.y
    pu, pv = seg_service[["xu", "yu"]].to_numpy(), seg_service[["xv", "yv"]].to_numpy()
    close = (np.hypot(pu[:, 0] - x0, pu[:, 1] - y0) < 200) | (np.hypot(pv[:, 0] - x0, pv[:, 1] - y0) < 200)
    if not close.any():
        return None
    strokes = shapely.MultiLineString([[a, b] for a, b in zip(pu[close], pv[close])])
    return strokes if 1.5 <= strokes.distance(m) <= 15.0 else None


def assumed_platforms(zr, stl, seg, tracks, platforms_osm_l):
    """D-029: assumed typical platforms for each underground station × line without any platform.

    `platforms_osm_l`: drawn OSM platforms [{geometry, ligne, z}]. Returns (features, altitudes, exclusions). Typical
    layout: two side platforms, each on the outside of its track; an OSM track that is not one-way is the axis of a
    two-track station; a lone one-way track has a single platform, on an assumed side. Length, width and height
    above the rail: typical gauges of the line. Centred on the station. No platform on an OSM platform of the same level."""
    tracks_t = {}
    if tracks is not None and len(tracks):
        for r in tracks.itertuples():
            tracks_t[r.fid] = {"tags": getattr(r, "tags", None), "nodes": [int(i) for i in getattr(r, "nodes", [])]}
    qo = [(shapely.force_2d(q["geometry"]), set(str(q["line"]).split(";")), float(q["z"])) for q in platforms_osm_l]
    sv = seg[seg.service.notna() & seg.u.isin(zr.index) & seg.v.isin(zr.index)]
    seg_service = pd.DataFrame({"xu": zr.x.reindex(sv.u).values, "yu": zr.y.reindex(sv.u).values,
                                "xv": zr.x.reindex(sv.v).values, "yv": zr.y.reindex(sv.v).values})
    # tracks (non-service) of all lines, to reject a platform crossed by a track of another line
    sp = seg[seg.service.isna() & seg.u.isin(zr.index) & seg.v.isin(zr.index)]
    v_strokes = shapely.linestrings(np.stack([np.c_[zr.x.reindex(sp.u).values, zr.y.reindex(sp.u).values],
                                             np.c_[zr.x.reindex(sp.v).values, zr.y.reindex(sp.v).values]], 1)) \
        if len(sp) else np.array([])
    v_z = (zr.z.reindex(sp.u).values + zr.z.reindex(sp.v).values) / 2
    v_l = [set(str(x).split(";")) for x in (sp.line if "line" in sp else zr.line_dom.reindex(sp.u)).values]
    v_tree = shapely.STRtree(v_strokes) if len(sp) else None
    feats, zrows, excluded = [], [], []
    seen = set()
    for r in stl.itertuples():
        if (r.station_id, r.line) in seen:
            continue
        seen.add((r.station_id, r.line))
        ids = [int(i) for i in r.nodes if int(i) in zr.index]
        if not ids:
            continue
        category = zr.loc[ids, "category"].mode().iloc[0]
        if category in ("elevated", "surface"):
            continue                                           # D-029.5: outside the underground perimeter
        pts = shapely.multipoints(zr.loc[ids, ["x", "y"]].to_numpy(dtype=float))
        if any(r.line in l and g.distance(pts) < RADIUS_STATION_PLATFORM for g, l, _ in qo):
            continue                                           # the station has an OSM platform of its line
        written = WRITTEN_LAYOUTS.get((r.station_id, r.line))
        base = {"station": r.station_id, "line": r.line}
        if written and written["layout"] == "superposes":
            excluded.append({**base, "station_entiere": True,
                           "rationale": f"written layout ({written['fact']}: {written['text']}) cannot be represented: OSM "
                                    "draws a single track at a single altitude; no typical platform rather than a "
                                    "layout contrary to the text"})
            continue
        leads = _leads(ids, seg, zr, tracks_t)
        if not leads:
            excluded.append({**base, "station_entiere": True, "rationale": "no track drawn between the station nodes"})
            continue
        long = [p for p in leads if p[0].length >= 20.0]
        if len(long) > 2:
            excluded.append({**base, "station_entiere": True,
                           "rationale": f"{len(long)} tracks in the station (junction or stacked levels): "
                                    "the typical two-side-platform layout does not apply"})
            continue
        t = platform_type(r.line)
        L, W = t["length"], t["width"]
        A = leads[0]
        B = next((p for p in leads[1:] if 1.5 <= p[0].distance(A[0]) <= 15.0), None)
        if B is not None:                                      # two tracks: one platform on the outside of each
            disp = "two side platforms, each on the outside of its track"
            cA = A[0].length / 2
            cB = B[0].project(A[0].interpolate(cA))
            cand = []
            for (P, other, c) in ((A, B, cA), (B, A, cB)):
                d = t["nose"] + W / 2
                m = P[0].interpolate(c)
                s_ = 1.0 if P[0].offset_curve(d).distance(other[0].interpolate(other[0].project(m))) > \
                    P[0].offset_curve(-d).distance(other[0].interpolate(other[0].project(m))) else -1.0
                cand.append((P, c, s_ * d))
            elevation = ""
        elif (serv := _track_of_long_service(A[0], seg_service, zr)) is not None and not A[2] and not A[3]:
            # a service track runs alongside the station track: single track, platform on the opposite side
            disp = "a single platform, on the side opposite the service track running alongside the track"
            d = t["nose"] + W / 2
            m = A[0].interpolate(A[0].length / 2)
            s_ = 1.0 if A[0].offset_curve(d).distance(serv) > A[0].offset_curve(-d).distance(serv) else -1.0
            cand = [(A, A[0].length / 2, s_ * d)]
            elevation = ""
        elif A[2] and not A[3]:                                # a one-way track: a single platform
            disp = "a single platform, the station having only one drawn one-way track"
            cand = [(A, A[0].length / 2, -(t["nose"] + W / 2))]
            elevation = "; assumed side (to the right of the OSM track's direction of travel)"
        else:                                                  # axis of a two-track station
            disp = "two side platforms on either side of the axis (a single OSM line for both tracks)"
            d = t["entraxe"] / 2 + t["nose"] + W / 2
            cand = [(A, A[0].length / 2, d), (A, A[0].length / 2, -d)]
            elevation = ""
        shifted = ""
        if written and written["layout"] == "decales" and len(cand) == 2:
            cand = [(cand[0][0], cand[0][1] - L / 2, cand[0][2]), (cand[1][0], cand[1][1] + L / 2, cand[1][2])]
            shifted = (f"; platforms offset in plan according to the text ({written['fact']}: {written['text']}), "
                      f"offset of one assumed platform length")
            disp = "two side platforms offset in plan"
        for j, (P, c, d) in enumerate(cand):
            poly = _platform_on(P[0], c, L, d, W)
            m = poly.centroid
            k = min(P[1], key=lambda n: float(np.hypot(zr.at[n, "x"] - m.x, zr.at[n, "y"] - m.y)))
            z = zr.loc[k]
            zq = float(z.z + t["height"])
            gene = [q for q in qo if abs(q[2] - zq) < DZ_OVERLAP and q[0].intersects(poly)
                    and (q[0].intersection(poly).area > 1.0 or q[0].geom_type.endswith("LineString"))]
            if not gene and v_tree is not None:
                for i in v_tree.query(poly, predicate="intersects"):
                    if r.line not in v_l[i] and abs(v_z[i] - float(z.z)) < DZ_OVERLAP:
                        excluded.append({**base, "station_entiere": False,
                                       "rationale": f"assumed platform no. {j} not drawn: track {';'.join(sorted(v_l[i]))} "
                                                f"crosses it at rail level ({v_z[i]:.2f} m versus {z.z:.2f} m)"})
                        gene = True
                        break
                if gene is True:
                    continue
            if gene:
                excluded.append({**base, "station_entiere": False,
                               "rationale": f"assumed platform no. {j} not drawn: it overlaps an OSM platform at the same level "
                                        f"({';'.join(sorted(gene[0][1]))}, {gene[0][2]:.2f} m)"})
                continue
            fid = f"suppose:quai:{r.station_id}:{r.line.replace(' ', '_')}:{j}"
            sid = schema.PILOT if r.station_id in HUB_PILOT else r.station_id
            sig = float(np.hypot(z.sigma, 0.15))
            feats.append({"id": fid, "layer": z["mode"], "type": "platform", "geometry": shapely.force_3d(poly, zq),
                          "entity": None, "width": W, "height": 0.3, "floor_level": None, "station": sid,
                          "line": r.line, "ref_track": None, "source_id": SOURCE_ASSUMED_PLATFORM, "assumed": True,
                          "elevated": False, "method": "heuristic", "sigma": sig, "category": z.category,
                          "service": None, "display_name": f"assumed platform ({LABEL_ASSUMED_PLATFORM})"})
            zrows.append((fid, -1, zq, "heuristic", sig, None, SOURCE_ASSUMED_PLATFORM,
                          f"{LABEL_ASSUMED_PLATFORM} (D-029) : {disp}{elevation}{shifted} ; longueur {L:g} m "
                          f"({rule(t['g_longueur'])}), width {W:g} m ({rule(t['g_largeur'])}), position in plan "
                          f"({t['g_plan']}); altitude: model rail + {t['height']:.2f} m ({rule(t['g_hauteur'])}); "
                          f"rail : {z.method}, {z.rule}"))
        if not any(f["id"].startswith(f"suppose:quai:{r.station_id}:{r.line.replace(' ', '_')}:") for f in feats[-2:]):
            excluded.append({**base, "station_entiere": True,
                           "rationale": "all assumed platforms overlap an OSM platform or a track of another line at the "
                                    "same level: model altitudes to be reviewed here, no typical platform placed in another "
                                    "object"})
    return feats, zrows, excluded


def build():
    PARTS.mkdir(parents=True, exist_ok=True)
    tracks = gpd.read_parquet(MOD / "rail_tracks.parquet")
    seg = pd.read_parquet(MOD / "rail_segments.parquet")
    zr = pd.read_parquet(MOD / "z_rail.parquet").set_index("id")
    stl = pd.read_parquet(MOD / "rail_stations.parquet")
    nodes_osm = gpd.read_parquet(OSM / "network_nodes.parquet").drop_duplicates("osm_id").set_index("osm_id")

    # station (platform zone) of each node
    st_node = {}
    for r in stl.itertuples():
        sid = schema.PILOT if r.station_id in HUB_PILOT else r.station_id
        for i in r.nodes:
            st_node[int(i)] = sid
    # pilot hub: platform tracks named by the Topologist
    ref_node = {}
    fp = MOD / "rail_hubs.parquet"
    if fp.exists():
        for r in pd.read_parquet(fp).itertuples():
            ref_node[int(r.node)] = r.ref_track
            st_node[int(r.node)] = schema.PILOT if r.hub in HUB_PILOT else r.hub
    deg = pd.concat([seg.u, seg.v]).value_counts()
    shared = pd.concat([seg[["u", "fid"]].rename(columns={"u": "n"}), seg[["v", "fid"]].rename(columns={"v": "n"})])
    num_fid = shared.drop_duplicates().groupby("n").size()
    topo = set(deg.index[deg != 2]) | set(num_fid.index[num_fid > 1]) | (set(nodes_osm.index) & set(zr.index))

    feats, zrows, edges = [], [], []
    for r in tracks.itertuples():
        ids = [int(i) for i in r.nodes]
        xy = shapely.get_coordinates(r.geometry)
        zz = zr.z.reindex(ids).values
        meth = zr.method.reindex(ids).values
        cl = zr.category.reindex(ids).values
        two = '"passenger_lines": "2"' in (r.tags or "")
        mode = "metro" if r.railway == "subway" else "rer"
        # key of each segment: least reliable method of its two ends, common station
        keys = []
        for k in range(len(ids) - 1):
            m = meth[k] if RANK[meth[k]] >= RANK[meth[k + 1]] else meth[k + 1]
            sa, sb = st_node.get(ids[k]), st_node.get(ids[k + 1])
            ra, rb = ref_node.get(ids[k]), ref_node.get(ids[k + 1])
            keys.append((m, sa if sa == sb else None, ra if ra == rb else None))
        start, part = 0, 0
        for k in range(1, len(ids)):
            end = k == len(ids) - 1
            if end or keys[k] != keys[k - 1] or ids[k] in topo:
                sl = slice(start, k + 1)
                fid = f"{r.fid}:{part}"
                m, sta, refv = keys[k - 1]
                if refv is None and sta == schema.PILOT and mode == "rer":
                    sta = None            # within the hub, only the named tracks are « platform tracks »
                sig = zr.sigma.reindex(ids[sl]).values
                larg, top = section(mode, r.category, two, r.line)
                lvl = None
                if r.level is not None and r.level == r.level:
                    try:
                        lvl = float(np.mean([float(x) for x in str(r.level).replace(",", ";").split(";")]))
                    except ValueError:
                        lvl = None
                feats.append({
                    "id": fid, "layer": mode, "type": "track",
                    "geometry": shapely.LineString(np.column_stack([xy[sl], zz[sl]])),
                    "width": larg, "height": top, "floor_level": lvl, "station": sta, "line": r.line,
                    "ref_track": refv, "entity": f"clh_voie_{refv}" if refv else None, "source_id": "osm", "assumed": False,
                    "elevated": r.category == "elevated", "method": m, "sigma": float(np.median(sig)),
                    "category": r.category, "service": r.service, "display_name": r.name})
                for vi, i in enumerate(ids[sl]):
                    z = zr.loc[i]
                    zrows.append((fid, vi, float(z.z), z.method, float(z.sigma), z.anchor or None,
                                  z.source_id or "osm+ign_rge_alti", z.rule))
                L = float(np.hypot(*np.diff(xy[sl], axis=0).T).sum())
                edges.append({"id": fid, "graph": "rail", "u": nest(ids[start]), "v": nest(ids[k]), "type": "track",
                              "line": r.line, "station": sta, "ref_track": refv, "feature_id": fid,
                              "length": L, "assumed": False})
                start, part = k, part + 1

    # assumed crossovers (components of a line connected for lack of a link in OSM)
    src_comm = {f"suppose:communication:{c['id']}": c["source"] for fjs in files_topologist()
                for c in json.loads(fjs.read_text()).get("crossovers_metro", []) if c.get("source")}
    for r in seg[seg.assumed].itertuples():
        a, b = zr.loc[r.u], zr.loc[r.v]
        fid = r.fid
        feats.append({"id": fid, "layer": "metro" if r.railway == "subway" else "rer", "type": "track",
                      "geometry": shapely.LineString([(a.x, a.y, a.z), (b.x, b.y, b.z)]),
                      "width": 3.5, "height": 5.2, "floor_level": None, "station": None, "line": r.line,
                      "ref_track": None, "entity": None,
                      "source_id": src_comm.get(fid, "regle:communication_supposee"),
                      "assumed": True,
                      "elevated": False, "method": "heuristic", "sigma": float(max(a.sigma, b.sigma)),
                      "category": r.category, "service": "crossover", "display_name": "assumed crossover"})
        for vi, z in enumerate((a, b)):
            zrows.append((fid, vi, float(z.z), "heuristic", float(z.sigma), None, None,
                          f"assumed crossover (existence: {src_comm[fid]}; heuristic position)"
                          if fid in src_comm else
                          "assumed crossover: OSM maps no link between the two directions"))
        edges.append({"id": fid, "graph": "rail", "u": nest(r.u), "v": nest(r.v), "type": "crossover",
                      "line": r.line, "station": None, "ref_track": None, "feature_id": fid,
                      "length": r.length, "assumed": True})

    # topology nodes
    nodes = []
    used = set(e["u"] for e in edges) | set(e["v"] for e in edges)
    for i in zr.index:
        s = nest(int(i))
        if s not in used:
            continue
        z = zr.loc[i]
        t = nodes_osm["type"].get(int(i)) if int(i) in nodes_osm.index else None
        typ = {"switch": "switch", "buffer_stop": "buffer_stop", "stop_position": "point_stop",
               "crossing": "traverse"}.get(t, "junction")
        nodes.append({"id": s, "graph": "rail", "type": typ, "x": z.x, "y": z.y, "z": z.z, "line": z.line_dom,
                      "station": st_node.get(int(i)), "feature_id": None, "assumed": False})
        if typ == "switch":
            fid = f"osm:node:{i}"
            feats.append({"id": fid, "layer": z["mode"], "type": "switch", "geometry": shapely.Point(z.x, z.y, z.z),
                          "width": None, "height": None, "floor_level": None, "station": st_node.get(int(i)),
                          "line": z.line_dom, "ref_track": None, "entity": None, "source_id": "osm", "assumed": False,
                          "elevated": z.category == "elevated", "method": z.method, "sigma": float(z.sigma),
                          "category": z.category, "service": None, "display_name": nodes_osm["ref"].get(int(i))})
            nodes[-1]["feature_id"] = fid
            zrows.append((fid, -1, float(z.z), z.method, float(z.sigma), z.anchor or None,
                          z.source_id or "osm+ign_rge_alti", z.rule))

    # OSM platforms: horizontal, at platform height above the nearest rail of the same line
    # platform rail: station node of the same line, otherwise track of the same lines (non-service), otherwise previous rule
    # (rail_du_quai; Place d'Italie: the M5 platform was taking the M5;M7 connecting track of the lower level)
    platforms = gpd.read_parquet(OSM / "network_platforms.parquet")
    ctx_q = context_platforms(zr, stl, seg, tracks)
    discarded_platforms, f_q = [], []
    for q in platforms.itertuples():
        p = placed_platform_osm(q, zr, ctx_q)
        k_att = None if p is None or "ecarte" in p else p["k_att"]
        if p is not None and p.get("ecarte"):
            discarded_platforms.append(p["ecarte"])
        if k_att is None:
            continue
        za, z = zr.iloc[k_att], zr.iloc[p["k"]]
        zq, sig = p["zq"], float(np.hypot(z.sigma, 0.15))
        fid = f"osm:{q.osm_type}:{q.osm_id}"
        sid = st_node.get(int(zr.index[k_att])) or (norm(q.station) if isinstance(q.station, str) else None)
        if sid in HUB_PILOT:
            sid = schema.PILOT
        lvl = None
        try:
            lvl = float(str(q.level).split(";")[0]) if q.level is not None and q.level == q.level else None
        except ValueError:
            pass
        ent_q = None
        if sid == schema.PILOT and za["mode"] == "rer" and isinstance(q.name, str) and q.name.strip().lower().startswith("quai "):
            ent_q = f"clh_quai_{q.name.strip().split()[-1]}"
        f_q.append({"id": fid, "layer": za["mode"], "type": "platform", "geometry": shapely.force_3d(q.geometry, zq),
                    "entity": ent_q, "width": None, "height": 0.3, "floor_level": lvl, "station": sid,
                    "line": p["lines_q"], "ref_track": None, "source_id": "osm", "assumed": False,
                    "elevated": za.category == "elevated", "method": z.method, "sigma": sig, "category": za.category,
                    "service": None,
                    "display_name": q.name if isinstance(q.name, str) else (f"Quai {q.ref}" if isinstance(q.ref, str) else None)})
        zrows.append((fid, -1, zq, z.method, sig, z.anchor or None, z.source_id or "osm+ign_rge_alti",
                      f"horizontal platform {p['hq']:.2f} m above the rail ({rule(p['g_hq'])}); "
                      f"rail pris {RAIL_PLATFORM[p['rule_platform']]}"
                      + (f" ; rattachement : {p['rationale_c']}" if p["rationale_c"] else "") + f" ; rail : {z.rule}"))
    feats += f_q
    # D-029: assumed typical platforms where an underground station × line has no platform
    q_of = [{"id": x["id"], "geometry": x["geometry"], "line": x["line"],
            "z": float(shapely.get_coordinates(x["geometry"], include_z=True)[0, 2])} for x in f_q]
    f_s, z_s, excluded_s = assumed_platforms(zr, stl, seg, tracks, q_of)
    feats += f_s
    zrows += z_s
    print(f"assumed platforms (D-029): {len(f_s)}; excluded stations × lines: "
          f"{sorted({(e['station'], e['line']) for e in excluded_s if e['station_entiere']})}", flush=True)

    print(f"discarded platforms (track missing from the model): {len(discarded_platforms)} "
          f"{sorted({r_ for _, r_, _ in discarded_platforms})}", flush=True)

    # surface entrances: ground altitude (IGN DEM)
    from pipeline.adapters.terrain import altitude
    ent = gpd.read_parquet(OSM / "network_entrances.parquet")
    ground = altitude(ent.geometry.x.values, ent.geometry.y.values)
    for e, zs in zip(ent.itertuples(), ground):
        if not np.isfinite(zs):
            continue
        fid = f"osm:node:{e.osm_id}"
        sid = norm(e.stop_area_name) if isinstance(e.stop_area_name, str) else None
        if sid in HUB_PILOT:
            sid = schema.PILOT
        feats.append({"id": fid, "layer": "pedestrian", "type": "access", "geometry": shapely.Point(e.geometry.x, e.geometry.y, float(zs)),
                      "width": 3.25, "height": None, "floor_level": 0.0, "station": sid,
                      "line": e.lines_stop_area if isinstance(e.lines_stop_area, str) else None, "ref_track": None,
                      "entity": None, "source_id": "osm", "assumed": False, "elevated": False, "method": "cited", "sigma": 0.5,
                      "category": "surface", "service": None,
                      "display_name": " ".join(x for x in [e.ref if isinstance(e.ref, str) else None, e.name if isinstance(e.name, str) else None] if x) or None})
        zrows.append((fid, -1, float(zs), "cited", 0.5, None, "ign_rge_alti", "surface entrance: IGN DEM altitude"))

    f = gpd.GeoDataFrame(feats, geometry="geometry", crs=2154)
    f.to_parquet(PARTS / "features_network.parquet")
    pd.DataFrame(zrows, columns=schema.Z_COLS).to_parquet(PARTS / "z_network.parquet")
    pd.DataFrame(nodes).to_parquet(PARTS / "nodes_network.parquet")
    pd.DataFrame(edges).to_parquet(PARTS / "edges_network.parquet")
    print(f"features {len(f)} ({f["type"].value_counts().to_dict()}), altitudes {len(zrows)}, nodes {len(nodes)}, edges {len(edges)}")
    print("track methods (share of length):",
          (f[f["type"] == "track"].assign(L=lambda d: d.geometry.length).groupby("method").L.sum() / f[f["type"] == "track"].geometry.length.sum()).round(3).to_dict())
    return f


if __name__ == "__main__":
    build()
