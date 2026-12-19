"""Gare de l'Est: the chain of written heights (RATP bulletin 1975). The exit corridor is « au niveau du quai de la
ligne 7 direction Ivry » and two 4,25 m escalators rise from it to the concourse: OSM level -1
(halls matched to the concourse, assumed matching) is fitted at « quai M7 + 4,25 m ». It is a written
fixed point of the hub's level scale; a level already held by a model platform is never refitted. The other
written height differences (6 m and 5,65 m from line 4, 3,7 m to the suburban platforms, 4,50 or 4,55 m to the
SNCF gallery) are checks."""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
LVL = ROOT / "data/interim/hubs/written_floor_levels.yaml"
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
ZP = ROOT / "data/interim/parts/z_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "gare_de_l_est"
PAS_PERDUS = "osm:relation:6037971"


def _zq_m7():
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == HUB) & (c["type"] == "platform") & (c.line == "M7") & (c.floor_level < 0)]
    return float(pd.Series([shapely.get_coordinates(g, include_z=True)[0, 2] for g in q.geometry]).median())


def test_written_level_table():
    e = {x["id"]: x for x in yaml.safe_load(LVL.read_text())["floor_levels"]}["gde_level_pas_perdus"]
    assert e["hub"] == HUB and e["level"] == -1 and e["from"] == {"station": HUB, "line": "M7"}
    assert e["dz"] == 4.25 and {"gde_eq_018", "gde_eq_021"} <= set(e["facts"])
    assert "suppos" in e["matching"]


def test_annotations_table():
    a = {x["id"]: x for x in yaml.safe_load(ANNOT.read_text())["annotations"] if x["hub"] == HUB}
    pp = a["gde_salle_pas_perdus"]
    assert PAS_PERDUS in pp["objects"]
    assert {c["dz"] for c in pp["checks_dz"]} >= {4.25, 3.7}
    m4 = a["gde_escaliers_m4_m7"]
    assert {c["dz"] for c in m4["checks_dz"]} >= {6.0}
    assert any("4,55" in d for d in a["gde_galerie_sncf"]["disagreements"]), "4,50 versus 4,55 m: disagreement kept"


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return {x["id"]: x for x in json.loads(HUBS.read_text())["hubs"]}


def test_written_level_applied(hub):
    s = {x["id"]: x for x in hub[HUB]["written_floor_levels"]}["gde_level_pas_perdus"]
    assert s["status"].startswith("applied")
    assert s["z"] == pytest.approx(_zq_m7() + 4.25, abs=0.02)
    assert hub["republique"]["written_floor_levels"] == [], "no other hub touched"


def test_osm_floor_fitted(hub):
    f = gpd.read_parquet(FEATS)
    r = f[f.id == f"poles:{HUB}:{PAS_PERDUS}"].iloc[0]
    assert r.doc_id == "gde_salle_pas_perdus" and r.origin == "osm" and not r.assumed
    z = float(shapely.get_coordinates(r.geometry, include_z=True)[0, 2])
    assert z == pytest.approx(_zq_m7() + 4.25, abs=0.05)
    zr = pd.read_parquet(ZP)
    rule = zr[zr.feature_id == r.id].rule.iloc[0]
    assert "4,25 m written" in rule and "M7" in rule
    t = {x["id"]: x for x in hub[HUB]["documented_annotations"]}["gde_salle_pas_perdus"]
    c = [c for c in t["checks"] if c["written_dz"] == 4.25][0]
    assert abs(c["deviation_m"]) < 0.05


def test_mechanism_refuses_a_level_held_by_a_platform():
    from pipeline.export import hub_interiors as P
    pts = {-2.0: {"z": 39.0}}
    ok, rationale = P.written_floor_level_admissible(-2.0, pts)
    assert not ok and "platform" in rationale
    assert P.written_floor_level_admissible(-1.0, pts)[0]
