"""Hub sheet: the detailed altitude sentence comes out as soon as an object of the hub does not have its altitude from the
OpenStreetMap floors (assumed path, typical value, written height, written elevation), not only when a written height exists.
Finding of the coordinator (2026-12-14): at Stalingrad, the sheet said « Altitudes déduites des étages d'OpenStreetMap »
whereas the 1942 hall has an assumed level and half of the objects are assumed paths."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HUBS = ROOT / "data/interim/hubs/hubs.json"
GENERIC = "Elevations inferred from the OpenStreetMap storeys"


def test_assumed_alone_gives_detailed_sentence():
    from pipeline.export import hub_interiors as P
    ph = P.sentence_altitudes({"elevation_document": 0, "relative_platform": 0, "storeys_osm": 8, "value_type": 1, "assumed_linked": 7})
    assert not ph.startswith(GENERIC)
    assert "7 assumed paths" in ph and "1 at a typical value" in ph and "8 inferred from the OpenStreetMap storeys" in ph


def test_typical_value_alone_gives_detailed_sentence():
    from pipeline.export import hub_interiors as P
    ph = P.sentence_altitudes({"elevation_document": 0, "relative_platform": 0, "storeys_osm": 3, "value_type": 2, "assumed_linked": 0})
    assert not ph.startswith(GENERIC) and "typical value" in ph


def test_osm_only_keeps_generic_sentence():
    from pipeline.export import hub_interiors as P
    assert P.sentence_altitudes({"elevation_document": 0, "relative_platform": 0, "storeys_osm": 12, "value_type": 0,
                               "assumed_linked": 0}).startswith(GENERIC)


@pytest.fixture(scope="module")
def hubs():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return {p["id"]: p for p in json.loads(HUBS.read_text())["hubs"]}


def test_stalingrad(hubs):
    q = hubs["stalingrad"]["quality_detail"]
    assert q["altitudes_by_method"]["assumed_linked"] >= 1
    assert not q["sentence_altitudes"].startswith(GENERIC)
    assert "assumed paths placed between the spaces" in q["sentence_altitudes"]


def test_every_record_follows_the_rule(hubs):
    for pid, p in hubs.items():
        c = p["quality_detail"]["altitudes_by_method"]
        other = c["elevation_document"] + c["relative_platform"] + c["value_type"] + c["assumed_linked"]
        assert p["quality_detail"]["sentence_altitudes"].startswith(GENERIC) == (other == 0), pid
