"""La Défense: exchange hall, Faille, Grande Arche emergence and RER E interchanges described by OSM: annotated
(written height differences as checks, never imposed); level scale not corrected (deviation reported)."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "la_defense"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"] if a["hub"] == HUB}


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_table(annot):
    assert {"ldf_salle_echanges", "ldf_faille", "ldf_emergence_grande_arche", "ldf_corr_rer_a", "ldf_corr_ouest"} <= set(annot)
    dz = {k: a["checks_dz"][0]["dz"] for k, a in annot.items() if a.get("checks_dz")}
    assert dz["ldf_faille"] == pytest.approx(20.55) and dz["ldf_emergence_grande_arche"] == pytest.approx(24.73)
    assert dz["ldf_corr_rer_a"] == pytest.approx(5.67) and dz["ldf_corr_ouest"] == pytest.approx(17.71)
    assert "apport_eole_eia_2018_045" in annot["ldf_faille"]["facts"]
    assert any("57,74" in x for x in annot["ldf_emergence_grande_arche"]["disagreements"])
    for a in annot.values():
        assert "supposé" in a["matching"]


def test_annotated_objects_and_checks(hub):
    f = gpd.read_parquet(FEATS)
    f = f[f.id.str.startswith(f"poles:{HUB}:")]
    fa = f[f.id == f"poles:{HUB}:osm:way:1318134668"].iloc[0]
    assert fa.doc_id == "ldf_faille" and "Faille" in fa.display_name and not fa.assumed
    a = {x["id"]: x for x in hub["documented_annotations"]}
    assert not any(x["missing"] for x in a.values())
    for x in a.values():
        for c in x["checks"]:
            assert c["dz_model"] is not None and c["corrected"] is False
    # no assumed object added for this hub by the texts
    assert not f[f.assumed & f.doc_id.notna()].doc_id.astype(str).str.startswith("ldf").any()
