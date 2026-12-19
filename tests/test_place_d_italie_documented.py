"""Place d'Italie: hub with no OSM interior, « reconstitué d'après des textes » (D-026, supplement of 2026-12-14).
Written: NGF altitudes of the SA 220 ticket hall (+56,77) and of the CR 218 interchange corridor (+47,85), corridor -> hall
escalator (8,92 m from the altitudes), 5 m stairs M6 platforms -> corridor (2021-2023 design: not
drawn as existing escalators); check of the model's M6 platform against 47,85 + 5 = 52,85 reported, not corrected."""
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
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
ZP = ROOT / "data/interim/parts/z_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "place_d_italie"
QUALITY = "reconstructed"
M6 = ("pit_cr218_quai_m6_etoile", "pit_cr218_quai_m6_nation")


@pytest.fixture(scope="module")
def halls():
    return {s["id"]: s for s in yaml.safe_load(HALLS.read_text())["halls"]}


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


def test_halls_sa220_cr218_table(halls):
    s = halls["pit_salle_billets_sa220"]
    assert s["hub"] == HUB and s["floor_level"]["written_ngf"]["value"] == 56.77
    assert "pit_eq_001" in s["floor_level"]["facts"] and not s["dimensions"]["written"]
    c = halls["pit_couloir_cr218"]
    assert c["floor_level"]["written_ngf"]["value"] == 47.85 and "pit_eq_002" in c["floor_level"]["facts"]


def test_links_table(corresp):
    e = corresp["pit_sa220_cr218"]
    assert e["written_flights"][0]["type"] == "escalator" and e["written_flights"][0]["height_difference_m"] == pytest.approx(8.92)
    for cid in M6:
        d = corresp[cid]
        assert d["from"]["hall"] == "pit_couloir_cr218" and d["to"]["lines"] == ["M6"] and d["to"].get("platform_id")
        v = d["written_flights"][0]
        assert v["height_difference_m"] == 5 and v["state"] == "projected" and v["type"] == "stair", "design: not an existing escalator"


def test_reconstruction_rule():
    from pipeline.export import hub_interiors as P
    assert P.reconstitution_texts(HUB), "a space with a written level and its written links to the platforms"
    assert not P.reconstitution_texts("charles_de_gaulle_etoile"), "halls with an assumed level: no reconstruction"
    assert not P.reconstitution_texts("nation")


def test_hub_exported_and_quality():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB]
    assert len(p) == 1
    p = p[0]
    assert p["quality"] == QUALITY
    cd = {x["id"]: x for x in p["documented_connections"]}
    assert all(cd[k]["trace"] for k in M6), [cd[k]["notes"] for k in M6]
    assert any("52,85" in n for k in M6 for n in cd[k]["notes"]), "check 47,85 + 5 m against the model's M6 platform"


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    x = gpd.read_parquet(FEATS)
    return x[x.id.str.startswith(f"poles:{HUB}:")]


def test_reconstructed_objects(f):
    addition = f[~f.id.str.contains(":osm:")]
    assert len(addition) and addition.assumed.all()
    s = f[f.doc_id == "pit_salle_billets_sa220"].iloc[0]
    assert shapely.get_coordinates(s.geometry, include_z=True)[0, 2] == pytest.approx(56.77, abs=0.01)
    assert s.method == "elevation_document" and "position" in s.doc_part and "assumed" in s.doc_part
    z = pd_read(ZP)
    zs = z[z.feature_id == s.id]
    assert (zs.method == "elevation_document").all() and zs.anchor.fillna("").str.contains("pit_eq_001").all()
    c = f[f.doc_id == "pit_couloir_cr218"].iloc[0]
    assert shapely.get_coordinates(c.geometry, include_z=True)[0, 2] == pytest.approx(47.85, abs=0.01)
    assert not len(f[f.doc_id.isin(M6) & (f["type"] == "escalator")]), "planned escalators not drawn as existing"
    em = f[(f.doc_id == "pit_sa220_cr218") & (f["type"] == "escalator")]
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]
    d = {x["id"]: x for x in p["documented_connections"]}["pit_sa220_cr218"]
    if d["trace"]:      # 8,92 m escalator drawn with its written height difference, or refused by the guards (never forced)
        assert len(em) == 1 and float(np.ptp(shapely.get_coordinates(em.iloc[0].geometry, include_z=True)[:, 2])) == pytest.approx(8.92, abs=0.02)
    else:
        assert not len(em) and any("would cut at the same level" in n for n in d["notes"])


def pd_read(p):
    import pandas as pd
    return pd.read_parquet(p)


def test_map_knows_the_quality():
    assert QUALITY in (ROOT / "viewer/src/panel.ts").read_text()
    assert QUALITY in (ROOT / "viewer/src/data.ts").read_text()
