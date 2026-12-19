"""Candidates « ap_008 » and following: second wave of user contributions (D-022), separate batch `campagne_apports2`.

Prepared by pipeline/inference/campaign_anchors.py; none enters the model without a Verifier verdict.
The batches `campagne_nuit` and `campagne_apports` must remain identical when the script is rerun.
"""
from __future__ import annotations

import json
import re

import pytest

from pipeline.inference import campaign_anchors as ac

VAGUE2 = ("apport_avp_l14n_livret2_a", "apport_avp_l14n_livret2_b", "apport_avp_l14n_livret3",
          "apport_avp_l15s_livret2", "apport_navigateur_divers")
TUNNEL = ("apport_avp_l14n_livret3:apport_avp_l14n_livret3_p90_10",   # L14 rail at OA 631
          "apport_avp_l14n_livret3:apport_avp_l14n_livret3_p75_8",    # L14 rail at OA 332
          "apport_avp_l14n_livret3:apport_avp_l14n_livret3_p93_1",    # rail au puits Cachin
          "apport_avp_l14n_livret3:apport_avp_l14n_livret3_p93_2",
          "apport_avp_l14n_livret3:apport_avp_l14n_livret3_p93_3")


def _num(i):
    return int(i.split("_")[1])


@pytest.fixture(scope="module")
def facts():
    return ac.read_facts()


@pytest.fixture(scope="module")
def built():
    if not (ac.ROOT / "data/interim/model/rail_stations.parquet").exists():
        pytest.skip("model absent")
    return ac.build(write=False)


@pytest.fixture(scope="module")
def lot2():
    if not ac.OUTPUT_APPORTS2.exists():
        pytest.skip("campagne_apports2 batch missing (run pipeline.inference.campaign_anchors)")
    return [json.loads(l) for l in ac.OUTPUT_APPORTS2.read_text().splitlines() if l.strip()]


def test_exit_kept_separate():
    assert ac.OUTPUT_APPORTS2.name == "campagne_apports2.jsonl"
    assert ac.OUTPUT_APPORTS2.parent == ac.OUTPUT_CONTRIBUTIONS.parent
    assert ac.exit_of("cn_001") == ac.OUTPUT
    assert ac.exit_of("ap_001") == ac.OUTPUT_CONTRIBUTIONS and ac.exit_of("ap_007") == ac.OUTPUT_CONTRIBUTIONS
    assert ac.exit_of("ap_008") == ac.OUTPUT_APPORTS2 and ac.exit_of("ap_042") == ac.OUTPUT_APPORTS2


def test_the_five_batches_are_read(facts):
    for stem in VAGUE2:
        assert any(k.startswith(stem + ":") for k in facts), stem


def test_vague2_candidates_in_the_table():
    ids = [c["id"] for c in ac.TABLE if c["id"].startswith("ap_") and _num(c["id"]) >= 8]
    assert ids, "no candidate ap_008 and following"
    assert ids == sorted(ids)
    for c in ac.TABLE:
        if c["id"] in ids:
            refs = [r for v in c["facts"].values() for r in (v if isinstance(v, list) else [v])]
            assert all(r.split(":")[0] in VAGUE2 for r in refs), c["id"]


def test_replay_restores_existing_batches(built):
    """The batches already written (and their verdicts) do not move: same content to the byte."""
    kept, _, _ = built
    for exit in (ac.OUTPUT, ac.OUTPUT_CONTRIBUTIONS):
        expected = "".join(json.dumps(l, ensure_ascii=False) + "\n" for l, _ in kept if ac.exit_of(l["id"]) == exit)
        assert expected == exit.read_text(), exit.name


def test_lot2_carries_only_vague2(lot2):
    assert lot2
    assert all(re.fullmatch(r"ap_\d{3}", d["id"]) and _num(d["id"]) >= 8 for d in lot2)
    first = [json.loads(l) for l in ac.OUTPUT_CONTRIBUTIONS.read_text().splitlines() if l.strip()]
    assert all(_num(d["id"]) <= 7 for d in first)


