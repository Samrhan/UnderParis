"""Rail altitudes: naive estimate (phase 2) then constrained fit (phase 4).

Inputs: data/interim/model/rail_*.parquet, data/interim/osm/water.parquet,
        data/interim/anchors.parquet (optional: validated depth anchors).
Outputs: data/interim/model/z_rail.parquet (one row per node),
         data/interim/model/crossings.parquet, reports/cross_validation.json, reports/adjustment.md

Unknown: NGF altitude of the running surface at each node. Nothing is measured here: the method
of each altitude (cite, niveau_converti, interpole, heuristique) is written next to the value.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from pipeline.publication import files_topologist
from pipeline.gauges import G, S, slope_max, rule
from pipeline.inference.adjustment import System, variances
from pipeline.inference.station_tracks import SIGMA_TIE

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "data/interim/model"
L_CORR = 1500.0     # correlation length of the error of a typical depth (m)
# linear penalty on crossing slacks: strong enough to be exact against the curvature terms
PENALTY = 5000.0
EPS_END = 1e-7          # tolerance of the final pass and of the cross-validation (check: reports/adjustment.md)
S_CURVATURE = 0.006  # ordinary slope change between two consecutive segments
MULTIPLICITY = True  # D-024: soft terms counted once per profile, not once per drawn track
LIFTED = True         # D-028.2: `layer` orders lifted by the LIFTED_ORDERS table in production (--no-lifted to turn off)
LINK = True       # section F (essais_a_b.md): two directions of the same line in a station tied (--no-link to turn off)
SUSPENSION = True    # D-028.1: written orders suspended by the SUSPENDED_ORDERS table (--no-suspension to turn off)
# prior for a track carried by layer >= 1 without bridge (deck or embankment, unknown height); no Estimator
# value for an embankment: Modeler's rule (reports/modeler/diagnostic_supports_non_tracked.md)
S_GATE = 3.0
COUV_MIN = {"metro": 4.2, "rer": 5.0, "RER C": 4.0}   # minimum depth of the rail in tunnel (m)
GUARD = {"metro": 5.75, "rer": 8.5}   # rail-to-rail clearance above a tunnel: tunnel height + vault (m)


def _floor_level(v):
    """OSM level -> (mean level, half-range) or None."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    try:
        xs = [float(x) for x in str(v).replace(",", ";").split(";")]
    except ValueError:
        return None
    return (float(np.mean(xs)), (max(xs) - min(xs)) / 2)


def _family(line: str):
    """Typical depth of the rail underground: (depth, sigma, gauge identifier)."""
    l = line.split(";")[0]
    if l == "M14":
        return G("metro_profondeur_quais_l14_type") + 1.0, 5.0, "metro_profondeur_quais_l14_type"
    if l.startswith("M"):
        return G("metro_profondeur_rail_type_tranchee_voirie"), 3.0, "metro_profondeur_rail_type_tranchee_voirie"
    if l == "RER A":
        return G("rer_profondeur_a_troncon_central"), 6.0, "rer_profondeur_a_troncon_central"
    if l in ("RER B", "RER D"):
        return G("rer_bd_tunnel_chatelet_gare_du_nord_profondeur"), 5.0, "rer_bd_tunnel_chatelet_gare_du_nord_profondeur"
    if l == "RER C":
        return G("rer_c_profondeur_rail_type"), 3.0, "rer_c_profondeur_rail_type"
    return G("rer_profondeur_e_troncon_central"), 7.0, "rer_profondeur_e_troncon_central"


def load():
    nd = pd.read_parquet(MOD / "rail_nodes.parquet")
    seg = pd.read_parquet(MOD / "rail_segments.parquet")
    tracks = gpd.read_parquet(MOD / "rail_tracks.parquet")
    stl = pd.read_parquet(MOD / "rail_stations.parquet")
    nd = nd.reset_index(drop=True)
    idx = pd.Series(nd.index.values, index=nd.id.values)
    seg["i"] = idx.loc[seg.u.values].values
    seg["j"] = idx.loc[seg.v.values].values
    seg["mode"] = np.where(seg.railway == "subway", "metro", "rer")
    # terrain smoothed along the tracks (moving average over ~100 m): reduces the noise of the 10 m DEM
    n = len(nd)
    A = csr_matrix((np.ones(len(seg)), (seg.i.values, seg.j.values)), shape=(n, n))
    A = A + A.T
    deg = np.asarray(A.sum(1)).ravel()
    sl = nd.ground.values.copy()
    for _ in range(12):
        sl = (sl + A @ sl) / (1 + deg)
    nd["smoothed_ground"] = sl
    lv = tracks.set_index("fid").level
    seg["level"] = seg.fid.map(lv)
    cut = tracks.set_index("fid").cutting.notna()
    seg["trench"] = seg.fid.map(cut).fillna(False).astype(bool)
    tun = tracks.set_index("fid").tunnel
    seg["tunnel_tag"] = seg.fid.map(tun)
    # subclass: an « underground » track without a tunnel tag (negative layer only) or in a cutting is a trench
    seg["cl"] = seg.category
    seg.loc[(seg.category == "underground") & (seg.tunnel_tag != "yes"), "cl"] = "trench"
    seg.loc[(seg.category == "surface") & seg.trench, "cl"] = "trench"
    return nd, seg, tracks, stl, idx


def naive(nd, seg):
    """Naive altitude per node: terrain minus converted level, or minus typical depth."""
    n = len(nd)
    # prior depth per segment
    d = np.zeros(len(seg)); s = np.zeros(len(seg))
    meth = np.empty(len(seg), dtype=object); reg = np.empty(len(seg), dtype=object)
    # Track « at ground level » carried by layer >= 1 without a bridge tag (a bridge=* track is already « aerien »): OSM says
    # only that it passes above the ground or what surrounds it (deck, embankment), not by how much. The DEM
    # does not observe its rail: widened prior, heuristic method, and an « above ground » bound in systeme().
    lay = pd.to_numeric(seg.layer_num, errors="coerce").to_numpy(dtype=float)
    gate = (seg.cl.values == "surface") & (np.nan_to_num(lay, nan=0.0) >= 1)
    seg = seg.assign(gate=gate)
    h_lvl_m, h_lvl_p = G("pieton_osm_level_hauteur_metro"), G("pieton_osm_level_hauteur_grand_pole")
    floor = G("pieton_osm_level_plancher_niveau_moins_1")
    for k, r in enumerate(seg.itertuples()):
        if r.cl == "underground":
            lvl = _floor_level(r.level)
            if lvl is not None and lvl[0] <= -1:
                h = h_lvl_p if abs(lvl[0]) >= 4 else h_lvl_m
                d[k] = floor + (abs(lvl[0]) - 1) * h + 1.0
                s[k] = max(2.0, 1.2 * abs(lvl[0])) + lvl[1] * h
                meth[k] = "floor_level_converted"
                reg[k] = f"level OSM {r.level} x {h:.1f} m/niveau ({rule('pieton_osm_level_hauteur_metro')})"
            else:
                d[k], s[k], gid = _family(r.line)
                if r.mode == "metro" and r.layer_num is not None and r.layer_num <= -2 and not r.line.startswith("M14"):
                    d[k] += 3.5 * (abs(r.layer_num) - 1)      # layer rank: structure below another
                    s[k] += 1.0
                    reg[k] = f"{rule(gid)} + 3,5 m per OSM layer rank ({r.layer_num:.0f})"
                else:
                    reg[k] = rule(gid)
                meth[k] = "heuristic"
        elif r.cl == "elevated":
            d[k] = -(G("metro_viaduc_hauteur_rail_type") if r.mode == "metro" else 5.5)
            s[k] = 2.0 if r.mode == "metro" else 3.0
            meth[k] = "heuristic"; reg[k] = rule("metro_viaduc_hauteur_rail_type")
        elif r.cl == "trench":
            d[k], s[k], meth[k], reg[k] = 1.0, 3.0, "heuristic", "trench or covered track: DEM ground minus 1 m (rule)"
        elif r.cl == "covered":
            d[k], s[k], meth[k], reg[k] = 0.0, 2.0, "heuristic", "covered track at ground level (rule)"
        elif r.gate:
            d[k], s[k], meth[k] = 0.0, S_GATE, "heuristic"
            reg[k] = (f"carried track (OSM layer {r.layer_num:.0f} without bridge): above ground, unknown height; "
                      f"DEM ground ± {S_GATE:.0f} m (rule)")
        else:
            d[k], s[k], meth[k], reg[k] = 0.0, 1.0, "cited", "track at ground level: IGN DEM altitude at the track"
    seg = seg.assign(depth=d, s_depth=s, meth=meth, rule=reg)
    # at the node: mean weighted by the length of the incident segments
    w = np.zeros(n); dz = np.zeros(n); sz = np.zeros(n)
    for col in ("i", "j"):
        np.add.at(w, seg[col].values, seg.length.values / 2)
        np.add.at(dz, seg[col].values, seg.length.values / 2 * seg.depth.values)
        np.add.at(sz, seg[col].values, seg.length.values / 2 * seg.s_depth.values)
    w = np.maximum(w, 1e-6)
    ground_l = nd.smoothed_ground.values if "smoothed_ground" in nd else nd.ground.values
    out = pd.DataFrame({"id": nd.id.values, "z_naive": ground_l - dz / w, "s_naive": np.maximum(sz / w, 0.5),
                        "poids_m": w})
    # dominant method, rule and class: those of the longest incident segment
    cols = ["length", "meth", "rule", "cl", "mode", "line", "gate"]
    lon = pd.concat([seg[["i"] + cols].rename(columns={"i": "k"}), seg[["j"] + cols].rename(columns={"j": "k"})])
    dom = lon.sort_values("length").groupby("k").last()
    for c, c2 in (("meth", "naive_method"), ("rule", "naive_rule"), ("mode", "mode"), ("line", "line_dom")):
        out[c2] = dom[c].reindex(range(n)).values
    out["gate"] = dom.gate.reindex(range(n)).fillna(False).astype(bool).values
    cls = lon.groupby("k").cl.agg(lambda x: x.iloc[0] if x.nunique() == 1 else "transition")
    out["category"] = cls.reindex(range(n)).values
    out.loc[out.category == "transition", "s_naive"] = np.maximum(out.s_naive, 3.0)
    return out, seg


def _cited_lines(text):
    """Lines named in a label such as « M1 », « RER A, B et D », « RER B+D »."""
    import re
    out = set(re.findall(r"M\d+(?:bis)?", text))
    for m in re.finditer(r"RER ([A-E](?:(?:, | et |\+| )[A-E]\b)*)", text):
        out |= {"RER " + x for x in re.findall(r"[A-E]", m.group(1))}
    return out


def documented_orders(c, radius=220.0):
    """Vertical orders established by a text (Track Topologist): they take precedence over OSM `layer` values.

    Reads data/interim/topologist/*.json (key ordre_vertical). A relation « X above Y » based on a
    text applies to the crossings of lines X and Y located less than `radius` from the described place.
    """
    import json
    n = 0
    for f in files_topologist():
        for o in json.loads(f.read_text()).get("order_vertical", []):
            if "text" not in o.get("evidence", "") or not o.get("xy_l93"):
                continue
            top, bottom = _cited_lines(o["above"]), _cited_lines(o["below"])
            if not top or not bottom:
                continue
            x, y = o["xy_l93"]
            near = np.hypot(c.x - x, c.y - y) < radius
            for k in c.index[near]:
                lp, lq = set(c.line_p[k].split(";")), set(c.line_q[k].split(";"))
                if lp <= top and lq <= bottom:
                    d = "p"
                elif lq <= top and lp <= bottom:
                    d = "q"
                else:
                    continue
                if c.above[k] != d or not str(c.order_source[k]).startswith("layer_osm"):
                    n += 1
                c.loc[k, "above"] = d
                c.loc[k, "order_source"] = "text"
    return n


