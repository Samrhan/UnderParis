"""Odéon (station of the saint_michel_notre_dame hub). Written (RATP bulletin June-July 1972, a single sentence): M4 platforms at
11,20 m and M10 platforms at 6,37 m below ground (4,83 m between them); common landing of the M4 platforms and of the M10 platform towards
Austerlitz, stairs of 22 and 27 steps to the M4 platforms, level gallery to the M10 platform, corridor of about 65 m and
5,44 m escalator. The model has no platform at Odéon and OSM describes no interior space there: nothing is placed;
the entries are kept for what is written, with their reason. No fixed altitude."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "saint_michel_notre_dame"


def test_tables():
    s = {x["id"]: x for x in yaml.safe_load(HALLS.read_text())["halls"]}["ode_palier_commun"]
    assert s["hub"] == HUB and s["station"] == "odeon" and s["place"] is False and "quai" in s["rationale"]
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}
    c = d["ode_couloir_1972"]
    assert c["written_length_m"] == 65 and c["draw"] is False
    assert c["written_height_differences_m"][0]["value"] == pytest.approx(5.44) and "dlc_eq_004" in c["written_height_differences_m"][0]["facts"]
    q = d["ode_palier_quais_m4"]
    assert q["draw"] is False and "22" in q["written_floor_level"]["text"] and "27" in q["written_floor_level"]["text"]
    assert any("4,83" in x for x in s["disagreements"])


def test_nothing_placed():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    st = {x["id"]: x for x in p["documented_halls"]}["ode_palier_commun"]
    assert st["status"].startswith("not placed")
    cd = {x["id"]: x for x in p["documented_connections"]}
    assert not cd["ode_couloir_1972"]["trace"] and not cd["ode_palier_quais_m4"]["trace"]
    if FEATS.exists():
        f = gpd.read_parquet(FEATS)
        assert not len(f[f.doc_id.fillna("").str.startswith("ode_")])
