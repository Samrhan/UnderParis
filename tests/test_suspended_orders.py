"""Suspension of a WRITTEN order contradicted by written elevations (counterpart of the lifting of `layer` orders).

Rules checked:
- mechanism inactive by default (option `--suspend-orders`, table `SUSPENDED_ORDERS`);
- each entry names the order, the lines, the support stations on each side, the facts and supports that contradict it,
  the number of sigmas and the decision;
- safeguard: an entry is only admitted if the contradiction computed with the verified supports and deviations of the moment
  exceeds 2 sigmas; otherwise the computation refuses the entry with a message (ValueError);
- effect: the suspended order is not imposed; the crossing keeps its previous source (`layer_osm`, liftable afterwards);
- a verified deviation one end of which carries a support gives a pseudo-support to the other end (z = z_appui ∓ deviation);
- cross-validation: if the withdrawn station leaves a side without a cited station, the written order returns;
- the fit report says which order is suspended and why.
"""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import crossing_orders as OC


def _network(z_m2=10.0):
    """M1: a-b-c (supports s1 at a, s3 at c, z 20); M2: d-e-f (supports s2 at d, s4 at f); crossing between a-b and d-e."""
    nd = pd.DataFrame({"id": list("abcdef"), "x": [0.0, 100.0, 200.0, 50.0, 50.0, 50.0],
                       "y": [0.0, 0.0, 0.0, -100.0, 50.0, 150.0]})
    seg = pd.DataFrame({"i": [0, 1, 3, 4], "j": [1, 2, 4, 5], "length": [100.0, 100.0, 150.0, 100.0],
                        "line": ["M1", "M1", "M2", "M2"]})
    anc = pd.DataFrame({"station_id": ["s1", "s3", "s2", "s4"], "line": ["M1", "M1", "M2", "M2"],
                        "z": [20.0, 20.0, z_m2, z_m2], "sigma": [1.0, 1.0, 1.0, 1.0], "k0": [0, 2, 3, 5],
                        "nodes": [[0], [2], [3], [5]], "anchor": ["x1", "x3", "x2", "x4"]})
    return nd, seg, anc


def _cross(written=True):
    """M1 x M2 crossing. Before the written order: layer_osm, M1 on top. With the written order or_t: M2 on top (text)."""
    c = pd.DataFrame({"p": [0], "q": [2], "tp": [0.5], "tq": [2 / 3], "x": [50.0], "y": [0.0],
                      "line_p": ["M1"], "line_q": ["M2"], "fid_p": ["osm:way:1"], "fid_q": ["osm:way:2"],
                      "above": ["p"], "guard": [5.75], "order_source": ["layer_osm"], "written_order": [""]})
    if written:
        c.loc[0, ["above", "order_source", "written_order"]] = ["q", "text", "or_t"]
    return c


ORDER = {"id": "or_t", "type": "order", "above": {"line": "M2"}, "below": {"line": "M1"},
         "xy_l93": [50.0, 0.0], "radius_m": 100.0}
ENTRANCE = {"or_t": {"lines": ["M1", "M2"], "stations": {"M1": ["s1", "s3"], "M2": ["s2", "s4"]},
                   "facts": ["lot:f1"], "supports": ["x1", "x2"], "n_sigma": 4.0,
                   "rationale": "sentence without a reference contradicted by written elevations", "decision": "trial"}}


def _recomputation(orders):
    return _cross(written=any(o["id"] == "or_t" for o in orders))


def test_inactive_by_default():
    assert inspect.signature(A.run).parameters["suspend_orders"].default is False
    assert "suspend_orders" not in A.options([])
    assert A.options(["--suspend-orders"])["suspend_orders"] is True
    assert isinstance(OC.SUSPENDED_ORDERS, dict)


def test_versioned_table_well_formed():
    for key, e in OC.SUSPENDED_ORDERS.items():
        assert key.startswith("or_")
        assert len(e["lines"]) == 2 and set(e["stations"]) == set(e["lines"])
        assert e["facts"] and e["supports"] and e["rationale"] and e["decision"] and e["n_sigma"] > 2


def test_written_order_contradiction():
    nd, seg, anc = _network()
    r = OC.contradiction_written_order(_cross(), "or_t", nd, seg, anc)
    assert len(r) == 1 and r.n_sigma.iloc[0] > 2          # written M2 on top; elevations: M1 at 20, M2 at 10