ORDERS = ROOT / "data/interim/depth-hunter/ordres_ecrits.jsonl"


def read_orders(file=None, verdicts=None, trial=False):
    """Written vertical orders at the hubs kept for the fit (batch `written_orders`, type « ordre »).

    Same reading as the offsets (`read_deviations`): kept only with an « accord » verdict from the Verifier
    (reports/verification/ancrages_<lot>.json); `trial=True` also takes the orders without a verdict (explicit trial
    parameter, nothing is assumed); an order judged in disagreement stays excluded.
    """
    from pipeline.inference.anchors import _verdicts
    f = Path(file) if file is not None else ORDERS
    if not f.exists():
        return []
    verdicts = _verdicts() if verdicts is None else verdicts
    out = []
    for line in f.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("type") != "order":
            continue
        v = verdicts.get(d["id"])
        if v is not None and v.get("verdict") == "agreement":
            out.append({**d, "kept_by": "verdict"})
        elif v is None and trial:
            out.append({**d, "kept_by": "trial"})
    return out


def written_orders_verified(c, orders):
    """Verified written orders (batch `written_orders`): source « texte », like those of the Topologist.

    An order « X above Y » applies to the plan crossings of lines X and Y less than `radius_m` from the written
    place (`xy_l93`), and to them alone; if it cites `tracks` (written section), only to the crossings of these
    tracks. It takes precedence over a `layer`, a class or a typical depth. A crossing
    already set by a Topologist text is not rewritten: same direction, nothing to do; opposite direction, it is not
    overwritten and the conflict is returned. Returns (number of crossings set, conflicts)."""
    n, conflicts = 0, []
    for o in orders or []:
        top, bottom = {o["above"]["line"]}, {o["below"]["line"]}
        x, y = o["xy_l93"]
        near = np.hypot(c.x - x, c.y - y) < float(o.get("radius_m", 220.0))
        if o.get("tracks") and "fid_p" in c:
            # written section set by its OSM tracks: the order applies only to the crossings of these tracks
            v = set(o["tracks"])
            near &= c.fid_p.isin(v).to_numpy() | c.fid_q.isin(v).to_numpy()
        for k in c.index[near]:
            lp, lq = set(str(c.line_p[k]).split(";")), set(str(c.line_q[k]).split(";"))
            if lp <= top and lq <= bottom:
                d = "p"
            elif lq <= top and lp <= bottom:
                d = "q"
            else:
                continue
            if c.order_source[k] == "text":
                if c.above[k] != d:
                    conflicts.append({"order": o["id"], "crossing": int(k)})
                continue
            if "written_order" not in c:
                c["written_order"] = ""
            if "order_source_before" not in c:
                # replaced state, kept to judge the batch on the model without its own orders (ordres_ecrits)
                c["order_source_before"] = ""
                c["above_before"] = pd.Series([None] * len(c), index=c.index, dtype=object)
            c.loc[k, "order_source_before"] = c.order_source[k]
            c.loc[k, "above_before"] = c.above[k]
            c.loc[k, "above"] = d
            c.loc[k, "order_source"] = "text"
            c.loc[k, "written_order"] = o["id"]
            n += 1
    return n, conflicts


def merged_crossed(xy, seg, tol=0.01, angle_min=20.0):
    """Pairs of distinct nodes at the same point, carried by disjoint lines that cross there (angle of at least
    `angle_min` degrees): (segments p, segments q, tp, tq), t = 0 or 1 depending on the end of the segment. Two lines
    stacked in parallel (same route drawn twice) do not form a crossing."""
    from scipy.spatial import cKDTree
    empty = (np.zeros(0, int), np.zeros(0, int), np.zeros(0), np.zeros(0))
    if len(xy) < 2:
        return empty
    pairs = sorted(cKDTree(xy).query_pairs(tol))
    if not pairs:
        return empty
    si, sj = seg.i.to_numpy(), seg.j.to_numpy()
    ln = seg.line.astype(str).to_numpy()
    wanted = {k for pr in pairs for k in pr}
    inc = {}
    for s_, (i, j) in enumerate(zip(si, sj)):
        if i in wanted:
            inc.setdefault(int(i), []).append(s_)
        if j in wanted:
            inc.setdefault(int(j), []).append(s_)

    def direction(k):
        other = [sj[s_] if si[s_] == k else si[s_] for s_ in inc.get(k, [])]
        if not other:
            return None
        v = xy[other[-1]] - xy[other[0]] if len(other) >= 2 else xy[other[0]] - xy[k]
        n_ = np.hypot(*v)
        return v / n_ if n_ > 0 else None

    sin_min = np.sin(np.radians(angle_min))
    P, Q, TP, TQ = [], [], [], []
    for a_, b_ in pairs:
        if not inc.get(a_) or not inc.get(b_):
            continue
        la = {l for s_ in inc[a_] for l in ln[s_].split(";")}
        lb = {l for s_ in inc[b_] for l in ln[s_].split(";")}
        if la & lb:
            continue
        ua, ub = direction(a_), direction(b_)
        if ua is None or ub is None or abs(ua[0] * ub[1] - ua[1] * ub[0]) < sin_min:
            continue
        sp_, sq_ = min(inc[a_]), min(inc[b_])
        if sp_ > sq_:
            sp_, sq_, a_, b_ = sq_, sp_, b_, a_
        P.append(sp_); Q.append(sq_)
        TP.append(0.0 if si[sp_] == a_ else 1.0); TQ.append(0.0 if si[sq_] == b_ else 1.0)
    return np.array(P, int), np.array(Q, int), np.array(TP), np.array(TQ)


def crossings(nd, seg, z_naive, orders=None):
    """Plan crossings of two segments without a common node, with the chosen vertical order.

    `orders`: verified written orders (lire_ordres), applied after those of the Topologist."""
    xy = nd[["x", "y"]].values
    a, b = xy[seg.i.values], xy[seg.j.values]
    lines = shapely.linestrings(np.stack([a, b], axis=1))
    tree = shapely.STRtree(lines)
    p, q = tree.query(lines, predicate="crosses")
    m = p < q
    p, q = p[m], q[m]
    si, sj = seg.i.values, seg.j.values
    common = (si[p] == si[q]) | (si[p] == sj[q]) | (sj[p] == si[q]) | (sj[p] == sj[q])
    p, q = p[~common], q[~common]
    pts = shapely.intersection(lines[p], lines[q])
    X = shapely.get_coordinates(shapely.centroid(pts))
    tp = np.hypot(*(X - a[p]).T) / seg.length.values[p]
    tq = np.hypot(*(X - a[q]).T) / seg.length.values[q]
    # X crossing on two coincident nodes (shared OSM node, split by graphe_rail): the segments touch
    # without « crossing » in the shapely sense. Added at the end of the table: the numbers of the other crossings do not change.
    cp, cq, ctp, ctq = merged_crossed(xy, seg)
    if len(cp):
        p, q = np.concatenate([p, cp]), np.concatenate([q, cq])
        X = np.vstack([X.reshape(-1, 2), xy[np.where(ctp == 0, si[cp], sj[cp])]])
        tp, tq = np.concatenate([tp, ctp]), np.concatenate([tq, ctq])
    c = pd.DataFrame({"p": p, "q": q, "tp": np.clip(tp, 0, 1), "tq": np.clip(tq, 0, 1), "x": X[:, 0], "y": X[:, 1]})
    for display_name, col in (("layer", "layer_num"), ("cl", "cl"), ("mode", "mode"), ("fid", "fid"), ("line", "line")):
        c[f"{display_name}_p"] = seg[col].values[p]; c[f"{display_name}_q"] = seg[col].values[q]
    rank = {"elevated": 2, "surface": 1, "covered": 1, "trench": 0, "underground": -1}
    zp = z_naive[si[p]] * (1 - c.tp) + z_naive[sj[p]] * c.tp
    zq = z_naive[si[q]] * (1 - c.tq) + z_naive[sj[q]] * c.tq
    order, source = [], []
    for k, r in enumerate(c.itertuples()):
        rp, rq = rank[r.cl_p], rank[r.cl_q]
        lp = r.layer_p if r.layer_p == r.layer_p and r.layer_p is not None else None
        lq = r.layer_q if r.layer_q == r.layer_q and r.layer_q is not None else None
        if lp is None and rp >= 1:
            lp = 0.0 if rp == 1 else 1.0
        if lq is None and rq >= 1:
            lq = 0.0 if rq == 1 else 1.0
        if lp is not None and lq is not None and lp != lq:
            order.append("p" if lp > lq else "q"); source.append("layer_osm")
        elif rp != rq:
            order.append("p" if rp > rq else "q"); source.append("class_osm")
        elif abs(zp.iloc[k] - zq.iloc[k]) > 3.0:
            order.append("p" if zp.iloc[k] > zq.iloc[k] else "q"); source.append("depth_type")
        else:
            order.append(None); source.append("undetermined")
    c["above"] = order; c["order_source"] = source
    # Contradictory OSM orders: at the same place (200 m), line A is given both above and
    # below line B. Both cannot be respected: the majority order is kept, and on a tie
    # that of the typical depths. The reversed crossings are marked « layer_osm_contradictoire ».
    c["zp"] = zp.values; c["zq"] = zq.values
    from scipy.spatial import cKDTree
    import networkx as nx
    d = c[c.above.notna()]
    if len(d):
        pairs = cKDTree(d[["x", "y"]].values).query_pairs(150.0)
        ga = nx.Graph(); ga.add_nodes_from(range(len(d))); ga.add_edges_from(pairs)
        for cluster in nx.connected_components(ga):
            grp = d.iloc[sorted(cluster)]
            # groups of lines: two sets of lines that share a line form the same group
            gl = nx.Graph()
            for js in pd.concat([grp.line_p, grp.line_q]).unique():
                ls = js.split(";")
                nx.add_path(gl, ls) if len(ls) > 1 else gl.add_node(ls[0])
            num = {l: k for k, comp in enumerate(nx.connected_components(gl)) for l in comp}
            gp = grp.line_p.apply(lambda x: num[x.split(";")[0]]).values
            gq = grp.line_q.apply(lambda x: num[x.split(";")[0]]).values
            top = np.where(grp.above == "p", gp, gq); bottom = np.where(grp.above == "p", gq, gp)
            for a_, b_ in {tuple(sorted(t)) for t in zip(gp, gq) if t[0] != t[1]}:
                m = ((top == a_) & (bottom == b_)) | ((top == b_) & (bottom == a_))
                n_a, n_b = int((top[m] == a_).sum()), int((top[m] == b_).sum())
                if n_a == 0 or n_b == 0:
                    continue
                g2 = grp[m]
                if n_a != n_b:
                    winner = a_ if n_a > n_b else b_
                else:
                    za = np.where(gp[m] == a_, g2.zp, g2.zq).mean(); zb = np.where(gp[m] == b_, g2.zp, g2.zq).mean()
                    winner = a_ if za > zb else b_
                inv = g2.index[top[m] != winner]
                c.loc[inv, "above"] = np.where(c.loc[inv, "above"] == "p", "q", "p")
                c.loc[inv, "order_source"] = "layer_osm_contradictory"
    documented_orders(c)
    if orders:
        n_o, conflicts_o = written_orders_verified(c, orders)
        print(f"verified written orders (batch ordres_ecrits): {len(orders)} orders, {n_o} crossings set, "
              f"{len(conflicts_o)} conflicts with the Topologist (not overwritten)", flush=True)
    # required clearance: that of the lower structure; none between two ground-level or elevated tracks of the same rank
    guard = []
    for r in c.itertuples():
        if r.above is None:
            guard.append(np.nan); continue
        bottom_cl = r.cl_q if r.above == "p" else r.cl_p
        bottom_mode = r.mode_q if r.above == "p" else r.mode_p
        top_cl = r.cl_p if r.above == "p" else r.cl_q
        if bottom_cl == "underground":
            guard.append(GUARD[bottom_mode] if top_cl in ("underground", "trench") else 0.0)
        elif top_cl == "elevated":
            guard.append(5.2)          # clearance under beams
        else:
            guard.append(0.0)
    c["guard"] = guard
    # Two tracks connected by the network less than 600 m away (flying junction, connection) share a structure:
    # the clearance is that of a tunnel with a steel deck (3.5 m headroom + 1.02 m of girders + track).
    n = len(nd)
    g = csr_matrix((seg.length.values, (seg.i.values, seg.j.values)), shape=(n, n))
    src = np.unique(si[c.p.values]) if len(c) else np.array([], dtype=int)
    c["dist_network"] = np.inf
    if len(src):
        D = dijkstra(g, directed=False, indices=src, limit=600.0)
        rank_src = {s_: k for k, s_ in enumerate(src)}
        c["dist_network"] = [D[rank_src[si[p_]], si[q_]] for p_, q_ in zip(c.p.values, c.q.values)]
    close = np.isfinite(c.dist_network) & (c.guard > 4.7)
    c.loc[close, "guard"] = 4.7
    c["guard_rule"] = np.where(close, "shared structure (steel deck)", "tunnel + vault")
    return c


