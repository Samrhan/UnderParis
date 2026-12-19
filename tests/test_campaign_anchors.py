"""Batch of anchors « campagne_nuit » (pipeline/inference/campaign_anchors.py): light checks."""
from __future__ import annotations

import json
import re

import pytest

from pipeline.inference import campaign_anchors as ac

BATCH = ac.OUTPUT


@pytest.fixture(scope="module")
def batch():
    if not BATCH.exists():
        pytest.skip("campagne_nuit batch missing (run pipeline.inference.campaign_anchors)")
    return [json.loads(l) for l in BATCH.read_text().splitlines() if l.strip()]


@pytest.fixture(scope="module")
def facts():
    return ac.read_facts()


def test_batch_loads(batch):
    assert batch
    from pipeline.inference.anchors import _read
    ids = {d["id"] for d in _read() if d["batch"] == "campagne_nuit"}
    assert ids == {d["id"] for d in batch}
    for d in batch:
        assert d["measured_object"] in ("rail", "platform", "vault", "invert", "unknown")
        assert ("depth_m" in d) != ("altitude_ngf_m" in d)
        assert d["station_id"] and d["line"] and d["source_id"] and d["quote"]
        assert d["sigma"] >= 0.5 and d["state"] in ("existing", "projected")


def test_unique_ids(batch):
    ids = [d["id"] for d in batch]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("cn_") for i in ids)


def test_each_candidate_refers_to_existing_facts(batch, facts):
    for d in batch:
        assert d["facts_origin"], d["id"]
        for r in d["facts_origin"] + d.get("cross_check", []):
            assert r in facts, (d["id"], r)
        for r in d["facts_origin"]:
            assert not facts[r].get("correction"), (d["id"], r, "fact corrected by a Reader")


def test_no_elevation_from_an_old_elevation_value(batch, facts):
    for d in batch:
        if "altitude_ngf_m" not in d:
            continue
        assert d["rule"] in ("altitude", "altitude_relative"), d["id"]
        f0 = facts[d["facts_origin"][0]]
        assert "NGF" in str(f0.get("unit")), d["id"]
        assert not re.search(r"non dit|cote 1[89]\d\d|Lallemand|repère local", str(f0.get("unit"))), d["id"]
        for r in d["facts_origin"]:
            assert not r.startswith(("genie_civil_", "hervieu_")), (d["id"], r)


def test_difference_of_two_elevations_from_the_same_document(batch, facts):
    for d in batch:
        if d["rule"] != "difference":
            continue
        fo, fs = (facts[r] for r in d["facts_origin"])
        assert fo["source_id"] == fs["source_id"], d["id"]
        assert d["evidence"] == "elevation_on_plan"
        assert abs(d["depth_m"] - (float(fs["value"]) - float(fo["value"]))) < 1e-6


def test_stations_exist_in_the_model(batch):
    import pandas as pd
    f = ac.ROOT / "data/interim/model/rail_stations.parquet"
    if not f.exists():
        pytest.skip("model absent")
    stl = pd.read_parquet(f)
    keys = set(zip(stl.station_id, stl.line))
    assert all((d["station_id"], d["line"]) in keys for d in batch)
