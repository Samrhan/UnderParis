"""Arts et Métiers (lines 3 and 11). Written: levels B1 mezzanine, B2 L3 platforms, B3 L11 platforms (bvd_eq_036); service
connection under line 3 and above line 11 (bvd_eq_033 to bvd_eq_035); line 11 escalator of
4,40 m (1935), start and end not written. No elevation common to both lines: nothing is drawn from the texts."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "arts_et_metiers"


def test_written_order():
    from pipeline.export import hub_interiors as P
    assert any(o["hub"] == HUB and o["below"] == "M11" and o["above"] == "M3" for o in P.KNOWN_ORDERS)


def test_l11_staircase_annotated():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}["aem_escalier_mecanique_l11"]
    assert d["draw"] is False and "4,40" in d["written_floor_level"]["text"]
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    assert any(x["id"] == "aem_escalier_mecanique_l11" for x in p["documented_connections"])
    assert p["assumed_links"], "the generic M3 - M11 link remains"