def nodes_under_water(nd, seg):
    """Tunnel nodes located under the Seine, the Marne or a canal: (indices, rail ceiling)."""
    water = gpd.read_parquet(ROOT / "data/interim/osm/water.parquet")
    water = water[water.main].copy()
    water["layer"] = water.tags.apply(lambda t: json.loads(t).get("layer")).astype(float)
    sout = seg[seg.cl == "underground"]
    ids = np.unique(np.concatenate([sout.i.values, sout.j.values]))
    lay = pd.concat([sout[["i", "layer_num"]].rename(columns={"i": "k"}), sout[["j", "layer_num"]].rename(columns={"j": "k"})])
    lay = lay.groupby("k").layer_num.min()
    mode = pd.concat([sout[["i", "mode"]].rename(columns={"i": "k"}), sout[["j", "mode"]].rename(columns={"j": "k"})]).groupby("k")["mode"].first()
    pts = gpd.GeoDataFrame({"k": ids}, geometry=gpd.points_from_xy(nd.x.values[ids], nd.y.values[ids]), crs=2154)
    j = gpd.sjoin(pts, water[["geometry", "type", "tunnel", "layer", "cours"]], predicate="within")
    rows = []
    extr = {"metro": G("metro_tunnel_cmp_2v_extrados_au_dessus_rail"), "rer": 6.0}
    for r in j.itertuples():
        ground = nd.ground.values[r.k]
        covered = r.tunnel == "yes"
        l_voie = lay.get(r.k)
        if covered:
            l_water = r.layer if r.layer == r.layer else -1.0
            if l_voie is None or not (l_voie == l_voie) or l_voie >= l_water:
                continue            # the track passes above (or beside) the vault of the canal: no constraint
            water_ngf = ground - 6.0     # water level of a covered canal: about 6 m below the roadway (rule)
            depth, couv = G("canal_saint_martin_profondeur"), 1.0
        elif r.type == "canal":
            water_ngf, depth, couv = ground, G("canal_saint_martin_profondeur"), 1.0
        else:
            water_ngf, depth, couv = ground, G("seine_profondeur"), G("couverture_min_sous_lit_caisson")
        rows.append((r.k, water_ngf - depth - couv - extr[mode.get(r.k, "metro")], r.cours, water_ngf - depth))
    return pd.DataFrame(rows, columns=["k", "ceiling", "cours", "lit"]).drop_duplicates("k")


def anchors_rail(stl, idx, folder=None):
    """Validated anchors -> (station_id, ligne, z_rail, sigma, method, source, nodes).

    `folder`: where to read ancrages.parquet and ancrages_points.parquet (by default data/interim/; a copy for
    trials that must not see the supports change along the way).
    """
    base = Path(folder) if folder is not None else ROOT / "data/interim"
    f = base / "anchors.parquet"
    if not f.exists():
        return pd.DataFrame(columns=["station_id", "line", "z", "sigma", "method", "source_id", "anchor", "nodes", "k0"])
    a = pd.read_parquet(f)
    rows = []
    for r in a.itertuples():
        s = stl[(stl.station_id == r.station_id) & (stl.line == r.line)]
        if s.empty or len(s.iloc[0].nodes) == 0:
            continue
        s = s.iloc[0]
        rows.append({"station_id": r.station_id, "line": r.line, "z": r.z_rail, "sigma": r.sigma,
                     "method": r.method, "source_id": r.source_id, "anchor": r.anchor_id,
                     "nodes": [int(idx[i]) for i in s.nodes], "k0": int(idx[s.nodes[0]])})
    # open-line anchors (published elevation at a tunnel point located by a street or a watercourse)
    # ancrages_points_documents.parquet: open-line points from the submitted documents (D-032, ancrages.construire);
    # missing from a trial folder that has none (appuis_S, appuis_W): nothing is added
    fps = [base / "anchors_points.parquet", base / "anchors_points_documents.parquet"]
    pts = [pd.read_parquet(f) for f in fps if f.exists()]
    if pts:
        for r in pd.concat(pts, ignore_index=True).itertuples():
            if r.node in idx.index:
                k = int(idx[r.node])
                rows.append({"station_id": "point:" + r.datum, "line": r.line, "z": r.z_rail, "sigma": r.sigma,
                             "method": r.method, "source_id": r.source_id, "anchor": r.anchor_id, "nodes": [k], "k0": k})
    return pd.DataFrame(rows)


DEVIATIONS = ROOT / "data/interim/depth-hunter/ecarts_entre_lignes.jsonl"
DEVIATIONS_P = ROOT / "data/interim/depth-hunter/ecarts_profondeurs.jsonl"   # two depths, same sentence
RADIUS_CROSSING = 150.0   # search radius for a crossing around the reference station (m)
DISTANCE_NEIGHBOR = 40.0     # maximum distance between the point of a station and the track of the other line (m)


def read_deviations(file=None, verdicts=None, trial=False):
    """Written offsets between two lines kept for the fit (batch `ecarts_entre_lignes`).

    An offset is the difference of two elevations written on the same figure: z_A − z_B = valeur_m ± sigma, at the rail.
    Kept only with an « accord » verdict from the Verifier, read by `pipeline.inference.anchors._verdicts` in
    reports/verification/ancrages_<lot>.json, like the supports; a correction by the Verifier is applied (sigma
    never reduced). `trial=True`: explicit trial parameter, offsets without a verdict are taken too (no verdict
    written or assumed; an offset judged in disagreement stays excluded). The direct supports of the same batch are not offsets:
    `pipeline.inference.anchors` reads them.
    """
    from pipeline.inference.anchors import _verdicts
    fs = [Path(file)] if file is not None else [DEVIATIONS, DEVIATIONS_P]
    lines = [l for f in fs if f.exists() for l in f.read_text().splitlines()]
    if not lines:
        return []
    verdicts = _verdicts() if verdicts is None else verdicts
    out = []
    for line in lines:
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("type") != "deviation":
            continue
        v = verdicts.get(d["id"])
        if v is not None and v.get("verdict") == "agreement":
            c = v.get("correction") or {}
            if "value_m" in c:
                d["value_m"] = float(c["value_m"])
            if c.get("sigma"):
                d["sigma"] = max(float(c["sigma"]), float(d["sigma"]))
            out.append({**d, "kept_by": "verdict"})
        elif v is None and trial:
            out.append({**d, "kept_by": "trial"})
    return out


def _station_line(stl, sta, ln):
    s = stl[(stl.station_id == sta) & (stl.line == ln)]
    if s.empty or len(s.iloc[0].nodes) == 0:
        return None
    return s.iloc[0]


def _gate(lines, l):
    return l in str(lines).split(";")


def equations_deviations(deviations, nd, seg, stl, idx, cross):
    """Offsets -> equations of the program: (list of {id, idx, coef, d, sigma, sources, lieu}, list of those not placed).

    Three ways of placing the ends (field `place`):
      stations    support node (first node) of the station x line A and of the station x line B, like a support;
      croisement  plan crossings of the tracks of A and B less than `radius_m` from the point of the station `near_of`:
                  altitudes interpolated on the two segments; n crossings (tracks drawn one by one) give n
                  equations with standard deviation sigma x sqrt(n), i.e. the weight of a single observation;
      voisin      support node of station A and point of line B nearest to the point of station A
                  (projection onto the segment, less than `distance_max_m` away): station sitting on a tunnel.
    """
    eqs, non_places = [], []
    xy = nd[["x", "y"]].to_numpy(dtype=float)
    for e in deviations:
        a, b = e.get("a") or {}, e.get("b") or {}
        place = e.get("place", "stations")
        base = {"id": e["id"], "d": float(e["value_m"]), "place": place,
                "sources": set(str(e.get("source_id") or "").split(";")) - {""}}
        s0 = float(e["sigma"])
        if place == "stations":
            sa, sb = _station_line(stl, a.get("station_id"), a.get("line")), _station_line(stl, b.get("station_id"), b.get("line"))
            if sa is None or sb is None:
                non_places.append({"id": e["id"], "rationale": "station x line missing from the model"}); continue
            eqs.append({**base, "idx": np.array([int(idx[sa.nodes[0]]), int(idx[sb.nodes[0]])]),
                        "coef": np.array([1.0, -1.0]), "sigma": s0})
        elif place == "crossing":
            ref = e.get("near_of") or a
            s = _station_line(stl, ref.get("station_id"), ref.get("line"))
            if s is None or cross is None or not len(cross):
                non_places.append({"id": e["id"], "rationale": "reference station or crossings missing"}); continue
            la, lb = a["line"], b["line"]
            near = np.hypot(cross.x.to_numpy(float) - float(s.x), cross.y.to_numpy(float) - float(s.y)) \
                <= float(e.get("radius_m", RADIUS_CROSSING))
            pa = np.array([_gate(x, la) for x in cross.line_p]); pb = np.array([_gate(x, lb) for x in cross.line_p])
            qa = np.array([_gate(x, la) for x in cross.line_q]); qb = np.array([_gate(x, lb) for x in cross.line_q])
            pq, qp = near & pa & qb, near & pb & qa & ~(pa & qb)
            n = int(pq.sum() + qp.sum())
            if n == 0:
                non_places.append({"id": e["id"], "rationale": f"no crossing {la} x {lb} less than "
                                                           f"{float(e.get('radius_m', RADIUS_CROSSING)):.0f} m"}); continue
            for k in np.where(pq | qp)[0]:
                r = cross.iloc[k]
                if pq[k]:
                    sa_, ta, sb_, tb = int(r.p), float(r.tp), int(r.q), float(r.tq)
                else:
                    sa_, ta, sb_, tb = int(r.q), float(r.tq), int(r.p), float(r.tp)
                ii = np.array([seg.i.values[sa_], seg.j.values[sa_], seg.i.values[sb_], seg.j.values[sb_]], dtype=int)
                eqs.append({**base, "idx": ii, "coef": np.array([1 - ta, ta, -(1 - tb), -tb]), "sigma": s0 * np.sqrt(n)})
        elif place == "voisin":
            sa = _station_line(stl, a.get("station_id"), a.get("line"))
            if sa is None:
                non_places.append({"id": e["id"], "rationale": "station x line missing from the model"}); continue
            m = np.array([_gate(x, b["line"]) for x in seg.line.values])
            if not m.any():
                non_places.append({"id": e["id"], "rationale": f"line {b['line']} missing from the model"}); continue
            i, j = seg.i.values[m], seg.j.values[m]
            p = np.array([float(sa.x), float(sa.y)])
            u = xy[j] - xy[i]
            t = np.clip(((p - xy[i]) * u).sum(1) / np.maximum((u * u).sum(1), 1e-9), 0.0, 1.0)
            dist = np.hypot(*(xy[i] + t[:, None] * u - p).T)
            k = int(np.argmin(dist))
            if dist[k] > float(e.get("distance_max_m", DISTANCE_NEIGHBOR)):
                non_places.append({"id": e["id"], "rationale": f"track {b['line']} {dist[k]:.0f} m from the station point"})
                continue
            eqs.append({**base, "idx": np.array([int(idx[sa.nodes[0]]), int(i[k]), int(j[k])]),
                        "coef": np.array([1.0, -(1 - t[k]), -t[k]]), "sigma": s0})
        else:
            non_places.append({"id": e["id"], "rationale": f"unknown place: {place}"})
    return eqs, non_places


