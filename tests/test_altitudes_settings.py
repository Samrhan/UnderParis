"""Settings of the altitude fit (follow-up of the diagnosis of supports not followed).

A. The curvature stiffness and the input and output folders can be set without touching the pipeline outputs,
   to choose between values by cross-validation.
B. A ground-level track carried by `layer` >= 1 without a `bridge` tag is not « au niveau du MNT »: OSM only says
   that it is above the ground. Widened prior, « heuristique » method, never « cite ».
C. Where the model does not follow a support, the published uncertainty of the station nodes is at least the deviation.
"""
from __future__ import annotations

import inspect
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.inference import altitudes as A


# ---------- A. parameters ----------

def test_command_line_options():
    o = A.options(["--no-validation", "--curvature", "0.012", "--output", "trial", "--anchors", "copie"])
    assert o["validation"] is False
    assert o["s_curvature"] == 0.012
    assert o["exit"] == Path("trial")
    assert o["anchors"] == Path("copie")


def test_default_options():
    o = A.options([])
    assert o == {"validation": True, "s_curvature": None, "exit": None, "anchors": None}


def test_default_paths_unchanged():
    c = A.paths(None)
    assert c["z_rail"] == A.MOD / "z_rail.parquet"
    assert c["crossings"] == A.MOD / "crossings.parquet"
    assert c["validation"] == A.ROOT / "reports/cross_validation.json"
    assert c["adjustment"] == A.ROOT / "reports/adjustment.md"
    assert c["withdrawals"] == A.ROOT / "reports/crossings_removed.csv"


def test_isolated_paths(tmp_path):
    c = A.paths(tmp_path)
    assert all(Path(p).parent == tmp_path for p in c.values())


def test_curvature_adjustable_without_changing_default():
    for f in (A.system, A.solve_with_withdrawals, A.run):
        assert inspect.signature(f).parameters["s_curvature"].default is None
    p = inspect.signature(A.run).parameters
    assert p["exit"].default is None and p["anchors"].default is None


def test_anchors_read_from_a_copy(tmp_path):
    empty = A.anchors_rail(pd.DataFrame(columns=["station_id", "line", "nodes"]), pd.Series(dtype=int), folder=tmp_path)
    assert len(empty) == 0


# ---------- B. carried tracks (layer >= 1 without bridge) ----------

def _small_network():
    nd = pd.DataFrame({"id": ["a", "b", "c", "d"], "x": [0.0, 10.0, 30.0, 60.0], "y": 0.0,
                       "ground": [40.0, 40.0, 40.0, 40.0]})
    nd["smoothed_ground"] = nd.ground
    seg = pd.DataFrame({"i": [0, 1, 2], "j": [1, 2, 3], "length": [10.0, 20.0, 30.0],
                        "cl": ["surface", "surface", "surface"], "layer_num": [1.0, 1.0, np.nan],
                        "level": [None, None, None], "line": ["RER A"] * 3, "mode": ["rer"] * 3})
    return nd, seg


def test_carried_track_is_not_cited():
    nd, seg = _small_network()
    zn, s = A.naive(nd, seg)
    assert zn.naive_method[0] == "heuristic" and zn.naive_method[1] == "heuristic"
    assert zn.s_naive[0] >= 3.0
    assert "layer" in zn.naive_rule[0]
    assert bool(zn.gate[0]) and bool(zn.gate[1])
    assert set(s.meth[s.layer_num >= 1]) == {"heuristic"}


def test_ground_track_without_layer_stays_cited():
    nd, seg = _small_network()
    zn, s = A.naive(nd, seg)
    assert zn.naive_method[3] == "cited"
    assert zn.s_naive[3] < 3.0
    assert not bool(zn.gate[3])
    assert zn.category[3] == "surface" and zn.category[0] == "surface"     # the class does not change


def test_layer_zero_stays_cited():
    nd, seg = _small_network()
    seg["layer_num"] = [0.0, 0.0, 0.0]
    zn, _ = A.naive(nd, seg)
    assert set(zn.naive_method) == {"cited"} and not zn.gate.any()


# ---------- C. uncertainty where the model does not follow a support ----------

def _exit():
    out = pd.DataFrame({"z": [7.66, 7.66, 7.66, 30.0, 30.1], "sigma": [1.8, 1.8, 1.8, 0.9, 0.9],
                        "rule": ["r"] * 5})
    anc = pd.DataFrame({"station_id": ["saint_lazare", "other"], "line": ["M14", "M3"], "z": [13.82, 30.05],
                        "sigma": [2.42, 1.0], "nodes": [[0, 1, 2], [3, 4]], "k0": [0, 3], "anchor": ["ap_006", "x"]})
    return out, anc


def test_sigma_at_least_the_offset_to_the_support():
    out, anc = _exit()
    out2, n = A.sigma_supports_non_tracked(out, anc)
    assert n == 1
    assert np.allclose(out2.sigma[:3], 13.82 - 7.66)
    assert all("ap_006" in t for t in out2.rule[:3])


def test_sigma_unchanged_if_the_support_is_tracked():
    out, anc = _exit()
    out2, _ = A.sigma_supports_non_tracked(out, anc)
    assert list(out2.sigma[3:]) == [0.9, 0.9]
    assert list(out2.rule[3:]) == ["r", "r"]
