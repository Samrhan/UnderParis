"""Candidates « ap_ » taken from the user's contributions (D-022), prepared by pipeline/inference/campaign_anchors.py.

They go into a separate batch (`campagne_apports`), in the same format as `campagne_nuit`; none enters the model
without a Verifier verdict.
"""
from __future__ import annotations

import json
import re

import pytest

from pipeline.inference import campaign_anchors as ac

BATCH = ac.OUTPUT_CONTRIBUTIONS
RATIONALE = "data/interim/document-reader/apport_*.jsonl"


@pytest.fixture(scope="module")
def batch():
    if not BATCH.exists():
        pytest.skip("campagne_apports batch missing (run pipeline.inference.campaign_anchors)")
    return [json.loads(l) for l in BATCH.read_text().splitlines() if l.strip()]


@pytest.fixture(scope="module")
def facts():
    return ac.read_facts()


@pytest.fixture(scope="module")
def built():
    if not (ac.ROOT / "data/interim/model/rail_stations.parquet").exists():
        pytest.skip("model absent")
    return ac.build(write=False)


def test_contributions_are_read(facts):
    assert RATIONALE in ac.FILES
    for stem in ("apport_eole_eia_2018", "apport_gares_poles", "apport_divers"):
        assert any(k.startswith(stem + ":") for k in facts), stem


def test_ap_ids_in_table_and_cn_unchanged():
    ids = [c["id"] for c in ac.TABLE]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"(cn|ap)_\d{3}", i) for i in ids)
    assert any(i.startswith("ap_") for i in ids)


def test_contributions_batch_carries_only_ap(batch):
    assert batch
    assert all(d["id"].startswith("ap_") for d in batch)
    night = [json.loads(l) for l in ac.OUTPUT.read_text().splitlines() if l.strip()]
    assert all(d["id"].startswith("cn_") for d in night)


def test_same_format_as_night_batch(batch):
    night = [json.loads(l) for l in ac.OUTPUT.read_text().splitlines() if l.strip()]
    keys_night = set().union(*(set(d) for d in night)) - {"depth_m", "altitude_ngf_m"}
    for d in batch:
        assert set(d) - {"depth_m", "altitude_ngf_m"} == keys_night, d["id"]
        assert ("depth_m" in d) != ("altitude_ngf_m" in d)
        assert d["measured_object"] in ac.OBJECTS
        assert d["sigma"] >= 0.5 and d["state"] in ("existing", "projected")


def test_batch_loads_under_its_name(batch):
    from pipeline.inference.anchors import _read
    ids = {d["id"] for d in _read() if d["batch"] == BATCH.stem}
    assert ids == {d["id"] for d in batch}


def test_source_facts_neither_corrected_nor_duplicated(batch, facts):
    for d in batch:
        for r in d["facts_origin"] + d.get("cross_check", []):
            assert r in facts, (d["id"], r)
        for r in d["facts_origin"]:
            assert not facts[r].get("correction"), (d["id"], r)
            assert not facts[r].get("duplicate_batch"), (d["id"], r)


def test_batch_duplicate_is_refused():
    facts = {"x:a": {"id": "a", "value": 10.0, "unit": "m NGF", "source_id": "s", "page": 1, "state": "existing",
                     "duplicate_batch": "autre lot"}}
    c = dict(id="ap_999", station_id="s", line="M1", object="platform", rule="altitude", facts={"values": ["x:a"]},
             sigma_min=0.5, rationale_sigma="", note="", cross_check=[])
    with pytest.raises(ValueError, match="duplicate"):
        ac.build_candidate(c, facts)


def test_elevations_only_if_ngf_written(batch, facts):
    for d in batch:
        if "altitude_ngf_m" not in d:
            continue
        assert d["rule"] in ("altitude", "altitude_relative"), d["id"]
        for r in d["facts_origin"]:
            assert ac.datum_written_ngf(facts[r]), (d["id"], r)
            assert "non écrit" not in str(facts[r].get("unit")), (d["id"], r)


def test_differences_same_document_same_page(batch, facts):
    for d in batch:
        if d["rule"] != "difference":
            continue
        fo, fs = (facts[r] for r in d["facts_origin"])
        assert fo["source_id"] == fs["source_id"] and str(fo["page"]) == str(fs["page"]), d["id"]
        assert abs(d["depth_m"] - (float(fs["value"]) - float(fo["value"]))) < 1e-6


def test_projected_sigma_without_the_10_percent(batch, facts):
    """The `sigma` field of the Eole 2018 facts follows « +10 % pour un état projeté »: it is not taken over for an elevation."""
    for d in batch:
        fs = [facts[r] for r in d["facts_origin"]]
        if d["rule"] in ("altitude", "difference") and any(f.get("sigma_reading") is not None for f in fs):
            floor = next(c["sigma_min"] for c in ac.TABLE if c["id"] == d["id"])
            expected = floor + (ac.PROJECTED_INCREASE if d["state"] == "projected" else 0.0)
            assert d["sigma"] <= max(expected, max(float(f.get("sigma_reading") or 0) for f in fs)) + 1e-6, d["id"]
            assert d["sigma"] < 2.6, d["id"]


def test_porte_maillot_rer_e_rereads_the_rail_elevation(batch, facts):
    d = next((x for x in batch if x["station_id"] == "porte_maillot" and x["line"] == "RER E"), None)
    assert d is not None
    assert d["measured_object"] == "rail"
    assert d["altitude_ngf_m"] == pytest.approx(float(facts[d["facts_origin"][0]]["value"]))


def test_nothing_unclassified_and_contributions_classified(built, facts):
    kept, discarded, non_classes = built
    assert non_classes == []
    used = {r for c in ac.TABLE for v in c["facts"].values() for r in (v if isinstance(v, list) else [v])}
    used |= {r for c in ac.TABLE for r in c["cross_check"]}
    discarded_facts = {r for _, _, refs in ac.DISCARDED for r in refs}
    for k, d in facts.items():
        if k.startswith("apport_") and ac.examinable(d):
            assert k in used | discarded_facts, k


def test_build_separates_the_two_batches(built):
    kept, _, _ = built
    ids = {l["id"] for l, _ in kept}
    assert any(i.startswith("ap_") for i in ids) and any(i.startswith("cn_") for i in ids)
    for l, _ in kept:
        expected = "user contributions (D-022)" if l["id"].startswith("ap_") else "night campaign (D-021)"
        assert l["batch_origin"] == expected
