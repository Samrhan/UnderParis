"""Proposed in section D of reports/modeler/trials_a_b.md (decision to be made): an OSM node shared by two
different lines that both cross it is not a junction. The graph splits it (one node per line, same coordinates): otherwise the fit imposes on the two lines
the same altitude (Montparnasse M6 x M13, Franklin D. Roosevelt M1 x M9, Marcadet M4 x M12, M8 x M9 on the Grands
Boulevards)."""
from pipeline.inference.rail_graph import split_crossed_nodes


def _w(fid, line, nids, service=None):
    return {"fid": fid, "line": line, "service": service, "nids": list(nids)}


def test_x_crossing_of_two_lines_split():
    ways = [_w("a", "M6", [1, 5, 2]), _w("b", "M13", [3, 5, 4])]
    prochain = [-100]
    journal = split_crossed_nodes(ways, prochain)
    # « M13 » precedes « M6 » in alphabetical order: M13 keeps the identifier, M6 receives a new node
    assert ways[1]["nids"] == [3, 5, 4]
    assert ways[0]["nids"] == [1, -100, 2]
    assert prochain == [-101]
    assert len(journal) == 1 and journal[0]["node"] == 5 and journal[0]["new"] == -100
    assert journal[0]["line"] == "M13" and journal[0]["ligne_nouveau"] == "M6"


def test_crossed_by_two_ways_of_the_same_line():
    # line M9 is cut into two ways at the shared node: it still crosses it
    ways = [_w("a", "M8", [1, 5, 2]), _w("b1", "M9", [3, 5]), _w("b2", "M9", [5, 4])]
    prochain = [-7]
    split_crossed_nodes(ways, prochain)
    assert ways[1]["nids"] == [3, -7] and ways[2]["nids"] == [-7, 4]
    assert ways[0]["nids"] == [1, 5, 2]


def test_several_shared_nodes_along_an_overlap():
    ways = [_w("a", "M8", [1, 5, 6, 2]), _w("b", "M9", [3, 5, 6, 4])]
    prochain = [-1]
    j = split_crossed_nodes(ways, prochain)
    assert ways[1]["nids"] == [3, -1, -2, 4] and len(j) == 2


def test_junction_of_the_same_line_unchanged():
    ways = [_w("a", "M13", [1, 5, 2]), _w("b", "M13", [3, 5, 4])]
    assert split_crossed_nodes(ways, [-1]) == []
    assert ways[1]["nids"] == [3, 5, 4]


def test_non_disjoint_lines_unchanged():
    # RER B;RER D common trunk crossing RER B alone: a line in common is not a crossing
    ways = [_w("a", "RER B;RER D", [1, 5, 2]), _w("b", "RER B", [3, 5, 4])]
    assert split_crossed_nodes(ways, [-1]) == []


def test_tie_in_unchanged():
    # a line ends at the node (connection, terminus): it is a junction
    ways = [_w("a", "M6", [1, 5, 2]), _w("b", "M13", [3, 5])]
    assert split_crossed_nodes(ways, [-1]) == []


def test_service_track_unchanged():
    ways = [_w("a", "M6", [1, 5, 2]), _w("b", "M13", [3, 5, 4], service="crossover")]
    assert split_crossed_nodes(ways, [-1]) == []


def test_real_network_montparnasse_m13_no_longer_shares_node_with_m6():
    import pandas as pd
    from pipeline.inference.rail_graph import OUT
    tracks = pd.read_parquet(OUT / "rail_tracks.parquet")
    v = tracks.set_index("osm_id")
    m13 = set(v.loc[982027038].nodes)
    for w in (677923104, 677923266):
        assert not (m13 & set(v.loc[w].nodes)), "graph to rebuild: uv run python -m pipeline.inference.rail_graph"


# ---------- crossing in plan on two coincident nodes (after splitting) ----------

