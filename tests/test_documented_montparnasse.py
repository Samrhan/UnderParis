"""Montparnasse - Bienvenüe: the moving walkway gallery and the metro - rail station exchange hall are drawn by OSM:
annotated (written lengths and height, disagreements kept), neither duplicated nor moved."""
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
HUB = "montparnasse_bienvenue"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"] if a["hub"] == HUB}


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_gallery_and_hall_table(annot):
    g = annot["mpb_galerie_trottoirs"]
    assert {"osm:way:679262559", "osm:way:679474667"} <= set(g["objects"])
    assert g["written_length_m"] == 210 and g["length_equipment_m"]["min"] == 180 and g["length_equipment_m"]["max"] == 185
    assert any("183" in x and "185" in x for x in g["disagreements"])
    s = annot["mpb_salle_echange_gare"]
    assert "osm:way:1063659669" in s["objects"] and "supposé" in s["matching"]
    c = s["checks_dz"][0]
    assert c["dz"] == pytest.approx(4.5) and "mpb_eq_011" in c["facts"]
    assert any("1,50" in x for x in s["disagreements"])


def test_interchange_updated():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}["montparnasse_nord_sud"]
    assert {"mpb_eq_010", "mpb_eq_019", "mpb_eq_039"} <= set(d["facts"])
    assert d["length_equipment_m"]["value"] == 183


def test_annotated_osm_objects_not_duplicated(hub):
    f = gpd.read_parquet(FEATS)
    f = f[f.id.str.startswith(f"poles:{HUB}:")]
    tr = f[f.id == f"poles:{HUB}:osm:way:679474667"].iloc[0]
    assert tr.doc_id == "mpb_galerie_trottoirs" and not tr.assumed and "trottoir" in tr.display_name
    gal = f[f.id == f"poles:{HUB}:osm:way:679262559"].iloc[0]
    assert gal.doc_id == "mpb_galerie_trottoirs" and "trottoirs roulants" in gal.display_name
    assert not f.doc_id.astype(str).str.startswith("montparnasse").any(), "no assumed corridor added"
    a = {x["id"]: x for x in hub["documented_annotations"]}
    lg = {x["object"]: x for x in a["mpb_galerie_trottoirs"]["lengths"]}
    assert "osm:way:679474667" in lg and lg["osm:way:679262559"]["length_object_m"] > 0
    assert a["mpb_salle_echange_gare"]["checks"][0]["dz_model"] is not None
