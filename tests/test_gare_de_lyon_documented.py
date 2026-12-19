"""Gare de Lyon: annotation of the exchange hall described by OSM (written elevations from the same section, check of the height
deviations without correction), documented footbridge from the line 14 platform to the hall (missing from OSM), existing
RER - line 1 corridor without the planned moving walkway drawn as existing."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "gare_de_lyon"
HALL_OSM = "osm:relation:9996533"


@pytest.fixture(scope="module")
def annot():
    return {a["id"]: a for a in yaml.safe_load(ANNOT.read_text())["annotations"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_hall_annotation_table(annot):
    a = annot["gdl_salle_echanges"]
    assert a["hub"] == HUB and HALL_OSM in a["objects"]
    c = {(x["top"].get("osm") or x["top"].get("platform"), x["bottom"].get("platform")): x for x in a["checks_dz"]}
    assert c[(HALL_OSM, "RER A")]["dz"] == pytest.approx(11.2) and {"hlra_051", "hlra_053"} <= set(c[(HALL_OSM, "RER A")]["facts"])
    assert any(x["dz"] == pytest.approx(6.2) for x in a["checks_dz"])
    assert any("25,95" in t and "26,10" in t for t in a["disagreements"])


def test_annotated_osm_hall_not_moved(hub):
    f = gpd.read_parquet(FEATS)
    s = f[f.id == f"poles:{HUB}:{HALL_OSM}"].iloc[0]
    assert s.doc_id == "gdl_salle_echanges" and not s.assumed
    assert "écrit" in s.doc_part and "assumed" in s.doc_part and "hlra_053" in s.fact_id
    a = {x["id"]: x for x in hub["documented_annotations"]}["gdl_salle_echanges"]
    assert a["annotated_objects"] >= 1
    for c in a["checks"]:
        assert c["corrected"] is False and c["deviation_m"] is not None
    assert hub["quality_detail"]["texts"], "the text is cited in the hub sheet"


def test_m14_footbridge(corresp, hub):
    d = corresp["gdl_m14_passerelle"]
    assert "gdl_eq_026" in d["facts"] and d["to"].get("osm")
    s = {x["id"]: x for x in hub["documented_connections"]}["gdl_m14_passerelle"]
    assert s["status"].startswith("drawn (assumed)")
    # generic link TOWARDS line 14: one of its ends carries only line 14 (a generic link towards line 1
    # from the component already linked to line 14 is not targeted; adjustment of 2026-12-14, see the report)
    gen = [l for l in hub["assumed_links"] if not l.get("doc_id") and ["M14"] in (l["lines_a"], l["lines_b"])]
    assert not gen, "the generic link towards line 14 is replaced by the documented footbridge"


def test_rer_m1_without_projected_walkway(corresp):
    d = corresp["gare_de_lyon_rer_m1"]
    assert d["state"] == "existing" and "gdl_eq_024" in d["facts"]
    assert not d.get("length_equipment_m"), "moving walkway only planned: not a length of an existing object"
    assert any("projet" in x for x in d["disagreements"] + [d.get("note", "")])


def test_published_text_osm_not_stated_as_assumed():
    main = (ROOT / "viewer/src/main.ts").read_text()
    assert "o.sup ? trl`${o.doc} — assumed path`" in main
