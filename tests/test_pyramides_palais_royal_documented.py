"""Pyramides (lines 7 and 14) and Palais Royal - Musée du Louvre (lines 1 and 7). Pyramides: no OSM interior, no
space with a written level (L14 station of 120 m by 11 m, 25 m depth of an unstated object): the « reconstitué
d'après des textes » rule is not met, nothing is invented. Palais Royal: no written value matchable to an
OSM object: nothing is added. One test per hub in this file (two hubs with no value to apply)."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HUBS = ROOT / "data/interim/hubs/hubs.json"
TABLES = [ROOT / f"data/interim/hubs/{n}.yaml" for n in ("documented_halls", "documented_connections",
                                                          "documented_annotations", "written_floor_levels")]


def _entrances(hub):
    out = []
    for t in TABLES:
        y = yaml.safe_load(t.read_text()) or {}
        out += [e for v in y.values() if isinstance(v, list) for e in v if isinstance(e, dict) and e.get("hub") == hub]
    return out


def test_pyramides_nothing_invented():
    from pipeline.export import hub_interiors as P
    assert not P.reconstitution_texts("pyramides")
    assert not _entrances("pyramides")
    assert not [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == "pyramides"]


def test_palais_royal_unchanged():
    assert not _entrances("palais_royal_musee_du_louvre")
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == "palais_royal_musee_du_louvre"][0]
    assert p["assumed_links"] and not p["documented_connections"]
