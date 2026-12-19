"""Gare du Nord: RER mezzanine and stacked halls of the south entrances described by OSM (annotated, elevations from the same text as
checks), La Chapelle corridor updated (facts of 1981-1982, disagreements kept), planned walkways not drawn."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "gare_du_nord"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"] if a["hub"] == HUB}


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_table(annot):
    mz = annot["gdn_mezzanine_rer"]
    assert "osm:relation:10172956" in mz["objects"] and mz["written_length_m"] == 320
    assert mz["checks_dz"][0]["dz"] == pytest.approx(5.0) and {"hl_096", "hl_097"} <= set(mz["checks_dz"][0]["facts"])
    south = annot["gdn_salles_acces_sud"]
    assert {"osm:relation:6109148", "osm:relation:13852076"} <= set(south["objects"])
    assert south["checks_dz"][0]["dz"] == pytest.approx(3.64) and "supposé" in south["matching"]


def test_la_chapelle_updated():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}["gare_du_nord_la_chapelle"]
    assert {"gdn_eq_025", "gdn_eq_033", "gdn_eq_027"} <= set(d["facts"])
    assert any("120" in x for x in d["disagreements"]) and any("1981" in x and "1993" in x for x in d["disagreements"])
    assert not d.get("length_equipment_m"), "no moving walkway in 1981: no equipment length"


def test_annotated_objects(hub):
    f = gpd.read_parquet(FEATS)
    f = f[f.id.str.startswith(f"poles:{HUB}:")]
    h4 = f[f.id == f"poles:{HUB}:osm:relation:10172956"].iloc[0]
    assert h4.doc_id == "gdn_mezzanine_rer" and h4.display_name == "Hall 4" and not h4.assumed
    a = {x["id"]: x for x in hub["documented_annotations"]}
    assert a["gdn_salles_acces_sud"]["annotated_objects"] == 2
    assert all(c["dz_model"] is not None and c["corrected"] is False for x in a.values() for c in x["checks"])
    assert not f.doc_id.astype(str).str.contains("trottoirs_mezzanine").any()
