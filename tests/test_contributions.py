"""Registration in the register of user contributions (D-020, D-022)."""
import json

import yaml

from pipeline.inference import contributions


def test_key_matches_variants_of_the_same_address():
    a = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/voie/exports/geojson"
    b = "https://opendata.paris.fr/explore/dataset/voie/export/"
    assert contributions._key(a) == contributions._key(b) == "opendata.paris.fr/dataset/voie"
    assert contributions._key("https://www.exemple.fr/doc.pdf") == contributions._key("http://exemple.fr/doc.pdf/")
    assert contributions._key("https://exemple.fr/a.pdf") != contributions._key("https://exemple.fr/b.pdf")


def test_registry_records_only_obtained_and_present_files(tmp_path, monkeypatch):
    deposit = tmp_path / "apport_utilisateur"
    deposit.mkdir()
    (deposit / "present.pdf").write_bytes(b"%PDF-1.4")
    lines = [
        {"url": "https://exemple.fr/present.pdf", "title": "Present", "status": "ok", "file": "present.pdf",
         "sha256": "ab" * 32, "via": "script", "date": "2026-12-13T11:00:00+01:00"},
        {"url": "https://exemple.fr/absent.pdf", "title": "Announced but missing from disk", "status": "ok",
         "file": "absent.pdf", "sha256": "cd" * 32, "via": "script", "date": "2026-12-13T11:00:00+01:00"},
        {"url": "https://exemple.fr/refuse.pdf", "title": "Refused", "status": "refusal", "http": 403},
        {"url": "", "title": None, "status": "a_rattacher", "file": "depose.pdf", "sha256": "ef" * 32,
         "via": "browser", "date": "2026-12-13T14:40:00+01:00"},
    ]
    (deposit / "depose.pdf").write_bytes(b"%PDF-1.4")
    journal = deposit / "telechargements.jsonl"
    journal.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    before = journal.read_bytes()
    exit = tmp_path / "contributions.yaml"
    monkeypatch.setattr(contributions, "DEPOSIT", deposit)
    monkeypatch.setattr(contributions, "JOURNAL", journal)
    monkeypatch.setattr(contributions, "OUTPUT", exit)
    monkeypatch.setattr(contributions, "_known_registry", lambda: {
        "exemple.fr/present.pdf": {"id": "doc_connu", "title": "Register title", "license": "Licence Ouverte",
                                   "republishable": "yes", "layer": "rer"}})

    sources = contributions.registry()

    assert [s["id"] for s in sources] == ["apport_doc_connu", "apport_depose"]
    assert sources[1]["url"] is None and "not yet linked" in sources[1]["note"]
    s = yaml.safe_load(exit.read_text())["sources"][0]
    assert s["url"] == "https://exemple.fr/present.pdf" and s["sha256"] == "ab" * 32
    assert s["file"] == "data/raw/apport_utilisateur/present.pdf"
    assert s["license"] == "Licence Ouverte" and "Supplied by the user" in s["note"]
    assert journal.read_bytes() == before, "the user's log must never be modified"
