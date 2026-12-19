"""Stalingrad (elevated M2, M5, M7): OSM describes no hall there; the model has no platform for M5 and M7 (supports on
the tracks). Written: 1942 underground hall near entrance 1 and the west end of the M5 platforms, linked to the elevated
M2 platforms by fixed stairs and an up escalator; gallery of about 100 m going round the M5 platforms on
the south side; corridor of 60 m x 3 m under line 7 (50 m according to Wikipedia: disagreement kept) and 5,30 m escalator
to the M7 platform towards Mairie d'Ivry (5,27 m in 1970: disagreement kept). The corridor under line 7 is at « appui M7
- 5,30 m »; position and paths assumed; the guards apply."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "data/interim/hubs"
HUBS = T / "hubs.json"
HUB = "stalingrad"


def test_tables():
    s = {x["id"]: x for x in yaml.safe_load((T / "documented_halls.yaml").read_text())["halls"]}["sta_salle_1942"]
    assert s["position"]["access"]["number"] == 1 and "ist_eq_056" in s["facts"] and s["floor_level"]["level"] == -1
    c = {x["id"]: x for x in yaml.safe_load((T / "documented_connections.yaml").read_text())["connections"]}
    m7 = c["sta_couloir_sous_m7"]
    assert m7["written_flight"]["height_difference_m"] == 5.3 and m7["written_floor_level"]["application"]["dz"] == -5.3
    assert m7["written_width_m"] == 3 and any("50" in d and "60" in d for d in m7["disagreements"])
    assert any("5,27" in d for d in m7["disagreements"])
    assert "ist_eq_057" in c["sta_salle_m2"]["facts"] and c["sta_salle_m5"]["existence"] == "inferred"


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_hall_and_links(hub):
    s = {x["id"]: x for x in hub["documented_halls"]}["sta_salle_1942"]
    assert s["status"].startswith("placed")
    c = {x["id"]: x for x in hub["documented_connections"]}
    for k in ("sta_salle_m2", "sta_salle_m5", "sta_couloir_sous_m7"):
        st = c[k]["status"]
        assert st.startswith("drawn (assumed)") or st.startswith("documented path refused by the guards"), (k, st)
    m7 = c["sta_couloir_sous_m7"]
    # relaxed on 2026-12-14: the written level (M7 support - 5,30 m) crosses the M5 track at grade; the path retained is the variant
    # without level, and the deviation of the flight at 5,30 m is reported (never forced)
    if m7["status"].startswith("drawn (assumed)"):
        assert any("5,3 m" in n and "on the path" in n for n in m7["notes"])
        if not m7["trace"]["floor_level"]:
            assert any("variant discarded" in n and "with level" in n for n in m7["notes"])
