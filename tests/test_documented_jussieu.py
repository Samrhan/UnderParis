"""Jussieu (lines 7 and 10). Written: the two stations « au même niveau », parallel (dla_eq_008, dla_eq_009: in words,
not an elevation); passages through the common side wall: three (m7_023) or four (dla_eq_012), disagreement kept. OSM
draws four transverse corridors between the M10 platform towards Boulogne and the M7 platform towards Villejuif: annotated
(assumed matching). Check: deviation of the two platforms in the model versus 0 written, reported, never imposed."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "jussieu"


def test_table():
    a = {x["id"]: x for x in yaml.safe_load(ANNOT.read_text())["annotations"]}["jus_passages_piedroit"]
    assert len(a["objects"]) == 4 and "suppos" in a["matching"]
    assert any("trois" in x and "quatre" in x for x in a["disagreements"])
    c = a["checks_dz"][0]
    assert c["dz"] == 0 and set(c["facts"]) >= {"dla_eq_008", "dla_eq_009"}


def test_hub():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    a = {x["id"]: x for x in p["documented_annotations"]}["jus_passages_piedroit"]
    assert a["annotated_objects"] >= 4 and not a["missing"]
    c = a["checks"][0]
    assert c["dz_model"] is not None and c["corrected"] is False
    assert c["deviation_m"] == pytest.approx(c["dz_model"])
