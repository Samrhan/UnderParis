"""Étoile: link from the Carnot hall -> « proche » RER A platform by a « descente d'abord » (flight within the hall footprint,
then landing at platform level), tried as a last resort; the guards remain applied (nothing is forced)."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely

ROOT = Path(__file__).resolve().parents[1]
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "charles_de_gaulle_etoile"


@pytest.fixture(scope="module")
def doc():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    return {x["id"]: x for x in p["documented_connections"]}


def test_carnot_rer_close_drawn_through_the_hall(doc):
    d = doc["etoile_carnot_rer_proche"]
    assert d["status"].startswith("drawn (assumed)")
    f = gpd.read_parquet(FEATS)
    s = f[f.doc_id == "etoile_salle_carnot"].iloc[0].geometry
    v = f[(f.doc_id == "etoile_carnot_rer_proche") & (f["type"] == "stair")]
    assert len(v) == 1
    g = v.iloc[0].geometry
    # the flight is within the hall footprint and descends from the hall floor
    assert shapely.force_2d(s).buffer(0.5).contains(shapely.force_2d(g))
    z = shapely.get_coordinates(g, include_z=True)[:, 2]
    assert z.max() == pytest.approx(shapely.get_coordinates(s, include_z=True)[0, 2], abs=0.05)
    assert "within the hall footprint" in " ".join(d["notes"]) or "within the hall footprint" in v.iloc[0].doc_part


def test_guards_always_applied(doc):
    # the opposite platform remains refused: nothing is written about passing over or under the tracks
    assert doc["etoile_carnot_rer_oppose"]["status"].startswith("documented path refused")
