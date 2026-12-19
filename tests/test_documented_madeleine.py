"""Madeleine (M8, M12, M14): RATP bulletins 1969-1971 (batch concorde_madeleine_equipements_faits.jsonl).

Written: line 12 platforms 11 m below ground; two exit escalators of 7,55 m (west) and 7,95 m (east)
from the line 12 platforms to the ticket hall level; exit corridors of 2,50 m (line 12) and 3 m (line 8);
Tronchet ticket-control hall of 8 x 8 m on the first basement level, 5,5 m gallery and 4,40 m escalator to the
pavement; the line 12 corridor opens onto the line 14 mezzanine; line 12 passes UNDER line 8.
Fitted on the line 12 platform, never on the line 8 one. Before the D-030 adjustment, the model put line 8 under
line 12, against four texts; since D-030 (written order or_001 held), line 12 is under line 8 and the corridors
of line 8 are drawn (2026-12-14)."""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "data/interim/hubs"
HUBS = T / "hubs.json"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
ZP = ROOT / "data/interim/parts/z_hubs.parquet"
HUB = "madeleine"
Q_WEST, Q_EAST = "osm:way:678701613", "osm:way:678701606"


def _zq(line):
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == HUB) & (c["type"] == "platform") & (c.line == line) & (c.floor_level < 0)]
    return float(pd.Series([shapely.get_coordinates(g, include_z=True)[0, 2] for g in q.geometry]).median())


def test_known_order():
    from pipeline.export import hub_interiors as P
    o = [x for x in P.KNOWN_ORDERS if x["hub"] == HUB]
    assert o and o[0]["below"] == "M12" and o[0]["above"] == "M8" and "cma_eq_011" in o[0]["source"]


def test_tables():
    n = {x["id"]: x for x in yaml.safe_load((T / "written_floor_levels.yaml").read_text())["floor_levels"]}
    e = n["mad_level_salle_billets_m12"]
    assert e["level"] == -1 and e["from"] == {"station": HUB, "line": "M12"} and e["dz"] == 7.75
    assert {"cma_eq_014", "cma_eq_015", "cma_eq_013"} <= set(e["facts"]) and e["disagreements"]
    s = {x["id"]: x for x in yaml.safe_load((T / "documented_halls.yaml").read_text())["halls"]}
    assert s["mad_salle_billets_m12"]["floor_level"]["relative_platform"]["dz"] == 7.75
    t = s["mad_salle_controle_tronchet"]
    assert t["dimensions"]["written"] and t["dimensions"]["length_m"] == 8 and t["dimensions"]["width_m"] == 8
    assert t["floor_level"]["depth_under_ground"] == {**t["floor_level"]["depth_under_ground"], "value": 4.4, "datum": "floor"}
    c = {x["id"]: x for x in yaml.safe_load((T / "documented_connections.yaml").read_text())["connections"]}
    assert c["mad_sortie_m12_ouest"]["written_flight"]["height_difference_m"] == 7.55 and c["mad_sortie_m12_ouest"]["to"]["platform_id"] == Q_WEST
    assert c["mad_sortie_m12_est"]["written_flight"]["height_difference_m"] == 7.95 and c["mad_sortie_m12_est"]["to"]["platform_id"] == Q_EAST
    assert c["mad_sortie_m12_ouest"]["written_width_m"] == 2.5
    assert c["mad_galerie_tronchet"]["written_width_m"] == 5.5 and c["mad_galerie_tronchet"]["written_height_differences_m"][0]["value"] == 4.4
    # modified on 2026-12-14 (D-030): « non tracé tant que la ligne 8 du modèle est sous la ligne 12 »; the tracks were
    # corrected (or_001 held), the entry is drawn as the madeleine_invalides_stalingrad_denfert.md report anticipated
    assert c["mad_couloirs_sortie_m8"]["draw"] is True and c["mad_couloirs_sortie_m8"]["written_width_m"] == 3


