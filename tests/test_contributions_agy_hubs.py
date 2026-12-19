"""Facts from the user contributions read by Antigravity and checked by the Verifier (D-031), integrated into the hubs.

Rules held here:
- only the retained facts (`apports_agy_retenus.jsonl`: « verifie » or « accepte_par_echantillon ») are cited by the hub
  tables; the facts withdrawn by the Verifier (disagreement) never are;
- a project or a variant is not the existing state: no fact about another state is cited as existing;
- each object that cites one of these facts carries its source, its page, a quote of 12 words at most and the mention
  « lu par Antigravity, vérifié » or « lu par Antigravity, accepté par échantillon »;
- a lift floor numbering is read as a level only if floor 0 is written as the street (Saint-Lazare M14,
  Pont Cardinet); it is never converted into an altitude;
- the written checks (height difference, depth, order, level) are reported, never imposed;
- the facts for rail altitudes are not integrated (neither anchor nor fitted level).
"""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import yaml

from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[1]
KEPT = ROOT / "data/interim/document-reader/apports_agy_retenus.jsonl"
ALL = ROOT / "data/interim/document-reader/apports_agy.jsonl"
TABLES = {
    "documented_annotations.yaml": "annotations",
    "documented_halls.yaml": "halls",
    "documented_connections.yaml": "connections",
    "written_floor_levels.yaml": "floor_levels",
    "written_checks.yaml": "checks",
}
REMOVED = {"agy_ap_0241", "agy_ap_0242", "agy_ap_0557", "agy_ap_0183", "agy_ap_0182", "agy_ap_0244", "agy_ap_0338",
           "agy_ap_0247", "agy_ap_0342"}


def _kept():
    return {json.loads(l)["id"]: json.loads(l) for l in KEPT.read_text().splitlines() if l.strip()}


def _cited(obj):
    """All the agy_ap_ identifiers cited anywhere in a table entry."""
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _cited(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _cited(v)]
    return [obj] if isinstance(obj, str) and obj.startswith("agy_ap_") else []


def _entrances():
    out = []
    for f, key in TABLES.items():
        fp = ROOT / "data/interim/hubs" / f
        for e in (yaml.safe_load(fp.read_text()) or {}).get(key, []) if fp.exists() else []:
            out.append((f, e))
    return out


def _hub(pid):
    return [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == pid][0]


def test_only_retained_facts_cited():
    ret = _kept()
    cited = {(f, e["id"], x) for f, e in _entrances() for x in _cited(e)}
    assert len({x for _, _, x in cited}) >= 40, "the contributions must be integrated (at least 40 facts cited)"
    outside = sorted((f, i, x) for f, i, x in cited if x not in ret)
    assert not outside, f"facts not retained by the Verifier cited: {outside[:5]}"
    assert not {x for _, _, x in cited} & REMOVED
    for o in P.KNOWN_ORDERS:
        assert not [x for x in _cited(o) if x not in ret]


def test_removed_facts_absent_from_retained():
    # reading safeguard: the list of the Verifier's disagreements is not among the retained facts
    assert not REMOVED & set(_kept())
    all_ = {json.loads(l)["id"] for l in ALL.read_text().splitlines() if l.strip()}
    assert REMOVED <= all_


def test_projects_not_existing():
    ret = _kept()
    for f, e in _entrances():
        state = e.get("state", "existing")
        for x in _cited(e):
            if ret[x]["state"] != "existing":
                assert state in ("projected", "project"), f"{e['id']} cites {x} ({ret[x]['state']}) as existing"


def test_loading_rejects_a_removed_fact():
    with pytest.raises(AssertionError):
        P.verify_contributions(["agy_ap_0557"], "trial")
    P.verify_contributions(["agy_ap_0542", "hl_036"], "trial")


