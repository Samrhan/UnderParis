"""Entrances enriched by the open contributions (IDFM: names and direction; Ville de Paris: stair footprints).

Three rules checked on constructed cases (no dependency on the extracts, which are outside Git):
  1. unambiguous footprint matching (point in the polygon, or a single footprint within 15 m);
  2. without the extracts, nothing changes (no part written, identical map objects, line in the report);
  3. an entrance declared by IDFM and added receives no link (neither node nor edge of the pedestrian graph).
Plus, if the real outputs exist: no added entrance appears in a graph.
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely

from pipeline.export import contributed_accesses as A

ROOT = Path(__file__).resolve().parents[1]


def _access(pts):
    return gpd.GeoDataFrame({"id": [p[0] for p in pts]},
                            geometry=[shapely.Point(p[1], p[2], 35.0) for p in pts], crs=2154)


def _footprints(polys):
    return gpd.GeoDataFrame({"objectid": [p[0] for p in polys],
                             "source_id": "apport_paris_plan-de-voirie-acces-pietons-metro-et-parkings"},
                            geometry=[p[1] for p in polys], crs=2154)


def _idfm(rows):
    base = {"code": None, "description": None, "provider": "RATP", "zdaids": "1",
            "source_id": "apport_idfm_acces+apport_idfm_relations-acces"}
    return pd.DataFrame([{**base, "accid": r[0], "display_name": r[1], "x": r[2], "y": r[3], "entrance": r[4], "exit": r[5],
                          "station_id": r[6]} for r in rows])


# ---------------------------------------------------------------------------------------------- 1. appariement
def test_footprint_matching_without_ambiguity():
    box = shapely.box
    access = _access([
        ("osm:node:1", 5, 5),        # dans P1
        ("osm:node:2", 105, 5),      # 5 m from P2, the only footprint within 15 m
        ("osm:node:3", 205, 5),      # 5 m from P3 and 8 m from P4: ambiguous
        ("osm:node:4", 305, 5),      # dans P5
        ("osm:node:5", 316, 5),      # 6 m from P5 only, but P5 already contains entrance 4
        ("osm:node:6", 405, 5),      # 20 m from P6: too far
    ])
    emp = _footprints([
        (1, box(0, 0, 10, 10)),
        (2, box(110, 0, 120, 10)),
        (3, box(210, 0, 220, 10)),
        (4, box(190, 0, 197, 10)),
        (5, box(300, 0, 310, 10)),
        (6, box(425, 0, 435, 10)),
    ])
    m, n = A.match_footprints(access, emp)
    got = dict(zip(m.id, m.objectid))
    assert got == {"osm:node:1": 1, "osm:node:2": 2, "osm:node:4": 5}
    rules = dict(zip(m.id, m.rule))
    assert rules["osm:node:1"] == A.RULE_IN and rules["osm:node:2"] == A.RULE_ONLY
    assert n["ambiguous_several_footprints"] == 1 and n["footprint_already_taken"] == 1


def test_confirmation_name_and_direction():
    access = _access([("osm:node:1", 0, 0), ("osm:node:2", 100, 0), ("osm:node:3", 200, 0)])
    idfm = _idfm([
        (10, "r. de Rivoli", 3, 4, "false", "true", "s1"),     # 5 m: confirms osm:node:1, exit only
        (11, "pl. du Châtelet", 108, 0, "true", "true", "s1"),  # 8 m: confirms osm:node:2
        (12, "bd Sébastopol", 260, 0, "true", "true", "s1"),    # 60 m: nothing within 15 m
    ])
    conf, d = A.confirm(access, idfm)
    c = conf.set_index("id")
    assert set(c.index) == {"osm:node:1", "osm:node:2"}
    assert c.loc["osm:node:1", "name_idfm"] == "r. de Rivoli" and c.loc["osm:node:1", "sens"] == "sortie seule"
    assert c.loc["osm:node:2", "sens"] is None or pd.isna(c.loc["osm:node:2", "sens"])
    assert (c.source_id == "apport_idfm_acces+apport_idfm_relations-acces").all()
    assert int((d.of_osm <= A.THRESHOLD).sum()) == 2


# ---------------------------------------------------------------------------------------------- 2. without extracts
def test_export_identical_without_extracts(tmp_path, monkeypatch):
    empty = tmp_path / "contributions"            # folder missing
    parts = tmp_path / "parts"
    parts.mkdir()
    # leftovers of a previous run with extracts: they must disappear
    for display_name in (A.PART_FEATURES, A.PART_Z):
        (parts / display_name).write_bytes(b"ancien")
    side = tmp_path / "access_contributions.parquet"
    side.write_bytes(b"ancien")
    monkeypatch.setattr(A, "PARTS", parts)
    monkeypatch.setattr(A, "SIDECAR", side)
    canon = gpd.GeoDataFrame({"id": ["osm:node:1"], "type": ["access"], "layer": ["pedestrian"], "category": ["surface"],
                              "station": ["s1"]}, geometry=[shapely.Point(0, 0, 35.0)], crs=2154)
    info = A.process(canon, write=True, folder=empty)
    assert info["present"] is False
    assert not any(parts.iterdir()) and not side.exists()
    assert "missing" in A.lines_report(info)[0]
    # map side: without the annex file, the objects are rendered as they are
    f = gpd.GeoDataFrame({"id": ["osm:node:1", "x"], "type": ["access", "corridor"], "src": ["osm", "osm"]},
                         geometry=[shapely.Point(0, 0, 35.0), shapely.LineString([(0, 0, 1), (1, 1, 1)])], crs=2154)
    g = A.enrich(f.copy(), side)
    pd.testing.assert_frame_equal(pd.DataFrame(g.drop(columns="geometry")), pd.DataFrame(f.drop(columns="geometry")))
    assert all(a.equals(b) for a, b in zip(g.geometry, f.geometry))


# ---------------------------------------------------------------------------------------------- 3. no link
def test_added_entrance_without_invented_link():
    access = _access([("osm:node:1", 0, 0)])
    idfm = _idfm([
        (20, "r. Lointaine", 400, 0, "true", "true", "s1"),     # no OSM entrance within 150 m: missing
        (21, "r. Voisine", 20, 0, "true", "true", "s1"),        # free OSM entrance at 20 m: duplicate, discarded
    ])
    _, d = A.confirm(access, idfm)
    ctrl = A.missing_check(access, d, {"s1"}, footprints=None, manual={})
    dec = dict(zip(ctrl.accid, ctrl.decision))
    assert dec[20] == "manquant" and dec[21] != "manquant"
    feats, zrows = A.build_additions(ctrl[ctrl.decision == "manquant"], lambda x, y: [35.0] * len(x))
    assert [f["id"] for f in feats] == ["idfm:acces:20"]
    f0 = feats[0]
    assert f0["type"] == "access" and f0["geometry"].geom_type == "Point" and not f0["assumed"]
    assert "not connected" in f0["note_access"]
    # the module writes neither node nor edge: nothing links an added entrance to the interior spaces
    assert not hasattr(A, "build_links")
    assert zrows[0][0] == "idfm:acces:20" and zrows[0][1] == -1


def test_real_exits_without_link():
    """On the real outputs (if they exist): no added entrance is the end or the object of an edge."""
    fp = ROOT / "data/interim/parts" / A.PART_FEATURES
    if not fp.exists():
        pytest.skip("no added entrance (extracts missing)")
    ids = set(gpd.read_parquet(fp).id)
    assert ids and all(i.startswith("idfm:acces:") for i in ids)
    for e in sorted((ROOT / "data/interim/parts").glob("edges_*.parquet")):
        ed = pd.read_parquet(e)
        assert not (set(ed.feature_id.dropna()) & ids), e.name
    for n in sorted((ROOT / "data/interim/parts").glob("nodes_*.parquet")):
        nd = pd.read_parquet(n)
        assert not (set(nd.feature_id.dropna()) & ids), n.name
