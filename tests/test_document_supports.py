"""Supports drawn from the documents submitted by the user (apports_agy and apports_opus batches, verified): trial W.

Each fact marked « rail » by the Interior Modeler, and each depth category of the accessibility
booklets, receives a written translation in a versioned table (`document_supports.TRANSLATION`):
station anchor, point anchor, deviation between two lines, soft bound, confirmation or justified deviation.
Rules checked here:
- no fact without a verdict, or judged in disagreement, enters;
- no elevation from an unwritten datum enters as an altitude: only an elevation where « NGF » is written, or the difference of
  two elevations from the same figure;
- a range is not a point anchor: soft bound;
- the trial batch is written to a trial folder; the production anchors are not touched by the trial.
Since D-032, the anchors, points and deviations of the batch also enter the default chain
(tests/test_supports_documents_production.py): the trial is compared with production without the batch.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import document_supports as AD
from pipeline.inference import anchors as AN

ROOT = Path(__file__).resolve().parents[1]
USED = {"anchor", "point", "deviation", "bound", "dans_ancrage"}


def _sorting(batch):
    return json.loads((ROOT / f"data/interim/interior-modeler/contributions_{batch}_sorting.json").read_text())["facts"]


# ---------- la table ----------

def test_translation_covers_rail_facts_and_booklets():
    rail = {f["id"] for f in _sorting("agy") if "rail altitudes" in str(f.get("rationale"))}
    rail |= {f["id"] for f in _sorting("opus") if f.get("rail")}
    assert len(rail) == 24 + 59
    missing = rail - set(AD.TRANSLATION)
    assert not missing, missing
    booklets = {i for i, f in AD.facts().items()
               if "station" in str(f.get("quote")).lower() and "profond" in str(f.get("quote")).lower()
               and f.get("type") in ("depth", "height_difference")}
    assert not booklets - set(AD.TRANSLATION), booklets - set(AD.TRANSLATION)
    for i, t in AD.TRANSLATION.items():
        assert t["mecanisme"] in USED | {"confirmation", "ecarte"}, i
        assert len(t.get("rationale", "")) > 10, i


def test_no_refused_or_unverified_fact_used():
    v = AD.verdicts()
    for i, t in AD.TRANSLATION.items():
        if t["mecanisme"] in USED:
            for f in [i] + t.get("faits_lies", []):
                assert v.get(f, {}).get("verdict") in ("agreement", "imprecise"), (i, f)
    refused = [i for i, r in v.items() if r.get("verdict") == "disagreement"]
    assert refused
    for i in refused:
        assert AD.TRANSLATION.get(i, {"mecanisme": "ecarte"})["mecanisme"] not in USED, i


def test_no_elevation_with_an_unwritten_datum():
    f = AD.facts()
    st = AD.anchors_station().set_index("id")
    for i, r in st.iterrows():
        if r.altitude_ngf_m is not None and np.isfinite(r.altitude_ngf_m):
            assert "NGF" in str(f[i].get("unit")), i
    # Créteil: 38,40 NGF written, minus the platform − rail difference from the same figure
    t = AD.TRANSLATION["opus_projets_correspondances_080"]
    assert t["mecanisme"] == "anchor" and t["object"] == "rail"
    assert set(t["faits_lies"]) == {"opus_projets_correspondances_083", "opus_projets_correspondances_084"}
    assert st.loc["opus_projets_correspondances_080", "altitude_ngf_m"] == pytest.approx(
        38.40 - (38.40 - np.median([37.48, 37.50])))
    for i in ("opus_projets_correspondances_083", "opus_projets_correspondances_084"):
        assert AD.TRANSLATION[i]["mecanisme"] == "dans_ancrage"
    for i in ("opus_m1_val_de_fontenay_012", "opus_m1_val_de_fontenay_013", "opus_anciens_a_017",
              "opus_anciens_a_018", "opus_anciens_a_019", "opus_anciens_a_020"):
        assert AD.TRANSLATION[i]["mecanisme"] == "ecarte", i


def test_line_11_from_1936_discarded():
    l11 = [i for i in AD.TRANSLATION if i.startswith("opus_anciens_b_0") and i not in ("opus_anciens_b_012", "opus_anciens_b_013")]
    assert len(l11) >= 8
    assert all(AD.TRANSLATION[i]["mecanisme"] == "ecarte" for i in l11)


def test_m14_north_confirmations_and_discarded_cases():
    for i in ("opus_projets_correspondances_139", "opus_projets_correspondances_142",
              "opus_projets_correspondances_145", "opus_projets_correspondances_148"):
        assert AD.TRANSLATION[i]["mecanisme"] == "confirmation"
    for i in ("agy_ap_0292", "agy_ap_0369", "agy_ap_0012", "agy_ap_0147", "opus_projets_correspondances_137",
              "agy_ap_0330"):
        assert AD.TRANSLATION[i]["mecanisme"] == "ecarte", i


def test_booklet_categories_match_the_verifier():
    v = AD.verdicts()
    f = AD.facts()
    n = 0
    for i, t in AD.TRANSLATION.items():
        if t.get("categorie") is None:
            continue
        n += 1
        assert t["mecanisme"] == "bound"
        lo, hi = AD.CATEGORIES_BOOKLET[t["categorie"]]
        c = v[i].get("correction") or {}
        if "value_min" in c or "value_max" in c:
            if lo is not None:
                assert c.get("value_min") == lo
            if hi is not None:
                assert c.get("value_max") == hi
        else:      # Opus batches: value and direction of the bound in the fact
            g = str(f[i].get("quantity"))
            if t["categorie"] == "mean":
                assert "6 et 7,5" in g
            elif t["categorie"] == "tres_profonde":
                assert "supérieur à 7,5" in g
            else:
                assert "inférieur à 6" in g
    assert n == 35


# ---------- building the trial folder (real data) ----------

def _hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def trial(tmp_path_factory):
    prod = [ROOT / "data/interim" / n for n in ("anchors.parquet", "anchors_points.parquet", "anchors_detail.parquet")]
    before = [_hash(p) for p in prod]
    d = tmp_path_factory.mktemp("appuis_W")
    r = AD.build(d)
    assert [_hash(p) for p in prod] == before, "the production anchors must not change"
    return d, r


def test_grouping_identical_to_anchors():
    det = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground = {(r.station_id, r.line): r.ground for r in stl.itertuples()}
    a = AD.group(det, ground).set_index(["station_id", "line"]).sort_index()
    b = pd.read_parquet(ROOT / "data/interim/anchors.parquet").set_index(["station_id", "line"]).sort_index()
    assert list(a.index) == list(b.index)
    assert np.allclose(a.z_rail, b.z_rail) and np.allclose(a.sigma, b.sigma)


def _base_without_batch():
    det = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground = {(r.station_id, r.line): r.ground for r in stl.itertuples()}
    return AD.group(det[det.batch != AD.BATCH], ground).set_index(["station_id", "line"])


def test_trial_anchors(trial):
    d, r = trial
    base = _base_without_batch()
    w = pd.read_parquet(d / "anchors.parquet").set_index(["station_id", "line"])
    new = set(w.index) - set(base.index)
    assert new == {("nationale", "M6"), ("villejuif_louis_aragon", "M7"), ("pont_de_sevres", "M9"),
                        ("gare_d_austerlitz", "M10"), ("creteil_l_echat", "M8")}
    assert not set(base.index) - set(w.index)
    changes = {k for k in base.index if not np.isclose(base.loc[k, "z_rail"], w.loc[k, "z_rail"])
               or not np.isclose(base.loc[k, "sigma"], w.loc[k, "sigma"]) or base.loc[k, "anchor_id"] != w.loc[k, "anchor_id"]}
    assert changes <= {("bagneux_lucie_aubrac", "M4"), ("val_de_fontenay_rer_a", "RER A")}
    c = w.loc[("creteil_l_echat", "M8")]
    assert c.z_rail == pytest.approx(37.49) and c.sigma == pytest.approx(0.15) and c.method == "elevation_document"
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground_nat = float(stl[(stl.station_id == "nationale") & (stl.line == "M6")].ground.iloc[0])
    assert w.loc[("nationale", "M6"), "z_rail"] == pytest.approx(ground_nat + 8.67 - 0.85)
    assert w.loc[("nationale", "M6"), "sigma"] >= 1.0


def test_trial_deviation_and_bound_points(trial):
    d, r = trial
    pb = pd.read_parquet(ROOT / "data/interim/anchors_points.parquet")
    pw = pd.read_parquet(d / "anchors_points.parquet")
    assert len(pw) == len(pb) + 3
    pd.testing.assert_frame_equal(pw.iloc[:len(pb)].reset_index(drop=True), pb.reset_index(drop=True), check_dtype=False)
    h = pw.iloc[len(pb):]
    assert h.datum.nunique() == 1 and set(h.line) == {"M3", "M9", "M12"}
    assert np.allclose(sorted(h.depth), sorted([6.64, 11.86, 16.37]))
    assert set(h.source_id) == {AD.SOURCE_HAUSSMANN}
    ec = [json.loads(l) for l in (d / "deviations.jsonl").read_text().splitlines()]
    assert {e["id"] for e in ec} == {"opus_anciens_a_025", "opus_anciens_a_026", "opus_m1_val_de_fontenay_014"}
    e = {x["id"]: x for x in ec}
    assert e["opus_anciens_a_025"]["value_m"] == 5.22 and e["opus_anciens_a_025"]["sigma"] == 0.5
    assert e["opus_anciens_a_025"]["source_id"] == AD.SOURCE_HAUSSMANN
    assert e["opus_m1_val_de_fontenay_014"]["value_m"] == pytest.approx(6.5 + AN._hq("RER A") - AN._hq("RER E"))
    b = [json.loads(l) for l in (d / "bounds.jsonl").read_text().splitlines()]
    bm = {(x["station_id"], x["line"]): x for x in b}
    assert ("corvisart", "M6") not in bm
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground = float(stl[(stl.station_id == "montgallet") & (stl.line == "M8")].ground.iloc[0])
    assert bm[("montgallet", "M8")]["zmax"] == pytest.approx(ground - 6.0 - 0.85)
    assert bm[("montgallet", "M8")]["zmin"] == pytest.approx(ground - 7.5 - 0.85)
    assert bm[("picpus", "M6")]["zmax"] is None or bm[("picpus", "M6")]["zmin"] is None
    assert len(b) == 35 + 3     # 35 booklet categories; Stalingrad, Auber excavation bottom, Porte Maillot box
    t = pd.read_csv(d / "translation.csv")
    assert set(t.id) == set(AD.TRANSLATION)
