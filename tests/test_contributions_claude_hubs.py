"""Third batch of contributions integrated into the hubs: 78 new facts read by Claude (API), second reader of the 117
Antigravity documents, retained one by one by the Verifier (D-031, reports/verification/apports_claude.md).

What these tests hold:
- guard at loading: a cl_ap_ identifier missing from the retained facts makes the table that cites it fail;
- provenance « lu par Claude (API), vérifié »;
- complete and justified triage (each fact: integrated, or reason); Pyramides: hub not exported;
- written vertical links of the batch: tracked in poles.json (drawn or refused with a reason), never invented without
  a written position or levels;
- Châtelet-Les Halles: the written track order is COMPARED with the model's (the pilot is not modified);
- nothing on the rail: no cl_ap_ in the anchors nor in the fitted levels.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[1]
KEPT = ROOT / "data/interim/document-reader/apports_claude_retenus.jsonl"
HUBS = ROOT / "data/interim/hubs"


def _kept():
    return {json.loads(l)["id"]: json.loads(l) for l in KEPT.read_text().splitlines() if l.strip()}


def _cited(obj):
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _cited(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _cited(v)]
    return [obj] if isinstance(obj, str) and obj.startswith("cl_ap_") else []


def test_guard_and_provenance():
    with pytest.raises(AssertionError):
        P.verify_contributions(["cl_ap_9999"], "trial")
    P.verify_contributions(["cl_ap_0158", "opus_anciens_b_029", "agy_ap_0542"], "trial")
    pv = P.provenance_contributions(["cl_ap_0158", "hl_036"])
    assert [p["fact"] for p in pv] == ["cl_ap_0158"] and pv[0]["reading"] == "read by Claude (API), verified"
    assert len(pv[0]["quote"].split()) <= 12
    assert "read by Claude (API)" in P.mention_contributions(["cl_ap_0158"])


def test_cited_facts_retained_and_existing():
    ret = _kept()
    for f in HUBS.glob("*.yaml"):
        for x in _cited(yaml.safe_load(f.read_text())):
            assert x in ret, (f.name, x)
    lv = yaml.safe_load((HUBS / "vertical_links_written.yaml").read_text())["links"]
    for e in lv:
        for x in _cited(e):
            assert ret[x]["state"] == "existing", (e["id"], x)


def test_batch_links_tracked():
    lv = yaml.safe_load((HUBS / "vertical_links_written.yaml").read_text())["links"]
    of_batch = [e for e in lv if _cited(e)]
    assert {"smn_rer_c_ascenseur_ajoute", "smn_rer_c_escaliers_mecaniques_ajoutes", "den_ascenseur_quai_sud",
            "mdl_ascenseur_m11"} <= {e["id"] for e in of_batch}
    hubs = json.loads((HUBS / "hubs.json").read_text())["hubs"]
    tracked = {t["id"]: t for p in hubs for t in p.get("vertical_links_written", [])}
    for e in of_batch:
        t = tracked[e["id"]]
        assert t["status"].startswith(("drawn", "refused")) and t["corrected"] is False
        assert t["contributions"] and all(a["reading"] == "read by Claude (API), verified" for a in t["contributions"] if a["fact"].startswith("cl_ap_"))
        if not e.get("position"):
            assert t["status"].startswith("refused")


def test_complete_sorting():
    from pipeline.export import contributions_claude_sorting as T
    t = {x["id"]: x for x in T.sort(write=False)}
    ret = _kept()
    assert set(t) == set(ret)
    for x in t.values():
        assert (x["decision"] == "integrated") == bool(x["cited_by"])
        assert x["rationale"] or x["cited_by"]
        assert x["rail"] is False or x["decision"] == "not integrated"
    assert "hub not exported" in t["cl_ap_0103"]["rationale"] or "sans intérieur" in t["cl_ap_0103"]["rationale"]
    assert sum(x["decision"] == "integrated" for x in t.values()) >= 5


def test_chatelet_track_order_compared():
    from pipeline.export import contributions_claude_sorting as T
    c = T.order_tracks_chatelet()
    assert c["written"] == ["1A", "1B", "3", "Z", "4", "2B", "2A"]
    assert len(c["model"]) == 7 and c["verdict"] in ("agrees", "agrees (read the other way)", "differs")
    t = {x["id"]: x for x in T.sort(write=False)}
    assert c["verdict"] in t["cl_ap_0055"]["rationale"]


def test_nothing_on_the_rail():
    a = pd.read_parquet(ROOT / "data/interim/anchors.parquet")
    assert not a.astype(str).apply(lambda s: s.str.contains("cl_ap_")).any().any()
    assert not _cited(yaml.safe_load((HUBS / "written_floor_levels.yaml").read_text()))
    assert not _cited(yaml.safe_load((HUBS / "written_checks.yaml").read_text())), "no fact of the batch is a hub height difference"
