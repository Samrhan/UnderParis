"""Saint-Ouen (line 14, RER C). Written: M14 platforms at 18,3 m depth (l14_eq_048); natural ground at +31 m NGF in
line with the box structure (l14_eq_020); lifts from the main reception hall serving each platform directly
(l14_eq_043). Annotation of the four OSM « -2;-4 » lifts (assumed matching) and checks reported, never
imposed (no platform or level moved). No fixed altitude: only checks that the checks are computed."""
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
HUB = "saint_ouen"


def test_table():
    a = {x["id"]: x for x in yaml.safe_load((ROOT / "data/interim/hubs/documented_annotations.yaml").read_text())["annotations"]}
    s = a["so_ascenseurs_quais"]
    assert len(s["objects"]) == 4 and "suppos" in s["matching"] and "l14_eq_043" in s["facts"]
    assert s["checks_dz"][0]["dz"] == pytest.approx(18.3) and s["checks_dz"][0]["top"] == {"ground": HUB}
    assert s["checks_ngf"][0]["ngf"] == 31 and "ouvrage cadre" in s["checks_ngf"][0]["text"]


def test_hub():
    p = [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == HUB][0]
    t = {x["id"]: x for x in p["documented_annotations"]}["so_ascenseurs_quais"]
    assert t["annotated_objects"] >= 4 and not t["missing"]
    assert t["checks"][0]["dz_model"] is not None and t["checks"][0]["corrected"] is False
    assert t["checks_ngf"][0]["z_model"] is not None and t["checks_ngf"][0]["corrected"] is False
