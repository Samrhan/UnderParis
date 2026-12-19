"""Franklin D. Roosevelt (lines 1 and 9). Written: 1942 interchange corridor (campagne_m1_075), stopping points about
200 m apart (campagne_m1_074), line 9 under line 1 at the crossing under the roundabout (dlb_eq_022), not at the stations.
No written length, width or height difference: annotation entry, the generic link remains; no station order."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "franklin_d_roosevelt"


def test_annotation_entry():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}["fdr_couloir_l1_l9"]
    assert d["draw"] is False and d["written_length_m"] is None and "campagne_m1_075" in d["facts"]
    assert any("200 m" in x for x in d["disagreements"]), "distance between stopping points: not a corridor length"


def test_no_station_order():
    from pipeline.export import hub_interiors as P
    assert not [o for o in P.KNOWN_ORDERS if o["hub"] == HUB], "the written order is that of the tunnel crossing"


def test_hub():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    assert any(x["id"] == "fdr_couloir_l1_l9" and x["status"].startswith("not drawn") for x in p["documented_connections"])
    assert p["assumed_links"]