def test_provenance_unit():
    pv = P.provenance_contributions(["hl_036", "agy_ap_0542", "agy_ap_0548"])
    assert [p["fact"] for p in pv] == ["agy_ap_0542", "agy_ap_0548"]
    ret = _kept()
    for p in pv:
        assert p["source_id"] == ret[p["fact"]]["source_id"] and p["page"] == ret[p["fact"]]["page"]
        assert len(p["quote"].split()) <= 12
        assert p["reading"] == ("read by Antigravity, verified" if ret[p["fact"]]["status"] == "verified"
                                else "read by Antigravity, accepted by sample")
    assert pv[0]["reading"].endswith("verified") and pv[1]["reading"].endswith("accepted by sample")
    txt = P.mention_contributions(["agy_ap_0542"])
    assert "Antigravity" in txt and "p. 1" in txt and ret["agy_ap_0542"]["source_id"] in txt
    assert P.mention_contributions(["hl_036"]) == ""


def test_truncated_quote():
    long = " ".join(f"m{i}" for i in range(30))
    assert len(P.short_quote(long).split()) <= 12


def test_written_deviation():
    assert P.written_deviation(9.0, dz=10.0) == pytest.approx(-1.0)
    assert P.written_deviation(5.0, dz_min=6.0, dz_max=7.5) == pytest.approx(-1.0)
    assert P.written_deviation(6.5, dz_min=6.0, dz_max=7.5) == 0.0
    assert P.written_deviation(9.0, dz_min=6.0, dz_max=7.5) == pytest.approx(1.5)
    assert P.written_deviation(28.0, dz_min=30.0) == pytest.approx(-2.0)
    assert P.written_deviation(31.0, dz_min=30.0) == 0.0
    assert P.written_deviation(20.0, dz_max=23.0) == 0.0
    assert P.written_deviation(None, dz=3.0) is None


def test_checks_table():
    t = yaml.safe_load((ROOT / "data/interim/hubs/written_checks.yaml").read_text())["checks"]
    ids = [c["id"] for c in t]
    assert len(ids) == len(set(ids))
    for c in t:
        assert c["type"] in ("dz", "order", "floor_level") and c.get("facts") and c.get("text"), c["id"]
        if c["type"] == "dz":
            # written value, bound or range; or two elevations from the same figure (Opus batch: height difference computed from them)
            assert any(c.get(k) is not None for k in ("dz", "dz_min", "dz_max", "elevations")), c["id"]
    # a floor numbering is only read in a group where floor 0 is written as the street
    groups = {}
    for c in t:
        if c["type"] == "floor_level":
            groups.setdefault(c["group"], []).append(c)
    assert groups
    for g, cs in groups.items():
        zero = [c for c in cs if c["written_floor_level"] == 0]
        assert zero and "ground" in zero[0]["object"], f"group {g}: floor 0 = street not written"
    # the categories of the accessibility booklets are ranges, never a value
    for c in t:
        if any(json.loads(l)["id"] in c["facts"] for l in KEPT.read_text().splitlines()
               if "moyenne profondeur" in json.loads(l)["quote"] or "peu profonde" in json.loads(l)["quote"]):
            assert c.get("dz") is None and (c.get("dz_min") is not None or c.get("dz_max") is not None), c["id"]


def test_rail_not_integrated():
    # no rail support nor fitted level cites a contribution: the facts for rail altitudes are listed, not integrated
    a = pd.read_parquet(ROOT / "data/interim/anchors.parquet")
    # D-032: only the anchors of the `apports_documents` batch (appuis_documents.TRADUCTION) cite a contribution
    from pipeline.inference.document_supports import TRANSLATION
    cited = {i for col in a.columns for v in a[col].astype(str) for i in v.split("+") if "agy_ap_" in i}
    assert cited and cited <= set(TRANSLATION), sorted(cited - set(TRANSLATION))
    lvl = yaml.safe_load((ROOT / "data/interim/hubs/written_floor_levels.yaml").read_text())
    assert not _cited(lvl)


