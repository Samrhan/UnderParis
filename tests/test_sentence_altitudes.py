"""Hub sheet: the sentence on the nature of the altitudes depends on what the hub contains (elevation written in a document,
height written relative to a platform, OpenStreetMap floors, typical value, assumed paths between two spaces). Remark
from the user: at Place d'Italie, the sheet said « Altitudes déduites des étages d'OpenStreetMap » whereas the hall
and the corridor are at written NGF altitudes there."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HUBS = ROOT / "data/interim/hubs/hubs.json"


def test_sentence_mechanism():
    from pipeline.export import hub_interiors as P
    ph = P.sentence_altitudes({"elevation_document": 2, "relative_platform": 0, "storeys_osm": 0, "value_type": 1, "assumed_linked": 11})
    assert "NGF elevation written" in ph and "OpenStreetMap storeys, fitted" not in ph and "typical value" in ph
    ph2 = P.sentence_altitudes({"elevation_document": 0, "relative_platform": 0, "storeys_osm": 50, "value_type": 0, "assumed_linked": 0})
    assert ph2.startswith("Elevations inferred from the OpenStreetMap storeys")
    ph3 = P.sentence_altitudes({"elevation_document": 0, "relative_platform": 3, "storeys_osm": 40, "value_type": 0, "assumed_linked": 2})
    assert "height written relative to a model platform" in ph3 and "40" in ph3


@pytest.fixture(scope="module")
def hubs():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return {p["id"]: p for p in json.loads(HUBS.read_text())["hubs"]}


def test_place_d_italie(hubs):
    q = hubs["place_d_italie"]["quality_detail"]
    assert q["altitudes_by_method"]["elevation_document"] >= 2
    assert "NGF elevation written" in q["sentence_altitudes"] and not q["sentence_altitudes"].startswith("Elevations inferred from the OpenStreetMap storeys")


@pytest.mark.parametrize("pid", ["republique", "saint_lazare_auber_opera", "gare_de_l_est"])
def test_written_deviation(hubs, pid):
    q = hubs[pid]["quality_detail"]
    assert q["altitudes_by_method"]["relative_platform"] >= 1
    assert "height written relative to a model platform" in q["sentence_altitudes"]


def test_tiles_export_the_sentence():
    from pipeline.export.tiles import _hub_map
    p = {"id": "x", "station_id": "s", "center": [0, 0], "footprint_south_west_north_east": [0, 0, 0, 0], "prefix_ids": "poles:x:",
         "quality_detail": {"sentence_altitudes": "Altitudes: test."}}
    assert _hub_map(p)["sentence_altitudes"] == "Altitudes: test."
