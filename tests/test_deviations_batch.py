"""Batch of « ecarts_entre_lignes » candidates (pipeline/inference/line_offsets.py).

Rules checked:
- two elevations from the same document, the same page (and the same figure when the Reader names it);
- value = difference of the two written elevations, brought to the rail by the typical platform height; no elevation converted;
- no fact measured on a drawing (D-015) nor corrected;
- a tunnel is never taken for a station (« croisement » or « voisin » end);
- a single reference per figure (no redundant triangle);
- a deviation between two elevations of the same figure is proposed even if each elevation also serves as a support (decision of
  the coordinator after the verdicts: the deviation carries the correlation of the two supports, without the common uncertainty of
  the ground or the datum): Gare de Lyon is a candidate (ec_011);
- without a Verifier verdict, the mechanism retains nothing from the batch.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict

import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import line_offsets as el
from pipeline.inference.anchors import _hq


@pytest.fixture(scope="module")
def facts():
    return el.read_facts()


@pytest.fixture(scope="module")
def built():
    return el.build(write=False, compare=False)


@pytest.fixture(scope="module")
def batch(built):
    return built[0]


def test_location():
    assert el.OUTPUT.as_posix().endswith("data/interim/depth-hunter/ecarts_entre_lignes.jsonl")
    assert el.REPORT.as_posix().endswith("reports/modeler/ecarts_entre_lignes.md")


def test_identifiers_and_status(batch):
    ids = [e["id"] for e in batch]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"ec_\d{3}", i) for i in ids)
    assert all(e["type"] == "deviation" and e["status"] == "candidate" for e in batch)


def test_same_document_same_page(batch, facts):
    for e in batch:
        fa, fb = facts[e["a"]["fact"]], facts[e["b"]["fact"]]
        assert fa["source_id"] == fb["source_id"] == e["source_id"], e["id"]
        assert str(fa["page"]) == str(fb["page"]), e["id"]
        assert el.same_figure(fa, fb), e["id"]       # « fig. 17 et 18 » and « fig. 18 »: fig. 18 in common


def test_value_recomputed(batch, facts):
    for e in batch:
        za = el.read_value(facts[e["a"]["fact"]])[0] - (_hq(e["a"]["line"]) if e["a"]["object"] == "platform" else 0.0)
        zb = el.read_value(facts[e["b"]["fact"]])[0] - (_hq(e["b"]["line"]) if e["b"]["object"] == "platform" else 0.0)
        assert e["value_m"] == pytest.approx(za - zb, abs=1e-6), e["id"]


def test_no_measurement_on_drawing_nor_correction(batch, facts):
    for e in batch:
        for k in (e["a"]["fact"], e["b"]["fact"]):
            assert facts[k].get("evidence") not in ("measured_on_plan", "measured_image"), k
            assert not facts[k].get("correction"), k


def test_tunnel_never_station(batch, facts):
    for e in batch:
        tips = {"stations": ("a", "b"), "voisin": ("a",), "crossing": ()}[e["place"]]
        for c in tips:
            g = str(facts[e[c]["fact"]].get("quantity") or "").lower()
            assert "tunnel" not in g and "crossing" not in g, (e["id"], c, g)


def test_sigma_and_reason(batch, facts):
    for e in batch:
        assert e["sigma"] >= 0.5 and e["rationale_sigma"], e["id"]
        projected = any(facts[e[c]["fact"]].get("state") == "projected" for c in ("a", "b"))
        if projected and not e["confirmation_project"]:
            assert e["sigma"] >= 1.0, e["id"]


def test_one_reference_per_figure(batch, facts):
    """n objects of a figure give at most n − 1 deviations (no triangle counted twice)."""
    g = defaultdict(lambda: (set(), 0))
    for e in batch:
        f = facts[e["a"]["fact"]]
        k = (f["source_id"], str(f["page"]), f.get("figure"))
        objects, n = g[k]
        g[k] = (objects | {(e["a"]["fact"], e["a"]["line"]), (e["b"]["fact"], e["b"]["line"])}, n + 1)
    for k, (objects, n) in g.items():
        assert n <= len(objects) - 1, k


def test_expected_candidates(batch):
    pairs = {(e["a"].get("station_id") or e.get("near_of", {}).get("station_id"), e["a"]["line"], e["b"]["line"],
               e["place"]) for e in batch}
    for p in [("charles_de_gaulle_etoile", "M1", "RER A", "stations"),
              ("charles_de_gaulle_etoile", "M6", "RER A", "stations"),
              ("charles_de_gaulle_etoile", "M2", "RER A", "crossing"),
              ("saint_augustin", "M9", "RER A", "voisin"),
              ("nation", "M2", "RER A", "stations"),
              ("reaumur_sebastopol", "M4", "M3", "crossing"),
              ("opera", "M3", "M8", "stations"),
              ("saint_lazare", "M14", "RER E", "crossing"),
              ("gare_de_l_est", "M5", "M4", "stations"),
              ("gare_de_l_est", "M7", "M4", "stations"),
              ("gare_de_lyon", "RER D", "RER A", "stations")]:
        assert p in pairs, p


def test_discarded_with_reasons(built, facts):
    _, discarded = built
    rationale = {k: c for c, _, refs in discarded for k in refs}
    assert "histolab_rer_a_coupes:hlra_051" not in rationale               # Gare de Lyon: candidate ec_011, no longer discarded
    assert rationale["etoile_rer_1965_1967:etrer_040"] == "contradiction not resolved"   # Auber 1965 / 1967
    assert rationale["republique_equipements_faits:rep_eq_032"] == "link not written"
    assert rationale["place_d_italie_equipements_faits:pit_eq_002"] == "link not written"
    for k in rationale:
        assert k in facts, k


def test_nothing_retained_without_verdict(batch, tmp_path):
    """On the batch built in memory, written to a temporary file, with no verdict at all: nothing is retained
    (the test stays active when the verdicts of the real batch exist)."""
    f = tmp_path / "deviations.jsonl"
    f.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in batch))
    assert A.read_deviations(file=f, verdicts={}) == []
    assert len(A.read_deviations(file=f, verdicts={}, trial=True)) == len(batch)


def test_batch_placed_in_the_model(batch):
    if not (A.MOD / "rail_stations.parquet").exists() or not (A.MOD / "crossings.parquet").exists():
        pytest.skip("model absent")
    import pandas as pd
    nd, seg, tracks, stl, idx = A.load()
    cross = pd.read_parquet(A.MOD / "crossings.parquet")
    eqs, non_places = A.equations_deviations(batch, nd, seg, stl, idx, cross)
    assert non_places == []
    assert {q["id"] for q in eqs} == {e["id"] for e in batch}


def test_module_writes_no_verdict():
    from pipeline.inference import line_offsets
    written = {line_offsets.OUTPUT, line_offsets.REPORT}
    assert all("verification" not in p.as_posix() for p in written)
    src = (A.ROOT / "pipeline/inference/line_offsets.py").read_text()
    assert src.count("write_text(") == 2 and "VERIF" not in src


def test_batch_without_machine_path():
    if el.OUTPUT.exists():
        assert "/Users/" not in el.OUTPUT.read_text()
        for l in el.OUTPUT.read_text().splitlines():
            assert json.loads(l)["type"] == "deviation"


def test_details_corrected_after_verdicts(batch):
    e2 = next(e for e in batch if e["id"] == "ec_002")
    assert "48,25 à 48,29" in e2["quote"] and "48 25" not in e2["quote"]
    e8 = next(e for e in batch if e["id"] == "ec_008")
    assert e8["file"] == "data/raw/apport_utilisateur/EOLE-EIA-Chapitre2.pdf"


def test_judged_values_unchanged(batch):
    """The ten candidates judged « accord » keep their value and their sigma (verdicts of 2026-12-14)."""
    judged = {"ec_001": (16.205, 0.5), "ec_002": (16.19, 0.5), "ec_003": (9.7, 0.61), "ec_004": (16.6, 1.187),
              "ec_005": (19.49, 0.5), "ec_006": (4.5, 1.049), "ec_007": (10.0, 1.01), "ec_008": (9.234, 1.53),
              "ec_009": (6.0, 1.005), "ec_010": (6.0, 1.005)}
    by = {e["id"]: e for e in batch}
    for k, (v, s) in judged.items():
        assert by[k]["value_m"] == pytest.approx(v, abs=1e-3) and by[k]["sigma"] == pytest.approx(s, abs=1e-3), k


def test_gare_de_lyon_candidate(batch):
    e = next(e for e in batch if e["id"] == "ec_011")
    assert e["status"] == "candidate" and e["value_m"] == pytest.approx(6.38, abs=1e-3)
