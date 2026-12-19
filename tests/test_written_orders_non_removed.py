"""A written vertical order (source « texte »: verified written order or documented by a Topologist) is never silently
removed by `solve_with_withdrawals`. If it cannot be held, it stays in the system (elastic, exact
penalty), it is listed separately in `info["ordres_ecrits_non_tenus"]`, announced by a message and in the report; it
is not counted among the ordinary removals. An untenable `layer` order is still removed as before."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A


def _network(source="text", z1=10.0, z2=20.0, sig=0.001):
    """M1 a-b-c (station s1 at b) crosses M2 d-e-f (station s2 at e). The order says M1 above M2; the supports,
    very tight, put M1 10 m below M2: the order is untenable."""
    nd = pd.DataFrame({"id": list("abcdef"),
                       "x": [0.0, 100.0, 200.0, 50.0, 50.0, 50.0],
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
                          "line_p": ["M1"], "line_q": ["M2"], "layer_p": [np.nan], "layer_q": [np.nan],
                          "above": ["p"], "guard": [5.75], "order_source": [source], "written_order": ["or_t"]})
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1", "s2"], "line": ["M1", "M2"], "z": [z1, z2], "sigma": [sig, sig],
                        "k0": [1, 4], "nodes": [[1], [4]], "anchor": ["x1", "x2"], "source_id": ["docX", "docY"]})
    return nd, seg, zn, stl, idx, cross, water, anc


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(6, 40.0), np.full(6, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def test_untenable_written_order_not_removed_and_announced(isolated, capsys):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc)
    assert withdrawals == []                                   # not counted among the ordinary removals
    assert cross.order_source.tolist() == ["text"]          # ni « retire:texte »
    assert cross.above.tolist() == ["p"]                    # the order stays in the system
    assert list(S_._itag).count("crossing") == 1
    nt = info["written_orders_non_held"]
    assert len(nt) == 1 and nt[0]["crossing"] == 0 and nt[0]["written_order"] == "or_t" and nt[0]["deviation_m"] > 1.0
    assert "WRITTEN ORDER NOT KEPT" in capsys.readouterr().out


def test_untenable_layer_order_always_removed(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network(source="layer_osm")
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc)
    assert len(withdrawals) == 1 and cross.order_source.tolist() == ["retire:layer_osm"]
    assert info["written_orders_non_held"] == []


def test_written_order_met_nothing_to_flag(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network(z1=20.0, z2=10.0, sig=1.0)
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc)
    assert withdrawals == [] and info["written_orders_non_held"] == []


def test_report_text():
    assert A.text_orders_non_held([]) == ""
    t = A.text_orders_non_held([{"crossing": 412, "written_order": "or_007", "line_p": "M6", "line_q": "M13",
                                   "x": 650165.2, "y": 6860454.2, "guard": 5.75, "deviation_m": 0.57}])
    assert "NOT KEPT" in t and "or_007" in t and "412" in t and "0.57" in t
