"""Soft bounds drawn from the documents (ranges of the accessibility booklets, « plus de X m », excavation bottom).

A written range (« dénivelé rue-quai de 6 à 7,5 m ») is not a point anchor: inside the range, the
document prefers no value. It enters the program as a soft bound: no term inside;
beyond, a quadratic penalty (excess / sigma)², sigma being the uncertainty of the datum (access street versus DEM
ground, typical platform height). Rules checked here:
- without a soft bound, the system and the solution are identical to the bit;
- inside the range, the bound moves nothing; beyond, weighted compromise with the other terms;
- cross-validation: the bound of a withdrawn station is withdrawn with its supports;
- trial options `--bounds FICHIER` and `--extra-deviations FICHIER`, absent by default.
"""
from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference.adjustment import System


# ---------- solveur ----------

def _a_node(z_support, bound=None):
    s = System(1)
    s.value([0], [z_support], 1.0)
    s.max_z([0], 1e6)          # an inactive hard inequality: OSQP path
    if bound is not None:
        s.soft_bound([0], [bound[0]], [bound[1]], [bound[2]])
    return s.solve(eps=1e-9)


def test_bound_inactive_inside():
    z0, _ = _a_node(5.0)
    z1, info = _a_node(5.0, (0.0, 10.0, 1.0))
    assert abs(z1[0] - z0[0]) < 1e-6
    assert info["bornes_souples"].max() < 1e-6


def test_bound_beyond_weighted_compromise():
    # appui 0 ± 1, borne z >= 2 (sigma 1) : minimum de z²/2 + (2 − z)²/2, soit z = 1
    z, info = _a_node(0.0, (2.0, np.inf, 1.0))
    assert abs(z[0] - 1.0) < 1e-3
    # two sides: support 10 ± 1, range [0, 4], sigma 1: z = 7
    z, _ = _a_node(10.0, (0.0, 4.0, 1.0))
    assert abs(z[0] - 7.0) < 1e-3


def test_one_sided_bound():
    z, _ = _a_node(10.0, (-np.inf, 4.0, 0.5))        # z <= 4, sigma 0,5 : z = (10 + 4·4)/(1 + 4) = 5,2
    assert abs(z[0] - 5.2) < 1e-3
    z, _ = _a_node(10.0, (-np.inf, 20.0, 0.5))
    assert abs(z[0] - 10.0) < 1e-6


def test_no_bound_solution_bit_identical():
    def chain(with_empty):
        s = System(5)
        s.value([0, 4], [0.0, -3.0], 0.5)
        s.difference(np.arange(4), np.arange(1, 5), 0.0, 1.0)
        s.slope_max(np.arange(4), np.arange(1, 5), 100.0, 0.02)
        s.inequality(np.array([[1, 3]]), [1.0, -1.0], -0.5, "crossing")
        if with_empty:
            s.soft_bound(np.array([], dtype=int), [], [], [])
        return s.solve()
    za, ia = chain(False)
    zb, ib = chain(True)
    assert np.array_equal(za, zb)
    assert len(ia["departure"][0]) == len(ib["departure"][0])


