"""Gare d'Austerlitz: the line 10 distribution hall (dimensioned sketch of 1977, datum not written) is 6,85 m above
platform 1 (28.55 - 21.70, same figure). OpenStreetMap does not describe it (its underground halls are those of the RER C):
it is added as a documented hall at « quai M10 du modèle + 6,85 m » (position and footprint assumed), linked to the
M10 platform and to entrance 1 Boulevard de l'Hôpital (5,72 to 5,92 m written below the stair heads). The exchange hall of the
RER C, under the tracks (named levels of 1969), is annotated."""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "gare_d_austerlitz"


def _zq_m10():
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == HUB) & (c["type"] == "platform") & (c.line == "M10")]
    return float(pd.Series([shapely.get_coordinates(g, include_z=True)[0, 2] for g in q.geometry]).median())


def test_tables():
    s = {x["id"]: x for x in yaml.safe_load(HALLS.read_text())["halls"]}["aus_salle_distribution_m10"]
    rq = s["floor_level"]["relative_platform"]
    assert rq["line"] == "M10" and rq["dz"] == 6.85 and "aus_eq_020" in s["floor_level"]["facts"]
    assert not s["dimensions"]["written"]
    c = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"] if x["hub"] == HUB}
    assert {"aus_salle_m10_quai", "aus_salle_m10_acces_hopital"} <= set(c)
    a = {x["id"]: x for x in yaml.safe_load(ANNOT.read_text())["annotations"] if x["hub"] == HUB}
    assert "osm:relation:6113098" in a["aus_salle_echanges_rer_c"]["objects"]


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_hall_fitted_to_the_platform(hub):
    f = gpd.read_parquet(FEATS)
    r = f[(f.id.str.startswith(f"poles:{HUB}:")) & (f.doc_id == "aus_salle_distribution_m10")]
    assert len(r) == 1 and r.iloc[0].assumed and r.iloc[0].method == "floor_level_converted"
    z = float(shapely.get_coordinates(r.iloc[0].geometry, include_z=True)[0, 2])
    assert z == pytest.approx(_zq_m10() + 6.85, abs=0.05)
    assert "6,85 m above the platforms" in r.iloc[0].doc_part


def test_links_drawn_or_refused(hub):
    d = {x["id"]: x for x in hub["documented_connections"]}
    for i in ("aus_salle_m10_quai", "aus_salle_m10_acces_hopital"):
        assert d[i]["trace"] or "refus" in d[i]["status"]
    t = {x["id"]: x for x in hub["documented_annotations"]}
    assert t["aus_salle_echanges_rer_c"]["annotated_objects"] >= 1
