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

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "data/interim/model"
L_CORR = 1500.0     # correlation length of the error of a typical depth (m)
# linear penalty on crossing slacks: strong enough to be exact against the curvature terms
PENALTY = 5000.0
EPS_END = 1e-7          # tolerance of the final pass and of the cross-validation (check: reports/adjustment.md)
S_CURVATURE = 0.006  # ordinary slope change between two consecutive segments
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
    lon = pd.concat([seg[["i", "length", "meth", "rule", "cl", "mode", "line"]].rename(columns={"i": "k"}),
                     seg[["j", "length", "meth", "rule", "cl", "mode", "line"]].rename(columns={"j": "k"})])
    dom = lon.sort_values("length").groupby("k").last()
    for c, c2 in (("meth", "naive_method"), ("rule", "naive_rule"), ("mode", "mode"), ("line", "line_dom")):
        out[c2] = dom[c].reindex(range(n)).values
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


def crossings(nd, seg, z_naive):
    """Plan crossings of two segments without a common node, with the chosen vertical order."""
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


def anchors_rail(stl, idx):
    """Validated anchors -> (station_id, ligne, z_rail, sigma, method, source, nodes)."""
    f = ROOT / "data/interim/anchors.parquet"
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
    fp = ROOT / "data/interim/anchors_points.parquet"
    if fp.exists():
        for r in pd.read_parquet(fp).itertuples():
            if r.node in idx.index:
                k = int(idx[r.node])
                rows.append({"station_id": "point:" + r.datum, "line": r.line, "z": r.z_rail, "sigma": r.sigma,
                             "method": r.method, "source_id": r.source_id, "anchor": r.anchor_id, "nodes": [k], "k0": k})
    return pd.DataFrame(rows)


_MEMO: dict = {}


def bounds_stairs(stl, idx, cl):
    """Bounds taken from OSM stairs: « the platform is at least X m below the street » (reports/stairs.md).

    X = sum of the height differences of fixed staircases with a known number of steps between the surface and the platform, with the
    low step height (0.14 m). The method always underestimates (sections covered by escalator
    not counted): it serves only as a bound. Applied to fully underground stations; since the rail is below
    the platform, the bound holds a fortiori for the rail.
    """
    f = ROOT / "data/interim/stairs/depths.jsonl"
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
        rows.append({"station_id": r.station_id, "line": r.line, "k0": int(ks[0]), "borne_m": float(lo),
                     "zmax": float(r.ground - lo)})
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


def system(nd, seg, zn, stl, idx, cross, water, anc, no=None):
    n = len(nd)
    lay_node = layer_by_node(seg, n)
    S_ = System(n)
    ground = nd.ground.values
    cl = zn.category.values
    # 1. prior: the deviation between the real depth and the typical depth is a correlated process along
    #    the line (Ornstein-Uhlenbeck: standard deviation s_naif, correlation length L_CORR). It translates into
    #    a weak pull at each node and a « depth varies slowly » term on each segment.
    w = np.maximum(zn.poids_m.values, 1.0)
    direct = np.isin(cl, ["surface", "covered"])          # ground observed directly by the DEM
    s_node = np.where(direct, 2.0 * zn.s_naive.values, zn.s_naive.values * np.sqrt(2 * L_CORR / w))
    S_.value(np.arange(n), zn.z_naive.values, s_node, "a_priori")
    zi, zj = zn.z_naive.values[seg.i.values], zn.z_naive.values[seg.j.values]
    s_seg = np.minimum(zn.s_naive.values[seg.i.values], zn.s_naive.values[seg.j.values])
    jump = np.abs((ground[seg.j.values] - zj) - (ground[seg.i.values] - zi))     # change of typical depth
    s_inc = np.maximum(s_seg * np.sqrt(2 * seg.length.values / L_CORR), 0.05) + jump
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
        S_.curvature(t[:, 0].astype(int), t[:, 1].astype(int), t[:, 2].astype(int), np.maximum(t[:, 3], 1.0), np.maximum(t[:, 4], 1.0), S_CURVATURE)
    # 3. stations horizontales
    for r in stl.itertuples():
        for ks in groups_station(r, idx, lay_node, cl):
            if len(ks) > 1:
                S_.difference(np.full(len(ks) - 1, ks[0]), ks[1:], 0.0, 0.003, "quai_horizontal")
    # 4. ancrages
    for r in anc.itertuples():
        if no is not None and r.station_id == no:      # validation: the whole station is removed
            continue
        S_.value([r.k0], [r.z], [r.sigma], "anchor")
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
    if len(water):
        S_.max_z(water.k.values, water.ceiling.values, "sous_l_eau")
    be = bounds_stairs(stl, idx, cl)
    if len(be):
        S_.max_z(be.k0.values, be.zmax.values, "escaliers_borne")
    c = cross[cross.above.notna() & (cross.guard > 0)]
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


def solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc, tol=0.05):
    """Solves; the vertical orders that cannot be kept are removed and listed.

    Maximum slopes, ground, water: hard constraints. Crossings: elastic (exact penalty). The vertical
    orders come from OSM layer tags, which in places contradict each other or contradict the maximum
    slopes and the passages under water. A crossing whose slack stays positive is untenable: it becomes
    « indéterminé » (no clearance imposed or checked any more) and it is listed in reports/crossings_removed.csv.
    """
    withdrawals = []
    for pass_ in range(4):
        S_ = system(nd, seg, zn, stl, idx, cross, water, anc)
        z, info = S_.solve(penalty=PENALTY)
        c = cross[cross.above.notna() & (cross.guard > 0)]
        deviations = info["deviations"]
        assert len(c) == len(deviations)
        wrong = c.index[deviations > tol]
        print(f"  pass {pass_ + 1}: {info['status']}, {info['iterations']} iterations, max hard violation "
              f"{info['violation_max']:.3f} m, croisements intenables {len(wrong)}", flush=True)
        if len(wrong) == 0:
            break
        for k, e in zip(wrong, deviations[deviations > tol]):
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
    return S_, z, info, withdrawals


def run(validation=True):
    nd, seg, tracks, stl, idx = load()
    zn, seg = naive(nd, seg)
    cross = crossings(nd, seg, zn.z_naive.values)
    cross.to_parquet(MOD / "crossings.parquet")
    water = nodes_under_water(nd, seg)
    anc = anchors_rail(stl, idx)
    cross = orders_by_anchors(cross, anc, nd)
    print(f"nodes {len(nd)}, segments {len(seg)}, crossings {len(cross)} "
          f"(order: {cross.order_source.value_counts().to_dict()}), nodes under water {len(water)}, anchors {len(anc)}", flush=True)
    S_, z, info, withdrawals = solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc)
    cross.to_parquet(MOD / "crossings.parquet")
    pd.DataFrame(withdrawals).to_csv(ROOT / "reports/crossings_removed.csv", index=False)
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
    report = {"n_anchors": int(len(anc)), "hash_anchors": hash}
    fv = ROOT / "reports/cross_validation.json"
    if not validation and fv.exists():
        # without validation: the previous validation is reused if it covers the same anchors (same fingerprint,
        # or same count for a report from before the fingerprint); otherwise the report is emptied, so that nothing stale is shown
        old = json.loads(fv.read_text())
        if "median_error_fitted" in old and old.get("hash_anchors", hash) == hash \
                and old.get("n_anchors") == len(anc):
            report = {**old, "hash_anchors": hash}
            f = float(old.get("factor_sigma", 1.0))
            out.loc[(out.anchor == "") & (out.category != "surface"), "sigma"] *= f
            print(f"cross-validation reused from the previous run (same anchors), sigma factor {f:.2f}")
    if validation and len(anc) >= 3:
        # cross-validation: remove all the anchors of a station, refit, compare with the published value
        err_a, err_n, zsc = np.zeros(len(anc)), np.zeros(len(anc)), np.zeros(len(anc))
        for sta, grp in anc.groupby("station_id", sort=False):
            S2 = system(nd, seg, zn, stl, idx, cross, water, anc, no=sta)
            z2, info2 = S2.solve(penalty=PENALTY, departure=info.get("departure"), eps=EPS_END)
            var2 = variances(info2["N_libre"], indices=grp.k0.values)
            for pos, r, v2 in zip(anc.index.get_indexer(grp.index), grp.itertuples(), np.atleast_1d(var2)):
                err_a[pos] = z2[r.k0] - r.z; err_n[pos] = zn.z_naive.values[r.k0] - r.z
                zsc[pos] = (z2[r.k0] - r.z) / np.hypot(np.sqrt(max(v2, 0.0)), r.sigma)
                print(f"  validation {r.station_id} {r.line}: naive {err_n[pos]:+.1f} m, fitted {err_a[pos]:+.1f} m "
                      f"({info2['status']}, {info2.get('iterations')} it.)", flush=True)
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
    out.to_parquet(MOD / "z_rail.parquet")
    (ROOT / "reports/cross_validation.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    (ROOT / "reports/adjustment.md").write_text(
        "# Fit of the rail altitudes\n\nProduced by `uv run python -m pipeline.inference.altitudes`.\n\n"
        f"- Nodes: {n}; segments: {len(seg)}; anchors: {len(anc)}.\n"
        f"- Crossings in plan: {len(cross)}; vertical order by {cross.order_source.value_counts().to_dict()}.\n"
        f"- Vertical orders removed as untenable: {len(withdrawals)} (reports/croisements_retires.csv).\n"
        f"- Tunnel nodes under water: {len(water)} ({water.cours.value_counts().to_dict() if len(water) else {}}).\n"
        f"- Solver: {info['status']}; inequalities (count, violated by more than 5 cm, maximum in m): {summary}.\n"
        f"- Methods (share of nodes): {out.method.value_counts(normalize=True).round(3).to_dict()}.\n"
        f"- Median uncertainty (underground): {out[out.category=='underground'].sigma.median():.2f} m.\n"
        f"- Cross-validation: {json.dumps({k: v for k, v in report.items() if k != 'detail'}, ensure_ascii=False)}\n")
    print(json.dumps({k: v for k, v in report.items() if k != "detail"}, ensure_ascii=False))
    print(out.method.value_counts().to_dict(), "median underground sigma", round(out[out.category == 'underground'].sigma.median(), 2))
    return out


if __name__ == "__main__":
    run(validation="--no-validation" not in sys.argv)
