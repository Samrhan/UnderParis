"""Duroc (lines 10 and 13). Written: ticket hall from which corridors and exits start (dlc_eq_031, 1993); M10 tracks under
M13 at the 1937 crossing (dlc_eq_028: order of the tracks, not of the platforms, L-shaped stations). No written height. The large
OSM hall at level -1, linked to the exits, is annotated (assumed matching); no station order is added."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HUB = "duroc"


def test_annotation():
    a = {x["id"]: x for x in yaml.safe_load((ROOT / "data/interim/hubs/documented_annotations.yaml").read_text())["annotations"]}
    s = a["dur_salle_recette"]
    assert s["objects"] == ["osm:way:676996727"] and "suppos" in s["matching"] and "dlc_eq_031" in s["facts"]
    p = [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == HUB][0]
    t = {x["id"]: x for x in p["documented_annotations"]}["dur_salle_recette"]
    assert t["annotated_objects"] == 1 and not t["missing"]


def test_no_station_order():
    from pipeline.export import hub_interiors as P
    assert not [o for o in P.KNOWN_ORDERS if o["hub"] == HUB]