def test_hub_pont_cardinet_provenance_and_levels():
    p = _hub("pont_cardinet")
    t = {x["id"]: x for x in p["documented_annotations"]}["pc_ascenseurs_quais"]
    assert {"agy_ap_0546", "agy_ap_0547"} <= {a["fact"] for a in t["contributions"]}
    f = gpd.read_parquet(ROOT / "data/interim/parts/features_hubs.parquet")
    d = f[f.id == "poles:pont_cardinet:osm:node:8238115763"].iloc[0]
    assert "read by Antigravity" in d.doc_text and "agy_ap_0547" in d.fact_id
    c = {x["id"]: x for x in p["written_checks"]}
    assert c["pc_ordre_salle_quais"]["held"] is True and c["pc_ordre_salle_quais"]["corrected"] is False
    lvl = [x for x in p["written_checks"] if x["type"] == "floor_level"]
    assert {x["written_floor_level"] for x in lvl} == {0, -1, -3}
    assert all(x["z_model"] is not None for x in lvl)
    assert any(x.get("level_osm") == -2 for x in lvl), "the OSM platform is at level -2 (different numbering, reported)"


def test_hub_saint_lazare_m14():
    p = _hub("saint_lazare_auber_opera")
    c = {x["id"]: x for x in p["written_checks"]}
    o = c["sl_m14_ordre_salle_quais"]
    assert o["type"] == "order" and o["dz_model"] is not None and isinstance(o["held"], bool)
    assert {c[i]["written_floor_level"] for i in ("sl_m14_niveau_rue", "sl_m14_niveau_salle", "sl_m14_niveau_quais")} == {0, -4, -5}
    assert c["auber_ordre_rer_a_m3"]["held"] is True


def test_checks_reported_never_corrected():
    hubs = json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"]
    all_ = [c for p in hubs for c in p.get("written_checks", [])]
    assert len(all_) >= 15
    for c in all_:
        assert c["corrected"] is False
        if c["type"] == "dz" and c["dz_model"] is not None:
            assert c["disagreement"] == (abs(c["deviation_m"]) > 1.0)
        assert c["contributions"] or not [x for x in c["facts"] if x.startswith("agy_ap_")]


def test_added_orders():
    o = {(x["hub"], x["below"], x["above"]) for x in P.KNOWN_ORDERS}
    assert ("la_defense", "RER E", "RER A") in o and ("saint_lazare_auber_opera", "RER A", "M3") in o
    p = _hub("la_defense")
    assert any("RER E below RER A" in x["detail"] for x in p["known_orders"])


def test_porte_de_saint_ouen_written_link():
    d = {x["id"]: x for x in yaml.safe_load((ROOT / "data/interim/hubs/documented_connections.yaml").read_text())["connections"]}
    e = d["pso_quai_saint_denis_sortie_3"]
    assert "agy_ap_0407" in e["facts"] and e["state"] == "existing"
    t = {x["id"]: x for x in _hub("porte_de_saint_ouen")["documented_connections"]}["pso_quai_saint_denis_sortie_3"]
    assert t.get("status")


def test_complete_sorting():
    from pipeline.export import contributions_agy_sorting as T
    t = T.sort(write=False)
    ret = _kept()
    assert len(t) == len(ret) and {x["id"] for x in t} == set(ret)
    for x in t:
        assert (x["decision"] == "integrated") == bool(x["cited_by"]) and (x["rationale"] is None) == bool(x["cited_by"]), x["id"]
        if x["state"] != "existing":
            assert x["decision"] == "not integrated", x["id"]
    # safe attachments only to stations of the model, and never in place of a station_id already given
    st = set(pd.read_parquet(ROOT / "data/canonical/features.parquet", columns=["station"]).station.dropna())
    for x in t:
        if x["attachment"]:
            assert x["station_id"] is None and x["kept_station"] in st, x["id"]
    assert sum(1 for x in t if x["attachment"]) >= 40
    assert sum(1 for x in t if x["decision"] == "integrated") >= 60
