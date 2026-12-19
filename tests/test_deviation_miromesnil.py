"""Deviation ec_012 at Miromesnil (`ecarts_entre_lignes` batch) and Jussieu discarded.

Rules checked:
- two platform elevations written on the same plate (RATP bulletin of May-July 1973, PDF p. 10), datum not written,
  not converted: only their difference is used;
- established objects only: the platform elevations (25,31 and 19,35), not the « rail » elevations whose object is assumed;
- widened sigma for the disagreement between the M9 platform elevation (25,31) and the level written in the text (25,60);
- Jussieu: « au même niveau » written in words, with no elevation: not a deviation.
"""
from __future__ import annotations

import math

import pytest

from pipeline.inference import line_offsets as el
from pipeline.inference.anchors import _hq

F = "deux_lignes_a_equipements_faits"


@pytest.fixture(scope="module")
def batch():
    return el.build(write=False, compare=False)[0]


def test_ec_012_platforms_of_the_plate(batch):
    e = next(e for e in batch if e["id"] == "ec_012")
    assert e["place"] == "stations"
    assert (e["a"]["station_id"], e["a"]["line"], e["a"]["object"]) == ("miromesnil", "M9", "platform")
    assert (e["b"]["station_id"], e["b"]["line"], e["b"]["object"]) == ("miromesnil", "M13", "platform")
    assert e["facts"] == [f"{F}:dla_eq_039", f"{F}:dla_eq_036"]
    assert e["written_difference_m"] == pytest.approx(5.96, abs=1e-6)
    assert e["value_m"] == pytest.approx((25.31 - _hq("M9")) - (19.35 - _hq("M13")), abs=1e-4)


def test_ec_012_without_assumed_object(batch):
    e = next(e for e in batch if e["id"] == "ec_012")
    assert f"{F}:dla_eq_037" not in e["facts"] and f"{F}:dla_eq_040" not in e["facts"]   # assumed rails
    assert f"{F}:dla_eq_037" not in e["confirmation"] and f"{F}:dla_eq_040" not in e["confirmation"]


def test_ec_012_sigma_carries_the_disagreement(batch):
    e = next(e for e in batch if e["id"] == "ec_012")
    assert e["sigma"] >= math.sqrt(0.5 ** 2 + 2 * 0.1 ** 2 + 0.29 ** 2) - 1e-3
    assert "25,60" in e["rationale_sigma"]


def test_jussieu_not_a_deviation(batch):
    assert not any("jussieu" in (e["a"].get("station_id"), e["b"].get("station_id")) for e in batch)
    rationales = " ".join(m for _, m, _ in el.DISCARDED)
    assert "Jussieu" in rationales


# ---------- Odéon (ec_013) and Champs-Élysées - Clemenceau ----------
FC = "deux_lignes_c_equipements_faits"


def test_ec_013_odeon_two_depths_same_sentence():
    """Separate batch (`ecarts_profondeurs.jsonl`, also read by the fit): the value is not a difference of elevations.
    Two depths below ground written in the same sentence: z = ground − depth; the difference depends on the ground
    only through the deviation between the two ground points (carried into sigma)."""
    e = next(e for e in el.batch_depths() if e["id"] == "ec_013")
    assert e["place"] == "stations"
    assert (e["a"]["station_id"], e["a"]["line"], e["a"]["object"]) == ("odeon", "M10", "platform")
    assert (e["b"]["station_id"], e["b"]["line"], e["b"]["object"]) == ("odeon", "M4", "platform")
    assert e["facts"] == [f"{FC}:dlc_eq_002", f"{FC}:dlc_eq_001"]
    assert e["value_m"] == pytest.approx(11.20 - 6.37, abs=1e-4)           # M10 above M4
    assert e["a"]["written_elevation"] == pytest.approx(-6.37) and e["b"]["written_elevation"] == pytest.approx(-11.20)
    assert "sol" in e["rationale_sigma"]
    assert e["sigma"] >= math.sqrt(0.5 ** 2 + 2 * 0.1 ** 2 + 0.28 ** 2) - 1e-3


def test_champs_elysees_no_deviation_across_two_pages(batch):
    """hl_081 (27,05, PDF p. 15) and hl_082 (20,05, PDF p. 16): different pages, the batch rule is not met."""
    assert not any("champs_elysees_clemenceau" in (e["a"].get("station_id"), e["b"].get("station_id")) for e in batch)
    refs = [r for _, _, rs in el.DISCARDED for r in rs]
    assert "campagne_histolab_faits:hl_081" in refs and "campagne_histolab_faits:hl_082" in refs


def test_read_deviations_reads_both_files():
    import inspect
    from pipeline.inference import altitudes as A
    assert A.DEVIATIONS_P == el.OUTPUT_P
    assert "DEVIATIONS_P" in inspect.getsource(A.read_deviations)