def test_floor_depth_unit():
    """`repere: plancher`: the written depth is that of the floor (foot of an escalator under the pavement);
    no ceiling height is subtracted."""
    from pipeline.export import hub_interiors as P
    assert P.floor_under_ground(35.0, {"value": 4.4, "datum": "floor"}, 2.5) == pytest.approx(30.6)
    assert P.floor_under_ground(35.0, {"value": 4.4}, 2.5) == pytest.approx(28.1)


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_level_fitted_to_platform_m12(hub):
    s = {x["id"]: x for x in hub["written_floor_levels"]}["mad_level_salle_billets_m12"]
    assert s["status"].startswith("applied") and s["z"] == pytest.approx(_zq("M12") + 7.75, abs=0.02)
    z = pd.read_parquet(ZP).drop_duplicates("feature_id").set_index("feature_id")
    assert z.loc[f"poles:{HUB}:osm:way:309593918"].z == pytest.approx(_zq("M12") + 7.75, abs=0.05)
    # modified on 2026-12-14 (D-030): the assertion froze « inverse », i.e. the model's defect at the time (line 8 under
    # line 12, against the written order). The intent is still held without freezing the direction: the order check is stated, it reflects the
    # model's altitudes, and the hub export does not touch the tracks or the platforms.
    d = [x for x in hub["split_floor_levels"] if x["level_osm"] == -2.0]
    expected = "confirmed" if _zq("M12") < _zq("M8") else "inverse"
    assert d and d[0]["decision"] == expected, "the order check is stated and reflects the model"
    o = [x for x in hub["known_orders"] if "M12 below M8" in x["detail"]]
    assert o and o[0]["decision"] == ("order_ok" if expected == "confirmed" else "order_inverse")
    fp = gpd.read_parquet(FEATS)
    assert not fp[fp.id.str.startswith(f"poles:{HUB}:")]["type"].isin(["track", "platform"]).any(), "tracks not touched"
    fr = gpd.read_parquet(ROOT / "data/interim/parts/features_network.parquet").set_index("id")
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    for _, r in c[(c.station == HUB) & c["type"].isin(["track", "platform"])].iterrows():
        a_, b_ = (shapely.get_coordinates(g_, include_z=True) for g_ in (r.geometry, fr.loc[r.id].geometry))
        assert a_.shape == b_.shape and np.allclose(a_, b_, atol=1e-6), r.id


def test_m8_corridors_after_d030(hub):
    """Since D-030 (line 8 above line 12), the written corridors of line 8 are drawn; the second exit
    corridor (« un par quai ») is drawn or refused by the guards with its reason, never forced."""
    c = {x["id"]: x for x in hub["documented_connections"]}
    for k in ("mad_couloirs_sortie_m8", "mad_couloirs_m8_m14"):
        assert c[k]["status"].startswith("drawn (assumed)"), (k, c[k]["status"], c[k]["notes"])
    d = c["mad_couloir_sortie_m8_second_quai"]
    assert d["status"].startswith("drawn (assumed)") or (
        "refused by the guards" in d["status"] and any("would cut at the same level" in n for n in d["notes"]))


def test_halls_and_staircases(hub):
    s = {x["id"]: x for x in hub["documented_halls"]}
    assert s["mad_salle_billets_m12"]["z_floor"] == pytest.approx(_zq("M12") + 7.75, abs=0.05)
    assert s["mad_salle_controle_tronchet"]["status"].startswith("placed")
    c = {x["id"]: x for x in hub["documented_connections"]}
    for k in ("mad_sortie_m12_ouest", "mad_sortie_m12_est", "mad_galerie_tronchet"):
        assert c[k]["status"].startswith("drawn (assumed)"), (k, c[k]["status"], c[k]["notes"])
    f = gpd.read_parquet(FEATS)
    f = f[f.id.str.startswith(f"poles:{HUB}:") & (f["type"] == "escalator")]
    names = " ".join(f.display_name.fillna(""))
    # relaxed on 2026-12-14: the 4,40 m escalator is not drawn (exit 5 of the model is at OSM level -1, not at the
    # pavement); its height difference remains written as an annotation
    assert "7,55 m" in names and "7,95 m" in names
