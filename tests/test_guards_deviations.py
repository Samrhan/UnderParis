"""Typical crossing guard versus verified written deviation (D-023.6, decided by the coordinator on 2026-12-14).

A crossing guard is a typical value; a written and verified deviation between the same two lines at the same place is
a document. Rules checked here:
- at a crossing of the two lines of a verified deviation (« accord » verdict), near the place of the deviation, the imposed guard
  does not exceed |deviation| − 2 sigmas, never negative; the order remains imposed (inequality kept, even with a zero guard);
- a deviation taken without a verdict (trial) reduces nothing;
- without a verified deviation, nothing changes (identical crossings, system and solution);
- cross-validation: the reduction drops when the deviation drops (same document as a support of the withdrawn station);
- the fit report lists the reduced guards and the deviation that reduces them.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A


def _network():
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
                          "above": ["q"], "guard": [5.75], "order_source": ["layer_osm"],
                          "above_osm": ["q"], "order_stations": [""]})
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1", "s2"], "line": ["M1", "M2"], "z": [20.0, 10.0], "sigma": [1.0, 1.0],
                        "k0": [1, 4], "nodes": [[1], [4]], "anchor": ["x1", "x2"], "source_id": ["docX", "docY"]})
    return nd, seg, zn, stl, idx, cross, water, anc


def _deviation(d=4.5, sigma=1.0, kept_by="verdict", source="docZ", place="stations", **k):
    e = {"id": "ec_t", "type": "deviation", "place": place, "value_m": d, "sigma": sigma, "source_id": source,
         "a": {"station_id": "s2", "line": "M2"}, "b": {"station_id": "s1", "line": "M1"}, "kept_by": kept_by}
    e.update(k)
    return e


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(6, 40.0), np.full(6, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def _ineq(S_):
    tags = np.array(S_._itag, dtype=object)
    bi = np.concatenate(S_._ib) if S_._ib else np.zeros(0)
    return bi[tags == "crossing"]


def test_no_verified_deviation_nothing_changes():
    *_, stl, idx, cross, water, anc = _network()
    for ecs in ([], None, [_deviation(kept_by="trial")]):
        c, red = A.guards_by_deviations(cross, ecs, stl)
        assert red == [] and c.equals(cross)


def test_reduced_guard():
    *_, stl, idx, cross, water, anc = _network()
    c, red = A.guards_by_deviations(cross, [_deviation()], stl)
    assert c.guard.iloc[0] == pytest.approx(2.5) and c.guard_type.iloc[0] == 5.75
    assert c.reduced_guard_by.iloc[0] == "ec_t" and c.above.iloc[0] == "q"
    assert len(red) == 1 and red[0]["deviation"] == "ec_t" and red[0]["guard"] == pytest.approx(2.5)


def test_deviation_larger_than_guard_nothing():
    *_, stl, idx, cross, water, anc = _network()
    c, red = A.guards_by_deviations(cross, [_deviation(d=12.0)], stl)
    assert red == [] and c.guard.iloc[0] == 5.75


def test_never_negative_and_order_kept(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, red = A.guards_by_deviations(cross, [_deviation(d=1.0, sigma=1.0)], stl)
    assert c.guard.iloc[0] == 0.0
    b = _ineq(A.system(nd, seg, zn, stl, idx, c, water, anc))
    assert len(b) == 1 and b[0] == 0.0           # the order remains imposed, without a guard


def test_other_lines_or_too_far_nothing():
    *_, stl, idx, cross, water, anc = _network()
    e = _deviation(a={"station_id": "s2", "line": "M3"})
    assert A.guards_by_deviations(cross, [e], stl)[1] == []
    assert A.guards_by_deviations(cross.assign(x=5000.0), [_deviation()], stl)[1] == []


def test_crossing_location_used_near():
    *_, stl, idx, cross, water, anc = _network()
    e = _deviation(place="crossing", a={"station_id": None, "line": "M2"}, b={"station_id": None, "line": "M1"},
               near_of={"station_id": "s1", "line": "M1"}, radius_m=60.0)
    assert len(A.guards_by_deviations(cross, [e], stl)[1]) == 1
    e["radius_m"] = 10.0
    assert A.guards_by_deviations(cross, [e], stl)[1] == []


def test_system_reduced_guard_and_cross_validation(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, _ = A.guards_by_deviations(cross, [_deviation(source="docX")], stl)
    assert _ineq(A.system(nd, seg, zn, stl, idx, c, water, anc))[0] == pytest.approx(-2.5)
    # s1 withdrawn: its support comes from docX, like the deviation -> the typical guard returns
    assert _ineq(A.system(nd, seg, zn, stl, idx, c, water, anc, no="s1"))[0] == pytest.approx(-5.75)
    # s2 withdrawn (docY): the reduction remains
    assert _ineq(A.system(nd, seg, zn, stl, idx, c, water, anc, no="s2"))[0] == pytest.approx(-2.5)


def test_identical_solution_without_verified_deviation(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, _ = A.guards_by_deviations(cross, [_deviation(kept_by="trial")], stl)
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    z1, _ = A.system(nd, seg, zn, stl, idx, c, water, anc).solve(penalty=A.PENALTY)
    assert np.array_equal(z0, z1)


def test_solve_with_withdrawals_zero_guard(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    c, _ = A.guards_by_deviations(cross, [_deviation(d=1.0)], stl)
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, c, water, anc)
    assert list(S_._itag).count("crossing") == 1


def test_report_lists_reduced_guards():
    *_, stl, idx, cross, water, anc = _network()
    _, red = A.guards_by_deviations(cross, [_deviation()], stl)
    t = A.text_reduced_guards(red)
    assert "ec_t" in t and "5.75" in t and "2.50" in t
    assert A.text_reduced_guards([]) == ""
