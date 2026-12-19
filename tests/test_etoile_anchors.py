"""Batch of anchor candidates « etoile_1965_1966 » (pipeline/inference/etoile_anchors.py).

RER notices of 1965 and 1967, article by Lupiac (1966): elevations in an unwritten datum. Rules checked here:
- only the ground − rail difference of two elevations written on the same figure enters (never an altitude);
- blurred figure: depth in the middle of the possible readings, sigma that covers the spread;
- ground followed by « env »: widened sigma; « projeté » state: widened sigma unless confirmed by the 1966 article;
- an unwritten object is not a rail; a Reader's reading prevails over the Documentalist's;
- only places identifiable without guessing (a station of the model), no measurement on a drawing (D-015).
"""
from __future__ import annotations

import json

import pytest

from pipeline.inference import etoile_anchors as ae

READERS = ("etoile_rer_1965_1967", "etoile_lupiac_1966", "navigateur_pages")
DOCUMENTALIST = "etoile_cotes_faits"


@pytest.fixture(scope="module")
def facts():
    return ae.read_facts()


@pytest.fixture(scope="module")
def built():
    if not (ae.ROOT / "data/interim/model/rail_stations.parquet").exists():
        pytest.skip("model absent")
    return ae.build(write=False)


@pytest.fixture(scope="module")
def batch():
    if not ae.OUTPUT.exists():
        pytest.skip("etoile_1965_1966 batch missing (run pipeline.inference.etoile_anchors)")
    return [json.loads(l) for l in ae.OUTPUT.read_text().splitlines() if l.strip()]


def _by_station(batch):
    return {(d["station_id"], d["line"]): d for d in batch}


def test_location_and_name():
    assert ae.OUTPUT.name == "etoile_1965_1966.jsonl"
    assert ae.OUTPUT.parent.name == "depth-hunter"
    assert ae.REPORT.as_posix().endswith("reports/modeler/etoile_1965_1966.md")


def test_the_three_fact_batches_are_read(facts):
    for stem in READERS + (DOCUMENTALIST,):
        assert any(k.startswith(stem + ":") for k in facts), stem


def test_middle_of_possible_readings(facts):
    """M6 rail of Doc. 133: 48,25; 48,28; 48,29 read, nothing settled -> middle 48,27, half-spread 0,02."""
    v, half = ae.read_value(facts["etoile_rer_1965_1967:etrer_002"])
    assert v == pytest.approx(48.27) and half == pytest.approx(0.02)
    v, half = ae.read_value(facts["etoile_rer_1965_1967:etrer_001"])
    assert v == pytest.approx(48.285) and half == pytest.approx(0.005)
    v, half = ae.read_value(facts["etoile_rer_1965_1967:etrer_003"])
    assert v == pytest.approx(41.78) and half == 0.0


def test_replay_restores_the_batch(built, batch):
    kept, _, _ = built
    expected = "".join(json.dumps(l, ensure_ascii=False) + "\n" for l, _ in kept)
    assert expected == ae.OUTPUT.read_text()


def test_format_read_by_anchors(batch):
    from pipeline.inference.anchors import _read
    assert batch
    ids = {d["id"] for d in _read() if d["batch"] == ae.OUTPUT.stem}
    assert ids == {d["id"] for d in batch}
    for d in batch:
        assert d["id"].startswith("et_")
        assert "depth_m" in d and "altitude_ngf_m" not in d, d["id"]
        assert d["station_id"] and d["line"] and d["source_id"] and d["quote"] and d["figure"]
        assert d["state"] in ("existing", "projected") and d["sigma"] >= 0.5 and d["rationale_sigma"]
        if d["rule"] == "difference":
            assert d["measured_object"] in ("rail", "unknown") and d["evidence"] == "elevation_on_plan"
            assert "difference" in d["label_evidence"] and "datum not written" in d["label_evidence"]
            assert "ground − " in d["computation"]
        else:   # published depth (pages read in the browser)
            assert d["rule"] == "depth" and d["measured_object"] in ("rail", "platform", "unknown")
            assert d["facts_origin"][0].startswith("navigateur_pages:") and d["evidence"] == "text"


def test_difference_on_a_single_figure(batch, facts):
    for d in [d for d in batch if d["rule"] == "difference"]:
        fs, fr = (facts[r] for r in (d["fact_ground"], d["fact_rail"]))
        assert d["facts_origin"] == [d["fact_rail"], d["fact_ground"]]
        assert fs["source_id"] == fr["source_id"] and str(fs["page"]) == str(fr["page"]), d["id"]
        assert fs.get("figure") == fr.get("figure"), d["id"]
        vr, half = ae.read_value(fr)
        assert d["depth_m"] == pytest.approx(ae.read_value(fs)[0] - vr, abs=1e-3), d["id"]
        assert d["sigma"] >= half, d["id"]


def test_readers_reading_prevails(batch):
    for d in batch:
        for r in d["facts_origin"] + d["confirmation"]:
            assert r.split(":")[0] in READERS, (d["id"], r)


