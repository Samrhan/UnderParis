"""Concorde (M1, M8, M12): no quantified equipment found. Only what is written is annotated: the M1 - M12 interchange
(Nord-Sud station lower, under line 1) and the west entrance on rue Royale linked to the car park. Nothing
is drawn: the entries are annotations only (`tracer: false`), the hub keeps its objects."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CORR = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"


def test_table():
    c = {x["id"]: x for x in yaml.safe_load(CORR.read_text())["connections"] if x["hub"] == "concorde"}
    a = c["con_correspondance_m1_m12"]
    assert a["draw"] is False and {"cma_eq_039", "campagne_m1_113"} <= set(a["facts"])
    assert c["con_acces_rue_royale_ouest"]["draw"] is False and "cma_eq_047" in c["con_acces_rue_royale_ouest"]["facts"]


def test_nothing_drawn():
    if not HUBS.exists():
        pytest.skip("outputs missing")
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == "concorde"][0]
    s = {x["id"]: x for x in p["documented_connections"]}
    assert s["con_correspondance_m1_m12"]["status"].startswith("not drawn")
    assert p["objects_models"] == 7 and not any(l.get("doc_id") for l in p["assumed_links"])
