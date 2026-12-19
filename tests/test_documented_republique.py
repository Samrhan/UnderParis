"""République: 1968 interchange hall under the line 5 tracks (10 x 6,60 m written), placed at
« quai L5 direction Pantin - 5,12 m » (written height difference of the 1974 escalator that ends at this platform; start in
the hall assumed); escalators of 5,12 m (L5 Pantin) and 4,16 m (L9 Pont de Sèvres) drawn with their written height
difference; corridor of 4 m by 80 m to the L11 Mairie des Lilas platform (written length imposed, shape assumed)."""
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
HUB = "republique"
Q_L5_PANTIN = "osm:way:313420199"      # OSM platform « Métro 5 - Bobigny »
Q_L9_SEVRES = "osm:way:313667931"      # M9 platform opposite the OSM space « Métro 9 - Mairie de Montreuil »
Q_L11_LILAS = "osm:way:313667978"      # OSM platform « Métro 11 - Mairie des Lilas »


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_hall_under_line_5_table(halls):
    s = halls["rep_salle_correspondance_1968"]
    assert s["hub"] == HUB and s["dimensions"]["written"]
    assert sorted([s["dimensions"]["length_m"], s["dimensions"]["width_m"]]) == [6.6, 10]
    rq = s["floor_level"]["relative_platform"]
    assert rq["dz"] == -5.12 and rq["platform"] == Q_L5_PANTIN and "rep_eq_033" in s["floor_level"]["facts"]
    assert "suppos" in rq["method"], "start of the escalator in the hall: matching not written, stated as assumed"


def test_staircases_and_corridor_table(corresp):
    l5, l9 = corresp["rep_salle_quai_l5_pantin"], corresp["rep_salle_quai_l9_pont_de_sevres"]
    assert l5["written_flight"]["height_difference_m"] == 5.12 and "rep_eq_033" in l5["written_flight"]["facts"]
    assert l9["written_flight"]["height_difference_m"] == 4.16 and "rep_eq_032" in l9["written_flight"]["facts"]
    assert l5["to"]["platform_id"] == Q_L5_PANTIN and l9["to"]["platform_id"] == Q_L9_SEVRES
    c = corresp["rep_couloir_l11_mairie_des_lilas"]
    assert c["written_length_m"] == 80 and c["written_width_m"] == 4 and c["length_imposed"]
    assert c["to"]["platform_id"] == Q_L11_LILAS
    assert corresp["rep_escalier_l11_1935"]["draw"] is False      # path not written: annotation


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def _zq(qid):
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    return float(shapely.get_coordinates(c[c.id == qid].geometry.iloc[0], include_z=True)[0, 2])


def test_hall_placed_under_the_pantin_platform(f):
    s = f[f.doc_id == "rep_salle_correspondance_1968"]
    assert len(s) == 1
    r = s.iloc[0]
    assert r["type"] == "hall" and r.assumed and r.method == "floor_level_converted"
    assert shapely.get_coordinates(r.geometry, include_z=True)[0, 2] == pytest.approx(_zq(Q_L5_PANTIN) - 5.12, abs=0.05)
    assert "5,12 m below platform" in r.doc_part and "assumed" in r.doc_part


@pytest.mark.parametrize("cid,dz", [("rep_salle_quai_l5_pantin", 5.12), ("rep_salle_quai_l9_pont_de_sevres", 4.16)])
def test_escalator_with_written_height_difference(f, cid, dz):
    em = f[(f.doc_id == cid) & (f["type"] == "escalator")]
    assert len(em) == 1 and em.iloc[0].assumed
    c3 = shapely.get_coordinates(em.iloc[0].geometry, include_z=True)
    assert float(np.ptp(c3[:, 2])) == pytest.approx(dz, abs=0.02)
    assert "height difference" in em.iloc[0].doc_part and "written" in em.iloc[0].doc_part
    qid = Q_L5_PANTIN if "l5" in cid else Q_L9_SEVRES
    assert float(c3[:, 2].max()) == pytest.approx(_zq(qid), abs=0.05), "the top of the escalator is at the platform"


def test_l11_corridor_at_written_length_or_refused_by_guards():
    """The 80 m corridor is drawn at its written length, or refused by the guards with the written reason (never forced)."""
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    d = {x["id"]: x for x in p["documented_connections"]}["rep_couloir_l11_mairie_des_lilas"]
    if d["trace"]:      # « tracé documenté refusé … » also starts with « tracé »
        assert d["trace"]["length_corridor_m"] == pytest.approx(80, abs=1.0)
    else:
        assert "refused by the guards" in d["status"] and any("would cut at the same level" in n for n in d["notes"])


def test_impose_length_mechanism():
    """A landing shorter than the written length receives an assumed detour that brings the length in plan to the written value."""
    from pipeline.export import hub_interiors as P
    pts = [(0.0, -500.0, -50.0), (30.0, -500.0, -50.0)]      # far from any track of the model
    notes = []
    pts2, rac2 = P.impose_length({"written_length_m": 80}, pts, set(), notes)
    L = sum(np.hypot(pts2[i + 1][0] - pts2[i][0], pts2[i + 1][1] - pts2[i][1]) for i in range(len(pts2) - 1))
    assert len(pts2) == 3 and L == pytest.approx(80, abs=0.01) and not rac2
    assert any("imposed" in n and "assumed" in n for n in notes)