RADIUS_GUARD = 300.0       # radius around the place of a verified offset where its two lines get their clearance reduced (m)


def _with_guard(cross):
    """Crossings that impose an order: positive clearance, or clearance reduced by a written offset (even zero)."""
    m = cross.guard > 0
    if "guard_type" in cross:
        m = m | (cross.guard_type > 0)
    return cross[cross.above.notna() & m]


def guards_by_deviations(cross, deviations, stl):
    """D-023.6: the typical clearance of a crossing does not exceed a verified written offset between the same two lines.

    For each offset kept by verdict (not a trial offset), the crossings of the two lines less than `radius_m`
    (or RADIUS_GUARD) from the point of the reference station (`near_of`, otherwise end A, otherwise end B) get the
    clearance min(garde, max(0, |offset| − 2 sigmas)). The order stays imposed. Columns added if there is a reduction:
    garde_type, garde_reduite_par, garde_sources. Returns (copy, reductions)."""
    c = cross.copy()
    red = []
    if not deviations or not len(c):
        return c, red
    for e in deviations:
        if e.get("kept_by") != "verdict":
            continue
        la, lb = e["a"]["line"], e["b"]["line"]
        ref = e.get("near_of") or (e["a"] if e["a"].get("station_id") else e["b"])
        s = _station_line(stl, ref.get("station_id"), ref.get("line"))
        if s is None:
            continue
        radius = float(e.get("radius_m") or RADIUS_GUARD)
        g = max(0.0, abs(float(e["value_m"])) - 2.0 * float(e["sigma"]))
        for k, r in c.iterrows():
            if r.above not in ("p", "q") or not (r.guard > 0 or ("guard_type" in c and c.at[k, "guard_type"] > 0)):
                continue
            lp, lq = set(str(r.line_p).split(";")), set(str(r.line_q).split(";"))
            if not ((la in lp and lb in lq) or (lb in lp and la in lq)):
                continue
            if np.hypot(float(r.x) - float(s.x), float(r.y) - float(s.y)) > radius or g >= r.guard:
                continue
            for col, v in (("guard_type", np.nan), ("reduced_guard_by", ""), ("guard_sources", "")):
                if col not in c:
                    c[col] = v
                    if col != "guard_type":
                        c[col] = c[col].astype(object)
            if not c.at[k, "guard_type"] == c.at[k, "guard_type"]:
                c.at[k, "guard_type"] = r.guard
            red.append({"crossing": int(k), "line_p": r.line_p, "line_q": r.line_q, "x": float(r.x),
                        "y": float(r.y), "guard_type": float(c.at[k, "guard_type"]), "guard": g, "deviation": e["id"],
                        "written": float(e["value_m"]), "sigma": float(e["sigma"])})
            c.at[k, "guard"] = g
            c.at[k, "reduced_guard_by"] = e["id"]
            c.at[k, "guard_sources"] = str(e.get("source_id") or "")
    return c, red


def text_reduced_guards(red):
    if not red:
        return ""
    t = [f"- Crossing clearances reduced by a verified written offset (D-023.6): {len(red)} crossings."]
    for r in red:
        t.append(f"  - crossing {r['crossing']} ({r['line_p']} x {r['line_q']}, {r['x']:.0f} {r['y']:.0f}): clearance "
                 f"typical {r['guard_type']:.2f} -> {r['guard']:.2f} m, offset {r['deviation']} written {r['written']:.2f} ± "
                 f"{r['sigma']:.2f}.")
    return "\n".join(t) + "\n"


def respect_deviations(eqs, z):
    """Per offset: written value, model value (mean of its equations), written sigma, deviation in sigmas."""
    out = {}
    for q in eqs:
        o = out.setdefault(q["id"], {"id": q["id"], "written": q["d"], "values": [], "sigma_eq": q["sigma"], "n": 0})
        o["values"].append(float(np.dot(q["coef"], z[q["idx"]])))
        o["n"] += 1
    res = []
    for o in out.values():
        m = float(np.mean(o["values"]))
        s = o["sigma_eq"] / np.sqrt(o["n"])
        res.append({"id": o["id"], "written": o["written"], "model": m, "sigma": float(s), "n_equations": o["n"],
                    "deviation_in_sigma": float((m - o["written"]) / s)})
    return res


def read_bounds(file):
    """Soft bounds from a trial folder (jsonl: id, station_id, ligne, zmin, zmax, sigma, source_id). A written
    range is not a point anchor: no value is preferred inside it (`System.soft_bound`)."""
    f = Path(file)
    if not f.exists():
        return []
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()]


def bounds_documents(bounds, stl, idx):
    """Bounds -> (DataFrame id, station_id, ligne, k0, zmin, zmax, sigma, source_id; list of those not placed).
    The bound is placed at the support node of the station (k0), like an anchor; zmin or zmax missing = one side only."""
    rows, non_places = [], []
    for b in bounds or []:
        s = _station_line(stl, b.get("station_id"), b.get("line"))
        if s is None:
            non_places.append({"id": b.get("id"), "rationale": "station x line missing from the model"})
            continue
        f = lambda v, d: d if v is None else float(v)
        rows.append({"id": b.get("id"), "station_id": s.station_id, "line": s.line, "k0": int(idx[s.nodes[0]]),
                     "zmin": f(b.get("zmin"), -np.inf), "zmax": f(b.get("zmax"), np.inf), "sigma": float(b["sigma"]),
                     "source_id": str(b.get("source_id") or "")})
    cols = ["id", "station_id", "line", "k0", "zmin", "zmax", "sigma", "source_id"]
    return pd.DataFrame(rows, columns=cols), non_places


def respect_bounds(b, z):
    """Per bound: model altitude at the support node, excess outside the range (m and in sigmas)."""
    out = []
    for r in b.itertuples():
        v = float(z[int(r.k0)])
        d = max(float(r.zmin) - v, v - float(r.zmax), 0.0)
        out.append({"id": r.id, "station": r.station_id, "line": r.line, "model": v,
                    "zmin": None if not np.isfinite(r.zmin) else float(r.zmin),
                    "zmax": None if not np.isfinite(r.zmax) else float(r.zmax),
                    "depassement_m": float(d), "depassement_en_sigma": float(d / float(r.sigma))})
    return out


_MEMO: dict = {}

# Written elevation of OSM level 0 where this level is not the terrain ground (forecourt on a slab). The stair
# count starts from level 0: the bound « platform at least X m below level 0 » is then counted from this elevation,
# not from the DEM at the station. La Défense: the forecourt is 11.8 m above the DEM (50,7); the written platform
# of the RER E (25,9 and 25,4 IGN 69) is 36.6 m below the forecourt (« plus de 36 m sous le parvis », AE opinion 2015) and the
# stair bound (at least 27.4 m) is compatible with it only when counted from the forecourt (reports/modeler/diagnostic_supports_non_tracked.md).
FLOOR_LEVEL_0_WRITTEN = {
    "la_defense_grande_arche": {"z": 62.48, "source_id": "apport_eole_eia_2018_chap2", "fact": "apport_eole_eia_2018_001",
                                "quote": "Niv 0 > PLACE MALRAUX +62.48 IGN 69"},
}


def bounds_stairs(stl, idx, cl, file=None, floor_level_0=None):
    """Bounds taken from OSM stairs: « the platform is at least X m below level 0 » (reports/stairs.md).

    X = sum of the height differences of fixed staircases with a known number of steps between the surface and the platform, with the
    low step height (0.14 m). The method always underestimates (sections covered by escalator
    not counted): it serves only as a bound. Applied to fully underground stations; since the rail is below
    the platform, the bound holds a fortiori for the rail. Level 0 is the terrain ground (DEM at the station),
    unless there is a written elevation of level 0 (`FLOOR_LEVEL_0_WRITTEN`, forecourt on a slab).
    """
    f = file or ROOT / "data/interim/stairs/depths.jsonl"
    floor_level_0 = FLOOR_LEVEL_0_WRITTEN if floor_level_0 is None else floor_level_0
    rows = []
    if not f.exists():
        return pd.DataFrame(rows)
    for line in f.read_text().splitlines():
        d = json.loads(line)
        b = d.get("lower_bound_m")
        if not b:
            continue
        lo = (d.get("range_tread_m") or [0.875 * b])[0]
        r = stl[(stl.station_id == d["station_id"]) & (stl.line == d["line"])]
        if r.empty or len(r.iloc[0].nodes) == 0:
            continue
        r = r.iloc[0]
        ks = np.array([int(idx[i]) for i in r.nodes])
        if not (cl[ks] == "underground").all():
            continue
        n0 = floor_level_0.get(r.station_id)
        ref = float(n0["z"]) if n0 else float(r.ground)
        text = (f"written level 0 {ref:.2f} ({n0['source_id']}, {n0['fact']})" if n0
                 else "terrain ground (DEM at the station)")
        rows.append({"station_id": r.station_id, "line": r.line, "k0": int(ks[0]), "borne_m": float(lo),
                     "zmax": ref - float(lo), "reference": text})
    return pd.DataFrame(rows)