def test_clean_facts(batch, facts):
    for d in batch:
        for r in d["facts_origin"] + d["confirmation"] + d["cross_check"]:
            f = facts[r]
            assert not f.get("correction"), (d["id"], r)
            assert f.get("evidence") not in ("measured_image", "measured_on_plan"), (d["id"], r)


def test_sigma_env_projected_object(batch, facts):
    for d in [d for d in batch if d["rule"] == "difference"]:
        fs, fr = (facts[r] for r in (d["fact_ground"], d["fact_rail"]))
        if "env" in f"{fs.get('quote')} {fs.get('written_object')}".lower():
            assert d["sigma"] >= 1.0, d["id"]
        if "rail" not in str(fr.get("written_object") or "").lower():
            assert d["measured_object"] == "unknown" and d["sigma"] >= 2.0, d["id"]
        projected = any(facts[r].get("state") == "projected" for r in d["facts_origin"])
        if projected and not d["confirmation"]:
            assert d["state"] == "projected" and d["sigma"] >= 0.5 + 0.5, d["id"]
        for r in d["confirmation"]:   # a confirmation repeats the same value, in the 1966 article
            assert r.startswith("etoile_lupiac_1966:"), (d["id"], r)
            assert ae.read_value(facts[r])[0] == pytest.approx(ae.read_value(fr)[0], abs=0.005), (d["id"], r)


def test_expected_candidates(batch):
    p = _by_station(batch)
    et = "charles_de_gaulle_etoile"
    assert p[(et, "M1")]["depth_m"] == pytest.approx(9.135, abs=1e-3)
    assert p[(et, "M6")]["depth_m"] == pytest.approx(9.15, abs=1e-3)
    assert p[(et, "RER A")]["depth_m"] == pytest.approx(25.34, abs=1e-3)
    assert p[("saint_augustin", "M9")]["depth_m"] == pytest.approx(8.67, abs=1e-3)
    assert p[(et, "RER A")]["confirmation"], "RER rail 32,08 confirmed by the 1966 article"
    vdf = p[("val_de_fontenay_rer_a", "RER A")]
    assert vdf["measured_object"] == "platform" and vdf["depth_m"] == pytest.approx(6.25)   # platform, not the rail


def test_et_011_removed_after_verdict(batch):
    """Resumption after verdict (reports/verification/ancrages_etoile_1965_1966.md): the 22 m of the Viguier page
    (world-architects) has the same origin as cp_m10m14_059 (Wikipedia EN, already retained): only one 22 m must remain.
    This test replaces the et_011 requirement of the first version (test specific to this batch, changed on verdict)."""
    assert all(d["id"] != "et_011" and d["station_id"] != "hopital_bicetre" for d in batch)
    conf = [refs for cat, _, refs in ae.DISCARDED if cat == "confirmation"]
    assert any("navigateur_pages:navp_054" in refs for refs in conf)


def test_station_and_not_tunnel(facts):
    """Check drawn from the fact itself (quantity written by the Reader), not only from the ECARTES list."""
    c = dict(id="et_999", rule="difference", station_id=ae.ET, line="M2", rail="etoile_rer_1965_1967:etrer_003",
             ground="etoile_rer_1965_1967:etrer_005", note="", confirmation=[], cross_check=[], disagreements=[])
    with pytest.raises(ValueError, match="station"):
        ae.build_candidate(c, facts)
    for c in ae.TABLE:
        if c["rule"] == "difference":
            g = str(facts[c["rail"]].get("quantity")).lower()
            assert "station" in g and "tunnel" not in g, c["id"]


def test_no_platforms_stated_as_existing(batch):
    for d in batch:
        assert "platform 33,18 and invert 31,39 existing" not in d["note"], d["id"]


def test_no_non_independent_confirmation(batch):
    """Saint-Ouen L14 (Structurae) and the 3 bis range repeat Wikipedia: not candidates."""
    used = {r for d in batch for r in d["facts_origin"]}
    assert "navigateur_pages:navp_049" not in used and "navigateur_pages:navp_027" not in used


def test_unidentifiable_or_contradictory_locations_absent(batch):
    for d in batch:
        assert not d["station_id"].startswith(("hors_station", "nanterre_station_m")), d["id"]
        assert d["station_id"] != "auber", d["id"]          # 1965 versus 1967: not settled
        assert (d["station_id"], d["line"]) != ("nation", "RER A")   # same drawing as cn_083: no duplicate
        assert (d["station_id"], d["line"]) != ("nation", "M2")


def test_model_stations(batch):
    import pandas as pd
    f = ae.ROOT / "data/interim/model/rail_stations.parquet"
    if not f.exists():
        pytest.skip("model absent")
    stl = pd.read_parquet(f)
    keys = set(zip(stl.station_id, stl.line))
    for d in batch:
        assert (d["station_id"], d["line"]) in keys, d["id"]


def test_every_examinable_fact_is_classified(built):
    _, _, non_classes = built
    assert non_classes == []


def test_table_and_discarded_disjoint():
    used = {r for c in ae.TABLE for r in [c["rail"], c["ground"]] + c["confirmation"] + c["cross_check"]}
    for _, _, refs in ae.DISCARDED:
        for r in refs:
            assert r not in used, r
