"""Bound taken from the OSM stairs: the count starts from OSM level 0.

Level 0 is not always the terrain ground: at La Défense, it is the forecourt on a slab, whose elevation is written
(« Niv 0 > PLACE MALRAUX +62.48 IGN 69 », Eole impact study 2018, fact apport_eole_eia_2018_001), 11,8 m above
the DEM directly above the station. Counting the bound from the DEM placed the RER E platform at least 27,4 m below a ground that was too
low, i.e. below the written and verified elevation of the platform (diagnosis: reports/modeler/diagnostic_supports_non_tracked.md).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from pipeline.inference import altitudes as A


def _cases(tmp_path):
    f = tmp_path / "depths.jsonl"
    f.write_text(json.dumps({"station_id": "x", "line": "RER E", "lower_bound_m": 31.28,
                             "range_tread_m": [27.37, 35.19]}) + "\n")
    stl = pd.DataFrame({"station_id": ["x"], "line": ["RER E"], "ground": [50.7], "nodes": [["n1", "n2"]]})
    idx = pd.Series([0, 1], index=["n1", "n2"])
    cl = np.array(["underground", "underground"], dtype=object)
    return f, stl, idx, cl


def test_bound_counted_from_the_ground_without_level_0_elevation(tmp_path):
    f, stl, idx, cl = _cases(tmp_path)
    b = A.bounds_stairs(stl, idx, cl, file=f, floor_level_0={})
    assert len(b) == 1
    assert abs(b.zmax.iloc[0] - (50.7 - 27.37)) < 1e-9
    assert "DEM" in b.reference.iloc[0]


def test_bound_counted_from_the_written_elevation_of_level_0(tmp_path):
    f, stl, idx, cl = _cases(tmp_path)
    n0 = {"x": {"z": 62.48, "source_id": "s", "fact": "f", "quote": "c"}}
    b = A.bounds_stairs(stl, idx, cl, file=f, floor_level_0=n0)
    assert abs(b.zmax.iloc[0] - (62.48 - 27.37)) < 1e-9
    assert "s" in b.reference.iloc[0]


def test_la_defense_level_0_is_the_written_forecourt_elevation():
    n0 = A.FLOOR_LEVEL_0_WRITTEN["la_defense_grande_arche"]
    assert n0["z"] == 62.48
    assert n0["source_id"] == "apport_eole_eia_2018_chap2"
    assert n0["fact"] == "apport_eole_eia_2018_001"
    assert "62.48" in n0["quote"]


def test_level_0_written_by_default():
    """Without an argument, the module table is applied (the pipeline has nothing to pass)."""
    import inspect
    sig = inspect.signature(A.bounds_stairs)
    assert sig.parameters["floor_level_0"].default is None