def _merged_network(dy_m2=(-100.0, 100.0)):
    """M1 a-b-c (east-west); M2 d-e-f, e coincident with b (same point, other node). dy_m2: y coordinates of d and f
    (north-south = X crossing; (0, 0) with d, f on the axis = parallel stacking)."""
    import numpy as np
    import pandas as pd
    nd = pd.DataFrame({"id": [1, 2, 3, 4, 5, 6],
                       "x": [0.0, 100.0, 200.0, 100.0 if dy_m2[0] else 50.0, 100.0, 100.0 if dy_m2[1] else 150.0],
                       "y": [0.0, 0.0, 0.0, dy_m2[0], 0.0, dy_m2[1]]})
    seg = pd.DataFrame({"i": [0, 1, 3, 4], "j": [1, 2, 4, 5], "length": [100.0, 100.0, 100.0, 100.0],
                        "layer_num": [-1.0, -1.0, -3.0, -3.0], "cl": "underground", "mode": "metro",
                        "fid": ["w1", "w1", "w2", "w2"], "line": ["M1", "M1", "M2", "M2"]})
    if not dy_m2[0]:
        seg["length"] = 50.0
    return nd, seg, np.full(6, 30.0)


def test_crossing_on_merged_nodes_detected(monkeypatch):
    from pipeline.inference import altitudes as A
    monkeypatch.setattr(A, "files_topologist", lambda: [])
    nd, seg, zn = _merged_network()
    c = A.crossings(nd, seg, zn)
    assert len(c) == 1
    r = c.iloc[0]
    assert (r.x, r.y) == (100.0, 0.0) and {r.line_p, r.line_q} == {"M1", "M2"}
    assert (r.line_p if r.above == "p" else r.line_q) == "M1" and r.order_source == "layer_osm"
    assert r.guard == A.GUARD["metro"]
    # the position on each segment does designate the coincident node
    for elevation in "pq":
        s = seg.iloc[int(r[elevation])]
        k = s.i if r["t" + elevation] == 0 else s.j
        assert (nd.x[k], nd.y[k]) == (100.0, 0.0)


def test_parallel_overlap_without_crossing(monkeypatch):
    from pipeline.inference import altitudes as A
    monkeypatch.setattr(A, "files_topologist", lambda: [])
    nd, seg, zn = _merged_network(dy_m2=(0.0, 0.0))
    assert len(A.crossings(nd, seg, zn)) == 0


def test_merged_crossings_appended_at_end_of_table(monkeypatch):
    """The crossings found by « crosses » keep their number (LIFTED_ORDERS tables, reports)."""
    import numpy as np
    import pandas as pd
    from pipeline.inference import altitudes as A
    monkeypatch.setattr(A, "files_topologist", lambda: [])
    nd, seg, zn = _merged_network()
    # a third segment M3 that crosses M1 at (50, 0) in the ordinary sense
    nd = pd.concat([nd, pd.DataFrame({"id": [7, 8], "x": [50.0, 50.0], "y": [-50.0, 50.0]})], ignore_index=True)
    seg = pd.concat([seg, pd.DataFrame({"i": [6], "j": [7], "length": [100.0], "layer_num": [-2.0],
                                        "cl": ["underground"], "mode": ["metro"], "fid": ["w3"], "line": ["M3"]})],
                    ignore_index=True)
    c = A.crossings(nd, seg, np.full(8, 30.0))
    assert len(c) == 2 and (c.iloc[0].x, c.iloc[0].y) == (50.0, 0.0) and (c.iloc[1].x, c.iloc[1].y) == (100.0, 0.0)


def test_real_network_split_nodes_at_end_of_table():
    """The split nodes are added at the end of the table: the order of the others does not move, nor therefore the order of the nodes
    of a platform zone (tree query), nor the support node k0 = first node of the station. Defect found in
    computation U: the Goncourt M11 support had moved from one track to the other."""
    import pandas as pd
    from pipeline.inference.rail_graph import OUT
    nd = pd.read_parquet(OUT / "rail_nodes.parquet")
    # duplicate of a split node: negative identifier (not an OSM node) at the same point as an OSM node
    pos = set(zip(nd.x[nd.id > 0].round(3), nd.y[nd.id > 0].round(3)))
    neg = nd[nd.id < 0]
    double = {i for i, x, y in zip(neg.id, neg.x.round(3), neg.y.round(3)) if (x, y) in pos}
    assert len(double) >= 34
    assert set(nd.id.iloc[-len(double):]) == double
