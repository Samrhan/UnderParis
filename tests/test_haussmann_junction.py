"""Haussmann - Saint-Lazare (hub saint_lazare_auber_opera): documented Caumartin hall (existence, area and vault
depth written; shape and position assumed) and Haussmann - Saint-Lazare <-> Havre-Caumartin link starting from the south side
of the station, in line with rue de Caumartin (batch haussmann_auber_jonction: hsl_j_*). No length is written."""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
SRC_BATCH = ROOT / "data/interim/new_sources/haussmann_auber_jonction.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
ZV = ROOT / "data/interim/parts/z_hubs.parquet"
HUB = "saint_lazare_auber_opera"
HALL = "haussmann_hall_caumartin"


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_hall_caumartin_table(halls):
    s = halls[HALL]
    assert s["hub"] == HUB and s["station"] == "haussmann_saint_lazare"
    all = set(s["facts"]) | set(s["dimensions"].get("facts") or []) | set(s["position"]["facts"]) | set(s["floor_level"].get("facts") or [])
    assert {"hsl_j_009", "hsl_j_001", "hsl_j_002", "hsl_j_012", "hsl_j_016"} <= all
    assert s["dimensions"]["surface_m2"] == 2400 and not s["dimensions"].get("length_m")
    assert s["floor_level"]["depth_under_ground"]["value"] == 10 and s["floor_level"]["depth_under_ground"]["object"] == "voûte"
    assert s["position"]["access"]["display_name"] == "Georges Berry"
    d = " ".join(s.get("disagreements") or [])
    assert "225" in d and "255" in d, "station length 225 / 255 m: disagreement kept"
    ids = {x["id"] for x in yaml.safe_load(SRC_BATCH.read_text())["sources"]}
    assert set(s["source_ids"]) <= ids | {"wikipedia_fr:Gare d'Haussmann - Saint-Lazare"}


def test_corrected_haussmann_link_table(corresp):
    h = corresp["haussmann_havre_caumartin_m9"]
    assert h["from"].get("hall") == HALL and h["from"].get("elevation") != "east", "hsl_j_016: not the east end of the platforms"
    assert {"hsl_j_012", "hsl_j_016", "hsl_j_031", "hsl_j_032", "auber_c_036"} <= set(h["facts"])
    assert {"enpc_eole_symphonie_technique_sous_sol", "stephanelarue_havre_caumartin_2027"} <= set(h["source_ids"])
    assert h["written_length_m"] is None
    dates = " ".join(h["dates"])
    assert "2027" in dates and "2029" in dates and "1999" in dates


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def test_hall_caumartin_exported(f):
    from pipeline.adapters.terrain import altitude
    s = f[(f.doc_id == HALL) & (f["type"] == "hall")]
    assert len(s) == 1
    r = s.iloc[0]
    assert r.method == "heuristic" and r.assumed
    assert r.geometry.area == pytest.approx(2400, rel=0.01), "written area 2 400 m², shape assumed"
    assert "assumed" in r.doc_part and "2 400" in r.doc_part.replace(" ", " ")
    c = r.geometry.centroid
    zf = float(shapely.get_coordinates(r.geometry, include_z=True)[0, 2])
    ground = float(np.asarray(altitude(np.array([c.x]), np.array([c.y])), float)[0])
    assert zf + float(r.height) == pytest.approx(ground - 10.0, abs=0.05), "vault written at 10 m below ground"
    z = pd.read_parquet(ZV)
    assert "10 m below the ground" in " ".join(z[z.feature_id == r.id].rule.astype(str))


def test_link_starts_from_the_south_side_of_the_hall(f):
    hall = f[(f.doc_id == HALL) & (f["type"] == "hall")].geometry.iloc[0]
    m = f[(f.doc_id == "haussmann_havre_caumartin_m9") & f["type"].isin(["corridor", "stair", "escalator"])]
    assert (m["type"] == "corridor").any()
    pts = np.vstack([shapely.get_coordinates(g) for g in m.geometry])
    d = [shapely.Point(p).distance(shapely.force_2d(hall).exterior) for p in pts]
    p0 = pts[int(np.argmin(d))]
    assert min(d) < 1.0, "the corridor starts from the edge of the Caumartin hall"
    assert p0[1] < hall.centroid.y, "start from the south side of the hall (hsl_j_012)"
