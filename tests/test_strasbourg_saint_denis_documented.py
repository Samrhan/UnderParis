"""Strasbourg - Saint-Denis (lines 4, 8, 9). Written: line 8 above line 9, directly above it (bvd_eq_009, bvd_eq_012,
bvd_eq_014); line 4 above lines 8 and 9 (campagne_m4_074); corridor from lines 8/9 to the L4 platform towards
Clignancourt: 4 m wide existing, 6 m and 16 m more planned (1966, completion not written). No quantified deviation
between the lines. The track model contradicts the written order (reported): the corridor is not drawn from the table."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "strasbourg_saint_denis"


def test_written_orders():
    from pipeline.export import hub_interiors as P
    o = {(x["below"], x["above"]) for x in P.KNOWN_ORDERS if x["hub"] == HUB}
    assert ("M9", "M8") in o and ("M8", "M4") in o


def test_annotated_corridor_not_drawn():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}["ssd_couloir_m8m9_quai_m4"]
    assert d["draw"] is False and d["written_width_m"] == 4 and d["state"] == "existing"
    assert any("6 m" in x and "projet" in x for x in d["disagreements"]), "planned width kept, not drawn as existing"
    assert "bvd_eq_001" in d["facts"] and "bvd_eq_003" in d["facts"]


def test_hub_tracked():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    s = {x["id"]: x for x in p["documented_connections"]}["ssd_couloir_m8m9_quai_m4"]
    assert s["status"].startswith("not drawn")
