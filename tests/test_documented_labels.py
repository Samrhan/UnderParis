"""Labels of the objects documented by texts (remarks seen on screen, Étoile and Auber):
1. displayed method of a hall whose floor is written relative to the platform: not « niveau OSM converti »;
2. « Texte publié » and « Écrit / supposé » of a hall say the same thing about its dimensions;
3. hub sheet: OSM objects, objects attested by texts and generic links distinguished, texts cited."""
import json
from pathlib import Path

import geopandas as gpd
import pytest

from pipeline.export import tiles

ROOT = Path(__file__).resolve().parents[1]
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    return gpd.read_parquet(FEATS)


def test_method_label_hall_relative_to_platform(f):
    s = f[f.doc_id == "auber_mezzanine_centre"].iloc[0]
    assert "method_caption" in f.columns
    lib = str(s.method_caption)
    assert "written offset" in lib and "model platforms" in lib and "OSM" not in lib
    # a hall placed by an assumed level keeps the label of its method (no particular label)
    c = f[f.doc_id == "etoile_salle_carnot"].iloc[0]
    assert c.method_caption is None or "écart écrit" not in str(c.method_caption)


def test_method_label_exported_and_displayed():
    src = (ROOT / "pipeline/export/tiles.py").read_text()
    assert '"ml"' in src and "method_caption" in src
    main = (ROOT / "viewer/src/main.ts").read_text()
    assert "o.ml" in main


def test_text_and_part_agree_mezzanine(f):
    s = f[f.doc_id == "auber_mezzanine_centre"].iloc[0]
    assert "17 m" in s.doc_part
    assert "aucune dimension écrite" not in s.doc_text and "17 m" in s.doc_text


def test_hub_record_distinguishes_origins():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == "charles_de_gaulle_etoile"][0]
    q = p["quality_detail"]
    assert q["assumed_documented"] + q["assumed_generic"] == q["assumed"]
    assert q["assumed_documented"] > 0 and q["objects"] - q["assumed"] >= 0
    assert q["texts"], "labels of the cited texts"
    c = tiles._hub_map(p)
    assert c["assumed_documented"] == q["assumed_documented"] and c["texts"] == q["texts"]
    panel = (ROOT / "viewer/src/panel.ts").read_text()
    assert "assumed_documented" in panel and "texts" in panel
