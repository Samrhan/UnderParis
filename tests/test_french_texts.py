"""French of the texts of the data (pipeline.export.french_texts): nothing left in English, nothing lost."""
import json
import re

import pytest

from pipeline.export import french_texts as F

MANIFEST = F.OUTPUT / "manifest.json"
data = pytest.mark.skipif(not MANIFEST.exists(), reason="map data not exported (pipeline.export.tiles)")


def test_rule_with_numbers():
    en = "OSM level -4: spread between level -3 (quais M1, 28.1 m) and level -6 (quais RER E, 11.8 m); scale common to hub porte_maillot"
    assert F.to_french(en) == ("niveau OSM -4 : réparti entre le niveau -3 (quais M1, 28,1 m) et le niveau -6 (quais RER E, 11,8 m) ; "
                               "échelle commune au pôle porte_maillot")


def test_quotation_kept_in_its_language():
    en = "existence written (blog) ; apports : « tunnels connecting to the Métro stations » (x_1, p. 2, agy_ap_3, read by Antigravity, verified)"
    fr = F.to_french(en)
    assert "« tunnels connecting to the Métro stations »" in fr and "lu par Antigravity, vérifié" in fr
    assert F.english_left(fr) == []


def test_french_and_identifiers_unchanged():
    for t in ("salle des pas perdus souterraine", "gabarit:pieton_osm_level_hauteur_metro (approximatif)", "2 Rue de la Chapelle (escalator)"):
        assert F.to_french(t) == t


def test_unknown_wording_is_reported():
    assert F.english_left(F.to_french("platform moved to the other side")) != []


@data
def test_no_english_left_in_the_map():
    d = F.build()                                     # stops if a text is still partly in English
    assert len(d["rules"]) == len(json.loads(MANIFEST.read_text())["rules"])


@data
def test_same_numbers_and_identifiers():
    """The translation neither loses nor changes a number, an identifier or a quotation."""
    def content(s):
        return sorted(re.findall(r"\d+", s)), sorted(re.findall(r"\b\w+:[\w:./-]*\w", s)), sorted(re.findall(r"« [^»]* »", s))
    texts = [*json.loads(MANIFEST.read_text())["rules"], *F.shown_texts(F.OUTPUT)]
    wrong = [t for t in texts if content(t) != content(F.to_french(t))]
    assert wrong == []


@data
def test_published_file_up_to_date():
    f = F.OUTPUT / F.NAME_FILE
    if not f.exists():
        pytest.skip("texts_fr.json not built")
    assert json.loads(f.read_text()) == F.build()
