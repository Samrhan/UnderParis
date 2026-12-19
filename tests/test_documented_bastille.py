"""Bastille: few written heights. The three interchange corridors are written in words (Wikipedia DE, plan of
1906): M1 - M8 the longest, on the east side of the square; M1 - M5 above the canal, at the south end of M5; M5 - M8
above the canal, north of the column. They replace the generic links (assumed path and level). No space
has a level written relative to a platform: the « reconstitué d'après des textes » rule does not apply. The OSM « salle »
object way 859801251 is a line 1 platform (railway=platform, ref 2): annotated and flagged. The public stairway to the port
de l'Arsenal is not a metro entrance: nothing is drawn."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "bastille"
IDS = ["bas_couloir_1_8", "bas_couloir_1_5", "bas_couloir_5_8"]


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"] if d["hub"] == HUB}


def test_three_corridors_table(corresp):
    assert set(IDS) <= set(corresp)
    assert corresp["bas_couloir_1_8"]["from"]["elevation"] == "east" and "bas_eq_052" in corresp["bas_couloir_1_8"]["facts"]
    assert corresp["bas_couloir_1_5"]["from"]["elevation"] == "south" and "bas_eq_054" in corresp["bas_couloir_1_5"]["facts"]
    assert corresp["bas_couloir_5_8"]["from"]["elevation"] == "north" and "bas_eq_055" in corresp["bas_couloir_5_8"]["facts"]
    for i in IDS:
        assert corresp[i]["written_length_m"] is None, "no written length"


def test_nothing_towards_the_port_de_l_arsenal(corresp):
    halls = [s for s in yaml.safe_load(HALLS.read_text())["halls"] if s["hub"] == HUB]
    for d in list(corresp.values()) + halls:
        assert "arsenal" not in json.dumps(d, ensure_ascii=False).lower() or not d.get("draw", True)


def test_annotation_platform_m1():
    a = {x["id"]: x for x in yaml.safe_load(ANNOT.read_text())["annotations"] if x["hub"] == HUB}["bas_quai_m1_2"]
    assert a["objects"] == ["osm:way:859801251"] and "railway=platform" in a["matching"]


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_hub_exported_without_reconstruction(hub):
    assert hub["quality"] != "reconstructed"
    d = {x["id"]: x for x in hub["documented_connections"]}
    assert set(IDS) <= set(d)
    for i in IDS:      # drawn (assumed) or refused by the guards with a reason: never forced
        assert d[i]["trace"] or "refus" in d[i]["status"]
    traces = [i for i in IDS if d[i]["trace"]]
    assert traces, "at least one documented corridor drawn"
    gen = {(tuple(l["lines_a"]), tuple(l["lines_b"])) for l in hub["assumed_links"] if not l.get("doc_id")}
    if d["bas_couloir_5_8"]["trace"]:
        assert (("M5",), ("M8",)) not in gen, "the generic M5 - M8 link is replaced"


def test_annotated_platform():
    f = gpd.read_parquet(FEATS)
    r = f[f.id == f"poles:{HUB}:osm:way:859801251"].iloc[0]
    assert r.doc_id == "bas_quai_m1_2" and "quai" in r.doc_text
