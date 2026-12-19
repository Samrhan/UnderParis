"""Nation: two stacked RER A ticket-control halls (36 x 43 m written; position and level assumed, entry
above, exit below: inference by the Documentalist), hall - RER platform and hall - metro links (assumed path),
entry nation_m9_m1_m2_m6 completed (second 3 m corridor, one way) without duplicate, Bel-Air lift annotated."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
ANNOT = ROOT / "data/interim/hubs/documented_annotations.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "nation"
HALLS_NAT = ("nat_salle_entree_rer", "nat_salle_sortie_rer")


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_stacked_halls_table(halls):
    e, s = halls["nat_salle_entree_rer"], halls["nat_salle_sortie_rer"]
    for x in (e, s):
        assert x["hub"] == HUB and x["dimensions"]["written"]
        assert sorted([x["dimensions"]["length_m"], x["dimensions"]["width_m"]]) == [36, 43]
        assert "nat_eq_002" in x["dimensions"]["facts"]
        assert x["position"].get("assumed"), "position not written: stated as assumed"
        assert x["floor_level"].get("level") is not None and "suppos" in x["floor_level"]["reason"]
    assert e["floor_level"]["level"] > s["floor_level"]["level"], "entry above the exit (inference flagged)"
    assert "déduction" in e["floor_level"]["reason"] or "déduit" in e["floor_level"]["reason"]
    assert any("carrée" in d for d in e.get("disagreements") or [])


def test_m9_entrance_completed_without_duplicate(corresp):
    d = corresp["nation_m9_m1_m2_m6"]
    assert {"nat_eq_026", "nat_eq_027", "nat_eq_028", "nat_eq_029"} <= set(d["facts"])
    other = [x for x in corresp.values() if x["hub"] == HUB and x["id"] != d["id"]
              and "M9" in (x["from"].get("lines") or []) and "M2" in (x["to"].get("lines") or [])]
    assert not other, "the second corridor completes the existing entry, it does not duplicate it"


def test_hall_links_in_the_table(corresp):
    nat = [x for x in corresp.values() if x["hub"] == HUB]
    for sid in HALLS_NAT:
        tips = [x for x in nat if x["from"].get("hall") == sid or x["to"].get("hall") == sid]
        assert any("RER A" in (x["to"].get("lines") or []) for x in tips), sid
        assert any(set(x["to"].get("lines") or []) & {"M1", "M2", "M6", "M9"} for x in tips), sid
    # the two halls are not linked to each other: separate circuits (written, nat_eq_031, nat_eq_033)
    assert not [x for x in nat if {x["from"].get("hall"), x["to"].get("hall")} == set(HALLS_NAT)]


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def test_halls_placed_stacked(f):
    z = {}
    for sid in HALLS_NAT:
        s = f[f.doc_id == sid]
        assert len(s) == 1, sid
        r = s.iloc[0]
        assert r["type"] == "hall" and r.assumed and "assumed" in r.doc_part and "écrit" in r.doc_part
        assert "level (level" in r.doc_part, "level not written: stated as assumed"
        z[sid] = (shapely.get_coordinates(r.geometry, include_z=True)[0, 2], shapely.force_2d(r.geometry))
    (ze, ge), (zs, gs) = z["nat_salle_entree_rer"], z["nat_salle_sortie_rer"]
    assert ze > zs + 2.5, "entry above the exit, by at least one hall height"
    assert ge.intersection(gs).area > 0.95 * ge.area, "stacked: same footprint"
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == HUB) & (c["type"] == "platform")]
    zq = lambda ln: [float(shapely.get_coordinates(g, include_z=True)[0, 2]) for g, l in zip(q.geometry, q.line.astype(str)) if ln in l]
    assert max(zq("RER A")) < zs and ze < max(zq("M1") + zq("M2") + zq("M6")), "between the RER and the metro"


def test_poles_json_tracked():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    sd = {x["id"]: x for x in p["documented_halls"]}
    assert set(HALLS_NAT) <= set(sd) and all(sd[k]["status"].startswith("placed") for k in HALLS_NAT)
    cd = {x["id"]: x for x in p["documented_connections"]}
    ids = [k for k, x in cd.items() if x["from"].get("hall") in HALLS_NAT]
    assert len(ids) >= 4 and all(cd[k]["status"] for k in ids)
    assert any(cd[k]["status"].startswith("drawn") for k in ids), "at least one hall link drawn"
    an = {x["id"]: x for x in p["documented_annotations"]}
    assert an["nat_ascenseur_bel_air"]["annotated_objects"] >= 1
