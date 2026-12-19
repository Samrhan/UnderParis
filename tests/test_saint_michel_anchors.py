"""« saint_michel_1987 » batch (pipeline/inference/saint_michel_anchors.py): direct supports drawn from the elevations of the
1987 Études-Projets review (hub Saint-Michel - Notre-Dame, Cluny - La Sorbonne).

Rules checked:
- each support cites a written fact (elevation on a figure), never measured on a drawing nor corrected (D-015);
- the value is the written elevation as is (no conversion); the datum, not written on the figures, is taken as
  NGF by cross-checking: the evidence label says so and the sigma carries a datum term;
- the object is the one the figure or the text designates; an inferred object (not written « Rail » or « Quai ») has a wider
  sigma;
- no double counting: the old RER C support is replaced (REMPLACEMENTS table), not added;
- no deviation between lines is drawn from these elevations (duplication with altitudes that are already direct).
"""
from __future__ import annotations

import json
import re

import pytest

from pipeline.inference import anchors as AN
from pipeline.inference import saint_michel_anchors as sm


@pytest.fixture(scope="module")
def facts():
    return sm.read_facts()


@pytest.fixture(scope="module")
def batch():
    return sm.build(write=False)[0]


def test_locations():
    assert sm.OUTPUT.as_posix().endswith("data/interim/depth-hunter/saint_michel_1987.jsonl")
    assert sm.REPORT.as_posix().endswith("reports/modeler/saint_michel_1987.md")


def test_identifiers(batch):
    ids = [a["id"] for a in batch]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"sm_\d{3}", i) for i in ids)


def test_expected_lines(batch):
    places = {(a["station_id"], a["line"]) for a in batch}
    assert ("saint_michel_notre_dame", "RER B") in places
    assert ("saint_michel_notre_dame", "RER C") in places
    assert ("cluny_la_sorbonne", "M10") in places


def test_written_elevation_taken_as_is(batch, facts):
    for a in batch:
        f = facts[a["fact"]]
        assert a["altitude_ngf_m"] == pytest.approx(float(f["value"]), abs=1e-9), a["id"]
        assert f.get("evidence") == "elevation_on_plan" and not f.get("correction"), a["id"]
        assert a["evidence"] == "elevation_on_plan" and "depth_m" not in a


def test_datum_stated_and_carried_into_sigma(batch):
    for a in batch:
        assert "taken as NGF" in a["label_evidence"], a["id"]
        assert "datum" in a["rationale_sigma"], a["id"]
        assert a["sigma"] >= round((sm.FLOOR_NET ** 2 + sm.S_DATUM ** 2) ** 0.5, 3), a["id"]


def test_inferred_object_wider_sigma(batch, facts):
    for a in batch:
        written = str(facts[a["fact"]].get("quote") or "").lower()
        if a["measured_object"] not in written:
            assert a["written_object"] is False and a["sigma"] >= 1.0, a["id"]


def test_rer_c_written_rail(batch):
    c = next(a for a in batch if a["line"] == "RER C")
    assert c["measured_object"] == "rail" and c["written_object"] is True
    assert c["altitude_ngf_m"] == pytest.approx(27.85)


def test_rer_c_replacement_in_the_table():
    c = next(a for a in sm.build(write=False)[0] if a["line"] == "RER C")
    assert AN.REPLACEMENTS.get("cn_081", (None,))[0] == c["id"]


def test_no_station_double_count(batch):
    places = [(a["station_id"], a["line"]) for a in batch]
    assert len(places) == len(set(places))


def test_no_deviation_derived(batch):
    assert all(a.get("type") != "deviation" for a in batch)


def test_read_by_anchors(batch, tmp_path, monkeypatch):
    """Format understood by `anchors._read`: batch named after the file, support fields present."""
    d = tmp_path / "data/interim/depth-hunter"
    d.mkdir(parents=True)
    (d / "saint_michel_1987.jsonl").write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in batch))
    monkeypatch.setattr(AN, "ROOT", tmp_path)
    read = [x for x in AN._read() if x["batch"] == "saint_michel_1987"]
    assert {x["id"] for x in read} == {a["id"] for a in batch}
    for x in read:
        assert x["measured_object"] in ("rail", "platform") and x["altitude_ngf_m"] is not None


def test_no_machine_path():
    if sm.OUTPUT.exists():
        assert "/Users/" not in sm.OUTPUT.read_text()


# ---------- after the verdicts (2026-12-14) ----------

def test_in_memory_batch_without_machine_path(batch):
    """The batch as it would be written, even if the file does not exist yet."""
    txt = "".join(json.dumps(a, ensure_ascii=False) + "\n" for a in batch)
    assert "/Users/" not in txt and "/private/" not in txt and "/home/" not in txt


def test_labels_without_ign_terrain(batch):
    for a in batch:
        t = a["label_evidence"] + " " + a.get("cross_check_datum", "")
        assert "IGN" not in t and "terrain" not in t, a["id"]
        assert "26,50 NGF" in t and "(26.50)" in t, a["id"]


def test_rer_c_written_chainage(batch):
    c = next(a for a in batch if a["id"] == "sm_001")
    assert "21.50 + 6,70" in c["cross_check_datum"] and "28.25" in c["cross_check_datum"]


def test_sm_002_inferred_object_and_platform_term(batch):
    b = next(a for a in batch if a["id"] == "sm_002")
    assert "object inferred from the text" in b["label_evidence"]
    assert "platform height not written" in b["rationale_sigma"]
    assert b["sigma"] >= 1.15


def test_sm_003_station_approach(batch):
    c = next(a for a in batch if a["id"] == "sm_003")
    assert "station throat" in c["note"]


def test_sigma_correction_applied_to_supports(tmp_path, monkeypatch):
    """An « accord » verdict with `correction.sigma` raises the sigma of a support, never reducing it."""
    import pandas as pd
    (tmp_path / "data/interim/depth-hunter").mkdir(parents=True)
    (tmp_path / "data/interim/model").mkdir(parents=True)
    (tmp_path / "reports/verification").mkdir(parents=True)
    batch = [{"id": "t_001", "station_id": "s", "line": "M10", "measured_object": "rail", "altitude_ngf_m": 25.0,
            "sigma": 1.118, "evidence": "elevation_on_plan", "source_id": "docT", "state": "existing"},
           {"id": "t_002", "station_id": "u", "line": "M10", "measured_object": "rail", "altitude_ngf_m": 20.0,
            "sigma": 2.0, "evidence": "elevation_on_plan", "source_id": "docT", "state": "existing"}]
    (tmp_path / "data/interim/depth-hunter/essai.jsonl").write_text(
        "".join(json.dumps(a) + "\n" for a in batch))
    (tmp_path / "reports/verification/ancrages_essai.json").write_text(json.dumps([
        {"id": "t_001", "verdict": "agreement", "correction": {"sigma": 1.5}},
        {"id": "t_002", "verdict": "agreement", "correction": {"sigma": 1.0}}]))
    pd.DataFrame({"station_id": ["s", "u"], "line": ["M10", "M10"], "x": [651896.0, 651537.0],
                  "y": [6861423.0, 6861551.0], "ground": [36.0, 35.0], "nodes": [[1], [2]]}).to_parquet(
        tmp_path / "data/interim/model/rail_stations.parquet")
    monkeypatch.setattr(AN, "ROOT", tmp_path)
    AN.build()
    det = pd.read_parquet(tmp_path / "data/interim/anchors_detail.parquet").set_index("id")
    assert det.loc["t_001", "sigma"] == pytest.approx(1.5)
    assert det.loc["t_002", "sigma"] == pytest.approx(2.0)        # never reduced
