"""Saint-Lazare and Opéra (hub saint_lazare_auber_opera, described by OSM). Annotations and checks of written height differences
(RATP bulletins 1971-1974) on OSM escalators, assumed matchings; nothing is moved. Line 12 ticket
hall on the rue Caumartin side (1974), missing from OSM: added, position, footprint and level assumed. What
existed at Auber (documented halls and galleries) remains drawn. No fixed altitude."""
import json
from pathlib import Path

import geopandas as gpd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ANN = ROOT / "data/interim/hubs/documented_annotations.yaml"
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "saint_lazare_auber_opera"
ANNOTS = ("op_escaliers_m8_m3", "op_sorties_m7", "op_sortie_m3", "sl_couloir_bas_m12", "sl_escaliers_pas_perdus")


def test_tables():
    a = {x["id"]: x for x in yaml.safe_load(ANN.read_text())["annotations"]}
    for k in ANNOTS:
        assert a[k]["hub"] == HUB and "supposé" in a[k]["matching"] and a[k]["checks_dz"]
    assert {c["dz"] for c in a["op_escaliers_m8_m3"]["checks_dz"]} >= {11.6, 11.9, 10}
    assert {c["dz"] for c in a["op_sorties_m7"]["checks_dz"]} == {6.05, 6.55}
    assert a["sl_couloir_bas_m12"]["checks_dz"][0]["dz"] == pytest.approx(5.3)
    assert a["sl_escaliers_pas_perdus"]["checks_dz"][0]["dz"] == pytest.approx(4.4)
    s = {x["id"]: x for x in yaml.safe_load(HALLS.read_text())["halls"]}["sl_salle_caumartin_m12"]
    assert s["hub"] == HUB and "slo_eq_030" in s["facts"] and not s["dimensions"]["written"]


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_checks_reported(hub):
    a = {x["id"]: x for x in hub["documented_annotations"]}
    for k in ANNOTS:
        assert a[k]["annotated_objects"] >= 1 and not a[k]["missing"], (k, a[k]["missing"])
        assert all(c["corrected"] is False and c["dz_model"] is not None for c in a[k]["checks"]), k


def test_auber_intact(hub):
    cd = {x["id"]: x for x in hub["documented_connections"]}
    for k in ("auber_opera", "auber_opera_galerie_superieure", "auber_salle_quai_a", "auber_salle_quai_b", "auber_havre_caumartin"):
        assert cd[k]["trace"], k
    sd = {x["id"]: x for x in hub["documented_halls"]}
    for k in ("auber_salle_echanges", "auber_mezzanine_centre", "haussmann_hall_caumartin"):
        assert sd[k]["status"].startswith("placed"), k


def test_caumartin_hall(hub):
    sd = {x["id"]: x for x in hub["documented_halls"]}
    assert sd["sl_salle_caumartin_m12"]["status"].startswith("placed")
    cd = {x["id"]: x for x in hub["documented_connections"]}
    assert cd["sl_caumartin_quai_m12"]["trace"] or any("couperait" in n for n in cd["sl_caumartin_quai_m12"]["notes"])
    if FEATS.exists():
        f = gpd.read_parquet(FEATS)
        s = f[f.doc_id == "sl_salle_caumartin_m12"]
        assert len(s) == 1 and s.iloc[0].assumed
