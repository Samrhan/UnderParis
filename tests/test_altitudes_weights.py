"""Strength of the soft terms of the fit against the support points (D-024).

The settings are exposed without changing the default behaviour: default value = current setting, bit for bit.
The written uncertainty of a support is never reduced; it is the inferred terms that are widened.
"""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd

from pipeline.inference import altitudes as A


def test_prior_factor_options():
    o = A.options(["--no-validation", "--apriori", "1.5"])
    assert o["f_apriori"] == 1.5


def test_default_options_without_new_key():
    # the default stays the previous one (the original test compares the whole dictionary)
    assert "f_apriori" not in A.options([])


def test_prior_factor_neutral_by_default():
    for f in (A.system, A.solve_with_withdrawals, A.run):
        assert inspect.signature(f).parameters["f_apriori"].default is None


# ---------- small system: prior, slow depth and support ----------

def _small():
    n = 5
    nd = pd.DataFrame({"id": list("abcde"), "x": np.arange(n) * 100.0, "y": 0.0, "ground": 40.0})
    nd["smoothed_ground"] = nd.ground
    seg = pd.DataFrame({"i": [0, 1, 2, 3], "j": [1, 2, 3, 4], "length": 100.0, "cl": "underground",
                        "layer_num": np.nan, "level": None, "line": "M1", "mode": "metro", "fid": [1, 1, 1, 1]})
    zn, seg = A.naive(nd, seg)
    stl = pd.DataFrame({"station_id": ["s"], "line": ["M1"], "nodes": [["c"]], "ground": [40.0]})
    idx = pd.Series(np.arange(n), index=nd.id.values)
    cross = pd.DataFrame(columns=["above", "guard"])
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s"], "line": ["M1"], "z": [20.0], "sigma": [1.0], "k0": [2],
                        "nodes": [[2]], "anchor": ["x"]})
    return nd, seg, zn, stl, idx, cross, water, anc


def _sigmas(S_):
    _, _, s = S_._mat()
    return s, np.array(S_._tag, dtype=object)


def test_factor_widens_prior_and_slow_depth_only(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(5, 40.0), np.full(5, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())
    args = _small()
    s1, t1 = _sigmas(A.system(*args))
    s2, t2 = _sigmas(A.system(*args, f_apriori=2.0))
    assert list(t1) == list(t2)
    for tag in ("a_priori", "profondeur_lente"):
        assert np.allclose(s2[t2 == tag], 2.0 * s1[t1 == tag])
    for tag in ("anchor", "curvature"):
        assert np.array_equal(s2[t2 == tag], s1[t1 == tag])      # the support keeps its written uncertainty


def test_factor_one_bit_identical(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(5, 40.0), np.full(5, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())
    args = _small()
    s1, _ = _sigmas(A.system(*args))
    s2, _ = _sigmas(A.system(*args, f_apriori=1.0))
    assert np.array_equal(s1, s2)


# ---------- tracks drawn twice: the same profile counted once (default placement of the soft terms) ----------

def _two_tracks(deviation=4.0):
    """Two parallel tracks of the same line (distinct ways), plus an isolated track of another line far away."""
    xs = np.arange(4) * 20.0
    nd = pd.DataFrame({"id": [f"a{k}" for k in range(4)] + [f"b{k}" for k in range(4)] + [f"c{k}" for k in range(4)],
                       "x": np.concatenate([xs, xs, xs]), "y": [0.0] * 4 + [deviation] * 4 + [500.0] * 4, "ground": 40.0})
    nd["smoothed_ground"] = nd.ground
    seg = pd.DataFrame({"i": [0, 1, 2, 4, 5, 6, 8, 9, 10], "j": [1, 2, 3, 5, 6, 7, 9, 10, 11], "length": 20.0,
                        "cl": "underground", "layer_num": np.nan, "level": None,
                        "line": ["M1"] * 6 + ["M2"] * 3, "mode": "metro",
                        "fid": ["w1"] * 3 + ["w2"] * 3 + ["w3"] * 3})
    return nd, seg


def test_multiplicity_two_parallel_tracks():
    nd, seg = _two_tracks()
    m = A.multiplicity_tracks(nd, seg)
    assert list(m[:6]) == [2] * 6
    assert list(m[6:]) == [1] * 3


def test_multiplicity_distant_tracks_or_other_line():
    nd, seg = _two_tracks(deviation=20.0)
    assert set(A.multiplicity_tracks(nd, seg)) == {1}
    nd, seg = _two_tracks()
    seg.loc[3:5, "line"] = "M3"            # two different lines side by side: two structures
    assert set(A.multiplicity_tracks(nd, seg)) == {1}


def test_multiplicity_extension_is_not_a_parallel_track():
    nd, seg = _two_tracks()
    seg.loc[3:5, "fid"] = ["w1b"] * 3       # same track split into two ways: no second track
    nd.loc[4:7, "y"] = 0.0
    nd.loc[4:7, "x"] = 60.0 + np.arange(4) * 20.0
    assert set(A.multiplicity_tracks(nd, seg)) == {1}


def test_multiplicity_options():
    assert A.options(["--multiplicity"])["multiplicity"] is True
    assert "multiplicity" not in A.options([])
    for f in (A.system, A.solve_with_withdrawals, A.run):
        assert inspect.signature(f).parameters["multiplicity"].default is False


def test_multiplicity_widens_soft_terms_not_the_support(monkeypatch):
    nd, seg = _two_tracks()
    zn, seg = A.naive(nd, seg)
    n = len(nd)
    monkeypatch.setitem(A._MEMO, "ground", (np.full(n, 40.0), np.full(n, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())
    stl = pd.DataFrame({"station_id": ["s"], "line": ["M1"], "nodes": [["a1", "b1"]], "ground": [40.0]})
    idx = pd.Series(np.arange(n), index=nd.id.values)
    anc = pd.DataFrame({"station_id": ["s"], "line": ["M1"], "z": [20.0], "sigma": [1.0], "k0": [1],
                        "nodes": [[1, 5]], "anchor": ["x"]})
    args = (nd, seg, zn, stl, idx, pd.DataFrame(columns=["above", "guard"]), pd.DataFrame(columns=["k", "ceiling"]), anc)
    s1, t1 = _sigmas(A.system(*args))
    s2, t2 = _sigmas(A.system(*args, multiplicity=True))
    assert list(t1) == list(t2)
    ap = t1 == "a_priori"
    assert np.allclose(s2[ap][:8], np.sqrt(2) * s1[ap][:8]) and np.allclose(s2[ap][8:], s1[ap][8:])
    pl = t1 == "profondeur_lente"
    assert np.allclose(s2[pl][:6], np.sqrt(2) * s1[pl][:6]) and np.allclose(s2[pl][6:], s1[pl][6:])
    co = t1 == "curvature"
    assert np.allclose(s2[co][:4], np.sqrt(2) * s1[co][:4]) and np.allclose(s2[co][4:], s1[co][4:])
    for tag in ("anchor", "quai_horizontal"):
        assert np.array_equal(s2[t2 == tag], s1[t1 == tag])
