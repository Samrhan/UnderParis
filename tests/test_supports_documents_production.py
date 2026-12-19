"""D-032: the supports drawn from the submitted documents (station anchors, boulevard Haussmann points, deviations) enter
the default chain; the booklet bounds remain inactive by default (--bounds option only).

A single source of truth: the retained facts (data/interim/document-reader/apports_*_retenus.jsonl) and the
Verifier's verdicts. The `TRANSLATION` table carries only the interpretation (mechanism, station, object, direction,
uncertainty of the document), never the value read.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import anchors as AN
from pipeline.inference import document_supports as AD

ROOT = Path(__file__).resolve().parents[1]
VALUES_FORBIDDEN = {"depth_m", "altitude_ngf_m", "value_m", "valeur_quais_m"}
DEVIATIONS_DOC = {"opus_anciens_a_025", "opus_anciens_a_026", "opus_m1_val_de_fontenay_014"}
NEW = {("nationale", "M6"), ("villejuif_louis_aragon", "M7"), ("pont_de_sevres", "M9"),
             ("gare_d_austerlitz", "M10"), ("creteil_l_echat", "M8")}


def _value(i):
    f, v = AD.facts()[i], AD.verdicts()[i]
    return float((v.get("correction") or {}).get("value", f["value"]))


def test_table_carries_no_read_value():
    for i, t in AD.TRANSLATION.items():
        assert not VALUES_FORBIDDEN & set(t), i
        if t["mecanisme"] == "bound" and not t.get("categorie"):
            assert t.get("prof_rail_min") is None and t.get("prof_rail_max") is None, i


def test_values_equal_to_facts():
    st = AD.anchors_station().set_index("id")
    assert set(st.index) == {i for i, t in AD.TRANSLATION.items() if t["mecanisme"] == "anchor"}
    for i, r in st.iterrows():
        if i == "opus_projets_correspondances_080":
            q = _value(i)
            rails = [_value(j) for j in AD.TRANSLATION[i]["faits_lies"]]
            assert r.altitude_ngf_m == pytest.approx(q - (q - float(np.median(rails))))
        elif i == "opus_anciens_b_012":     # platform above the street
            assert r.depth_m == pytest.approx(-_value(i))
        else:
            assert r.depth_m == pytest.approx(_value(i)), i
    assert st.loc["agy_ap_0246", "sigma_source"] == 3.0       # Verifier's correction
    ec = {e["id"]: e for e in AD.deviations_documents()}
    assert set(ec) == DEVIATIONS_DOC
    for i in ("opus_anciens_a_025", "opus_anciens_a_026"):
        assert ec[i]["value_m"] == pytest.approx(_value(i))
    assert ec["opus_m1_val_de_fontenay_014"]["value_m"] == pytest.approx(
        _value("opus_m1_val_de_fontenay_014") + AN._hq("RER A") - AN._hq("RER E"))
    assert all(e["kept_by"] == "verdict" for e in ec.values())
    pts = AD.points_documents().set_index("anchor_id")
    for i in ("opus_anciens_a_022", "opus_anciens_a_023", "opus_anciens_a_024"):
        assert pts.loc[i, "depth"] == pytest.approx(_value(i))


def test_points_at_crossings_of_the_two_lines():
    nd = pd.read_parquet(ROOT / "data/interim/model/rail_nodes.parquet").set_index("id")
    seg = pd.read_parquet(ROOT / "data/interim/model/rail_segments.parquet")
    pts = AD.points_documents()
    assert len(pts) == 3 and pts.datum.nunique() == 1
    for r in pts.itertuples():
        t = AD.TRANSLATION[r.anchor_id]
        key = seg[(seg.u == r.node) | (seg.v == r.node)]
        assert any(t["line"] in str(l).split(";") for l in key.line), r.anchor_id
        other = seg[seg.line.apply(lambda l: t["other"] in str(l).split(";"))]
        xa, ya = nd.loc[other.u, "x"].values, nd.loc[other.u, "y"].values
        assert np.hypot(xa - r.x, ya - r.y).min() < 30.0, r.anchor_id


def test_production_anchors_contain_the_batch():
    det = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    batch = det[det.batch == AD.BATCH]
    assert set(batch.id) == {i for i, t in AD.TRANSLATION.items() if t["mecanisme"] == "anchor"}
    assert batch.kept.all()
    anc = pd.read_parquet(ROOT / "data/interim/anchors.parquet").set_index(["station_id", "line"])
    assert NEW <= set(anc.index)
    assert anc.loc[("creteil_l_echat", "M8"), "z_rail"] == pytest.approx(37.49)
    assert "opus_m1_val_de_fontenay_015" in anc.loc[("val_de_fontenay_rer_a", "RER A"), "anchor_id"]
    assert "opus_projets_correspondances_053" in anc.loc[("bagneux_lucie_aubrac", "M4"), "anchor_id"]


def test_build_anchors_reproducible():
    """The chain rebuilds the anchors in place identically (nothing written: redirected writing)."""
    det = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    anc = pd.read_parquet(ROOT / "data/interim/anchors.parquet")
    pts = pd.read_parquet(ROOT / AD.FILE_POINTS)
    written = {}
    true = pd.DataFrame.to_parquet
    try:
        pd.DataFrame.to_parquet = lambda self, p, *a, **k: written.__setitem__(Path(p).name, self.copy())
        text = Path.write_text
        Path.write_text = lambda self, *a, **k: None
        AN.build()
    finally:
        pd.DataFrame.to_parquet = true
        Path.write_text = text
    pd.testing.assert_frame_equal(written["anchors.parquet"], anc)
    pd.testing.assert_frame_equal(written["anchors_detail.parquet"], det)
    pd.testing.assert_frame_equal(written[Path(AD.FILE_POINTS).name].reset_index(drop=True), pts.reset_index(drop=True))


def test_points_read_by_default_by_elevations(tmp_path):
    nd, seg, tracks, stl, idx = A.load()
    a = A.anchors_rail(stl, idx)
    h = a[a.station_id == "point:" + AD.DATUM_HAUSSMANN]
    assert len(h) == 3 and set(h.line) == {"M3", "M9", "M12"}
    assert len(pd.read_parquet(ROOT / "data/interim/anchors_points.parquet")) == 8     # points_tunnel unchanged
    # trial folder without a document points file (appuis_S, appuis_W): nothing is added
    import shutil
    for n in ("anchors.parquet", "anchors_points.parquet"):
        shutil.copy(ROOT / "data/interim" / n, tmp_path / n)
    a2 = A.anchors_rail(stl, idx, folder=tmp_path)
    assert not (a2.station_id == "point:" + AD.DATUM_HAUSSMANN).any()
    assert len(a) == len(a2) + 3


def test_document_deviations_by_default_without_duplicate(tmp_path):
    ids = [e["id"] for e in A._read_all_deviations()]
    assert DEVIATIONS_DOC <= set(ids) and len(ids) == len(set(ids))
    f = tmp_path / "e.jsonl"
    f.write_text("".join(json.dumps(e) + "\n" for e in AD.deviations_documents()))
    ids2 = [e["id"] for e in A._read_all_deviations(extra_deviations=f)]
    assert sorted(ids2) == sorted(ids)
    assert not DEVIATIONS_DOC & {e["id"] for e in A._read_all_deviations(no_documents=True)}


def test_bounds_inactive_by_default():
    r = A.settings([])
    assert "bounds" not in r and not r.get("no_documents")
    assert A.options(["--no-document-supports"])["no_documents"] is True
    import inspect
    assert inspect.signature(A.run).parameters["bounds"].default is None


def test_production_reproduces_wa():
    r = json.loads((ROOT / "reports/cross_validation.json").read_text())
    assert r["withdrawals"] == 2 and r["n_deviations"] == 16 and r["written_orders_non_held"] == []
    assert "n_bornes" not in r or r["n_bornes"] == 0
    ids = {e["id"] for e in r["deviations"]}
    assert DEVIATIONS_DOC <= ids
    st = {(d["station"], d["line"]) for d in r["detail"]}
    assert NEW <= st and ("point:" + AD.DATUM_HAUSSMANN, "M12") in st
