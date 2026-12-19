"""Rail graph of the network (metro + RER) from the intermediate OSM tables.

Inputs: data/interim/osm/network_tracks.parquet, reseau_noeuds.parquet, reseau_stations.parquet
Outputs (data/interim/model/):
  rail_voies.parquet     one row per retained way (densified 2D geometry, list of nodes)
  rail_noeuds.parquet    one node per vertex (OSM id, or negative for an added vertex)
  rail_segments.parquet  one segment per pair of consecutive vertices
  rail_stations.parquet  one row per station x line, with the nodes of the platform zone
  reports/rail_graph.md log of the choices (lines assigned, components linked or discarded)

Everything that is added (assumed link between two components) carries suppose=True.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

from pipeline.publication import files_topologist
from pipeline import gauges
from pipeline.adapters.terrain import altitude

ROOT = Path(__file__).resolve().parents[2]
OSM = ROOT / "data/interim/osm"
OUT = ROOT / "data/interim/model"
LINES = [f"M{i}" for i in list(range(1, 15)) + ["3bis", "7bis"]] + [f"RER {c}" for c in "ABCDE"]
STEP_MAX = 20.0          # maximum spacing of vertices after densification (m)
TIE_MAX = 40.0         # maximum distance of an assumed link between two components of a line (m)


def norm(display_name: str) -> str:
    s = unicodedata.normalize("NFKD", str(display_name)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s


def class_track(r) -> str:
    """elevated | underground | covered | surface, from the OSM tags."""
    layer = _layer_num(r.layer)
    if r.bridge in ("yes", "viaduct"):
        return "elevated"
    if r.tunnel == "yes":
        return "underground"
    if r.tunnel == "building_passage" or r.covered == "yes":
        return "covered"
    if layer is not None and layer < 0:
        return "underground"      # negative layer without a tunnel tag: treated as underground (missing tag)
    return "surface"


def _layer_num(v):
    """Numeric layer; for « -2;-3 » the deepest value is kept."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    try:
        return min(float(x) for x in str(v).split(";"))
    except ValueError:
        return None


def length_platform(line: str) -> float:
    if line.startswith("RER"):
        return gauges.G("rer_quai_longueur")
    k = f"metro_quai_longueur_{gauges.key_line(line)}"
    return gauges.G(k) if k in gauges.table() else 75.0