def test_accepted_suspension_restores_previous_source():
    nd, seg, anc = _network()
    c, remaining, susp = OC.suspend_orders(_cross(), [ORDER], nd, seg, anc, _recomputation, table=ENTRANCE)
    assert remaining == []
    assert c.order_source.iloc[0] == "layer_osm" and c.above.iloc[0] == "p"
    assert c.suspended.iloc[0] == "or_t" and c.suspended_above.iloc[0] == "q" and c.suspended_guard.iloc[0] == 5.75
    assert susp[0]["order"] == "or_t" and susp[0]["n_computed_sigma"] > 2 and susp[0]["crossings"] == [0]
    # the lifting of `layer` orders can then apply to the returned crossing
    lev = {"t": {"lines": ["M1", "M2"], "tracks": [["osm:way:1", "osm:way:2"]], "stations": {"M1": ["s1"], "M2": ["s2"]}}}
    c2, lifted = OC.lift_orders(c, lev)
    assert len(lifted) == 1 and pd.isna(c2.above.iloc[0]) and c2.order_source.iloc[0] == "leve:layer_osm"


def test_suspension_refused_below_two_sigmas():
    nd, seg, anc = _network(z_m2=30.0)                     # elevations in agreement with the written order
    with pytest.raises(ValueError, match="or_t.*refus"):
        OC.suspend_orders(_cross(), [ORDER], nd, seg, anc, _recomputation, table=ENTRANCE)


def test_refused_suspension_order_not_retained():
    nd, seg, anc = _network()
    with pytest.raises(ValueError, match="or_t.*refus"):
        OC.suspend_orders(_cross(written=False), [], nd, seg, anc, _recomputation, table=ENTRANCE)


def test_empty_table_nothing_changes():
    nd, seg, anc = _network()
    c0 = _cross()
    c, remaining, susp = OC.suspend_orders(c0, [ORDER], nd, seg, anc, _recomputation, table={})
    assert susp == [] and remaining == [ORDER]
    pd.testing.assert_frame_equal(c, c0)


def test_pseudo_supports_per_deviation():
    nd, seg, anc = _network(z_m2=np.nan)
    anc = anc[anc.line == "M1"]                          # M2 without a support: a deviation attaches it to s1 (M1)
    ec = [{"id": "ec_t", "place": "stations", "value_m": 12.0, "sigma": 0.5,
           "a": {"station_id": "s1", "line": "M1"}, "b": {"station_id": "s2", "line": "M2"}}]
    eqs = [{"id": "ec_t", "place": "stations", "idx": np.array([0, 3]), "coef": np.array([1.0, -1.0]), "sigma": 0.5,
            "d": 12.0}]
    p = OC.pseudo_supports_deviations(ec, eqs, anc)
    assert len(p) == 1 and p.line.iloc[0] == "M2" and int(p.k0.iloc[0]) == 3
    assert p.z.iloc[0] == pytest.approx(8.0) and p.sigma.iloc[0] == pytest.approx(np.hypot(1.0, 0.5))
    assert p.station_id.iloc[0] == "s1"                   # withdrawing s1 also withdraws the pseudo-support


def test_deviation_holds_in_the_safeguard():
    """Without a support on M2, the contradiction cannot be computed; with the verified deviation, it can."""
    nd, seg, anc = _network()
    anc1 = anc[anc.line == "M1"].copy()
    with pytest.raises(ValueError):
        OC.suspend_orders(_cross(), [ORDER], nd, seg, anc1, _recomputation, table=ENTRANCE)
    ec = [{"id": f"ec_{k}", "place": "stations", "value_m": 10.0, "sigma": 0.5,
           "a": {"station_id": s, "line": "M1"}, "b": {"station_id": t, "line": "M2"}}
          for k, (s, t) in enumerate((("s1", "s2"), ("s3", "s4")))]
    eqs = [{"id": "ec_0", "place": "stations", "idx": np.array([0, 3]), "coef": np.array([1.0, -1.0]), "sigma": 0.5},
           {"id": "ec_1", "place": "stations", "idx": np.array([2, 5]), "coef": np.array([1.0, -1.0]), "sigma": 0.5}]
    c, remaining, susp = OC.suspend_orders(_cross(), [ORDER], nd, seg, anc1, _recomputation, deviations=ec, eqs=eqs,
                                            table=ENTRANCE)
    assert susp and susp[0]["n_computed_sigma"] > 2


def test_cross_validation_written_order_returns():
    nd, seg, anc = _network()
    c, _, _ = OC.suspend_orders(_cross(), [ORDER], nd, seg, anc, _recomputation, table=ENTRANCE)
    assert OC.suspended_restore(c, "s1").above.iloc[0] == "p"      # s3 remains on the M1 side
    one = {"or_t": {**ENTRANCE["or_t"], "stations": {"M1": ["s1"], "M2": ["s2", "s4"]}}}
    c1, _, _ = OC.suspend_orders(_cross(), [ORDER], nd, seg, anc, _recomputation, table=one)
    r = OC.suspended_restore(c1, "s1")
    assert r.above.iloc[0] == "q" and r.order_source.iloc[0] == "text" and r.guard.iloc[0] == 5.75
    assert OC.suspended_restore(c1, None) is c1