def neighborhood_ground(nd, seg, cl):
    """Ground bounds of a node: (high point, low point) of the terrain around it.

    The 10 m DEM smooths breaks (platform walls, embankments, openings): the bound is taken over a box of
    +/- 12 m around the node. Less than 80 m from a tunnel portal or an abutment, where the terrain is reworked,
    it is widened to +/- 2 vertices (high point) and +/- 3 vertices (low point) along the track.
    """
    from pipeline.adapters.terrain import altitude
    n = len(nd)
    x, y = nd.x.values, nd.y.values
    ground = nd.ground.values.astype(float)
    top, bottom = ground.copy(), ground.copy()
    for dx in (-12.0, 0.0, 12.0):
        for dy in (-12.0, 0.0, 12.0):
            if dx == 0 and dy == 0:
                continue
            a = altitude(x + dx, y + dy)
            ok = np.isfinite(a)
            top[ok] = np.maximum(top[ok], a[ok]); bottom[ok] = np.minimum(bottom[ok], a[ok])
    i, j = seg.i.values, seg.j.values
    g = csr_matrix((seg.length.values, (i, j)), shape=(n, n))
    sout = cl == "underground"
    border = np.zeros(n, bool)
    diff = sout[i] != sout[j]
    border[i[diff]] = True; border[j[diff]] = True
    aer = cl == "elevated"
    diff = aer[i] != aer[j]
    border[i[diff]] = True; border[j[diff]] = True
    src = np.where(border)[0]
    near = np.zeros(n, bool)
    if len(src):
        near = dijkstra(g, directed=False, indices=src, min_only=True, limit=80.0) < 80.0
    h2, b2 = top.copy(), bottom.copy()
    for _ in range(2):
        t = h2.copy(); np.maximum.at(t, i, h2[j]); np.maximum.at(t, j, h2[i]); h2 = t
    for _ in range(3):
        t = b2.copy(); np.minimum.at(t, i, b2[j]); np.minimum.at(t, j, b2[i]); b2 = t
    top[near] = h2[near]; bottom[near] = b2[near]
    return top, bottom


def layer_by_node(seg, n):
    """Deepest OSM layer of the tracks incident to each node (NaN if missing)."""
    lay = np.full(n, np.nan)
    for col in ("i", "j"):
        k = seg[col].values; v = seg.layer_num.values.astype(float)
        ok = ~np.isnan(v)
        cur = lay[k[ok]]
        lay[k[ok]] = np.where(np.isnan(cur), v[ok], np.minimum(cur, v[ok]))
    return lay


def groups_station(r, idx, lay_node, cl=None):
    """Nodes of the platform zone of a station x line, grouped by OSM layer (two-level stations).

    Outside tunnels, `layer` does not designate a platform level (a bridge carries layer=1): a single group.
    """
    if len(r.nodes) == 0:
        return []
    ks = idx.loc[list(r.nodes)].values
    if getattr(r, "floor_level_unique", False):       # hub described by a Topologist: a single platform hall
        return [ks]
    key = np.where(np.isnan(lay_node[ks]), 0.0, lay_node[ks])   # without a layer tag: level 0
    if cl is not None:
        key = np.where(np.isin(cl[ks], ["underground", "trench"]), key, 0.0)
    return [ks[key == c] for c in np.unique(key)]


def multiplicity_tracks(nd, seg, radius=6.0, deviation_min=1.5, deviation_cluster=2.0):
    """Number of tracks drawn side by side for the same profile (D-024): 1 + parallel tracks of the same line.

    The two tracks of a double-track tunnel share a structure, hence a profile: the soft terms (prior,
    slow depth, curvature) placed on each drawn track count that same profile as many times as OSM has
    tracks. A parallel track is a segment of another way, of the same line, nearly parallel (|cos| > 0.9),
    whose perpendicular drawn from the middle of the segment falls inside it, between `deviation_min` and `radius` metres.
    Lateral offsets less than `deviation_cluster` apart count as a single track. Capped at 4.
    """
    xy = nd[["x", "y"]].to_numpy(dtype=float)
    a, b = xy[seg.i.values], xy[seg.j.values]
    mid = (a + b) / 2
    lon = np.maximum(np.hypot(*(b - a).T), 1e-9)
    d = (b - a) / lon[:, None]
    lines = shapely.linestrings(np.stack([a, b], 1))
    p, q = shapely.STRtree(lines).query(shapely.points(mid), predicate="dwithin", distance=radius)
    fid = seg.fid.to_numpy(dtype=object)
    m = (p != q) & (fid[p] != fid[q])
    p, q = p[m], q[m]
    mult = np.ones(len(seg), dtype=int)
    if not len(p):
        return mult
    by = np.abs((d[p] * d[q]).sum(1)) > 0.9
    lg = [set(str(s).split(";")) for s in seg.line.values]
    same = np.array([bool(lg[x] & lg[y]) for x, y in zip(p, q)])
    t = ((mid[p] - a[q]) * (b[q] - a[q])).sum(1) / np.maximum(((b[q] - a[q]) ** 2).sum(1), 1e-9)
    proj = a[q] + t[:, None] * (b[q] - a[q])
    v = proj - mid[p]
    dl = np.hypot(*v.T)
    elevation = np.sign(d[p, 0] * v[:, 1] - d[p, 1] * v[:, 0])
    ok = by & same & (t > 0) & (t < 1) & (dl > deviation_min) & (dl < radius)
    if not ok.any():
        return mult

    def cluster(x):
        x = np.sort(np.asarray(x, float))
        return 1 + int((np.diff(x) > deviation_cluster).sum())
    n_by = pd.DataFrame({"p": p[ok], "o": (elevation * dl)[ok]}).groupby("p").o.agg(cluster)
    mult[n_by.index.values] += n_by.values.astype(int)
    return np.minimum(mult, 4)


def system(nd, seg, zn, stl, idx, cross, water, anc, no=None, s_curvature=None, f_apriori=None, multiplicity=False,
            deviations=None, link_tracks=True, bounds=None):
    """`f_apriori`: factor on the standard deviations of the inferred terms « a_priori » and « profondeur_lente » (D-024;
    None = current setting, unchanged). The written uncertainty of the supports is never touched.
    `multiplicity`: the soft terms of a track drawn next to another of the same line are widened by
    sqrt(number of tracks) (`multiplicity_tracks`); False = current setting.
    `deviations`: equations of written offsets between two lines (`equations_deviations`), added to the supports without touching them;
    None or empty = no term added (system identical to the bit). Station `no` removed (cross-validation):
    an offset stays (independent information), unless it comes from a document that is also the source of a support
    removed from this station.
    `link_tracks`: the groups of main tracks of the same line in a station (separated by an OSM `layer`)
    are tied to the same altitude, unless there is a written exception (voies_station.TRACKS_SUPERPOSED); False = old
    behaviour (the support holds only the group of `k0`). The tie stays when the station is removed.
    `bounds`: written soft bounds (`bounds_documents`, trial); None or empty = no term. Station `no` removed:
    its bounds are removed with its supports."""
    s_curvature = S_CURVATURE if s_curvature is None else s_curvature
    n = len(nd)
    lay_node = layer_by_node(seg, n)
    S_ = System(n)
    ground = nd.ground.values
    cl = zn.category.values
    # 1. prior: the deviation between the real depth and the typical depth is a correlated process along
    #    the line (Ornstein-Uhlenbeck: standard deviation s_naif, correlation length L_CORR). It translates into
    #    a weak pull at each node and a « depth varies slowly » term on each segment.
    w = np.maximum(zn.poids_m.values, 1.0)
    gate = zn["gate"].to_numpy(dtype=bool) if "gate" in zn else np.zeros(n, bool)
    direct = np.isin(cl, ["surface", "covered"]) & ~gate    # ground observed directly by the DEM
    s_node = np.where(direct, 2.0 * zn.s_naive.values, zn.s_naive.values * np.sqrt(2 * L_CORR / w))
    if multiplicity:
        key = ("multiplicity", hashlib.sha256(np.ascontiguousarray(seg[["i", "j"]].to_numpy(dtype=np.int64)).tobytes()
                                              + np.ascontiguousarray(nd[["x", "y"]].to_numpy(dtype=float)).tobytes()
                                              + "|".join(map(str, seg.line.values)).encode()
                                              + "|".join(map(str, seg.fid.values)).encode()).hexdigest())
        if key not in _MEMO:
            _MEMO[key] = multiplicity_tracks(nd, seg).astype(float)
        m_seg = _MEMO[key]
        m_nd = np.ones(n)
        np.maximum.at(m_nd, seg.i.values, m_seg); np.maximum.at(m_nd, seg.j.values, m_seg)
        s_node = s_node * np.sqrt(m_nd)
    if f_apriori is not None:
        s_node = s_node * float(f_apriori)
    S_.value(np.arange(n), zn.z_naive.values, s_node, "a_priori")
    zi, zj = zn.z_naive.values[seg.i.values], zn.z_naive.values[seg.j.values]
    s_seg = np.minimum(zn.s_naive.values[seg.i.values], zn.s_naive.values[seg.j.values])
    jump = np.abs((ground[seg.j.values] - zj) - (ground[seg.i.values] - zi))     # change of typical depth
    s_inc = np.maximum(s_seg * np.sqrt(2 * seg.length.values / L_CORR), 0.05) + jump
    if multiplicity:
        s_inc = s_inc * np.sqrt(m_seg)
    if f_apriori is not None:
        s_inc = s_inc * float(f_apriori)
    S_.difference(seg.i.values, seg.j.values, zj - zi, s_inc, "profondeur_lente")
    # 2. slope continuity
    deg = np.bincount(np.concatenate([seg.i.values, seg.j.values]), minlength=n)
    vois = {}
    for i, j, L in zip(seg.i.values, seg.j.values, seg.length.values):
        if deg[i] == 2:
            vois.setdefault(i, []).append((j, L))
        if deg[j] == 2:
            vois.setdefault(j, []).append((i, L))
    sorting = [(v[0][0], k, v[1][0], v[0][1], v[1][1]) for k, v in vois.items() if len(v) == 2]
    if sorting:
        t = np.array(sorting)
        s_c = s_curvature * np.sqrt(m_nd[t[:, 1].astype(int)]) if multiplicity else s_curvature
        S_.curvature(t[:, 0].astype(int), t[:, 1].astype(int), t[:, 2].astype(int), np.maximum(t[:, 3], 1.0), np.maximum(t[:, 4], 1.0), s_c)
    # 3. stations horizontales
    for r in stl.itertuples():
        for ks in groups_station(r, idx, lay_node, cl):
            if len(ks) > 1:
                S_.difference(np.full(len(ks) - 1, ks[0]), ks[1:], 0.0, 0.003, "quai_horizontal")
    # 3 bis. two directions of the same line in a station: same altitude, except written stacked tracks
    if link_tracks:
        li = links_tracks(nd, seg, zn, stl, idx)
        if len(li):
            S_.difference(li.k0.values, li.k.values, 0.0, SIGMA_TIE, "voies_meme_ligne")
    # 4. ancrages
    for r in anc.itertuples():
        if no is not None and r.station_id == no:      # validation: the whole station is removed
            continue
        S_.value([r.k0], [r.z], [r.sigma], "anchor")
    # 4 bis. written offsets between two lines of the same figure (soft constraint, in addition to the supports)
    if deviations:
        excluded = set()
        if no is not None and "source_id" in anc:
            for src in anc.loc[anc.station_id == no, "source_id"]:
                excluded |= set(str(src).split(";"))
        excluded.discard("")
        for q in deviations:
            if no is not None and q["sources"] & excluded:
                continue
            S_.combination(q["idx"], q["coef"], q["d"], q["sigma"], "ecart_lignes")
    # 4 ter. written soft bounds (ranges from booklets, « plus de X m », excavation bottom): nothing inside
    if bounds is not None and len(bounds):
        b = bounds if no is None else bounds[bounds.station_id != no]
        if len(b):
            S_.soft_bound(b.k0.values, b.zmin.values, b.zmax.values, b.sigma.values, "borne_document")
    # 5. inequalities
    pm = seg.line.apply(lambda s: max(slope_max(l) for l in s.split(";"))).values
    S_.slope_max(seg.i.values, seg.j.values, seg.length.values, pm)
    mode = zn["mode"].values
    is_c = zn.line_dom.fillna("").astype(str).str.contains("RER C").to_numpy(dtype=bool)
    couv = np.where(mode == "metro", COUV_MIN["metro"], COUV_MIN["rer"])
    couv = np.where(is_c, COUV_MIN["RER C"], couv)
    # Bounds relative to the ground. The 10 m DEM is noisy near tunnel portals and abutments (embankment,
    # hillside): the bound of a tunnel node is the high point of the ground within +/- 40 m along the track, that of a
    # viaduct node the low point within +/- 60 m. Near a tunnel portal the required cover increases
    # gradually (25 mm per metre from 10 m), more slowly than the maximum gradient of a ramp.
    g = csr_matrix((seg.length.values, (seg.i.values, seg.j.values)), shape=(n, n))
    if "ground" not in _MEMO:
        _MEMO["ground"] = neighborhood_ground(nd, seg, cl)
    ground_top, ground_bottom = _MEMO["ground"]
    heads = np.where(cl != "underground")[0]
    of_head = dijkstra(g, directed=False, indices=heads, min_only=True, limit=250.0) if len(heads) else np.full(n, np.inf)
    couv = np.minimum(couv, np.maximum(0.0, (of_head - 10.0) * 0.025))
    k = np.where(cl == "underground")[0]
    S_.max_z(k, ground_top[k] - couv[k], "sous_le_sol")
    k = np.where(cl == "trench")[0]
    S_.max_z(k, ground_top[k] + 0.5, "tranchee_sous_le_sol")
    k = np.where(cl == "elevated")[0]
    S_.min_z(k, ground_bottom[k], "aerien_au_dessus_du_sol")
    k = np.where(gate & (cl != "elevated"))[0]               # carried track: above ground, unknown height
    if len(k):
        S_.min_z(k, ground_bottom[k], "porte_au_dessus_du_sol")
    if len(water):
        S_.max_z(water.k.values, water.ceiling.values, "sous_l_eau")
    be = bounds_stairs(stl, idx, cl)
    if len(be):
        S_.max_z(be.k0.values, be.zmax.values, "escaliers_borne")
    if no is not None and "lifted_above" in cross:
        # lifted `layer` order (--lift-orders): it comes back if the removed station was the only one cited on one side
        from pipeline.inference.crossing_orders import restore
        cross = restore(cross, no)
    if no is not None and "suspended" in cross:
        # suspended written order (--suspend-orders): it comes back if the removed station was the only one cited on one side
        from pipeline.inference.crossing_orders import suspended_restore
        cross = suspended_restore(cross, no)
    if no is not None and "guard_type" in cross:
        # removed station: a clearance reduced by an offset from the same document as one of its supports reverts to the typical clearance
        excl = set()
        if "source_id" in anc:
            for src in anc.loc[anc.station_id == no, "source_id"]:
                excl |= set(str(src).split(";"))
        excl.discard("")
        m = cross.guard_sources.fillna("").apply(lambda t: bool(set(str(t).split(";")) & excl)).values
        if m.any():
            cross = cross.copy()
            cross.loc[m, "guard"] = cross.loc[m, "guard_type"]
    c = _with_guard(cross)
    if no is not None and "order_stations" in c and len(c):
        # removed station: the orders it had reversed return to the OSM order (no leak)
        m = c.order_stations.apply(lambda t: no in t.split(";")).values
        if m.any():
            c = c.copy()
            c.loc[m, "above"] = c.loc[m, "above_osm"]
    if len(c):
        top = np.where(c.above == "p", c.p, c.q); bottom = np.where(c.above == "p", c.q, c.p)
        th = np.where(c.above == "p", c.tp, c.tq); tb = np.where(c.above == "p", c.tq, c.tp)
        si, sj = seg.i.values, seg.j.values
        idxs = np.stack([si[bottom], sj[bottom], si[top], sj[top]], 1)
        coef = np.stack([1 - tb, tb, -(1 - th), -th], 1)       # z_bottom - z_top <= -clearance
        S_.inequality(idxs, coef, -c.guard.values, "crossing")
    return S_