def split_crossed_nodes(ways, prochain):
    """OSM node shared by two lines that both pass through it: one node per line (same coordinates).

    OSM sometimes draws a level crossing (Montparnasse M6 x M13) or two stacked tracks (M8 x M9 under the
    Grands Boulevards) with shared nodes. This is not a junction: keeping the node would force the same
    altitude on both lines. Criteria, all required: at least two pairwise disjoint sets of lines; each set passes through
    the node (exactly two incident edges); no service track among them. A connection (a line
    ends at the node), a service track or a shared trunk (« RER B;RER D » and « RER B ») remain junctions.

    `ways`: list of dicts {fid, ligne, service, nids} (nids after densification), modified in place.
    `prochain`: [next free negative identifier], decremented. The set of lines that comes first in alphabetical
    order keeps the OSM identifier. Returns the log [{noeud, ligne, nouveau, ligne_nouveau}].
    """
    inc = {}
    for w_k, w in enumerate(ways):
        nids = w["nids"]
        for pos, nest in enumerate(nids):
            edges = (pos > 0) + (pos < len(nids) - 1)
            inc.setdefault(nest, []).append((w_k, edges))
    journal = []
    for nest in sorted(inc, key=lambda x: (x < 0, abs(x))):
        occ = inc[nest]
        if len({w_k for w_k, _ in occ}) < 2:
            continue
        groups = {}
        for w_k, edges in occ:
            groups.setdefault(str(ways[w_k]["line"]), []).append((w_k, edges))
        if len(groups) < 2:
            continue
        datasets = {g: set(g.split(";")) for g in groups}
        names = sorted(groups)
        if any(datasets[a] & datasets[b] for i, a in enumerate(names) for b in names[i + 1:]):
            continue
        if any(sum(a for _, a in groups[g]) != 2 for g in names):
            continue
        if any(isinstance(ways[w_k]["service"], str) and ways[w_k]["service"] for w_k, _ in occ):
            continue
        for g in names[1:]:
            new = prochain[0]; prochain[0] -= 1
            for w_k, _ in groups[g]:
                ways[w_k]["nids"] = [new if x == nest else x for x in ways[w_k]["nids"]]
            journal.append({"node": int(nest), "line": names[0], "new": int(new), "ligne_nouveau": g})
    return journal


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    journal: list[str] = []
    v = gpd.read_parquet(OSM / "network_tracks.parquet")
    n0 = len(v)
    v["line"] = v.lines.fillna(v.neighboring_lines).fillna(v.line_tag)
    v["line_method"] = np.where(v.lines.notna(), v.line_source.fillna("relation"),
                                  np.where(v.neighboring_lines.notna(), "neighboring_ambiguous", "tag_of_track"))
    other = v.other_lines.notna() & v.lines.isna()
    outside = ~v.line.fillna("").apply(lambda s: any(l in LINES for l in s.split(";")))
    journal.append(f"- Input OSM ways: {n0}. Discarded: {int((other | outside).sum())} "
                   f"(other network {int(other.sum())}, without a line in the perimeter {int((outside & ~other).sum())}: "
                   "Orlyval, lines 15 to 18, track bundles without neighbours).")
    v = v[~(other | outside)].copy()
    v["line"] = v.line.apply(lambda s: ";".join(l for l in s.split(";") if l in LINES))
    v["fid"] = "osm:way:" + v.osm_id.astype(str) + np.where(v.part > 0, ":" + v.part.astype(str), "")
    assert v.fid.is_unique
    v["category"] = [class_track(r) for r in v.itertuples()]
    v["layer_num"] = [_layer_num(x) for x in v.layer]

    # --- connectivity line by line -------------------------------------------------
    ties = []           # (ligne, u, v, distance)
    coord = {}
    for r in v.itertuples():
        xy = shapely.get_coordinates(r.geometry)
        for nest, p in zip(r.node_ids, xy):
            coord[int(nest)] = p
    for line in LINES:
        for _ in range(20):
            sub = v[v.line.apply(lambda s: line in s.split(";"))]
            g = nx.Graph()
            for r in sub.itertuples():
                ids = [int(i) for i in r.node_ids]
                nx.add_path(g, ids, fid=r.fid)
            for (l, a, b, _d) in ties:
                if l == line:
                    g.add_edge(a, b)
            comps = sorted(nx.connected_components(g), key=len, reverse=True)
            if len(comps) <= 1:
                break
            main = np.array(sorted(comps[0]))
            tree = cKDTree(np.array([coord[i] for i in main]))
            sec = comps[1]
            ids = np.array(sorted(sec))
            tips = [i for i in ids if g.degree[i] == 1]
            xy = np.array([coord[i] for i in ids])
            if tips:   # a link near an end (terminus, reversing sidings) is preferred
                bxy = np.array([coord[i] for i in tips])
                near = cKDTree(bxy).query(xy)[0] < 150
                cand = np.where(near)[0]
            else:
                cand = np.arange(len(ids))
            d, j = tree.query(xy[cand])
            k = int(np.argmin(d))
            fids = {g.edges[e]["fid"] for e in g.subgraph(sec).edges if "fid" in g.edges[e]}
            km = v[v.fid.isin(fids)].geometry.length.sum() / 1000
            if d[k] <= TIE_MAX:
                a, b = int(ids[cand[k]]), int(main[j[k]])
                ties.append((line, a, b, float(d[k])))
                journal.append(f"- {line}: component of {km:.1f} km linked by an ASSUMED crossover "
                               f"of {d[k]:.1f} m (nodes {a} – {b}); OSM maps no connection.")
            else:
                def removed(s):
                    return ";".join(x for x in s.split(";") if x != line)
                v.loc[v.fid.isin(fids), "line"] = v.loc[v.fid.isin(fids), "line"].apply(removed)
                journal.append(f"- {line}: component of {km:.1f} km discarded from the line ({d[k]:.0f} m from the rest; "
                               "isolated by the footprint clipping or a section without a connection).")
        v = v[v.line != ""].copy()

    # --- densification and node / segment tables ---------------------------------
    prochain = [-1]
    nodes = {}
    seg_rows, geoms, lists = [], [], []
    dense = []
    for r in v.itertuples():
        xy = shapely.get_coordinates(r.geometry)
        ids = [int(i) for i in r.node_ids]
        nxy, nids = [xy[0]], [ids[0]]
        for k in range(1, len(ids)):
            L = float(np.hypot(*(xy[k] - xy[k - 1])))
            m = int(np.ceil(L / STEP_MAX))
            for t in range(1, m):
                p = xy[k - 1] + (xy[k] - xy[k - 1]) * t / m
                nest = prochain[0]; prochain[0] -= 1
                nxy.append(p); nids.append(nest)
            nxy.append(xy[k]); nids.append(ids[k])
        dense.append({"fid": r.fid, "line": r.line, "service": r.service, "nids": nids, "nids0": list(nids),
                       "nxy": np.array(nxy)})
    # nodes shared by two lines that cross or are stacked: one node per line (new identifiers
    # allocated after densification: the other identifiers do not move)
    crossed = split_crossed_nodes(dense, prochain)
    if crossed:
        journal.append(f"- OSM nodes shared by two lines that pass through them (crossing or stacking drawn "
                       f"with shared nodes, not a junction): {len(crossed)}, split: "
                       + ", ".join(f"{c['node']} ({c['line']} / {c['ligne_nouveau']} -> {c['new']})" for c in crossed)
                       + ".")
    # the duplicates are placed at the end of the table: the order of the other nodes (hence of the platform zones and of the support node
    # k0, first node of a station) does not depend on the splitting
    end = {}
    for r, dn in zip(v.itertuples(), dense):
        nxy, nids = dn["nxy"], dn["nids"]
        for nid0, nest, p in zip(dn["nids0"], nids, nxy):
            nodes.setdefault(nid0, p)             # order before the splitting
            if nest != nid0:
                end.setdefault(nest, p)
        for k in range(1, len(nids)):
            seg_rows.append((nids[k - 1], nids[k], r.fid, float(np.hypot(*(nxy[k] - nxy[k - 1]))), False))
        geoms.append(shapely.LineString(nxy)); lists.append(nids)
    for nest in sorted(end, reverse=True):
        nodes.setdefault(nest, end[nest])
    v["geometry"] = geoms
    v["nodes"] = lists
    ties_fid = {}
    for (l, a, b, d) in ties:
        ties_fid[f"suppose:lien:{norm(l)}:{a}:{b}"] = (l, a)
        seg_rows.append((a, b, f"suppose:lien:{norm(l)}:{a}:{b}", d, True))
    # crossovers assumed by a Topologist (pilot hub): placed between the nearest existing nodes
    import json
    # search trees on the nodes before the splitting: the order of the answers (platform zones, support node
    # k0 = first node of a station) does not depend on the duplicates, placed at the end of the table
    n_before = len(nodes) - len(end)
    ids_n = np.array(list(nodes)[:n_before]); xy_n = np.array([nodes[i] for i in ids_n])
    tree_n = cKDTree(xy_n)
    for fjs in files_topologist():
        for c in json.loads(fjs.read_text()).get("crossovers_metro", []):
            xy2 = (c.get("assumed") or {}).get("xy_l93")
            if not xy2:
                continue
            (da, ka), (db, kb) = tree_n.query(xy2[0]), tree_n.query(xy2[1])
            if max(da, db) > 2.0 or ka == kb:
                journal.append(f"- Assumed crossover {c['id']} not placed (nodes not found).")
                continue
            a, b = int(ids_n[ka]), int(ids_n[kb])
            fid = f"suppose:communication:{c['id']}"
            ties_fid[fid] = (c["line"], a)
            seg_rows.append((a, b, fid, float(np.hypot(*(xy_n[ka] - xy_n[kb]))), True))
            journal.append(f"- Assumed crossover {c['id']} ({c['line']}) placed between nodes {a} and {b} ({c['source']}).")

    seg = pd.DataFrame(seg_rows, columns=["u", "v", "fid", "length", "assumed"])
    seg = seg[seg.length > 0].reset_index(drop=True)
    attrs = v.set_index("fid")[["line", "category", "layer_num", "service", "railway"]]
    seg = seg.join(attrs, on="fid")
    for fid_, (l, a) in ties_fid.items():   # an assumed link inherits the attributes of the track it extends
        m = seg.fid == fid_
        ref = seg[((seg.u == a) | (seg.v == a)) & ~seg.assumed].iloc[0]
        seg.loc[m, ["line", "category", "layer_num", "railway"]] = [l, ref.category, ref.layer_num, ref.railway]
        seg.loc[m, "service"] = "crossover"

    nd = pd.DataFrame({"id": list(nodes), "x": [p[0] for p in nodes.values()], "y": [p[1] for p in nodes.values()]})
    nd["ground"] = altitude(nd.x.values, nd.y.values)
    deg = pd.concat([seg.u, seg.v]).value_counts()
    nd["degree"] = nd.id.map(deg).fillna(0).astype(int)
    # lines and class at the node (most constraining class among the incident segments)
    ln = pd.concat([seg[["u", "line"]].rename(columns={"u": "id"}), seg[["v", "line"]].rename(columns={"v": "id"})])
    nd["line"] = nd.id.map(ln.groupby("id").line.agg(lambda s: ";".join(sorted({x for l in s for x in l.split(';')}))))
    sp = gpd.read_parquet(OSM / "network_nodes.parquet")
    nd["type_osm"] = nd.id.map(sp.drop_duplicates("osm_id").set_index("osm_id")["type"])
    nd["ref"] = nd.id.map(sp.drop_duplicates("osm_id").set_index("osm_id")["ref"])

    # --- stations: platform zone per station x line -------------------------------
    st = gpd.read_parquet(OSM / "network_stations.parquet")
    st = st[~st.outside_service.fillna(False)].copy()
    tree = cKDTree(nd[["x", "y"]].values[:n_before])
    nd_lines = nd.line.fillna("").str.split(";").values
    ids = nd.id.values
    ways_node = {}
    for u_, v_, f_ in zip(seg.u.values, seg.v.values, seg.fid.values):
        w_ = ":".join(f_.split(":")[:3])
        ways_node.setdefault(int(u_), set()).add(w_); ways_node.setdefault(int(v_), set()).add(w_)
    qo = gpd.read_parquet(OSM / "network_platforms.parquet")
    qo = qo[qo.geometry.notna() & ~qo.geometry.is_empty]
    platforms_geom = qo.geometry.values
    platforms_lines = [set(str(l).split(";")) for l in qo.lines]
    platforms_tree = shapely.STRtree(platforms_geom)
    alias = {}
    for c in crossed:
        alias.setdefault(c["node"], []).append(c["new"])
    pos_id = {int(i): k for k, i in enumerate(nd.id.values)}
    alias_pos = {pos_id[a]: [pos_id[b] for b in bs] for a, bs in alias.items()}

    def zone(cx, cy, r):
        """Nodes within r: answer of the tree (nodes before the splitting), each followed by its duplicates."""
        return [k2 for k in tree.query_ball_point([cx, cy], r) for k2 in [k] + alias_pos.get(k, [])]
    rows = []
    for r in st.itertuples():
        if not isinstance(r.lines, str):
            continue
        for line in r.lines.split(";"):
            if line not in LINES:
                continue
            R = length_platform(line) / 2 + 5
            # reference point: centroid of the stop positions of the line if they are on the graph
            sps = [int(i) for i in (r.stop_position_ids if r.stop_position_ids is not None else [])]
            sps += [a for i in sps for a in alias.get(i, [])]      # stop position on a split node
            pts = nd[nd.id.isin(sps) & nd.line.fillna("").apply(lambda s: line in s.split(";"))]
            if len(pts):
                cx, cy, ref = pts.x.mean(), pts.y.mean(), "points_of_stop"
            else:
                cx, cy, ref = r.geometry.x, r.geometry.y, "node_station"
            close = [k for k in zone(cx, cy, R + (0 if ref == "points_of_stop" else 25))
                       if line in nd_lines[k]]
            if not close:
                close = [k for k in zone(cx, cy, 150) if line in nd_lines[k]]
                ref = "track_a_minus_of_150_m"
            # without an OSM platform: only the ways that carry a stop position of the station are « à quai »
            if close and ref == "points_of_stop":
                ways_stop = set().union(*[ways_node.get(int(i), set()) for i in pts.id])
                on = [k for k in close if ways_node.get(int(ids[k]), set()) & ways_stop]
                if len(on) >= 2:
                    close = on
            # if there are OSM platforms in the zone, only the tracks running along them (within 9 m) are
            # « à quai »: neighbouring connections and service tracks are not required to be horizontal
            if close and len(platforms_geom):
                qs = platforms_tree.query(shapely.Point(cx, cy).buffer(R + 30))
                qs = [k for k in qs if line in platforms_lines[k]]
                if qs:
                    uq = shapely.union_all(platforms_geom[qs])
                    d = shapely.distance(shapely.points(nd.x.values[close], nd.y.values[close]), uq)
                    long = [k for k, dd in zip(close, d) if dd <= 9.0]
                    if len(long) >= 2:
                        close, ref = long, ref + "+quais"
            rows.append({"station_id": f"{norm(r.name)}", "display_name": r.name, "line": line, "mode": r.mode,
                         "osm_type": r.osm_type, "osm_id": r.osm_id, "x": cx, "y": cy, "reference": ref,
                         "nodes": [int(ids[k]) for k in close], "wikidata": r.wikidata,
                         "ref_fr_stif": r.ref_fr_stif, "ground": float(altitude(np.array([cx]), np.array([cy]))[0])})
    stl = pd.DataFrame(rows)
    stl["floor_level_unique"] = False
    hubs = []
    for fjs in files_topologist():
        dj = json.loads(fjs.read_text())
        cx, cy = dj["axis_rail_station"]["center_l93"]
        qs = [k for k in platforms_tree.query(shapely.Point(cx, cy).buffer(400)) if any(l.startswith("RER") for l in platforms_lines[k])]
        if not qs:
            continue
        uq = shapely.union_all(platforms_geom[qs])
        for vq in dj["tracks_a_platform"]:
            ways = set(vq["fids"])
            ks = [k for k in range(len(ids)) if ways_node.get(int(ids[k]), set()) & ways]
            d = shapely.distance(shapely.points(nd.x.values[ks], nd.y.values[ks]), uq)
            for k, dd in zip(ks, d):
                if dd <= 9.0:
                    hubs.append({"hub": dj["hub"], "ref_track": vq["ref_track"], "node": int(ids[k])})
    hubs = pd.DataFrame(hubs, columns=["hub", "ref_track", "node"])
    hubs.to_parquet(OUT / "rail_hubs.parquet")
    for hub, dpo in hubs.groupby("hub"):
        m = (stl.station_id == hub) & (stl["mode"] == "rer")
        for k in stl.index[m]:
            stl.at[k, "nodes"] = sorted(set(dpo.node))
        stl.loc[m, "floor_level_unique"] = True
        journal.append(f"- Hub {hub}: {dpo.ref_track.nunique()} named platform tracks ({', '.join(sorted(dpo.ref_track.unique()))}), "
                       f"{len(dpo)} nodes, a single platform level.")
    no = stl[stl.nodes.apply(len) == 0]
    journal.append(f"- Stations x line: {len(stl)}; without a linked track: {len(no)} ({', '.join(no.display_name + ' ' + no.line)}).")
    journal.append(f"- Origin of the platform zone: {stl.reference.value_counts().to_dict()}.")

    v_out = gpd.GeoDataFrame(v[["fid", "osm_id", "line", "line_method", "category", "layer_num", "layer", "level",
                                "service", "usage", "railway", "tunnel", "bridge", "covered", "cutting", "name",
                                "nodes", "tags", "geometry"]], crs=2154)
    v_out.to_parquet(OUT / "rail_tracks.parquet")
    nd.to_parquet(OUT / "rail_nodes.parquet")
    seg.to_parquet(OUT / "rail_segments.parquet")
    stl.to_parquet(OUT / "rail_stations.parquet")

    lines_txt = []
    for line in LINES:
        s = seg[seg.line.fillna("").apply(lambda x: line in x.split(";"))]
        g = nx.from_pandas_edgelist(s, "u", "v")
        lines_txt.append(f"| {line} | {s.length.sum()/1000:.1f} | {nx.number_connected_components(g)} | "
                          f"{(s[s.category=='underground'].length.sum()/max(s.length.sum(),1))*100:.0f} % | "
                          f"{(s[s.category=='elevated'].length.sum()/max(s.length.sum(),1))*100:.0f} % | "
                          f"{int(s.assumed.sum())} | {int((stl.line==line).sum())} |")
    (ROOT / "reports/rail_graph.md").write_text(
        "# Rail graph\n\nProduced by `uv run python -m pipeline.inference.rail_graph`.\n\n"
        f"Nodes: {len(nd)} (of which {int((nd.id<0).sum())} vertices added by densification at {STEP_MAX:.0f} m). "
        f"Segments: {len(seg)}. Ways: {len(v)}.\n\n## Choices\n\n" + "\n".join(journal)
        + "\n\n## By line\n\n| line | km of track | components | underground | elevated | assumed links | stations |\n|---|---|---|---|---|---|---|\n"
        + "\n".join(lines_txt) + "\n")
    print("\n".join(journal))
    print("\n".join(lines_txt))
    return v_out, nd, seg, stl


if __name__ == "__main__":
    build()
