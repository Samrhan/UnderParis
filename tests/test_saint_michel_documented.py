"""Saint-Michel - Notre-Dame: OpenStreetMap already draws the hub. The texts (RATP review Études-Projets 1987 and 1988)
annotate its objects: B-C exchange hall, landing of the south entrance, corridor under rue de la Harpe, Cluny hall, Petit Pont
ticket hall, north entrance, shafts of the B platforms, Xavier-Privas lift. The figure elevations (taken as NGF through
the Documentalist's written cross-check) and the written height differences are CHECKS: deviation reported, nothing is moved."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "saint_michel_notre_dame"
HALL = "osm:relation:13760536"
LANDING_SOUTH = "osm:way:602251056"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"] if a["hub"] == HUB}


def test_ticket_hall_table(annot):
    a = annot["smn_salle_echanges"]
    assert a["objects"] == [HALL] and "suppos" in a["matching"]
    dz = {c["dz"] for c in a["checks_dz"]}
    assert 12.5 in dz, "B platform shafts -> hall: 12,50 m written"
    ngf = {c["ngf"]: c for c in a["checks_ngf"]}
    assert 21.5 in ngf and "smn_eq_046" in ngf[21.5]["facts"]
    assert "recoupement" in a["text_ngf"], "NGF established by the Documentalist's written cross-check: stated as such"


def test_elevations_and_lengths_table(annot):
    assert {c["ngf"] for c in annot["smn_palier_acces_sud"]["checks_ngf"]} == {20.5}
    h = annot["smn_couloir_harpe"]
    assert h["written_length_m"] == 100 and h["written_width_m"] == 6.1
    assert {c["ngf"] for c in h["checks_ngf"]} == {29.7}
    assert {c["ngf"] for c in annot["smn_salle_cluny"]["checks_ngf"]} == {31.7}
    assert {c["ngf"] for c in annot["smn_salle_petit_pont"]["checks_ngf"]} == {32.7}
    n = annot["smn_acces_nord"]
    assert {c["dz"] for c in n["checks_dz"]} >= {4.8, 11.4} and n["written_length_m"] == 50
    assert annot["smn_ascenseur_xavier_privas"]["disagreements"], "OSM stops the lift at the hall; the text says platform B"


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_ngf_checks_exported_never_corrected(hub):
    t = {x["id"]: x for x in hub["documented_annotations"]}
    assert len([k for k in t if k.startswith("smn_")]) >= 8
    c = t["smn_salle_echanges"]["checks_ngf"]
    assert c and all(x["corrected"] is False for x in c)
    x = [x for x in c if x["z_written"] == 21.5][0]
    assert x["z_model"] is not None and x["deviation_m"] == pytest.approx(x["z_model"] - 21.5, abs=0.01)
    ground = [x for x in t["smn_salle_echanges"]["checks_ngf"] if "ground" in x["object"]]
    assert ground, "written ground 35,15 compared with the reference ground of the scale"


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def test_annotated_objects_not_moved(f):
    s = f[f.id == f"poles:{HUB}:{HALL}"].iloc[0]
    assert s.doc_id == "smn_salle_echanges" and not s.assumed and s.origin == "osm"
    z = float(shapely.get_coordinates(s.geometry, include_z=True)[0, 2])
    # adjusted on 2026-12-14 (level -3 fitted on « quai RER B + 12,50 m écrits »): the floor falls 0,01 m from the elevation
    # (21.50) through the written deviation, not through the elevation; so the method and the rule are checked, no longer the distance to the elevation
    assert s.method != "elevation_document", "OSM floor at its level: the written elevation is a check"
    zp = __import__("pandas").read_parquet(ROOT / "data/interim/parts/z_hubs.parquet")
    rule = zp[zp.feature_id == f"poles:{HUB}:{HALL}"].rule.iloc[0]
    assert "21.5" not in rule and "21,5" not in rule, "the written elevation does not enter the floor altitude"
    assert f[f.id == f"poles:{HUB}:{LANDING_SOUTH}"].iloc[0].doc_id == "smn_palier_acces_sud"
    assert len(f[f.doc_id.fillna("").str.startswith("smn_")]) >= 15
    assert not f.id.str.contains(":doc:").any(), "nothing added: the hub is drawn by OSM"


def test_ngf_check_mechanism_unit():
    """An NGF check compares the model's altitude (floor, top of flight, precise platform, ground of the scale) with a written
    elevation; the deviation is model - written."""
    from pipeline.export import hub_interiors as P
    c = P.check_ngf(24.0, "floor of x (model)", {"ngf": 21.5, "facts": ["f"], "text": "t"})
    assert c["deviation_m"] == 2.5 and c["corrected"] is False and c["z_written"] == 21.5
    assert P.check_ngf(None, "object missing", {"ngf": 1.0})["deviation_m"] is None
