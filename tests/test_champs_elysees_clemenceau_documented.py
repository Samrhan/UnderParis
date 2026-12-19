"""Champs-Élysées - Clemenceau: hub with no OSM interior, « reconstitué d'après des textes » (D-026, supplement).
Written (RATP bulletin 1975-01, a single article, elevation datum not written, never converted): L13 platforms 20,05,
intermediate hall 23,82, L1 platforms 27,05, ticket-control hall 29,05; escalators of about 3,20 m towards line 1;
four passages, including corridors at hall level passing under line 1. Only the differences are used, starting from
a model platform: intermediate hall = L1 platform - 3,23 m; ticket-control hall = L1 platform + 2,00 m. The model's deviations
(L1 - L13 platforms: 7,00 m written) are reported, never corrected. No fixed altitude: only written height differences."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
CANON = ROOT / "data/canonical/features.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "champs_elysees_clemenceau"
QUALITY = "reconstructed"
INTER, SUP = "cec_salle_intermediaire_echanges", "cec_salle_superieure_controles"
L1 = ("cec_salle_quai_l1_vincennes", "cec_salle_quai_l1_neuilly")
L13 = ("cec_salle_quai_l13_ouest", "cec_salle_quai_l13_est")


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_halls_table(halls):
    s = halls[INTER]
    rq = s["floor_level"]["relative_platform"]
    assert s["hub"] == HUB and rq["line"] == "M1" and rq["dz"] == pytest.approx(-3.23)
    assert {"hl_081", "hl_083", "dlb_eq_002"} <= set(s["floor_level"]["facts"])
    assert not s["dimensions"]["written"]
    t = halls[SUP]
    assert t["floor_level"]["relative_platform"]["line"] == "M1" and t["floor_level"]["relative_platform"]["dz"] == pytest.approx(2.00)
    assert {"hl_081", "hl_084"} <= set(t["floor_level"]["facts"])
    # the model's disagreement with the 7,00 m written between the platforms is kept visible
    assert any("7,00" in x for x in s["disagreements"])


def test_links_table(corresp):
    for cid in L1:
        d = corresp[cid]
        assert d["from"]["hall"] == INTER and d["to"]["lines"] == ["M1"] and d["to"]["platform_id"]
        assert d["written_flight"]["type"] == "escalator" and d["written_flight"]["height_difference_m"] == pytest.approx(3.20)
        assert "dlb_eq_001" in d["written_flight"]["facts"]
    assert corresp[L1[1]]["written_floor_level"]["application"]["dz"] == pytest.approx(-3.23), "corridors at hall level"
    for cid in L13:
        d = corresp[cid]
        assert d["to"]["lines"] == ["M13"] and d["written_flight"]["height_difference_m"] == pytest.approx(3.77)
    e = corresp["cec_salle_intermediaire_superieure"]
    assert e["written_flight"]["height_difference_m"] == pytest.approx(5.23) and "dlb_eq_005" in e["facts"]
    assert corresp["cec_entree_directe_quai_l1_vincennes"]["draw"] is False


def test_rule_and_order():
    from pipeline.export import hub_interiors as P
    assert set(P.reconstitution_texts(HUB)) >= {INTER}
    assert any(o["hub"] == HUB and o["below"] == "M13" and o["above"] == "M1" for o in P.KNOWN_ORDERS)


@pytest.fixture(scope="module")
def hub():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB]
    assert len(p) == 1, "hub exported"
    return p[0]


def test_quality(hub):
    assert hub["quality"] == QUALITY
    assert not hub["quality_detail"]["sentence_altitudes"].startswith("Elevations inferred from the OpenStreetMap storeys")


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def _z0(g):
    return float(shapely.get_coordinates(g, include_z=True)[0, 2])


def test_halls_at_platform_plus_height_difference(f):
    c = gpd.read_parquet(CANON)
    q1 = c[(c.station == HUB) & (c["type"] == "platform") & (c.line == "M1")]
    zq1 = float(np.median([_z0(g) for g in q1.geometry]))
    zi = _z0(f[f.doc_id == INTER].iloc[0].geometry)
    zs = _z0(f[f.doc_id == SUP].iloc[0].geometry)
    assert zi == pytest.approx(zq1 - 3.23, abs=0.01)
    assert zs == pytest.approx(zq1 + 2.00, abs=0.01)
    assert zs - zi == pytest.approx(5.23, abs=0.01), "written deviation between the two halls"
    assert f[~f.id.str.contains(":osm:")].assumed.all()


def test_flights(hub, f):
    cd = {x["id"]: x for x in hub["documented_connections"]}
    e = cd["cec_salle_intermediaire_superieure"]
    assert e["trace"], e["notes"]
    em = f[(f.doc_id == "cec_salle_intermediaire_superieure") & (f["type"] == "escalator")]
    assert len(em) == 1
    assert float(np.ptp(shapely.get_coordinates(em.iloc[0].geometry, include_z=True)[:, 2])) == pytest.approx(5.23, abs=0.02)
    for cid in L1 + L13:
        d = cd[cid]
        if d["trace"]:
            assert any("flight with written height difference" in n for n in d["notes"]), d["notes"]
        else:      # refused by the guards, never forced
            assert any("would cut at the same level" in n or "place insuffisante" in n for n in d["notes"]), d["notes"]
    assert cd["cec_salle_quai_l1_vincennes"]["trace"], cd["cec_salle_quai_l1_vincennes"]["notes"]
    assert any(cd[c]["trace"] for c in L13), [cd[c]["notes"] for c in L13]
