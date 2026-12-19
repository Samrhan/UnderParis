"""Porte Maillot: hub described by OSM (complete). Written: section from the Eole impact study (2018, planned state, elevations
from the same figure): finished floor of the RER E platforms +11,770, walkways (level -2) +29,803, M1 platform +28,130; RATP bulletins
1971-1974: hall on the Neuilly side just below the street, linked to the M1 platforms by two side corridors, level difference
corridors - hall 6,20 m. OSM level -2 (walkways, assumed matching) is fitted at « quai RER E + 18,03 m »
(difference of two elevations from the same figure). No fixed altitude."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
LVL = ROOT / "data/interim/hubs/written_floor_levels.yaml"
ANN = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
CANON = ROOT / "data/canonical/features.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "porte_maillot"


def test_level_table():
    e = {x["id"]: x for x in yaml.safe_load(LVL.read_text())["floor_levels"]}["pm_level_coursives"]
    assert e["hub"] == HUB and e["level"] == -2 and e["from"]["line"] == "RER E"
    assert e["dz"] == pytest.approx(29.803 - 11.770, abs=1e-6)
    assert {"apport_eole_eia_2018_069", "apport_eole_eia_2018_074"} <= set(e["facts"])
    assert "supposé" in e["matching"]


def test_annotations_table():
    a = {x["id"]: x for x in yaml.safe_load(ANN.read_text())["annotations"]}
    s = a["pm_salle_neuilly"]
    assert s["hub"] == HUB and "osm:way:1318511014" in s["objects"] and "supposé" in s["matching"]
    assert any(c["dz"] == pytest.approx(6.2) for c in s["checks_dz"])
    g = a["pm_gare_rer_e"]
    assert {c["ngf"] for c in g["checks_ngf"]} >= {11.77, 29.803, 28.13}
    assert any("29,23" in x and "35" in x for x in g["disagreements"]), "depths of the RER E station kept"


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_fit_applied(hub):
    t = {x["id"]: x for x in hub["written_floor_levels"]}["pm_level_coursives"]
    assert t["status"].startswith("applied"), t


def test_gangways_at_platform_plus_height_difference():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    c = gpd.read_parquet(CANON)
    qe = c[(c.station == HUB) & (c["type"] == "platform") & (c.line == "RER E")]
    zq = float(np.median([shapely.get_coordinates(g, include_z=True)[0, 2] for g in qe.geometry]))
    f = gpd.read_parquet(FEATS)
    s = f[f.id == f"poles:{HUB}:osm:relation:18092971"].iloc[0]
    assert float(shapely.get_coordinates(s.geometry, include_z=True)[0, 2]) == pytest.approx(zq + 18.033, abs=0.05)


def test_checks_reported(hub):
    a = {x["id"]: x for x in hub["documented_annotations"]}
    s = a["pm_salle_neuilly"]
    assert s["annotated_objects"] >= 2 and all(c["corrected"] is False for c in s["checks"])
    assert any(c["written_dz"] == pytest.approx(6.2) and c["dz_model"] is not None for c in s["checks"])
    g = a["pm_gare_rer_e"]
    assert len(g["checks_ngf"]) >= 3
