"""Pont Cardinet (line 14). Written: platforms at 20 m depth (l14_eq_055); only the main reception hall has
lifts serving each platform end (m121314_034); main entrance with two lifts (l14_eq_062). Annotation of the
two OSM lifts to the platforms (assumed matching), ground - platform check reported, never imposed."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
HUB = "pont_cardinet"


def test_table():
    a = {x["id"]: x for x in yaml.safe_load((ROOT / "data/interim/hubs/documented_annotations.yaml").read_text())["annotations"]}
    s = a["pc_ascenseurs_quais"]
    assert len(s["objects"]) == 2 and "suppos" in s["matching"] and "m121314_034" in s["facts"]
    assert s["checks_dz"][0]["dz"] == pytest.approx(20) and s["checks_dz"][0]["top"] == {"ground": HUB}


def test_hub():
    p = [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == HUB][0]
    t = {x["id"]: x for x in p["documented_annotations"]}["pc_ascenseurs_quais"]
    assert t["annotated_objects"] >= 2 and not t["missing"]
    assert t["checks"][0]["dz_model"] is not None and t["checks"][0]["corrected"] is False
