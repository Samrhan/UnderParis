"""Invalides (M8, M13, RER C): OSM draws the hub (« complet »). The texts (RATP bulletins 1975, 1977, 1980) annotate
its objects, checks only: 5,37 m escalator towards rue de Constantine, 7,75 m shaft with three
escalators (preliminary design of 1977), moving walkways (design lengths 174 / 168 m, 175 m TRAX abandoned:
disagreements kept), 4,74 m interchange stairway from the M8 platform to the M13 platforms (the model puts 9,1 m between these
platforms: reported, tracks not touched). Written order: line 8 is under line 13."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
CORR = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUB = "invalides"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"] if a["hub"] == HUB}


def test_tables(annot):
    assert {c["dz"] for c in annot["ist_inv_escalier_constantine"]["checks_dz"]} == {5.37}
    assert {c["dz"] for c in annot["ist_inv_gaine"]["checks_dz"]} == {7.75}
    t = annot["ist_inv_galerie_trottoirs"]
    assert t["length_equipment_m"]["min"] == 168 and t["length_equipment_m"]["max"] == 174
    assert any("175" in d for d in t["disagreements"]) and any("projet" in d for d in t["disagreements"])
    m = annot["ist_inv_corresp_m8_m13"]
    assert {c["dz"] for c in m["checks_dz"]} == {4.74} and "hl_090" in m["facts"]
    c = {x["id"]: x for x in yaml.safe_load(CORR.read_text())["connections"]}["invalides_rer_c_metro"]
    assert c["state"] == "existing" and "ist_eq_034" in c["facts"] and c["disagreements"]


def test_known_order():
    from pipeline.export import hub_interiors as P
    assert any(o["hub"] == HUB and o["below"] == "M8" and o["above"] == "M13" for o in P.KNOWN_ORDERS)


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_checks_reported(hub):
    t = {x["id"]: x for x in hub["documented_annotations"]}
    m = t["ist_inv_corresp_m8_m13"]["checks"][0]
    assert m["dz_model"] > 8 and m["deviation_m"] > 3 and m["corrected"] is False, "9,1 m in the model versus 4,74 m written"
    assert t["ist_inv_escalier_constantine"]["checks"][0]["dz_model"] is not None
    assert t["ist_inv_galerie_trottoirs"]["lengths"], "length of the OSM walkways compared with the design values"
    assert hub["objects_models"] == 106 and hub["quality"] == "complete"
    f = gpd.read_parquet(FEATS)
    assert not f.id.str.startswith(f"poles:{HUB}:doc:").any(), "nothing added"
