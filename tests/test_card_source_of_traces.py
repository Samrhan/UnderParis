"""Hub card, « Path source » line (remark seen on screen, Montparnasse and La Défense): objects ADDED
from texts (assumed position and route) and OpenStreetMap objects ANNOTATED by texts (OSM route) are
cited separately. A hub without an object added from a text does not say « position et tracé supposés »."""
import json
from pathlib import Path

from pipeline.export import tiles

ROOT = Path(__file__).resolve().parents[1]
HUBS = ROOT / "data/interim/hubs/hubs.json"


def _hubs():
    return {p["id"]: p for p in json.loads(HUBS.read_text())["hubs"]}


def test_montparnasse_annotated_only():
    q = _hubs()["montparnasse_bienvenue"]["quality_detail"]
    assert q["assumed_documented"] == 0
    assert q["texts"] == [], "no object added from a text"
    assert q["texts_annotations"], "annotated OSM objects: texts cited separately"


def test_etoile_both_lists():
    q = _hubs()["charles_de_gaulle_etoile"]["quality_detail"]
    assert q["assumed_documented"] > 0 and q["texts"]
    c = tiles._hub_map(_hubs()["charles_de_gaulle_etoile"])
    assert c["texts"] == q["texts"] and c["texts_annotations"] == q["texts_annotations"]


def test_panel_separates_the_two_cases():
    en = (ROOT / "viewer/src/panel.ts").read_text()
    # French interface texts live in the French dictionary of the viewer (src/i18n_fr.ts)
    s = en + (ROOT / "viewer/src/i18n_fr.ts").read_text()
    assert "objects added from texts (position and path assumed)" in en
    assert "OpenStreetMap objects annotated by texts" in en
    assert "objets ajoutés d’après des textes (position et tracé supposés)" in s
    assert "objets d’OpenStreetMap annotés par des textes" in s
    assert "objets attestés par des textes (position et tracé supposés)" not in s
    assert "texts_annotations" in (ROOT / "viewer/src/data.ts").read_text()
