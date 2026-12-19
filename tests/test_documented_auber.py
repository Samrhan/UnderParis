"""Auber (hub saint_lazare_auber_opera): documented exchange hall and mezzanines (platform footprint, level written
relative to the platform), stacked Auber - Opéra galleries with moving walkways and escalators at the Opéra
end (written height differences), documented link Haussmann - Saint-Lazare <-> Havre-Caumartin (line 9)."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "saint_lazare_auber_opera"


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_auber_ticket_hall_table(halls):
    s = halls["auber_salle_echanges"]
    assert s["hub"] == HUB and s["position"]["placement"] == "footprint_platforms"
    assert s["floor_level"]["relative_platform"]["dz"] == 5.2 and "hlra_026" in s["floor_level"]["facts"]
    assert s.get("disagreements"), "disagreement 5,20 m (section) / 9,20 m (31,40 - 22,20) to keep"
    mez = [x for x in halls.values() if x["id"].startswith("auber_mezzanine_")]
    assert len(mez) == 3 and all(x["floor_level"]["relative_platform"]["dz"] == 8.7 for x in mez)


def test_auber_opera_and_haussmann_table(corresp):
    sup = corresp["auber_opera_galerie_superieure"]
    assert {"hlra_037", "hlra_038"} <= set(sup["facts"])
    assert sup["written_floor_level"]["application"]["dz"] == pytest.approx(9.2)
    esc = corresp["auber_opera"]["stairs_extremity"]
    assert sorted(e["height_difference_m"] for e in esc["elements"]) == [11.5, 17.1, 20.3] and "hl_061" in esc["facts"]
    h = corresp["haussmann_havre_caumartin_m9"]
    assert "auber_c_036" in h["facts"] and h["state"] == "existing" and h["draw"]


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def test_auber_hall_above_the_platforms(f):
    s = f[f.doc_id == "auber_salle_echanges"]
    assert len(s) == 1
    r = s.iloc[0]
    assert r["type"] == "hall" and "écrit" in r.doc_part and "assumed" in r.doc_part
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == "auber") & (c["type"] == "platform") & c.line.astype(str).str.contains("RER A")]
    zq = float(np.median([shapely.get_coordinates(g, include_z=True)[0, 2] for g in q.geometry]))
    assert shapely.get_coordinates(r.geometry, include_z=True)[0, 2] == pytest.approx(zq + 5.2, abs=0.05)
    band = shapely.union_all([shapely.force_2d(g) for g in q.geometry])
    assert shapely.force_2d(r.geometry).intersection(band).area > 0.8 * band.area
    assert len(f[f.doc_id.astype(str).str.startswith("auber_mezzanine_") & (f["type"] == "hall")]) == 3


def test_stacked_galleries_and_staircases(f):
    inf = f[(f.doc_id == "auber_opera") & (f["type"] == "corridor")]
    sup = f[(f.doc_id == "auber_opera_galerie_superieure") & (f["type"] == "corridor")]
    assert len(inf) and len(sup)
    z = lambda d: max(float(np.median(shapely.get_coordinates(g, include_z=True)[:, 2])) for g in d.geometry)
    assert z(sup) - z(inf) == pytest.approx(4.0, abs=0.05)
    assert inf.display_name.str.contains("trottoirs roulants").any()
    em = f[(f.doc_id == "auber_opera") & (f["type"] == "escalator")]
    dz = sorted(round(float(np.ptp(shapely.get_coordinates(g, include_z=True)[:, 2])), 1) for g in em.geometry)
    assert len(em) == 3 and all(em.assumed)
    assert dz == [11.5, 17.1, 20.3] or "plafonné" in " ".join(em.doc_part.astype(str))


def test_haussmann_havre_caumartin_link():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    d = {x["id"]: x for x in p["documented_connections"]}["haussmann_havre_caumartin_m9"]
    assert d["status"].startswith("drawn")