# ---------- small network (same shape as test_ecarts_lignes) ----------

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
                          "line_p": ["M1"], "line_q": ["M2"], "above": [None], "guard": [np.nan]})
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1"], "line": ["M1"], "z": [20.0], "sigma": [1.0],
                        "k0": [1], "nodes": [[1]], "anchor": ["x1"], "source_id": ["docX"]})
    return nd, seg, zn, stl, idx, cross, water, anc


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(6, 40.0), np.full(6, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def _line_bound(sta="s2", ln="M2", zmin=33.0, zmax=34.0, sigma=0.5, id_="b1"):
    return {"id": id_, "station_id": sta, "line": ln, "zmin": zmin, "zmax": zmax, "sigma": sigma, "source_id": "docB"}


def test_read_bounds_and_place(tmp_path, isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    f = tmp_path / "bounds.jsonl"
    f.write_text(json.dumps(_line_bound()) + "\n" + json.dumps(_line_bound("missing", "M9", id_="b2")) + "\n"
                 + json.dumps(_line_bound(zmin=None, zmax=30.0, id_="b3")) + "\n")
    b, non_places = A.bounds_documents(A.read_bounds(f), stl, idx)
    assert list(b.id) == ["b1", "b3"] and list(b.k0) == [4, 4]
    assert b.zmin.iloc[1] == -np.inf and b.zmax.iloc[1] == 30.0
    assert [n["id"] for n in non_places] == ["b2"]


def test_system_without_bound_identical(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    base = A.system(nd, seg, zn, stl, idx, cross, water, anc)
    for empty in (None, pd.DataFrame(columns=["station_id", "line", "k0", "zmin", "zmax", "sigma", "id"])):
        S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, bounds=empty)
        assert S_._ms == 0
        assert list(S_._tag) == list(base._tag) and list(S_._itag) == list(base._itag)
    p = inspect.signature(A.system).parameters
    assert p["bounds"].default is None
    assert inspect.signature(A.solve_with_withdrawals).parameters["bounds"].default is None
    assert inspect.signature(A.run).parameters["bounds"].default is None
    assert inspect.signature(A.run).parameters["extra_deviations"].default is None


def test_bound_brings_station_closer_and_stays_out_of_validation(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    # range above the a priori altitude of s2 (32,5) and below the hard minimum cover (35,8)
    b, _ = A.bounds_documents([_line_bound(zmin=34.5, zmax=35.0, sigma=0.3)], stl, idx)
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, bounds=b)
    assert S_._ms == 1
    z1, info = S_.solve(penalty=A.PENALTY)
    assert z0[4] < 34.5 - 1.0             # without the bound, station s2 is lower than the range
    assert abs(z1[4] - 34.5) < abs(z0[4] - 34.5)
    assert z1[4] > 34.5 - 1.0
    # station withdrawn: its bound goes with it; another withdrawn station keeps it
    assert A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s2", bounds=b)._ms == 0
    assert A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s1", bounds=b)._ms == 1


def test_bounds_respected():
    b = pd.DataFrame({"id": ["b1", "b2"], "station_id": ["s1", "s2"], "line": ["M1", "M2"], "k0": [0, 1],
                      "zmin": [10.0, -np.inf], "zmax": [12.0, 5.0], "sigma": [0.5, 1.0]})
    r = A.respect_bounds(b, np.array([9.0, 4.0]))
    assert r[0]["depassement_m"] == pytest.approx(1.0) and r[0]["depassement_en_sigma"] == pytest.approx(2.0)
    assert r[1]["depassement_m"] == 0.0


def test_trial_options():
    assert "bounds" not in A.options([]) and "extra_deviations" not in A.options([])
    o = A.options(["--bounds", "b.jsonl", "--extra-deviations", "e.jsonl"])
    assert o["bounds"] == Path("b.jsonl") and o["extra_deviations"] == Path("e.jsonl")
    r = A.settings([])
    assert "bounds" not in r and "extra_deviations" not in r


def test_sup_deviations_verdict_by_fact_identifier(tmp_path):
    """A deviation from a trial folder carries the identifier of the fact it comes from: it is only retained with the
    « accord » verdict of that fact (Verifier's report on the contributions)."""
    f = tmp_path / "deviations.jsonl"
    e = {"id": "fait_1", "type": "deviation", "place": "stations", "value_m": 4.0, "sigma": 0.5, "source_id": "docE",
         "a": {"station_id": "s1", "line": "M1"}, "b": {"station_id": "s2", "line": "M2"}}
    f.write_text(json.dumps(e) + "\n" + json.dumps({**e, "id": "fait_2"}) + "\n" + json.dumps({**e, "id": "fait_3"}) + "\n")
    v = {"fait_1": {"verdict": "agreement"}, "fait_2": {"verdict": "disagreement"}}
    out = A.read_deviations(file=f, verdicts=v)
    assert [o["id"] for o in out] == ["fait_1"] and out[0]["kept_by"] == "verdict"