def test_lot2_same_format_as_night_batch(lot2):
    night = [json.loads(l) for l in ac.OUTPUT.read_text().splitlines() if l.strip()]
    keys = set().union(*(set(d) for d in night)) - {"depth_m", "altitude_ngf_m"}
    for d in lot2:
        assert set(d) - {"depth_m", "altitude_ngf_m"} == keys, d["id"]
        assert ("depth_m" in d) != ("altitude_ngf_m" in d)
        assert d["measured_object"] in ac.OBJECTS
        assert d["sigma"] >= 0.5 and d["state"] in ("existing", "projected")


def test_lot2_loads_under_its_name(lot2):
    from pipeline.inference.anchors import _read
    ids = {d["id"] for d in _read() if d["batch"] == ac.OUTPUT_APPORTS2.stem}
    assert ids == {d["id"] for d in lot2}


def test_clean_source_facts(lot2, facts):
    """Neither corrected, nor a batch duplicate, nor low confidence, nor a measurement on a drawing (D-015)."""
    for d in lot2:
        for r in d["facts_origin"]:
            f = facts[r]
            assert not f.get("correction") and not f.get("duplicate_batch"), (d["id"], r)
            assert float(f.get("confidence") or 1.0) >= 0.5, (d["id"], r)
            assert f.get("evidence") not in ("measured_image", "measured_on_plan"), (d["id"], r)


def test_elevations_only_if_ngf_written(lot2, facts):
    for d in lot2:
        if "altitude_ngf_m" in d:
            assert d["rule"] in ("altitude", "altitude_relative"), d["id"]
            assert all(ac.datum_written_ngf(facts[r]) for r in d["facts_origin"]), d["id"]
        if d["rule"] == "difference":
            fo, fs = (facts[r] for r in d["facts_origin"])
            assert fo["source_id"] == fs["source_id"] and str(fo["page"]) == str(fs["page"]), d["id"]


def test_projected_widened(lot2):
    for d in lot2:
        if d["state"] == "projected":
            assert d["sigma"] >= 1.0, d["id"]
            assert "project" in d["note"].lower(), d["id"]


def test_platform_gives_the_platform_height(lot2):
    for d in lot2:
        if d["measured_object"] in ("platform", "unknown"):
            assert "platform height" in d["note"], d["id"]


def test_tunnel_outside_station_discarded(facts):
    used = {r for c in ac.TABLE for v in c["facts"].values() for r in (v if isinstance(v, list) else [v])}
    discarded = {r: cat for cat, _, refs in ac.DISCARDED for r in refs}
    for r in TUNNEL:
        assert r in facts, r
        assert r not in used, r
        assert discarded.get(r) == "line point", r


def test_saint_denis_pleyel_platform_written_ngf(lot2, facts):
    d = next(x for x in lot2 if x["station_id"] == "saint_denis_pleyel" and x["line"] == "M14")
    assert d["measured_object"] == "platform" and d["rule"] == "altitude"
    assert d["altitude_ngf_m"] == pytest.approx(9.50)
    assert d["state"] == "projected" and d["sigma"] >= 1.0
    assert "apport_avp_l14n_livret2_b:apport_avp_l14n_livret2_b_008" in d["cross_check"]
    assert not any("p29_3" in r for r in d["facts_origin"])   # rail measured on the profile: cross-check at most


def test_sevran_beaudottes_level_s1(lot2):
    d = next(x for x in lot2 if x["station_id"] == "sevran_beaudottes" and x["line"] == "RER B")
    assert d["altitude_ngf_m"] == pytest.approx(49.0)
    assert d["facts_origin"] == ["apport_avp_l14n_livret2_a:apport_avp_l14n_livret2_a_039"]
    assert "p. 177" in d["note"]


def test_porte_de_saint_cloud_difference_project_1921(lot2, facts):
    d = next(x for x in lot2 if x["station_id"] == "porte_de_saint_cloud" and x["line"] == "M9")
    assert d["rule"] == "difference" and d["measured_object"] == "rail"
    assert d["state"] == "projected" and d["sigma"] >= 1.0
    assert 8.0 < d["depth_m"] < 9.0


def test_croix_de_chavaux_low_confidence_discarded(facts):
    r = "apport_navigateur_divers:andd_ark_001"
    assert r in facts
    assert r in {x for _, _, refs in ac.DISCARDED for x in refs}


def test_vague2_fully_classified(built, facts):
    _, _, non_classes = built
    assert not [k for k in non_classes if k.split(":")[0] in VAGUE2]
