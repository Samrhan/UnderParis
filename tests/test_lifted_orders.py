"""Crossing orders drawn from OpenStreetMap `layer`, lifted by a versioned table (D-023.5).

A vertical order « A au-dessus de B » drawn from the `layer` tag can be contradicted by verified written elevations.
Rules checked here:
- mechanism inactive by default: without the option, system and solution identical to the bit;
- the order is LIFTED, never reversed: no guard is imposed at the crossing (no inequality);
- only orders drawn from `layer` are lifted; a written order (text, anchors) never is;
- the table cites the facts and the support stations that contradict the order, on each side;
- cross-validation: if the withdrawn station leaves a side without any cited station, the order returns (no leak);
- the fit report says which orders are lifted;
- census: a `layer_osm` crossing contradicted by more than two sigmas by supports on both sides is listed.
"""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import crossing_orders as OC


def _network(order_source="layer_osm"):
    """M1: a-b-c (station s1 at b); M2: d-e-f (station s2 at e); crossing M1 x M2 between a-b and d-e, M2 on top."""
    nd = pd.DataFrame({"id": list("abcdef"), "x": [0.0, 100.0, 200.0, 50.0, 50.0, 50.0],
                       "y": [0.0, 0.0, 0.0, -100.0, 50.0, 150.0], "ground": 40.0})
    nd["smoothed_ground"] = nd.ground
    seg = pd.DataFrame({"i": [0, 1, 3, 4], "j": [1, 2, 4, 5], "length": [100.0, 100.0, 150.0, 100.0],
                        "cl": "underground", "layer_num": np.nan, "level": None,
                        "line": ["M1", "M1", "M2", "M2"], "mode": "metro", "fid": [1, 1, 2, 2]})
    zn, seg = A.naive(nd, seg)
    stl = pd.DataFrame({"station_id": ["s1", "s2"], "line": ["M1", "M2"], "nodes": [["b"], ["e"]],
                        "ground": [40.0, 40.0], "x": [100.0, 50.0], "y": [0.0, 50.0]})
    idx = pd.Series(np.arange(len(nd)), index=nd.id.values)
    cross = pd.DataFrame({"p": [0], "q": [2], "tp": [0.5], "tq": [2 / 3], "x": [50.0], "y": [0.0],
                          "line_p": ["M1"], "line_q": ["M2"], "fid_p": ["osm:way:1"], "fid_q": ["osm:way:2"],
                          "above": ["q"], "guard": [5.75], "order_source": [order_source],
                          "above_osm": ["q"], "order_stations": [""]})
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1", "s2"], "line": ["M1", "M2"], "z": [20.0, 10.0], "sigma": [1.0, 1.0],
                        "k0": [1, 4], "nodes": [[1], [4]], "anchor": ["x1", "x2"], "source_id": ["docX", "docY"]})
    return nd, seg, zn, stl, idx, cross, water, anc


