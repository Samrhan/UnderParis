"""Réaumur - Sébastopol (lines 3 and 4). Written: line 4 above line 3, 4,50 m between the rails (Hervieu,
bvd_eq_030); corridor from the L3 platform towards Lilas -> L4 platform towards Orléans: two descending flights to pass under
line 3, then an escalator with a 6,15 m rise (1967, bvd_eq_017) and a fixed stairway of 15 steps
(bvd_eq_020, bvd_eq_021); 1904 ticket hall of 17,20 x 8 m and 2,20 m high (bvd_eq_022, bvd_eq_023), position
along the street not written. No fixed altitude: only written height differences, and « tracé ou refusé »."""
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
HUBS = ROOT / "data/interim/hubs/hubs.json"
HUB = "reaumur_sebastopol"
COL = "rs_couloir_m3_lilas_m4_orleans"


@pytest.fixture(scope="module")
def corresp():
    return {d["id"]: d for d in yaml.safe_load(CORRESP.read_text())["connections"]}


@pytest.fixture(scope="module")
def hub():
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB]
    assert len(p) == 1
    return p[0]


def test_written_order():
    from pipeline.export import hub_interiors as P
    assert any(o["hub"] == HUB and o["below"] == "M3" and o["above"] == "M4" and "bvd_eq_030" in o["source"]
               for o in P.KNOWN_ORDERS)


def test_corridor_table(corresp):
    d = corresp[COL]
    assert d["state"] == "existing" and d["passage"] == {"at_below_of": "M3"}
    ve = d["written_flight"]
    assert ve["type"] == "escalator" and ve["height_difference_m"] == pytest.approx(6.15) and "bvd_eq_017" in ve["facts"]
    assert ve["complement"]["treads"] == 15 and "bvd_eq_020" in ve["complement"]["facts"]
    app = d["written_floor_level"]["application"]
    # landing under line 3 = L4 platform - (6,15 m written + 15 steps at the typical height): the typical part is stated as assumed
    assert app["line"] == "M4" and app["dz"] == pytest.approx(-(6.15 + 15 * 0.16)) and "suppos" in app["method"]


def test_hall_1904_not_placed():
    s = {x["id"]: x for x in yaml.safe_load(HALLS.read_text())["halls"]}["rs_salle_billets_1904"]
    assert s["place"] is False and s["rationale"]
    assert (s["dimensions"]["length_m"], s["dimensions"]["width_m"]) == (17.2, 8)
    assert any("2,20" in x for x in s["disagreements"])


def test_corridor_drawn_or_refused(hub):
    cd = {x["id"]: x for x in hub["documented_connections"]}
    d = cd[COL]
    if not d["trace"]:
        assert any("would cut at the same level" in n or "would pass" in n or "not enough room" in n for n in d["notes"]), d["notes"]
        return
    f = gpd.read_parquet(FEATS)
    f = f[f.doc_id == COL]
    em = f[f["type"] == "escalator"]
    assert len(em) == 1, "one escalator of 6,15 m written, distinct from the fixed stairway of 15 steps"
    z = shapely.get_coordinates(em.iloc[0].geometry, include_z=True)[:, 2]
    assert float(np.ptp(z)) == pytest.approx(6.15, abs=0.02)
    fixed = f[(f["type"] == "stair") & f.doc_part.str.contains("15 marches")]
    assert len(fixed) == 1
    assert float(np.ptp(shapely.get_coordinates(fixed.iloc[0].geometry, include_z=True)[:, 2])) == pytest.approx(2.4, abs=0.02)


def test_written_part_stated(hub):
    assert any(x["id"] == COL for x in hub["documented_connections"])
    assert any(x["id"] == "rs_salle_billets_1904" for x in hub["documented_halls"])


def test_split_flight_unit():
    """Mechanism: the flight on the end side is cut at the written height difference (escalator on the landing side, steps after)."""
    from pipeline.export.hub_interiors import split_flight
    d = {"written_flight": {"tip": "vers", "height_difference_m": 6.15, "complement": {"treads": 15}}}
    pts = [(0.0, 0.0, 24.0), (5.0, 0.0, 21.9), (8.0, 0.0, 21.9), (22.8, 0.0, 30.45)]
    p2, rac, i_em, cpl = split_flight(d, pts, set(), [])
    assert i_em == 2 and cpl["treads"] == 15 and len(p2) == 5
    assert p2[3][2] - p2[2][2] == pytest.approx(6.15) and p2[4][2] - p2[3][2] == pytest.approx(2.40)
    # flight lower than the written height difference: nothing is cut
    assert split_flight(d, [(0, 0, 21.9), (5, 0, 21.9), (12, 0, 26.0)], set(), [])[2] is None
