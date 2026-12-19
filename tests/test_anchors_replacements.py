"""Conditional replacement of a support by a written elevation of the same station (pipeline/inference/anchors.py).

Precedent of Porte Maillot (D-022, addendum « cote écrite avant profondeur ronde »): the round depth becomes a
confirmation. Here the replacement happens only if the replacing candidate is itself retained (verified « accord »):
otherwise the station would lose its support while awaiting the verdict.
"""
from __future__ import annotations

import pandas as pd

from pipeline.inference.anchors import REPLACEMENTS, apply_replacements


def _det(kept_and_003):
    return pd.DataFrame([
        {"id": "cn_003", "station_id": "charles_de_gaulle_etoile", "line": "RER A", "kept": True, "rationale": "",
         "z_rail": 32.70},
        {"id": "et_003", "station_id": "charles_de_gaulle_etoile", "line": "RER A", "kept": kept_and_003,
         "rationale": "" if kept_and_003 else "not verified", "z_rail": 32.36 if kept_and_003 else float("nan")},
        {"id": "other", "station_id": "nation", "line": "RER A", "kept": True, "rationale": "", "z_rail": 26.0},
    ])


def test_cn_003_replaced_by_et_003():
    assert REPLACEMENTS["cn_003"][0] == "et_003"
    assert "25 m" in REPLACEMENTS["cn_003"][1]


def test_replacement_if_the_replacement_is_retained():
    d = apply_replacements(_det(True)).set_index("id")
    assert not d.loc["cn_003", "kept"] and d.loc["cn_003", "rationale"].startswith("confirmation : ")
    assert d.loc["et_003", "kept"] and d.loc["other", "kept"]


def test_no_replacement_without_the_replacement_fact():
    d = apply_replacements(_det(False)).set_index("id")
    assert d.loc["cn_003", "kept"] and d.loc["cn_003", "rationale"] == ""


def test_no_replacement_between_two_stations_or_two_lines(monkeypatch):
    """Verifier's remark (second pass, 2026-12-13): a replacement from another station or another line
    removes nothing."""
    from pipeline.inference import anchors as A
    monkeypatch.setattr(A, "REPLACEMENTS", {"other": ("et_003", "badly written entry")})
    d = A.apply_replacements(_det(True)).set_index("id")
    assert d.loc["other", "kept"] and d.loc["other", "rationale"] == ""
    monkeypatch.setattr(A, "REPLACEMENTS", {"cn_003": ("et_003", "right station, other line")})
    det = _det(True); det.loc[det.id == "et_003", "line"] = "M1"
    d = A.apply_replacements(det).set_index("id")
    assert d.loc["cn_003", "kept"]
