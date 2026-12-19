"""Catacombs of Paris: PUBLIC visitor route only (pipeline.export.catacombs).

Written before the code. Two families:
  1. constructed cases (always run): written steps, inferred step height, assumed route under the street,
     objects and labels, check of the overlaps with the network structures, public perimeter;
  2. real data (data/interim/catacombs, Ville de Paris street network, canonical model): skipped with the reason
     if they are missing. Nothing is written in data/.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely

from pipeline import schema
from pipeline.gauges import G, table

ROOT = Path(__file__).resolve().parents[1]


def _C():
    from pipeline.export import catacombs as C
    return C


FACTS = [
    {"id": "cat_001", "type": "depth", "value": 20, "unit": "m", "sigma": 2.0, "source_id": "site"},
    {"id": "cat_006", "type": "link", "value": 131, "unit": "treads", "measured_object": "escalier de descente",
     "source_id": "site"},
    {"id": "cat_007", "type": "link", "value": 112, "unit": "treads", "measured_object": "escalier de remontée",
     "source_id": "site"},
    {"id": "cat_008", "type": "link", "value": 130, "unit": "treads", "measured_object": "escalier de descente",
     "source_id": "parisfr"},
    {"id": "cat_010", "type": "link", "value": 131, "unit": "treads", "measured_object": "escalier de descente",
     "source_id": "site"},
    {"id": "cat_011", "type": "link", "value": 130, "unit": "treads", "measured_object": "escalier de descente",
     "source_id": "wikipedia"},
    {"id": "cat_012", "type": "dimension", "value": 1500, "unit": "m", "source_id": "site"},
]


# ------------------------------------------------------------------------------------------- 1. cas construits
def test_own_layer_distinct_from_quarries():
    assert "catacombs" in schema.LAYERS and "quarries" in schema.LAYERS
    assert _C().LAYER == "catacombs"


def test_written_steps_and_disagreement():
    """131 (official site, two pages) and 130 (paris.fr, Wikipédia): both kept, median 130,5; 112 everywhere."""
    m = _C().treads(FACTS)
    d, r = m["descente"], m["remontee"]
    assert set(d["values"]) == {130, 131} and d["median"] == 130.5 and d["kept"] == 131
    assert sorted(d["facts"]) == ["cat_006", "cat_008", "cat_010", "cat_011"]
    assert d["sigma"] >= 1.0                       # widened to the deviation between the sources
    assert set(r["values"]) == {112} and r["median"] == 112 and r["kept"] == 112


def test_step_height_inferred_within_gauge():
    """Inferred (height difference / number of steps), not measured; within the range of old steps."""
    C = _C()
    g = table()["pieton_marche_hauteur"]
    for n in (130.5, 112):
        h = C.height_tread(20.0, n)
        assert h == pytest.approx(20.0 / n, abs=1e-3)
        assert float(g["min"]) <= h <= float(g["max"])
    assert C.check_tread(0.25) is False and C.check_tread(0.16) is True


def _streets():
    L = shapely.LineString
    return gpd.GeoDataFrame({"display_name": ["Rue A", "Rue B", "Rue C", "Rue D"]},
                            geometry=[L([(0, 0), (0, 100)]), L([(0, 100), (300, 100)]),
                                      L([(0, 0), (300, 0)]), L([(300, 0), (300, 100)])], crs=2154)


def test_shortest_path_under_streets_from_written_street():
    C = _C()
    t = C.assumed_trace(_streets(), shapely.Point(5, 20), shapely.Point(305, 90), "Rue A")
    assert [n for n, _ in t["streets"]] == ["Rue A", "Rue B", "Rue D"]
    assert [round(l) for _, l in t["streets"]] == [80, 300, 10]
    assert t["length"] == pytest.approx(400.0, abs=0.5)        # 5 + 80 + 300 + 10 + 5: no detour added
    c = shapely.get_coordinates(t["geometry"])
    assert tuple(c[0]) == (5, 20) and tuple(c[-1]) == (305, 90)


def test_path_starts_from_written_street_even_if_another_is_closer():
    C = _C()
    t = C.assumed_trace(_streets(), shapely.Point(5, 3), shapely.Point(305, 90), "Rue A")
    assert t["streets"][0][0] == "Rue A"


def _objects():
    C = _C()
    trace = {"geometry": shapely.LineString([(0, 0), (200, 0), (400, 0)]), "streets": [("Rue A", 400.0)],
             "length": 400.0, "joins": (0.0, 0.0)}
    ground = lambda x, y: np.full(np.shape(x), 60.0)
    return C.build_objects((0.0, 0.0), (400.0, 0.0), trace, ground, FACTS)


def test_objects_and_labels():
    feats, zrows, nodes, arcs = _objects()
    types = sorted(f["type"] for f in feats)
    assert types == ["access", "access", "stair", "stair", "tunnel"]      # ossuary not placed: nothing
    assert {f["layer"] for f in feats} == {"catacombs"}
    assert set(types) <= set(schema.TYPES)
    ids = {f["id"] for f in feats}
    assert ids <= {z[0] for z in zrows}, "object without a documented altitude"
    for z in zrows:
        assert z[3] in schema.METHODS and z[4] > 0 and (z[6] or z[7])
    for f in feats:
        assert f["method"] in schema.METHODS and f["sigma"] > 0 and f["source_id"]


def test_twenty_metre_vertical_shaft_staircases():
    feats, zrows, *_ = _objects()
    esc = {f["sens"]: f for f in feats if f["type"] == "stair"}
    for sens, n, h in (("descente", 131, 20 / 130.5), ("remontee", 112, 20 / 112)):
        f = esc[sens]
        c = shapely.get_coordinates(f["geometry"], include_z=True)
        assert np.hypot(*(c[0, :2] - c[-1, :2])) < 0.05                       # shaft: position in plan of the door
        assert c[:, 2].max() == pytest.approx(60.0) and c[:, 2].min() == pytest.approx(40.0)
        assert f["treads"] == n and f["height_tread"] == pytest.approx(h, abs=1e-3)
        assert "inferred" in f["doc_text"] and str(n) in f["doc_text"]
        assert f["assumed"] is True                                            # assumed shape of the shaft
    assert "130" in esc["descente"]["doc_text"]                              # the disagreement is stated


def test_assumed_gallery_short_and_stated_as_such():
    feats, zrows, *_ = _objects()
    g = next(f for f in feats if f["type"] == "tunnel")
    assert g["assumed"] is True
    z = shapely.get_coordinates(g["geometry"], include_z=True)[:, 2]
    assert np.allclose(z, 40.0)
    assert g["width"] == G("carrieres_calcaire_galerie_largeur") and g["height"] == G("carrieres_calcaire_galerie_hauteur")
    assert "1,5 km" in g["doc_text"] and "not known" in g["doc_text"]
    assert shapely.length(g["geometry"]) == pytest.approx(400.0)              # not lengthened towards 1 500 m
    zg = [r for r in zrows if r[0] == g["id"]]
    assert {r[3] for r in zg} == {"cited"} and min(r[4] for r in zg) >= 2.0


def test_osm_entrances_and_pedestrian_graph():
    feats, zrows, nodes, arcs = _objects()
    acc = [f for f in feats if f["type"] == "access"]
    assert all(f["assumed"] is False and f["source_id"].startswith("osm") for f in acc)
    import networkx as nx
    g = nx.Graph([(a["u"], a["v"]) for a in arcs])
    assert len(nodes) == 4 and len(arcs) == 3 and nx.is_connected(g)
    assert {n["graph"] for n in nodes} == {"pedestrian"} and {a["graph"] for a in arcs} == {"pedestrian"}


def _gdf(rows):
    return gpd.GeoDataFrame(rows, geometry="geometry", crs=2154)


def test_conflicts_with_structures():
    C = _C()
    gal = {"id": "g", "layer": "catacombs", "type": "tunnel", "width": 1.5, "height": 1.9,
           "geometry": shapely.LineString([(0, 0, 40), (100, 0, 40)])}
    def track(z, x=50):
        return {"id": f"v{z}{x}", "layer": "metro", "type": "track", "width": 3.55, "height": 5.2,
                "geometry": shapely.LineString([(x, -50, z), (x, 50, z)])}
    assert C.conflicts(_gdf([gal]), _gdf([track(41.0)]))
    assert not C.conflicts(_gdf([gal]), _gdf([track(55.0)]))
    assert not C.conflicts(_gdf([gal]), _gdf([track(40.0, x=500)]))


def test_realism_check_wired_in():
    import pipeline.checks as K
    gal = {"id": "g", "layer": "catacombs", "type": "tunnel", "width": 1.5, "height": 1.9,
           "geometry": shapely.LineString([(0, 0, 40), (100, 0, 40)])}
    v = {"id": "v", "layer": "metro", "type": "track", "width": 3.55, "height": 5.2,
         "geometry": shapely.LineString([(50, -50, 41), (50, 50, 41)])}
    assert K.catacombs_outside_structures in K.CHECKS
    assert K.catacombs_outside_structures(_gdf([gal, v]))
    assert not K.catacombs_outside_structures(_gdf([gal, {**v, "geometry": shapely.LineString([(50, -50, 55), (50, 50, 55)])}]))


def test_public_perimeter_only():
    """Only the three OSM objects of the public route are read; any object with private access or of another class is
    ignored, even if it was in the input file."""
    C = _C()
    assert set(C.PUBLIC_OSM.values()) == {493870538, 6496084588, 4816418121}
    lines = [
        {"osm_type": "node", "osm_id": 6496084588, "category": "route_public", "tags": {"entrance": "main"},
         "geometry": {"type": "Point", "coordinates": [2.332256, 48.8337578]}},
        {"osm_type": "node", "osm_id": 4816418121, "category": "route_public", "tags": {"name": "Sortie"},
         "geometry": {"type": "Point", "coordinates": [2.3345327, 48.8295257]}},
        {"osm_type": "way", "osm_id": 1, "category": "route_public", "tags": {"access": "private"},
         "geometry": {"type": "LineString", "coordinates": [[2.33, 48.83], [2.331, 48.831]]}},
        {"osm_type": "node", "osm_id": 2, "category": "context_denfert", "tags": {},
         "geometry": {"type": "Point", "coordinates": [2.33, 48.83]}},
    ]
    p = C.public_points(lines)
    assert set(p) == {"entrance", "exit"}
    assert p["entrance"]["osm_id"] == 6496084588


# ------------------------------------------------------------------------------------------- 2. real data
def _true():
    C = _C()
    try:
        return C, C.load()
    except FileNotFoundError as e:
        pytest.skip(f"missing input: {e}")


def test_true_path_rol_tanguy_then_rene_coty_without_detour():
    C, d = _true()
    t = d["trace"]
    assert t["streets"][0][0] == C.STREET_DEPARTURE
    assert 497.0 < t["length"] < 1500.0                     # longer than the straight line, not lengthened
    c = shapely.get_coordinates(t["geometry"])
    assert np.hypot(*(c[0] - d["entrance"])) < 1 and np.hypot(*(c[-1] - d["exit"])) < 1


def test_true_route_does_not_cross_denfert():
    C, d = _true()
    f = gpd.read_parquet(ROOT / "data/canonical/features.parquet") if (ROOT / "data/canonical/features.parquet").exists() else None
    if f is None:
        pytest.skip("canonical model absent")
    feats, *_ = C.build_objects(d["entrance"], d["exit"], d["trace"], d["ground"], d["facts"])
    other = f[f.layer.isin(["metro", "rer", "pedestrian"])]
    assert C.conflicts(_gdf(feats), other) == []