def links_tracks(nd, seg, zn, stl, idx):
    """Ties between the tracks of the same line in a station (voies_station.liaisons), on the model graph."""
    from pipeline.inference.station_tracks import links, main_nodes
    return links(stl, idx, layer_by_node(seg, len(nd)), zn.category.values, main_nodes(seg, len(nd)))


def orders_by_anchors(cross, anc, nd, radius=300.0, margin=3.0):
    """Vertical order of a crossing given by two published depths, when they contradict OSM.

    A published depth (cite, cote_document) prevails over a layer tag (niveau_converti). If the two lines
    of a crossing each have an anchor less than `radius` away and their altitudes differ by more than `margin`
    in the direction opposite to the chosen order, the order is reversed. The original order is kept (`above_osm`) with
    the stations involved (`order_stations`): the cross-validation restores it when it removes these stations.
    """
    cross["above_osm"] = cross.above
    cross["order_stations"] = ""
    if not len(anc):
        return cross
    ax, ay = nd.x.values[anc.k0.values], nd.y.values[anc.k0.values]
    n = 0
    for k, r in cross.iterrows():
        if r.above not in ("p", "q"):
            continue
        d = np.hypot(ax - r.x, ay - r.y)
        choice = {}
        for elevation in ("p", "q"):
            ln = set(str(r["line_" + elevation]).split(";"))
            m = np.array([l in ln for l in anc.line.values]) & (d < radius)
            if m.any():
                choice[elevation] = anc.iloc[np.where(m)[0][np.argmin(d[m])]]
        if len(choice) < 2 or choice["p"].k0 == choice["q"].k0:
            continue
        deviation = choice["p"].z - choice["q"].z
        if abs(deviation) > margin and ("p" if deviation > 0 else "q") != r.above:
            cross.loc[k, "above"] = "p" if deviation > 0 else "q"
            cross.loc[k, "order_source"] = "anchors"
            cross.loc[k, "order_stations"] = ";".join(sorted({choice["p"].station_id, choice["q"].station_id}))
            n += 1
    print(f"vertical orders reversed by two published depths: {n}", flush=True)
    return cross


def solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc, tol=0.05, s_curvature=None, f_apriori=None, multiplicity=False,
                           deviations=None, link_tracks=True, bounds=None):
    """Solves; the vertical orders that cannot be kept are removed and listed.

    Maximum slopes, ground, water: hard constraints. Crossings: elastic (exact penalty). The vertical
    orders come from OSM layer tags, which in places contradict each other or contradict the maximum
    slopes and the passages under water. A crossing whose slack stays positive is untenable: it becomes
    « indéterminé » (no clearance imposed or checked any more) and it is listed in reports/crossings_removed.csv.
    """
    withdrawals = []
    for pass_ in range(4):
        S_ = system(nd, seg, zn, stl, idx, cross, water, anc, s_curvature=s_curvature, f_apriori=f_apriori,
                     multiplicity=multiplicity, deviations=deviations, link_tracks=link_tracks, bounds=bounds)
        z, info = S_.solve(penalty=PENALTY)
        c = _with_guard(cross)
        e_cross = info["deviations"]
        assert len(c) == len(e_cross)
        # a written order (source « texte ») is never removed: it stays elastic and is reported separately
        written = (c.order_source.astype(str) == "text").to_numpy() if "order_source" in c else np.zeros(len(c), bool)
        wrong = c.index[(e_cross > tol) & ~written]
        print(f"  pass {pass_ + 1}: {info['status']}, {info['iterations']} iterations, max hard violation "
              f"{info['violation_max']:.3f} m, untenable crossings {len(wrong)} "
              f"(+ written orders not kept {int(((e_cross > tol) & written).sum())})", flush=True)
        if len(wrong) == 0:
            break
        for k, e in zip(wrong, e_cross[(e_cross > tol) & ~written]):
            r = cross.loc[k]
            withdrawals.append({"crossing": int(k), "x": float(r.x), "y": float(r.y), "line_p": r.line_p, "line_q": r.line_q,
                             "layer_p": r.layer_p, "layer_q": r.layer_q, "order_source": r.order_source,
                             "guard": float(r.guard), "deviation_m": float(e)})
        cross.loc[wrong, "order_source"] = "retire:" + cross.loc[wrong, "order_source"]
        cross.loc[wrong, "above"] = None
    # Final pass with tight convergence: at 1e-5 the solution still moves by more than a metre in places (weakly
    # constrained directions), and the cross-validation restarting from this solution would keep a trace of the removed anchor.
    z, info = S_.solve(penalty=PENALTY, departure=info.get("departure"), eps=EPS_END)
    print(f"  final pass ({EPS_END:g}): {info['status']}, {info['iterations']} iterations, max hard violation "
          f"{info['violation_max']:.3f} m", flush=True)
    c = _with_guard(cross)
    e_cross = info["deviations"]
    non_held = []
    if "order_source" in c and len(c):
        for k, e, src in zip(c.index, e_cross, c.order_source.astype(str)):
            if src == "text" and e > tol:
                r = cross.loc[k]
                non_held.append({"crossing": int(k), "written_order": str(r.get("written_order", "") or ""),
                                  "x": float(r.x), "y": float(r.y), "line_p": r.line_p, "line_q": r.line_q,
                                  "guard": float(r.guard), "deviation_m": float(e)})
    for o in non_held:
        print(f"  !!! WRITTEN ORDER NOT KEPT: crossing {o['crossing']} ({o['line_p']} x {o['line_q']}, "
              f"{o['written_order'] or 'Topologue'}) {o['deviation_m']:.2f} m short of its clearance {o['guard']:.2f} m. "
              f"Kept in the system, not removed: look for the constraint that opposes it.", flush=True)
    info["written_orders_non_held"] = non_held
    return S_, z, info, withdrawals


def text_orders_non_held(non_held):
    """Line of the fit report: written orders kept but not met (empty if there are none)."""
    if not non_held:
        return ""
    return ("- **WRITTEN ORDERS NOT KEPT** (kept in the system, never removed; to be diagnosed): "
            + "; ".join(f"croisement {o['crossing']} {o['line_p']} x {o['line_q']} ({o['written_order'] or 'Topologue'}, "
                        f"x {o['x']:.0f}, y {o['y']:.0f}): separation {o['deviation_m']:.2f} m below the clearance "
                        f"{o['guard']:.2f} m" for o in non_held) + ".\n")