TABLE = {"t_m1_m2": {"lines": ["M1", "M2"], "tracks": [["osm:way:1", "osm:way:2"]],
                     "stations": {"M1": ["s1"], "M2": ["s2"]}, "facts": ["lot:fait_1", "lot:fait_2"],
                     "rationale": "trial"}}


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(6, 40.0), np.full(6, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def _mat(S_):
    A_, b, s = S_._mat()
    return A_.toarray(), b, s, list(S_._tag), list(S_._itag)


def test_inactive_by_default():
    assert inspect.signature(A.run).parameters["lift_orders"].default is False
    assert "lift_orders" not in A.options([])
    assert A.options(["--lift-orders"])["lift_orders"] is True


def test_versioned_table_cites_facts_and_stations():
    assert "rer_a_m14_saint_lazare" in OC.LIFTED_ORDERS
    for key, e in OC.LIFTED_ORDERS.items():
        assert len(e["lines"]) == 2 and e["tracks"] and e["rationale"] and e["decision"]
        assert len(e["facts"]) >= 2
        assert set(e["stations"]) == set(e["lines"]) and all(e["stations"][l] for l in e["lines"])


def test_table_facts_exist():
    from pipeline.inference.line_offsets import read_facts
    facts = read_facts()
    import pandas as pd_
    det = pd_.read_parquet(A.ROOT / "data/interim/anchors_detail.parquet") if (
        A.ROOT / "data/interim/anchors_detail.parquet").exists() else None
    for e in OC.LIFTED_ORDERS.values():
        for f in e["facts"]:
            if f.startswith("appui:"):
                if det is not None:
                    assert f.split(":", 1)[1] in set(det.id.astype(str)), f
            elif f.startswith("ecart:"):
                continue
            else:
                assert f in facts, f


def test_lifted_without_inverting():
    *_, cross, water, anc = _network()
    c, lifted = OC.lift_orders(cross, TABLE)
    assert c.above.isna().all() and c.order_source.iloc[0] == "leve:layer_osm"
    assert c.lifted_above.iloc[0] == "q" and c.lifted_order.iloc[0] == "t_m1_m2"
    assert len(lifted) == 1 and lifted[0]["key"] == "t_m1_m2"
    assert cross.above.iloc[0] == "q"          # the input is not modified


def test_written_order_never_lifted():
    for src in ("text", "anchors", "depth_type", "class_osm"):
        *_, cross, water, anc = _network(src)
        c, lifted = OC.lift_orders(cross, TABLE)
        assert c.above.iloc[0] == "q" and lifted == []


def test_contradictory_osm_order_liftable():
    *_, cross, water, anc = _network("layer_osm_contradictory")
    c, lifted = OC.lift_orders(cross, TABLE)
    assert c.above.isna().all() and len(lifted) == 1


def test_different_tracks_or_lines_not_lifted():
    *_, cross, water, anc = _network()
    other = {"x": {**TABLE["t_m1_m2"], "tracks": [["osm:way:1", "osm:way:9"]]}}
    assert OC.lift_orders(cross, other)[1] == []
    other = {"x": {**TABLE["t_m1_m2"], "lines": ["M1", "M3"], "stations": {"M1": ["s1"], "M3": ["s2"]}}}
    assert OC.lift_orders(cross, other)[1] == []


def test_pair_order_irrelevant():
    *_, cross, water, anc = _network()
    inv = {"x": {**TABLE["t_m1_m2"], "tracks": [["osm:way:2", "osm:way:1"]]}}
    assert len(OC.lift_orders(cross, inv)[1]) == 1


def test_empty_table_identical():
    *_, cross, water, anc = _network()
    c, lifted = OC.lift_orders(cross, {})
    assert lifted == [] and c.equals(cross)


def test_lifted_order_no_guard(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    base = _mat(A.system(nd, seg, zn, stl, idx, cross, water, anc))
    assert base[4].count("crossing") == 1
    c, _ = OC.lift_orders(cross, TABLE)
    m = _mat(A.system(nd, seg, zn, stl, idx, c, water, anc))
    assert m[4].count("crossing") == 0
    assert m[3] == base[3]                      # equations unchanged: only the inequality disappears


def test_system_identical_without_lifting(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    base = _mat(A.system(nd, seg, zn, stl, idx, cross, water, anc))
    c, _ = OC.lift_orders(cross, {})
    m = _mat(A.system(nd, seg, zn, stl, idx, c, water, anc))
    for u, v in zip(base, m):
        assert (np.array_equal(u, v) if isinstance(u, np.ndarray) else u == v)
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    z1, _ = A.system(nd, seg, zn, stl, idx, c, water, anc).solve(penalty=A.PENALTY)
    assert np.array_equal(z0, z1)


def test_cross_validation_restored_if_one_side_empties(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, _ = OC.lift_orders(cross, TABLE)
    # s1 is the only cited station on the M1 side: withdrawing it restores the OSM order
    m = _mat(A.system(nd, seg, zn, stl, idx, c, water, anc, no="s1"))
    assert m[4].count("crossing") == 1
    # a station not cited: the order remains lifted
    m = _mat(A.system(nd, seg, zn, stl, idx, c, water, anc, no="s9"))
    assert m[4].count("crossing") == 0


def test_cross_validation_stays_lifted_if_two_stations():
    *_, cross, water, anc = _network()
    t = {"x": {**TABLE["t_m1_m2"], "stations": {"M1": ["s1", "s3"], "M2": ["s2"]}}}
    c, _ = OC.lift_orders(cross, t)
    assert OC.restore(c, "s1").above.isna().all()
    assert OC.restore(c, "s2").above.iloc[0] == "q"


def test_solve_with_withdrawals_lifted_order(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, _ = OC.lift_orders(cross, TABLE)
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, c, water, anc)
    assert withdrawals == [] and list(S_._itag).count("crossing") == 0


def test_report_states_lifted_orders():
    *_, cross, water, anc = _network()
    c, lifted = OC.lift_orders(cross, TABLE)
    t = OC.text_report(lifted)
    assert "t_m1_m2" in t and "lifted" in t
    assert OC.text_report([]) == ""


def test_contradicted_orders_census():
    """M2 given above M1 by `layer`, but supports: M1 at 20 on both sides, M2 at 5 on both sides."""
    nd = pd.DataFrame({"id": range(6), "x": [-500.0, 0.0, 500.0, 0.0, 0.0, 0.0],
                       "y": [0.0, 0.0, 0.0, -500.0, 0.0, 500.0], "ground": 40.0})
    seg = pd.DataFrame({"i": [0, 1, 3, 4], "j": [1, 2, 4, 5], "length": [500.0] * 4,
                        "line": ["M1", "M1", "M2", "M2"]})
    cross = pd.DataFrame({"p": [0], "q": [2], "tp": [0.99], "tq": [0.99], "x": [0.0], "y": [0.0],
                          "line_p": ["M1"], "line_q": ["M2"], "fid_p": ["w1"], "fid_q": ["w2"],
                          "above": ["q"], "guard": [5.75], "order_source": ["layer_osm"]})
    anc = pd.DataFrame({"station_id": ["a", "b", "c", "d"], "line": ["M1", "M1", "M2", "M2"],
                        "z": [20.0, 20.0, 5.0, 5.0], "sigma": [1.0] * 4, "k0": [0, 2, 3, 5]})
    r = OC.orders_contradicted(cross, nd, seg, anc)
    assert len(r) == 1 and r.iloc[0].n_sigma > 2
    assert r.iloc[0].above_osm == "M2"
    anc2 = anc.assign(z=[5.0, 5.0, 20.0, 20.0])
    assert len(OC.orders_contradicted(cross, nd, seg, anc2)) == 0
    # only one side supported: no census
    assert len(OC.orders_contradicted(cross, nd, seg, anc.iloc[[0, 2, 3]])) == 0


def test_table_deviation_facts_exist():
    """The deviations cited by the table exist in the batch of deviations (no fact is skipped)."""
    import json as js
    f = A.ROOT / "data/interim/depth-hunter/ecarts_entre_lignes.jsonl"
    ids = {js.loads(l)["id"] for l in f.read_text().splitlines() if l.strip()}
    cited = [x.split(":", 1)[1] for e in OC.LIFTED_ORDERS.values() for x in e["facts"] if x.startswith("ecart:")]
    assert cited and all(c in ids for c in cited)
