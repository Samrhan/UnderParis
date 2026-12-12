"""Tests of the OSM adapter (OSM Cartographer). No network access: pure functions,
then a check of the tables in data/interim/osm/ if they have been produced."""
import json

import pytest

from pipeline.adapters import osm
from tests.conftest import ROOT

INTERIM = ROOT / "data" / "interim" / "osm"


def test_line_labels():
    assert osm.label_relation({"route": "subway", "ref": "4"}) == "M4"
    assert osm.label_relation({"route": "subway", "ref": "3bis"}) == "M3bis"
    assert osm.label_relation({"route": "subway", "ref": "7 bis"}) == "M7bis"
    assert osm.label_relation({"route": "subway", "ref": "Orlyval"}) is None
    assert osm.label_relation({"route": "train", "ref": "B", "network": "RER"}) == "RER B"
    assert osm.label_relation({"route": "train", "ref": "H", "network": "Transilien"}) is None
    assert osm.join({"RER A", "M14", "M3bis", "M3"}) == "M3;M3bis;M14;RER A"
    assert osm.join(set()) is None


def test_unambiguous_propagation_only():
    nodes = {1: [10, 11], 2: [20, 21], 3: [11, 30], 4: [30, 31], 5: [11, 40, 20], 6: [90, 91]}
    assigned = {1: frozenset({"M1"}), 2: frozenset({"M2"})}
    res = osm.propagate(assigned, {3, 4, 5, 6}, nodes)
    # 3, 4 and 5 form a single component that touches M1 and M2: ambiguous
    assert res[3][0] is None and res[3][1] == frozenset({"M1", "M2"})
    assert res[6] == (None, frozenset())
    res = osm.propagate({1: frozenset({"M1"})}, {3, 4}, nodes)
    assert res[3][0] == frozenset({"M1"}) and res[4][0] == frozenset({"M1"})


def test_split_at_node():
    footprint = (0.0, 0.0, 1.0, 1.0)
    el = {"nodes": [1, 2, 3, 4, 5],
          "geometry": [{"lat": 0.5, "lon": -2}, {"lat": 0.5, "lon": -1}, {"lat": 0.5, "lon": 0.5},
                       {"lat": 0.5, "lon": 2}, {"lat": 0.5, "lon": 3}]}
    (nodes, geom), = osm.cut(el, footprint)
    assert nodes == [2, 3, 4] and len(geom) == 3


def test_missing_values():
    assert not osm.true(None) and not osm.true(float("nan")) and not osm.true("no")
    assert osm.true("yes") and osm.true("building_passage")
    assert osm.count("-5;-4") == -5 and osm.count("-3.5") == -3.5 and osm.count(None) is None


EXITS = {
    "network_tracks": ["osm_id", "geometry", "node_ids", "railway", "service", "usage", "tunnel",
                     "bridge", "covered", "cutting", "embankment", "layer", "level", "lines",
                     "name", "maxspeed", "gauge", "electrified", "tags"],
    "network_nodes": ["osm_id", "geometry", "type", "lines", "name", "ref", "tags"],
    "network_stations": ["osm_type", "osm_id", "geometry", "name", "lines", "mode", "ref_fr_stif",
                        "ref_fr_ratp", "wikidata", "wikipedia", "stop_area_id",
                        "stop_area_group_id", "tags", "stop_position_ids"],
    "network_platforms": ["osm_type", "osm_id", "geometry", "name", "ref", "lines", "level", "layer",
                     "station", "stop_area_id", "tags"],
    "network_entrances": ["osm_id", "geometry", "name", "ref", "level", "wheelchair",
                       "stop_area_id", "tags"],
    "water": ["osm_id", "geometry", "name", "type", "tunnel"],
    "pilot_objects": ["osm_type", "osm_id", "geometry", "node_ids", "railway",
                      "public_transport", "indoor", "level", "layer", "highway", "conveying",
                      "inclined", "step_count", "tunnel", "name", "ref", "tags"],
}


@pytest.fixture(scope="module")
def tables():
    gpd = pytest.importorskip("geopandas")
    if not (INTERIM / "network_tracks.parquet").exists():
        pytest.skip("tables OSM non produites (uv run python -m pipeline.adapters.osm)")
    return {n: gpd.read_parquet(INTERIM / f"{n}.parquet") for n in EXITS}


def test_table_schema(tables):
    for display_name, columns in EXITS.items():
        g = tables[display_name]
        assert g.crs.to_epsg() == 2154, display_name
        assert list(g.columns[:len(columns)]) == columns, display_name
        assert len(g) > 0, display_name


def test_tracks(tables):
    v = tables["network_tracks"]
    assert set(v.geometry.geom_type) == {"LineString"}
    assert all(len(n) == len(g.coords) for n, g in zip(v.node_ids, v.geometry))
    labels = {l for x in v.lines.dropna() for l in x.split(";")}
    assert labels == set(osm.LINES)
    assert v.tags.map(lambda t: isinstance(json.loads(t), dict)).all()


def test_network_tables(tables):
    assert set(tables["network_nodes"]["type"]) == {"switch", "crossing", "buffer_stop",
                                                    "stop_position"}
    st = tables["network_stations"]
    assert set(st["mode"]) == {"metro", "rer"}
    assert not st.duplicated(["osm_type", "osm_id", "mode"]).any()
    assert set(tables["network_platforms"].geometry.geom_type) <= {"Polygon", "MultiPolygon",
                                                              "LineString"}
    water = tables["water"]
    assert set(water["type"]) == {"river", "canal"}
    assert set(water.geometry.geom_type) <= {"Polygon", "MultiPolygon"}
    assert (water["tunnel"] == "yes").any()            # vaults of the canal Saint-Martin


def test_pilot(tables):
    p = tables["pilot_objects"]
    witness = p[(p.osm_type == "node") & (p.osm_id == 3190768000)]
    assert len(witness) == 1 and witness.level.iloc[0] == "-5"
    stops = p[(p.public_transport == "stop_position") & p.level.eq("-5")]
    refs = set(stops.ref.dropna())
    assert {"1A", "1B", "3", "4", "2B", "2A"} <= refs and {"3Z", "4Z"} <= refs
