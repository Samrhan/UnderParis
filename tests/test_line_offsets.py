"""Written deviations between two lines of the same hub (fit mechanism).

A document writes the elevations of two lines on the same figure: the difference does not depend on the datum, it is a reliable
fact. It enters the program as a soft constraint z_A − z_B = d ± sigma, in addition to the direct supports.
Rules checked here:
- without a retained deviation, the system and the solution are identical to the bit;
- a deviation is only retained with an « accord » verdict from the Verifier (or by the explicit trial parameter);
- it does not touch the supports: it adds an equation;
- cross-validation: the deviation remains when a station is withdrawn, unless it comes from the same document as a withdrawn support;
- three ways to place an end: support node of a station, crossing of two lines, neighbouring node of a station.
"""
from __future__ import annotations

import inspect
import json

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import anchors as AN


# ---------- small network: two lines, two stations, one crossing ----------

def _network():
    """Line M1: a-b-c (station s1 at b); line M2: d-e-f (station s2 at e), which crosses M1 between a and b."""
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
                          "line_p": ["M1"], "line_q": ["M2"], "above": [None], "guard": [np.nan]})
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1", "s2"], "line": ["M1", "M2"], "z": [20.0, 10.0], "sigma": [1.0, 1.0],
                        "k0": [1, 4], "nodes": [[1], [4]], "anchor": ["x1", "x2"], "source_id": ["docX", "docY"]})
    return nd, seg, zn, stl, idx, cross, water, anc


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(6, 40.0), np.full(6, 40.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def _deviation(id_="ec_t1", place="stations", d=13.0, sigma=0.5, source="docZ", **k):
    e = {"id": id_, "type": "deviation", "status": "candidate", "place": place, "value_m": d, "sigma": sigma,
         "source_id": source, "a": {"station_id": "s1", "line": "M1"}, "b": {"station_id": "s2", "line": "M2"}}
    e.update(k)
    return e


def _mat(S_):
    A_, b, s = S_._mat()
    return A_.toarray(), b, s, list(S_._tag)


# ---------- without a deviation: nothing changes ----------

def test_no_deviation_system_bit_identical(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    base = _mat(A.system(nd, seg, zn, stl, idx, cross, water, anc))
    for empty in (None, []):
        S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, deviations=empty)
        m = _mat(S_)
        assert np.array_equal(m[0], base[0]) and np.array_equal(m[1], base[1]) and np.array_equal(m[2], base[2])
        assert m[3] == base[3]


def test_no_deviation_solution_bit_identical(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    z1, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc, deviations=[]).solve(penalty=A.PENALTY)
    assert np.array_equal(z0, z1)


def test_neutral_default_parameters():
    assert inspect.signature(A.system).parameters["deviations"].default is None
    assert inspect.signature(A.solve_with_withdrawals).parameters["deviations"].default is None
    assert inspect.signature(A.run).parameters["deviations_trial"].default is False
    assert "deviations_trial" not in A.options([])
    assert A.options(["--trial-deviations"])["deviations_trial"] is True


# ---------- one deviation: one more equation, the supports intact ----------

def test_station_to_station_deviation_adds_an_equation(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    eqs, non_places = A.equations_deviations([_deviation()], nd, seg, stl, idx, cross)
    assert non_places == []
    assert len(eqs) == 1
    e = eqs[0]
    assert list(e["idx"]) == [1, 4] and list(e["coef"]) == [1.0, -1.0]
    assert e["d"] == 13.0 and e["sigma"] == 0.5
    base = A.system(nd, seg, zn, stl, idx, cross, water, anc)
    S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, deviations=eqs)
    Ab, bb, sb, tb = _mat(base)
    Ae, be, se, te = _mat(S_)
    assert te.count("ecart_lignes") == 1 and len(te) == len(tb) + 1
    k = te.index("ecart_lignes")
    assert be[k] == 13.0 and se[k] == 0.5
    assert Ae[k, 1] == 1.0 and Ae[k, 4] == -1.0
    # the supports keep value and uncertainty
    ia, ie = [i for i, t in enumerate(tb) if t == "anchor"], [i for i, t in enumerate(te) if t == "anchor"]
    assert np.array_equal(bb[ia], be[ie]) and np.array_equal(sb[ia], se[ie])


def test_deviation_brings_the_difference_closer(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    eqs, _ = A.equations_deviations([_deviation(d=13.0, sigma=0.2)], nd, seg, stl, idx, cross)
    z1, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc, deviations=eqs).solve(penalty=A.PENALTY)
    assert abs((z1[1] - z1[4]) - 13.0) < abs((z0[1] - z0[4]) - 13.0)
    assert abs((z1[1] - z1[4]) - 13.0) < 1.0


# ---------- cross-validation ----------

def test_cross_validation_independent_deviation_kept(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    eqs, _ = A.equations_deviations([_deviation(source="docZ")], nd, seg, stl, idx, cross)
    S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s1", deviations=eqs)
    t = list(S_._tag)
    assert t.count("ecart_lignes") == 1 and t.count("anchor") == 1


def test_cross_validation_same_document_deviation_removed(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    eqs, _ = A.equations_deviations([_deviation(source="docX")], nd, seg, stl, idx, cross)   # docX: source of the support of s1
    t = list(A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s1", deviations=eqs)._tag)
    assert t.count("ecart_lignes") == 0
    t = list(A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s2", deviations=eqs)._tag)
    assert t.count("ecart_lignes") == 1        # support of s2 withdrawn: other document, the deviation remains


def test_cross_validation_multiple_sources(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    anc = anc.assign(source_id=["docA;docX", "docY"])
    eqs, _ = A.equations_deviations([_deviation(source="docX")], nd, seg, stl, idx, cross)
    t = list(A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s1", deviations=eqs)._tag)
    assert t.count("ecart_lignes") == 0


# ---------- ends placed on a crossing or on the neighbouring node ----------

def test_crossing_deviation_interpolates_both_lines():
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    e = _deviation(place="crossing", d=6.0, sigma=0.6, near_of={"station_id": "s1", "line": "M1"}, radius_m=80.0)
    eqs, non_places = A.equations_deviations([e], nd, seg, stl, idx, cross)
    assert non_places == [] and len(eqs) == 1
    q = eqs[0]
    poids = dict(zip(map(int, q["idx"]), q["coef"]))
    # M1 at the crossing: middle of a-b; M2: 2/3 of d-e
    assert poids[0] == pytest.approx(0.5) and poids[1] == pytest.approx(0.5)
    assert poids[3] == pytest.approx(-1 / 3) and poids[4] == pytest.approx(-2 / 3)
    assert q["sigma"] == pytest.approx(0.6)


def test_crossing_deviation_counted_once_for_several_crossings():
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    two = pd.concat([cross, cross.assign(tp=0.4)], ignore_index=True)       # two tracks drawn: two crossings
    e = _deviation(place="crossing", d=6.0, sigma=0.6, near_of={"station_id": "s1", "line": "M1"}, radius_m=80.0)
    eqs, _ = A.equations_deviations([e], nd, seg, stl, idx, two)
    assert len(eqs) == 2
    assert all(q["sigma"] == pytest.approx(0.6 * np.sqrt(2)) for q in eqs)


def test_crossing_deviation_line_direction():
    """If the crossing is filed as « M2 / M1 », the sign still follows z_A − z_B."""
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    inv = cross.assign(p=[2], q=[0], tp=[2 / 3], tq=[0.5], line_p=["M2"], line_q=["M1"])
    e = _deviation(place="crossing", d=6.0, sigma=0.6, near_of={"station_id": "s1", "line": "M1"}, radius_m=80.0)
    eqs, _ = A.equations_deviations([e], nd, seg, stl, idx, inv)
    poids = dict(zip(map(int, eqs[0]["idx"]), eqs[0]["coef"]))
    assert poids[0] > 0 and poids[4] < 0


def test_crossing_deviation_outside_radius_not_placed():
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    e = _deviation(place="crossing", near_of={"station_id": "s1", "line": "M1"}, radius_m=20.0)
    eqs, non_places = A.equations_deviations([e], nd, seg, stl, idx, cross)
    assert eqs == [] and [n["id"] for n in non_places] == ["ec_t1"]


def test_neighbour_node_deviation():
    """M2 station (s2, at e) above an M1 tunnel: M1 end = point of M1 closest to the point of s2,
    interpolated on its segment (here the middle of a-b, at 50 m)."""
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    e = _deviation(place="voisin", d=-8.0, sigma=1.0, a={"station_id": "s2", "line": "M2"}, b={"line": "M1"},
               distance_max_m=60.0)
    eqs, non_places = A.equations_deviations([e], nd, seg, stl, idx, cross)
    assert non_places == []
    poids = dict(zip(map(int, eqs[0]["idx"]), eqs[0]["coef"]))
    assert poids[4] == pytest.approx(1.0)
    assert poids[0] == pytest.approx(-0.5) and poids[1] == pytest.approx(-0.5)
    e["distance_max_m"] = 10.0
    eqs, non_places = A.equations_deviations([e], nd, seg, stl, idx, cross)
    assert eqs == [] and len(non_places) == 1


def test_missing_station_not_placed():
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    e = _deviation(b={"station_id": "unknown", "line": "M2"})
    eqs, non_places = A.equations_deviations([e], nd, seg, stl, idx, cross)
    assert eqs == [] and len(non_places) == 1


# ---------- reading the batch: « accord » verdict required ----------

def _batch(tmp_path, lines):
    f = tmp_path / "ecarts_entre_lignes.jsonl"
    f.write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in lines))
    return f


def test_batch_without_verdict_nothing_retained(tmp_path):
    f = _batch(tmp_path, [_deviation("ec_001"), {"id": "ec_100", "station_id": "s1", "line": "M1", "depth_m": 9.0}])
    assert A.read_deviations(file=f, verdicts={}) == []


def test_batch_agreement_verdict_retained(tmp_path):
    f = _batch(tmp_path, [_deviation("ec_001"), _deviation("ec_002")])
    r = A.read_deviations(file=f, verdicts={"ec_001": {"id": "ec_001", "verdict": "agreement"},
                                          "ec_002": {"id": "ec_002", "verdict": "disagreement"}})
    assert [e["id"] for e in r] == ["ec_001"]


def test_verifier_correction_batch(tmp_path):
    f = _batch(tmp_path, [_deviation("ec_001", d=13.0, sigma=0.5)])
    r = A.read_deviations(file=f, verdicts={"ec_001": {"id": "ec_001", "verdict": "agreement",
                                                      "correction": {"value_m": 12.5, "sigma": 0.8}}})
    assert r[0]["value_m"] == 12.5 and r[0]["sigma"] == 0.8


def test_explicit_trial_batch_keeps_candidates(tmp_path):
    f = _batch(tmp_path, [_deviation("ec_001"), {"id": "ec_100", "station_id": "s1", "line": "M1", "depth_m": 9.0}])
    r = A.read_deviations(file=f, verdicts={}, trial=True)
    assert [e["id"] for e in r] == ["ec_001"]      # the supports of the same batch are not deviations


def test_missing_batch(tmp_path):
    assert A.read_deviations(file=tmp_path / "missing.jsonl", verdicts={}) == []


def test_verdicts_read_like_supports():
    """The verdicts of the deviations are those of reports/verification/ancrages_<lot>.json, read by the same function."""
    src = inspect.getsource(A.read_deviations)
    assert "_verdicts" in src


# ---------- the supports do not read the deviations ----------

def test_anchors_ignore_deviation_lines(tmp_path, monkeypatch):
    d = tmp_path / "data/interim/depth-hunter"
    d.mkdir(parents=True)
    (d / "ecarts_entre_lignes.jsonl").write_text(
        json.dumps(_deviation("ec_001")) + "\n"
        + json.dumps({"id": "ec_100", "station_id": "s1", "line": "M1", "depth_m": 9.0}) + "\n")
    monkeypatch.setattr(AN, "ROOT", tmp_path)
    ids = [r["id"] for r in AN._read()]
    assert ids == ["ec_100"]


def test_solve_with_withdrawals_and_deviations(isolated):
    """Several passes (crossing withdrawn then new solve) with deviations: the name of the solver's crossing deviations
    must not mask the deviations between lines (defect found at the first run of the trial)."""
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    cross = cross.assign(above=["p"], guard=[1.0], order_source=["layer_osm"], line_p=["M1"], line_q=["M2"],
                         layer_p=[np.nan], layer_q=[np.nan])
    eqs, _ = A.equations_deviations([_deviation()], nd, seg, stl, idx, cross)
    S_, z, info, withdrawals = A.solve_with_withdrawals(nd, seg, zn, stl, idx, cross, water, anc, tol=-1.0, deviations=eqs)
    assert len(withdrawals) == 1 and list(S_._tag).count("ecart_lignes") == 1