def test_report_says_which_and_why():
    nd, seg, anc = _network()
    _, _, susp = OC.suspend_orders(_cross(), [ORDER], nd, seg, anc, _recomputation, table=ENTRANCE)
    t = OC.text_suspensions(susp)
    assert "or_t" in t and "sentence without a reference" in t and "sigma" in t and "layer_osm" in t
    assert OC.text_suspensions([]) == ""


def test_pseudo_support_on_each_drawn_track():
    """Two tracks drawn for M2 (d-e-f and g-h, 10 m apart): the pseudo-support applies to the nodes of both tracks."""
    nd = pd.DataFrame({"id": list("abcdefgh"), "x": [0.0, 100.0, 200.0, 50.0, 50.0, 50.0, 60.0, 60.0],
                       "y": [0.0, 0.0, 0.0, -100.0, 50.0, 150.0, -100.0, 150.0]})
    seg = pd.DataFrame({"i": [0, 1, 3, 4, 6], "j": [1, 2, 4, 5, 7], "length": [100.0, 100.0, 150.0, 100.0, 250.0],
                        "line": ["M1", "M1", "M2", "M2", "M2"]})
    anc = pd.DataFrame({"station_id": ["s1"], "line": ["M1"], "z": [20.0], "sigma": [1.0], "k0": [0],
                        "nodes": [[0]], "anchor": ["x1"]})
    ec = [{"id": "ec_t", "place": "voisin", "value_m": 12.0, "sigma": 0.5,
           "a": {"station_id": "s1", "line": "M1"}, "b": {"line": "M2"}}]
    eqs = [{"id": "ec_t", "place": "voisin", "idx": np.array([0, 3, 4]), "coef": np.array([1.0, -0.9, -0.1]),
            "sigma": 0.5}]
    p = OC.pseudo_supports_deviations(ec, eqs, anc, nd=nd, seg=seg)
    assert len(p) == 1 and int(p.k0.iloc[0]) == 3 and sorted(p.nodes.iloc[0]) == [3, 6]


# ---------- D-028: production ----------

def test_production_lifting_and_suspension_by_default():
    """D-028.1 and D-028.2: in production (reglages), lifting and suspension are active; `--no-lifted` and
    `--no-suspension` turn them off for the attribution computation; `run` alone remains neutral."""
    r = A.settings([])
    assert r["lift_orders"] is True and r["suspend_orders"] is True
    assert A.settings(["--lift-orders"])["lift_orders"] is True          # kept for compatibility
    assert A.settings(["--no-lifted"])["lift_orders"] is False
    assert A.settings(["--no-lifted"])["suspend_orders"] is True
    assert A.settings(["--no-suspension"])["suspend_orders"] is False


def test_or_055_suspended_in_the_table():
    e = OC.SUSPENDED_ORDERS["or_055"]
    assert e["lines"] == ["M14", "RER A"] and "D-028" in e["decision"]
    assert e["stations"] == {"M14": ["saint_lazare", "madeleine"], "RER A": ["auber", "saint_augustin"]}
    assert "ecart:ec_004" in e["supports"] and "appui:ap_006" in e["supports"]
    assert e["n_sigma"] > 2
    from pipeline.inference.line_offsets import read_facts
    facts = read_facts()
    assert all(f in facts for f in e["facts"]), e["facts"]


@pytest.fixture(scope="module")
def real():
    nd, seg, tracks, stl, idx = A.load()
    zn, seg = A.naive(nd, seg)
    orders = A.read_orders()
    cross = A.crossings(nd, seg, zn.z_naive.values, orders=orders)
    anc = A.anchors_rail(stl, idx)
    ec = A.read_deviations()
    eqs, _ = A.equations_deviations(ec, nd, seg, stl, idx, cross)
    return nd, seg, zn, orders, cross, anc, ec, eqs


def test_or_055_suspended_crossings_layer_and_liftable(real):
    """With or_055 suspended (production table), crossings 237, 238, 648, 649 keep `layer_osm` and the lifting
    `rer_a_m14_saint_lazare` applies to them."""
    nd, seg, zn, orders, cross, anc, ec, eqs = real
    if not any(o["id"] == "or_055" for o in orders):
        pytest.skip("or_055 sans verdict « accord »")
    ks = [237, 238, 648, 649]
    assert set(cross.loc[ks, "order_source"]) == {"text"}                  # imposed without suspension
    c, remaining, susp = OC.suspend_orders(
        cross, orders, nd, seg, anc, lambda o: A.crossings(nd, seg, zn.z_naive.values, orders=o), deviations=ec, eqs=eqs)
    assert "or_055" not in {o["id"] for o in remaining}
    s = next(s for s in susp if s["order"] == "or_055")
    assert sorted(s["crossings"]) == ks and s["n_computed_sigma"] > 2
    assert set(c.loc[ks, "order_source"]) == {"layer_osm"} and set(c.loc[ks, "suspended"]) == {"or_055"}
    c2, lifted = OC.lift_orders(c)
    assert sorted(l["crossing"] for l in lifted if l["key"] == "rer_a_m14_saint_lazare") == ks
