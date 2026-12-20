"""Check of a built map before it is put online (pipeline.publication site)."""
import json

from pipeline.publication import verify_site


def _site(tmp_path, objects=None, extra=None, manifest_extra=None, page="<!doctype html><title>map</title>"):
    data = tmp_path / "data"
    (data / "layers").mkdir(parents=True)
    layer = {"layer": "metro", "common": {"rep": 1},
             "objects": objects if objects is not None else [{"id": "a", "src": "osm", "sup": 1}]}
    (data / "layers/metro.json").write_text(json.dumps(layer))
    m = {"republishable_only": True, "files": {"layers/metro.json": 1},
         "layers": {"metro": {"file": "layers/metro.json"}}, "sources": {}}
    m.update(manifest_extra or {})
    (data / "manifest.json").write_text(json.dumps(m))
    (tmp_path / "index.html").write_text(page)
    for name, text in (extra or {}).items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    return tmp_path


def test_clean_site_passes(tmp_path):
    assert verify_site(_site(tmp_path)) == []


def test_missing_manifest(tmp_path):
    assert verify_site(tmp_path)


def test_unfiltered_export_refused(tmp_path):
    pb = verify_site(_site(tmp_path, manifest_extra={"republishable_only": False}))
    assert any("unfiltered" in x for x in pb)


def test_stale_file_left_in_data(tmp_path):
    pb = verify_site(_site(tmp_path, extra={"data/graphe.json": "{}"}))
    assert any("data/graphe.json" in x and "not announced" in x for x in pb)


def test_object_flagged_non_republishable(tmp_path):
    pb = verify_site(_site(tmp_path, objects=[{"id": "a", "src": "osm", "sup": 1, "rep": 0}]))
    assert any("non-republishable" in x for x in pb)


def test_private_reading_source_refused_even_assumed(tmp_path):
    pb = verify_site(_site(tmp_path, objects=[{"id": "a", "src": "cartometro_paris", "sup": 1}]))
    assert any("non-republishable" in x for x in pb)


def test_register_may_name_the_private_source(tmp_path):
    reg = {"sources": {"cartometro_lecture_privee": {"title": None, "license": "all rights reserved", "rep": False}}}
    assert verify_site(_site(tmp_path, manifest_extra=reg)) == []


def test_private_mark_outside_the_register_refused(tmp_path):
    pb = verify_site(_site(tmp_path, manifest_extra={"note": "from cartometro_lecture_privee"}))
    assert any("private reading" in x for x in pb)


def test_local_path_in_a_script_refused(tmp_path):
    # Assembled at run time so that this test file itself stays free of a local path (the repo verifier checks it).
    home = "/" + "Users" + "/someone/project/x"
    pb = verify_site(_site(tmp_path, extra={"assets/index.js": f'const f="{home}";'}))
    assert any("assets/index.js" in x and "local path" in x for x in pb)


def test_source_map_refused(tmp_path):
    pb = verify_site(_site(tmp_path, extra={"assets/index.js.map": "{}"}))
    assert any("source map" in x for x in pb)
