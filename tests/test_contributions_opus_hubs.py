"""Second batch of contributions integrated into the hubs: facts read by Opus and retained by the Verifier (D-031), written
vertical links missing from OSM, order of the line 14 levels at Saint-Lazare.

What these tests hold:
- only the RETAINED facts are cited (the Verifier's 3 disagreements never); each object that cites one carries the
  mention « lu par Opus, vérifié » or « lu par Opus, accepté par échantillon »;
- an elevation with no written datum only enters through the DIFFERENCE of two elevations from the same document and page (figure);
  none is converted to NGF (no `ngf` field cites an elevation whose unit does not write « NGF »);
- the facts for rail altitudes are not integrated: listed separately;
- a written vertical link missing from OSM is drawn as assumed (stated position, model height difference), or refused
  with its reason; never on an assumed platform (D-029.3);
- Saint-Lazare: the hall above the line 14 platforms is placed above those platforms, within one typical level,
  and no level floor takes the median of the platforms of two lines more than 4 m apart.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely
import yaml

from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[1]
KEPT = ROOT / "data/interim/document-reader/apports_opus_retenus.jsonl"
HUBS = ROOT / "data/interim/hubs"
TABLES = {
    "documented_annotations.yaml": "annotations",
    "documented_halls.yaml": "halls",
    "documented_connections.yaml": "connections",
    "written_floor_levels.yaml": "floor_levels",
    "written_checks.yaml": "checks",
    "vertical_links_written.yaml": "links",
}
REMOVED = {"opus_anciens_a_003", "opus_travaux_livrets_036", "opus_anciens_b_026"}
# facts for rail altitudes (Verifier's report): listed separately, never supports nor fitted levels
RAIL = {"opus_anciens_a_017", "opus_anciens_a_018", "opus_anciens_a_019", "opus_anciens_a_020", "opus_anciens_a_022",
        "opus_anciens_a_023", "opus_anciens_a_024", "opus_anciens_a_025", "opus_anciens_a_026",
        "opus_projets_correspondances_083", "opus_projets_correspondances_084", "opus_anciens_b_012",
        "opus_projets_correspondances_137", "opus_travaux_livrets_114",
        "opus_projets_correspondances_070", "opus_projets_correspondances_053", "opus_anciens_b_002",
        "opus_anciens_b_003", "opus_anciens_b_006"}


def _kept():
    return {json.loads(l)["id"]: json.loads(l) for l in KEPT.read_text().splitlines() if l.strip()}


def _cited(obj):
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _cited(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _cited(v)]
    return [obj] if isinstance(obj, str) and obj.startswith("opus_") else []


def _entrances():
    out = []
    for f, key in TABLES.items():
        fp = HUBS / f
        for e in (yaml.safe_load(fp.read_text()) or {}).get(key, []) if fp.exists() else []:
            out.append((f, e))
    return out


def _hub(pid):
    return [x for x in json.loads((HUBS / "hubs.json").read_text())["hubs"] if x["id"] == pid][0]


def test_only_retained_facts_cited():
    ret = _kept()
    cited = {(f, e["id"], x) for f, e in _entrances() for x in _cited(e)}
    assert len({x for _, _, x in cited}) >= 40, "the Opus batch must be integrated (at least 40 facts cited)"
    outside = sorted((f, i, x) for f, i, x in cited if x not in ret)
    assert not outside, f"non-retained facts cited: {outside[:5]}"
    assert not {x for _, _, x in cited} & REMOVED
    assert not REMOVED & set(ret)
    for o in P.KNOWN_ORDERS:
        assert not [x for x in _cited(o) if x not in ret]


def test_projects_not_existing():
    ret = _kept()
    for f, e in _entrances():
        for x in _cited(e):
            if ret[x]["state"] != "existing":
                assert e.get("state") in ("projected", "project", "history"), f"{e['id']} cites {x} ({ret[x]['state']}) as existing"


def test_loading_rejects_a_removed_opus_fact():
    with pytest.raises(AssertionError):
        P.verify_contributions(["opus_anciens_a_003"], "trial")
    with pytest.raises(AssertionError):
        P.verify_contributions(["opus_inconnu_999"], "trial")
    P.verify_contributions(["opus_anciens_b_029", "agy_ap_0542", "hl_036"], "trial")


def test_opus_provenance():
    ret = _kept()
    ech = next(i for i, f in ret.items() if f["status"] == "accepted_by_sample")
    pv = P.provenance_contributions(["hl_036", "opus_anciens_b_029", ech, "agy_ap_0542"])
    assert [p["fact"] for p in pv] == ["opus_anciens_b_029", ech, "agy_ap_0542"]
    assert pv[0]["reading"] == "read by Opus, verified"
    assert pv[1]["reading"] == "read by Opus, accepted by sample"
    assert pv[2]["reading"] == "read by Antigravity, verified"
    assert pv[0]["source_id"] == ret["opus_anciens_b_029"]["source_id"] and len(pv[0]["quote"].split()) <= 12
    assert "read by Opus" in P.mention_contributions(["opus_anciens_b_029"])


def test_elevations_by_difference_only():
    ret = _kept()
    ctl = yaml.safe_load((HUBS / "written_checks.yaml").read_text())["checks"]
    by_elevations = [c for c in ctl if c.get("elevations")]
    assert len(by_elevations) >= 2      # Gare de l'Est 1931, Val de Fontenay 2019 (Magenta: OSM levels cannot be matched)
    for c in by_elevations:
        h, b = (ret[x] for x in c["elevations"])
        assert h["source_id"] == b["source_id"] and h["page"] == b["page"], c["id"]
        assert c.get("dz") is None, "the height difference is computed from the two elevations, it is not copied"
        assert P.dz_of_elevations(c) == pytest.approx(float(h["value"]) - float(b["value"]))
    # an elevation from two different pages is refused at loading
    with pytest.raises(AssertionError):
        P.dz_of_elevations({"id": "trial", "elevations": ["opus_anciens_b_027", "opus_projets_correspondances_020"]})
    # never an NGF value drawn from an elevation without « NGF » written
    for f, e in _entrances():
        for k in ("ngf", "checks_ngf", "written_ngf"):
            for x in _cited(e.get(k) if isinstance(e, dict) else None):
                assert "NGF" in str(ret[x].get("unit")) and "non écrit" not in str(ret[x].get("unit")), (f, e["id"], x)


def test_rail_not_integrated():
    a = pd.read_parquet(ROOT / "data/interim/anchors.parquet")
    # D-032: only the anchors of the `apports_documents` batch (appuis_documents.TRADUCTION) cite a contribution
    from pipeline.inference.document_supports import TRANSLATION
    cited = {i for col in a.columns for v in a[col].astype(str) for i in v.split("+") if "opus_" in i}
    assert cited and cited <= set(TRANSLATION), sorted(cited - set(TRANSLATION))
    assert not _cited(yaml.safe_load((HUBS / "written_floor_levels.yaml").read_text())), "neither fitted level nor written ground (sols key)"
    from pipeline.export import contributions_opus_sorting as T
    t = {x["id"]: x for x in T.sort(write=False)}
    for i in RAIL:
        assert t[i]["rail"] is True, i


def test_complete_sorting():
    from pipeline.export import contributions_opus_sorting as T
    t = T.sort(write=False)
    ret = _kept()
    assert len(t) == len(ret) and {x["id"] for x in t} == set(ret)
    for x in t:
        assert x["decision"] in ("integrated", "not integrated")
        assert (x["decision"] == "integrated") == bool(x["cited_by"])
        assert x["rationale"] or x["decision"] == "integrated"
    assert sum(x["decision"] == "integrated" for x in t) >= 40


def test_opus_checks_reported():
    hubs = json.loads((HUBS / "hubs.json").read_text())["hubs"]
    all = [c for p in hubs for c in p.get("written_checks", []) if any(x.startswith("opus_") for x in c["facts"])]
    assert len(all) >= 10
    for c in all:
        assert c["corrected"] is False and c["contributions"]
        assert any(a["reading"].startswith("read by Opus") for a in c["contributions"])
    gde = {x["id"]: x for x in _hub("gare_de_l_est")["written_checks"]}
    assert gde["gde_cotes_pas_perdus_1931"]["written_dz"] == pytest.approx(3.60)


def test_written_vertical_links():
    lv = yaml.safe_load((HUBS / "vertical_links_written.yaml").read_text())["links"]
    ids = {e["id"] for e in lv}
    for i in ("sl_m14_ascenseur_quai_1", "den_ascenseur_quai_nord_sortie_4", "nat_escalier_mecanique_sortie_4",
              "pso_escalier_mecanique_quai_saint_denis_sortie_3"):
        assert i in ids, i
    f = gpd.read_parquet(ROOT / "data/interim/parts/features_hubs.parquet")
    z = pd.read_parquet(ROOT / "data/interim/parts/z_hubs.parquet")
    hubs = json.loads((HUBS / "hubs.json").read_text())["hubs"]
    tracked = {t["id"]: t for p in hubs for t in p.get("vertical_links_written", [])}
    assert set(tracked) == ids
    traced = [t for t in tracked.values() if t["status"].startswith("drawn")]
    assert len(traced) >= 3
    for t in tracked.values():
        assert t["status"].startswith(("drawn", "refused")) and t["position"] is not None or t["status"].startswith("refused")
        assert t["corrected"] is False
    assert tracked["pso_escalier_mecanique_quai_saint_denis_sortie_3"]["status"].startswith("refused")
    assert "D-029" in tracked["pso_escalier_mecanique_quai_saint_denis_sortie_3"]["status"]
    for t in traced:
        d = f[f.id == t["feature_id"]]
        assert len(d) == 1, t["id"]
        d = d.iloc[0]
        assert bool(d.assumed) and d["type"] in ("elevator", "escalator") and d.origin.startswith("liaison écrite")
        assert "position" in d.doc_part and "assumed" in d.doc_part
        c = shapely.get_coordinates(d.geometry, include_z=True)
        assert abs((c[:, 2].max() - c[:, 2].min()) - t["dz_model"]) < 0.01
        assert t["dz_model"] > 0
        assert len(z[z.feature_id == t["feature_id"]]) == len(c)
    sl = tracked["sl_m14_ascenseur_quai_1"]
    assert sl["status"].startswith("drawn") and "milieu du quai" in sl["position"]


def test_saint_lazare_m14_levels():
    p = _hub("saint_lazare_auber_opera")
    dd = [x for x in p["split_floor_levels"] if x["station"] == "saint_lazare" and x["level_osm"] == -4.0]
    assert dd and dd[0]["decision"] == "confirmed", "the written order M14 under M13 (m3_112) splits level -4"
    c = {x["id"]: x for x in p["written_checks"]}
    zs, zq, zr = (c[i]["z_model"] for i in ("sl_m14_niveau_salle", "sl_m14_niveau_quais", "sl_m14_niveau_rue"))
    assert zq < zs < zr
    assert 2.0 <= zs - zq <= 8.0, f"hall {zs} at {zs - zq:.2f} m above the M14 platform"
    # no level floor at the median of the platforms of two separate lines (16,96 m between 12,80 and 21,13)
    z = pd.read_parquet(ROOT / "data/interim/parts/z_hubs.parquet")
    r = z[z.feature_id == "poles:saint_lazare_auber_opera:osm:way:500943233"].iloc[0]
    assert min(abs(r.z - 12.8), abs(r.z - 21.13)) < 0.6, r.z