def options(argv):
    """Command line: --no-validation, --curvature X, --output DOSSIER, --anchors DOSSIER, --apriori F,
    --multiplicity, --trial-deviations, --lift-orders, --trial-orders, --suspend-orders."""
    o = {"validation": "--no-validation" not in argv, "s_curvature": None, "exit": None, "anchors": None}
    if "--apriori" in argv:        # factor on the prior standard deviations (D-024); missing = current setting
        o["f_apriori"] = float(argv[argv.index("--apriori") + 1])
    if "--multiplicity" in argv:   # soft terms counted once per profile, not per drawn track (D-024)
        o["multiplicity"] = True
    if "--no-multiplicity" in argv:   # old setting (once per drawn track), for comparison
        o["multiplicity"] = False
    if "--trial-deviations" in argv:   # explicit trial: offsets between lines of the batch taken without a verdict (nothing is written)
        o["deviations_trial"] = True
    if "--trial-orders" in argv:   # explicit trial: written orders of the ordres_ecrits batch taken without a verdict
        o["orders_trial"] = True
    if "--lift-orders" in argv:   # explicit trial: `layer` orders lifted by the LIFTED_ORDERS table (D-023.5)
        o["lift_orders"] = True
    if "--suspend-orders" in argv:   # explicit trial: written orders suspended by the SUSPENDED_ORDERS table
        o["suspend_orders"] = True
    if "--no-link" in argv:   # attribution run: two directions of the same line in a station not tied (before F)
        o["link_tracks"] = False
    if "--bounds" in argv:         # trial: written soft bounds from a trial folder (appuis_documents)
        o["bounds"] = Path(argv[argv.index("--bounds") + 1])
    if "--no-document-supports" in argv:   # attribution run: without the offsets of the submitted documents (D-032)
        o["no_documents"] = True
    if "--extra-deviations" in argv:     # trial: offsets from a trial folder, in addition to the batches (verdict of the original fact)
        o["extra_deviations"] = Path(argv[argv.index("--extra-deviations") + 1])
    for key, display_name, conv in (("--curvature", "s_curvature", float), ("--output", "exit", Path), ("--anchors", "anchors", Path)):
        if key in argv:
            o[display_name] = conv(argv[argv.index(key) + 1])
    return o


def paths(exit=None):
    """Files written by executer(); all in `exit` for a trial (nothing overwritten in the pipeline)."""
    if exit is None:
        return {"z_rail": MOD / "z_rail.parquet", "crossings": MOD / "crossings.parquet",
                "validation": ROOT / "reports/cross_validation.json", "adjustment": ROOT / "reports/adjustment.md",
                "withdrawals": ROOT / "reports/crossings_removed.csv"}
    d = Path(exit)
    return {"z_rail": d / "z_rail.parquet", "crossings": d / "crossings.parquet", "validation": d / "cross_validation.json",
            "adjustment": d / "adjustment.md", "withdrawals": d / "crossings_removed.csv"}


def sigma_supports_non_tracked(out, anc):
    """Published uncertainty at least equal to the deviation between the model and the support, on the station's nodes.

    An inferred value does not display ± 1,8 m when a verified elevation is 6 m away. The deviation is taken at the support node
    (k0); the reason is appended to the `rule` column. Returns (output, number of station x line pairs affected).
    """
    out = out.copy()
    sig = out.sigma.to_numpy(dtype=float).copy()
    reg = out.rule.to_numpy(dtype=object).copy()
    zz = out.z.to_numpy(dtype=float)
    touched = 0
    for r in anc.itertuples():
        e = abs(float(zz[r.k0]) - float(r.z))
        ks = np.asarray(r.nodes, dtype=int)
        m = sig[ks] < e
        if not m.any():
            continue
        touched += 1
        for k in ks[m]:
            sig[k] = e
            reg[k] = (f"{reg[k]}; uncertainty raised to {e:.2f} m: the model is {e:.2f} m from the support "
                      f"{r.anchor} ({r.z:.2f})")
    out["sigma"] = sig
    out["rule"] = reg
    return out, touched


def settings(argv):
    """Command-line options, completed by the chosen settings (D-024: MULTIPLICITE; D-028: LEVEE,
    SUSPENSION). `--no-lifted` and `--no-suspension` turn off the lifting and the suspension (attribution run)."""
    r = {"multiplicity": MULTIPLICITY, "lift_orders": LIFTED, "suspend_orders": SUSPENSION, "link_tracks": LINK,
         **options(argv)}
    if "--no-lifted" in argv:
        r["lift_orders"] = False
    if "--no-suspension" in argv:
        r["suspend_orders"] = False
    return r


def verdicts_contributions():
    """Verifier verdicts on the facts from the user's contributions (reports/verification/apports_*.json), by
    fact identifier: an offset from a trial folder carries the identifier of the fact it comes from."""
    v = {}
    for f in sorted((ROOT / "reports/verification").glob("contributions_*.json")):
        for r in json.loads(f.read_text()):
            if isinstance(r, dict) and "id" in r:
                v[r["id"]] = r
    return v


def _read_all_deviations(deviations_trial=False, extra_deviations=None, no_documents=False):
    """Offsets of the batches (batch verdicts) + offsets of the submitted documents (D-032, `document_supports`, unless
    `--no-document-supports`) + offsets from a trial folder (`--extra-deviations`, verdict of the original fact).
    An identifier already read is not taken again (a trial folder may repeat the offsets of the documents)."""
    ec = read_deviations(trial=deviations_trial)
    if not no_documents:
        from pipeline.inference.document_supports import deviations_documents
        ec = ec + deviations_documents()
    if extra_deviations is not None:
        ec = ec + read_deviations(file=extra_deviations, verdicts=verdicts_contributions())
    seen, out = set(), []
    for e in ec:
        if e["id"] not in seen:
            seen.add(e["id"])
            out.append(e)
    return out


def text_bounds(resp, non_places):
    if not resp and not non_places:
        return ""
    outside = [r for r in resp if r["depassement_m"] > 0.05]
    detail = "; ".join(f"{r['station']} {r['line']} {r['depassement_m']:.2f} m" for r in outside)
    return (f"- Written soft bounds (trial): {len(resp)}; outside their range by more than 5 cm: {len(outside)}"
            + (f" ({detail})" if outside else "")
            + (f"; not placed: {non_places}" if non_places else "") + ".\n")


def run(validation=True, s_curvature=None, exit=None, anchors=None, f_apriori=None, multiplicity=False,
             deviations_trial=False, lift_orders=False, orders_trial=False, suspend_orders=False, link_tracks=True,
             extra_deviations=None, bounds=None, no_documents=False):
    s_curvature = S_CURVATURE if s_curvature is None else float(s_curvature)
    ch = paths(exit)
    if exit is not None:
        Path(exit).mkdir(parents=True, exist_ok=True)
    nd, seg, tracks, stl, idx = load()
    zn, seg = naive(nd, seg)
    orders_e = read_orders(trial=orders_trial)
    cross = crossings(nd, seg, zn.z_naive.values, orders=orders_e)
    suspended = []
    if suspend_orders:
        # suspended written orders (SUSPENDED_ORDERS table): safeguard computed with the verified supports and offsets
        from pipeline.inference.crossing_orders import suspend_orders as _suspend
        anc0 = anchors_rail(stl, idx, folder=anchors)
        ec0 = _read_all_deviations(deviations_trial, extra_deviations, no_documents)
        eqs0, _ = equations_deviations(ec0, nd, seg, stl, idx, cross)
        cross, orders_e, suspended = _suspend(
            cross, orders_e, nd, seg, anc0, lambda o: crossings(nd, seg, zn.z_naive.values, orders=o),
            deviations=ec0, eqs=eqs0)
        print(f"suspended written orders (ORDRES_SUSPENDUS table): {[(s_['order'], round(s_['n_computed_sigma'], 2)) for s_ in suspended]}",
              flush=True)
    cross.to_parquet(ch["crossings"])
    water = nodes_under_water(nd, seg)
    anc = anchors_rail(stl, idx, folder=anchors)
    cross = orders_by_anchors(cross, anc, nd)
    lifted = []
    if lift_orders:
        from pipeline.inference.crossing_orders import lift_orders as _lift
        cross, lifted = _lift(cross)
        print(f"lifted `layer` orders (ORDRES_LEVES table): {len(lifted)} crossings "
              f"{sorted({l['key'] for l in lifted})}", flush=True)
    ec = _read_all_deviations(deviations_trial, extra_deviations, no_documents)
    cross, guards_red = guards_by_deviations(cross, ec, stl)      # D-023.6: verified offsets only
    if guards_red:
        print(f"crossing clearances reduced by a verified written offset: {len(guards_red)} "
              f"{sorted({r_['deviation'] for r_ in guards_red})}", flush=True)
    eqs, non_places = equations_deviations(ec, nd, seg, stl, idx, cross)
    if ec:
        print(f"offsets between lines kept: {len(ec)} ({'essai explicite' if deviations_trial else 'verdicts'}), "
              f"equations {len(eqs)}, not placed {non_places}", flush=True)
    print(f"nodes {len(nd)}, segments {len(seg)}, crossings {len(cross)} "
          f"(order: {cross.order_source.value_counts().to_dict()}), nodes under water {len(water)}, anchors {len(anc)}", flush=True)
    print(f"curvature {s_curvature:g}; multiplicity {multiplicity}; carried tracks (layer >= 1 without bridge): {int(zn.gate.sum())} nodes", flush=True)
    bdf, b_non = (bounds_documents(read_bounds(bounds), stl, idx) if bounds is not None else (None, []))
    if bdf is not None:
        print(f"written soft bounds (trial): {len(bdf)} placed, not placed {b_non}", flush=True)
    S_, z, info, withdrawals = solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc, s_curvature=s_curvature,
                                                   f_apriori=f_apriori, multiplicity=multiplicity, deviations=eqs or None,
                                                   link_tracks=link_tracks, bounds=bdf)
    cross.to_parquet(ch["crossings"])
    pd.DataFrame(withdrawals).to_csv(ch["withdrawals"], index=False)
    print(f"vertical orders removed: {len(withdrawals)}", flush=True)
    viol = info["violations"]
    tags = np.array(S_._itag, dtype=object)
    summary = {}
    for t in np.unique(tags):
        m = tags == t
        summary[t] = (int(m.sum()), int((viol[m] > 0.05).sum()), float(viol[m].max()))
        print(f"  {t}: {summary[t][0]} inequalities, {summary[t][1]} violated by more than 5 cm, max {summary[t][2]:.3f}", flush=True)
    var = variances(info["N_libre"], n_probes=160)
    sigma = np.sqrt(np.maximum(var, 0.25))

    # method of each altitude
    n = len(nd)
    g = csr_matrix((seg.length.values, (seg.i.values, seg.j.values)), shape=(n, n))
    method = zn.naive_method.values.copy()
    rule_ = zn.naive_rule.values.copy()
    # object dtype: a fixed-width string array would truncate source identifiers to 12 characters
    source = np.where(method == "cited", "ign_rge_alti", "").astype(object)
    anchor = np.full(n, "", dtype=object)
    cl = zn.category.values
    if len(anc):
        k0 = anc.k0.values
        dist = dijkstra(g, directed=False, indices=k0, min_only=True, limit=1500.0)
        close = np.isfinite(dist) & np.isin(cl, ["underground", "transition", "trench", "elevated", "covered"])
        method[close] = "interpolated"
        rule_[close] = "interpolated between anchors under constraints (slopes, crossings, horizontal platforms)"
        for r in anc.itertuples():
            ks = np.array(r.nodes)
            method[ks] = r.method; source[ks] = r.source_id; anchor[ks] = r.anchor
            rule_[ks] = ("altitude measured on a scaled long profile (no written elevation), referred to the rail"
                          if r.method == "floor_level_converted" else "published depth anchor, referred to the rail")
    out = zn.assign(z=z, sigma=sigma, method=method, rule=rule_, source_id=source, anchor=anchor,
                    ground=nd.ground.values, x=nd.x.values, y=nd.y.values)

    hash = hashlib.sha256(json.dumps([[str(a), str(l), round(float(v), 3), round(float(sg), 3)] for a, l, v, sg in
                                           zip(anc.station_id, anc.line, anc.z, anc.sigma)]).encode()).hexdigest()[:16]
    report = {"n_anchors": int(len(anc)), "hash_anchors": hash, "s_curvature": s_curvature}
    li_tracks = links_tracks(nd, seg, zn, stl, idx)
    if link_tracks:
        report["linked_tracks"] = int(li_tracks[["station_id", "line"]].drop_duplicates().shape[0])
    if f_apriori is not None:
        report["f_apriori"] = float(f_apriori)
    if multiplicity:
        report["multiplicity"] = True
    if ec:
        report["n_deviations"] = len(ec)
        report["deviations_trial"] = bool(deviations_trial)
        report["deviations_non_places"] = non_places
        report["deviations"] = respect_deviations(eqs, z)
    if bdf is not None:
        report["n_bornes"] = int(len(bdf))
        report["bounds"] = respect_bounds(bdf, z)
        report["bornes_non_placees"] = b_non
    if guards_red:
        report["reduced_guards"] = [{k_: r_[k_] for k_ in ("crossing", "deviation", "guard_type", "guard")}
                                      for r_ in guards_red]
    if orders_e:
        report["written_orders"] = sorted(o["id"] for o in orders_e)
        report["orders_trial"] = bool(orders_trial)
    if suspended:
        report["suspended_orders"] = [{k_: s_[k_] for k_ in ("order", "crossings", "n_computed_sigma", "rationale",
                                                              "decision")} for s_ in suspended]
    if lifted:
        report["lifted_orders"] = sorted({l["key"] for l in lifted})
        report["n_lifted_crossings"] = len(lifted)
    if ec:
        for r_ in report["deviations"]:
            print(f"  offset {r_['id']}: written {r_['written']:.2f}, model {r_['model']:.2f}, "
                  f"{r_['deviation_in_sigma']:+.2f} sigma", flush=True)
    fv = ch["validation"]
    if not validation and fv.exists():
        # without validation: the previous validation is reused if it covers the same anchors (same fingerprint,
        # or same count for a report from before the fingerprint); otherwise the report is emptied, so that nothing stale is shown
        old = json.loads(fv.read_text())
        if "median_error_fitted" in old and old.get("hash_anchors", hash) == hash \
                and old.get("n_anchors") == len(anc) and old.get("s_curvature", 0.006) == s_curvature \
                and old.get("f_apriori") == report.get("f_apriori") \
                and old.get("multiplicity") == report.get("multiplicity") \
                and old.get("n_deviations", 0) == report.get("n_deviations", 0) \
                and old.get("deviations_trial") == report.get("deviations_trial") \
                and old.get("lifted_orders") == report.get("lifted_orders") \
                and old.get("suspended_orders") == report.get("suspended_orders") \
                and old.get("written_orders") == report.get("written_orders") \
                and old.get("reduced_guards") == report.get("reduced_guards") \
                and old.get("linked_tracks") == report.get("linked_tracks"):
            report = {**old, **{k: report[k] for k in ("deviations", "deviations_non_places") if k in report},
                       "hash_anchors": hash, "s_curvature": s_curvature}
            f = float(old.get("factor_sigma", 1.0))
            out.loc[(out.anchor == "") & (out.category != "surface"), "sigma"] *= f
            print(f"cross-validation reused from the previous run (same anchors), sigma factor {f:.2f}")
    if validation and len(anc) >= 3:
        # cross-validation: remove all the anchors of a station, refit, compare with the published value
        err_a, err_n, zsc = np.zeros(len(anc)), np.zeros(len(anc)), np.zeros(len(anc))
        val_bounds = []

        def _note_bounds(sta, z2):
            if bdf is not None and len(bdf):
                for r_ in respect_bounds(bdf[bdf.station_id == sta], z2):
                    val_bounds.append({"station": r_["station"], "line": r_["line"], "id": r_["id"],
                                       "zmin": r_["zmin"], "zmax": r_["zmax"], "modele_sans": r_["model"],
                                       "depassement_sans_m": r_["depassement_m"]})
        for sta, grp in anc.groupby("station_id", sort=False):
            S2 = system(nd, seg, zn, stl, idx, cross, water, anc, no=sta, s_curvature=s_curvature, f_apriori=f_apriori,
                         multiplicity=multiplicity, deviations=eqs or None, link_tracks=link_tracks, bounds=bdf)
            z2, info2 = S2.solve(penalty=PENALTY, departure=info.get("departure"), eps=EPS_END)
            _note_bounds(sta, z2)
            var2 = variances(info2["N_libre"], indices=grp.k0.values)
            for pos, r, v2 in zip(anc.index.get_indexer(grp.index), grp.itertuples(), np.atleast_1d(var2)):
                err_a[pos] = z2[r.k0] - r.z; err_n[pos] = zn.z_naive.values[r.k0] - r.z
                zsc[pos] = (z2[r.k0] - r.z) / np.hypot(np.sqrt(max(v2, 0.0)), r.sigma)
                print(f"  validation {r.station_id} {r.line}: naive {err_n[pos]:+.1f} m, fitted {err_a[pos]:+.1f} m "
                      f"({info2['status']}, {info2.get('iterations')} it.)", flush=True)
        if bdf is not None and len(bdf):
            # bounds of stations without a support: with the station (its bound) removed, is the model within the range?
            for sta in [s_ for s_ in dict.fromkeys(bdf.station_id) if s_ not in set(anc.station_id)]:
                S2 = system(nd, seg, zn, stl, idx, cross, water, anc, no=sta, s_curvature=s_curvature,
                             f_apriori=f_apriori, multiplicity=multiplicity, deviations=eqs or None, link_tracks=link_tracks,
                             bounds=bdf)
                z2, info2 = S2.solve(penalty=PENALTY, departure=info.get("departure"), eps=EPS_END)
                _note_bounds(sta, z2)
                print(f"  validation borne {sta} : {[round(v_['depassement_sans_m'], 2) for v_ in val_bounds if v_['station'] == sta]}"
                      f" ({info2['status']})", flush=True)
            report["validation_bornes"] = val_bounds
        err_a, err_n = np.array(err_a), np.array(err_n)
        report.update({
            "median_error_naive": float(np.median(np.abs(err_n))), "median_error_fitted": float(np.median(np.abs(err_a))),
            "mean_error_naive": float(np.mean(np.abs(err_n))), "mean_error_fitted": float(np.mean(np.abs(err_a))),
            "naive_bias": float(np.mean(err_n)), "fitted_bias": float(np.mean(err_a)),
            "deviation_type_score_z": float(np.std(zsc)),
            "method": "one station removed at a time (all its anchors), full refit, deviation from the published value",
            "detail": [{"station": s, "line": l, "naive": float(a), "fitted": float(b)}
                       for s, l, a, b in zip(anc.station_id, anc.line, err_n, err_a)]})
        # honest calibration: if the observed deviations exceed the stated uncertainty, it is widened
        f = max(1.0, float(np.sqrt(np.mean(np.square(zsc)))))
        report["factor_sigma"] = f
        no_anc = out.anchor == ""
        out.loc[no_anc & (out.category != "surface"), "sigma"] *= f
    out, n_c = sigma_supports_non_tracked(out, anc)
    report["stations_sigma_gate_to_deviation"] = n_c
    report["withdrawals"] = len(withdrawals)
    report["written_orders_non_held"] = info.get("written_orders_non_held", [])
    report["violation_lasts_max"] = float(info["violation_max"])
    print(f"stations whose uncertainty is raised to the deviation from the support: {n_c}", flush=True)
    out.to_parquet(ch["z_rail"])
    ch["validation"].write_text(json.dumps(report, indent=1, ensure_ascii=False))
    ch["adjustment"].write_text(
        "# Fit of the rail altitudes\n\nProduced by `uv run python -m pipeline.inference.altitudes`.\n\n"
        f"- Nodes: {n}; segments: {len(seg)}; anchors: {len(anc)}.\n"
        f"- Crossings in plan: {len(cross)}; vertical order by {cross.order_source.value_counts().to_dict()}.\n"
        f"- Vertical orders removed as untenable: {len(withdrawals)} (reports/croisements_retires.csv; a written order "
        f"is never removed).\n"
        + text_orders_non_held(info.get("written_orders_non_held", [])) +
        f"- Tunnel nodes under water: {len(water)} ({water.cours.value_counts().to_dict() if len(water) else {}}).\n"
        f"- Solver: {info['status']}; inequalities (count, violated by more than 5 cm, maximum in m): {summary}.\n"
        f"- Methods (share of nodes): {out.method.value_counts(normalize=True).round(3).to_dict()}.\n"
        f"- Soft terms counted once per profile (parallel tracks of the same line, D-024): "
        f"{'yes' if multiplicity else 'no'}.\n"
        f"- Curvature (S_COURBURE): {s_curvature:g}; carried tracks (layer >= 1 without bridge, heuristic method): "
        f"{int(zn.gate.sum())} nodes.\n"
        f"- Stations whose published uncertainty is raised to the deviation between the model and the support: {n_c}.\n"
        + (f"- Written offsets between two lines: {len(ec)} ({'essai explicite, sans verdict' if deviations_trial else 'verdict accord'}); "
           f"compliance (deviation in sigmas): {[(r_['id'], round(r_['deviation_in_sigma'], 2)) for r_ in report['deviations']]}.\n" if ec else "")
        + text_reduced_guards(guards_red)
        + (text_bounds(report.get("bounds", []), b_non) if bdf is not None else "")
        + __import__("pipeline.inference.station_tracks", fromlist=["text_report"]).text_report(li_tracks, active=link_tracks)
        + (__import__("pipeline.inference.crossing_orders", fromlist=["text_report"]).text_report(lifted)
           if lifted else "")
        + (__import__("pipeline.inference.crossing_orders", fromlist=["text_suspensions"]).text_suspensions(suspended)
           if suspended else "")
        + f"- Median uncertainty (underground): {out[out.category=='underground'].sigma.median():.2f} m.\n"
        f"- Cross-validation: {json.dumps({k: v for k, v in report.items() if k != 'detail'}, ensure_ascii=False)}\n")
    print(json.dumps({k: v for k, v in report.items() if k != "detail"}, ensure_ascii=False))
    print(out.method.value_counts().to_dict(), "median underground sigma", round(out[out.category == 'underground'].sigma.median(), 2))
    return out


if __name__ == "__main__":
    run(**settings(sys.argv[1:]))
