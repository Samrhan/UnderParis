"""Vertical orders written at the hubs (`written_orders` batch, pipeline/inference/written_orders.py) and how they are read by
the fit (pipeline/inference/altitudes.py: lire_ordres, ordres_ecrits_verifies).

Rules checked:
- a written order only enters the computation with an « accord » verdict from the Verifier (or by the explicit trial);
- it applies to the crossings of the two lines near the written place (radius), not to another crossing of the same
  lines;
- it takes precedence over `layer`, a class or a typical depth (source « texte »); an order already written by the Topologist
  is not duplicated, and a contrary order from the Topologist is not overwritten (conflict flagged);
- without a verified order, nothing changes;
- the batch only contains orders that the model contradicts or that only a `layer` (or a typical value) supports, and
  only where a crossing in plan exists; `anchors._read` ignores its lines.
"""
from __future__ import annotations

import inspect
import json
import re

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import anchors as AN
from pipeline.inference import written_orders as OE


def _cross(source="layer_osm", above="p", x=0.0):
    return pd.DataFrame({"p": [0], "q": [1], "tp": [0.5], "tq": [0.5], "x": [x], "y": [0.0],
                         "line_p": ["M12"], "line_q": ["M8"], "above": [above], "order_source": [source],
                         "cl_p": ["underground"], "cl_q": ["underground"]})


def _order(top="M8", bottom="M12", radius=100.0, kept_by="verdict"):
    return {"id": "or_t", "type": "order", "above": {"line": top}, "below": {"line": bottom},
            "xy_l93": [0.0, 0.0], "radius_m": radius, "kept_by": kept_by}


def test_written_order_prevails_over_layer():
    c = _cross()
    n, conflicts = A.written_orders_verified(c, [_order()])
    assert n == 1 and c.above.iloc[0] == "q" and c.order_source.iloc[0] == "text" and conflicts == []


def test_agreement_with_layer_becomes_text():
    c = _cross(above="q")
    n, _ = A.written_orders_verified(c, [_order()])
    assert n == 1 and c.above.iloc[0] == "q" and c.order_source.iloc[0] == "text"


def test_honest_location_radius():
    c = _cross(x=500.0)
    n, _ = A.written_orders_verified(c, [_order(radius=100.0)])
    assert n == 0 and c.above.iloc[0] == "p" and c.order_source.iloc[0] == "layer_osm"


def test_other_lines_nothing():
    c = _cross()
    n, _ = A.written_orders_verified(c, [_order(top="M8", bottom="M9")])
    assert n == 0 and c.order_source.iloc[0] == "layer_osm"


def test_topologist_neither_duplicated_nor_overwritten():
    c = _cross(source="text", above="q")       # already written, same direction
    n, conflicts = A.written_orders_verified(c, [_order()])
    assert n == 0 and conflicts == []
    c = _cross(source="text", above="p")       # contrary Topologist: it is not overwritten
    n, conflicts = A.written_orders_verified(c, [_order()])
    assert n == 0 and c.above.iloc[0] == "p" and len(conflicts) == 1


def test_no_order_nothing_changes():
    c = _cross()
    before = c.copy()
    assert A.written_orders_verified(c, [])[0] == 0 and c.equals(before)
    assert A.written_orders_verified(c, None)[0] == 0 and c.equals(before)


def test_reading_by_verdict(tmp_path):
    f = tmp_path / "orders.jsonl"
    o = {**_order(), "status": "candidate"}
    o.pop("kept_by")
    f.write_text(json.dumps(o) + "\n")
    assert A.read_orders(file=f, verdicts={}) == []
    assert len(A.read_orders(file=f, verdicts={"or_t": {"verdict": "agreement"}})) == 1
    assert A.read_orders(file=f, verdicts={"or_t": {"verdict": "désaccord"}}) == []
    assert len(A.read_orders(file=f, verdicts={}, trial=True)) == 1
    assert A.read_orders(file=tmp_path / "missing.jsonl") == []


def _crossed_network(layer_m12=-1.0, layer_m8=-2.0, mode_m8="metro"):
    """Two underground segments that cross at (0, 0): M12 (east-west) and M8 (north-south)."""
    nd = pd.DataFrame({"id": [1, 2, 3, 4], "x": [-50.0, 50.0, 0.0, 0.0], "y": [0.0, 0.0, -50.0, 50.0]})
    seg = pd.DataFrame({"i": [0, 2], "j": [1, 3], "length": [100.0, 100.0], "layer_num": [layer_m12, layer_m8],
                        "cl": ["underground", "underground"], "mode": ["metro", mode_m8],
                        "fid": ["osm:way:12", "osm:way:8"], "line": ["M12", "M8"]})
    return nd, seg, np.array([30.0, 30.0, 30.0, 30.0])


def _above(c):
    r = c.iloc[0]
    return r.line_p if r.above == "p" else r.line_q


def test_wired_into_crossings_behaviour(monkeypatch, tmp_path):
    """Behaviour of croisements(): layer alone; verified written order that prevails (guard recomputed); contrary
    Topologist order not overwritten; command-line option."""
    nd, seg, zn = _crossed_network()
    monkeypatch.setattr(A, "files_topologist", lambda: [])
    c0 = A.crossings(nd, seg, zn)
    assert len(c0) == 1 and _above(c0) == "M12" and c0.order_source.iloc[0] == "layer_osm"
    c1 = A.crossings(nd, seg, zn, orders=[_order(top="M8", bottom="M12")])
    assert _above(c1) == "M8" and c1.order_source.iloc[0] == "text" and c1.written_order.iloc[0] == "or_t"
    assert c1.guard.iloc[0] == A.GUARD["metro"]               # guard computed on the written order
    # conclusive guard: M8 as RER; RER guard (8,5) under the `layer` order, metro guard (5,75) under the written order
    ndr, segr, znr = _crossed_network(mode_m8="rer")
    assert A.GUARD["rer"] != A.GUARD["metro"]
    assert A.crossings(ndr, segr, znr).guard.iloc[0] == A.GUARD["rer"]
    assert A.crossings(ndr, segr, znr, orders=[_order(top="M8", bottom="M12")]).guard.iloc[0] == A.GUARD["metro"]
    far = {**_order(top="M8", bottom="M12"), "xy_l93": [500.0, 0.0], "radius_m": 100.0}
    assert _above(A.crossings(nd, seg, zn, orders=[far])) == "M12"      # outside the written place: nothing
    f = tmp_path / "topo.json"
    f.write_text(json.dumps({"order_vertical": [{"above": "M12", "below": "M8", "evidence": "text",
                                                  "xy_l93": [0.0, 0.0]}]}))
    monkeypatch.setattr(A, "files_topologist", lambda: [f])
    c2 = A.crossings(nd, seg, zn, orders=[_order(top="M8", bottom="M12")])
    assert _above(c2) == "M12" and c2.order_source.iloc[0] == "text" and "written_order" not in c2
    assert inspect.signature(A.run).parameters["orders_trial"].default is False
    assert "orders_trial" not in A.options([])
    assert A.options(["--trial-orders"])["orders_trial"] is True


def test_anchors_ignore_orders(tmp_path, monkeypatch):
    d = tmp_path / "data/interim/depth-hunter"
    d.mkdir(parents=True)
    (d / "x.jsonl").write_text(json.dumps({"id": "or_001", "type": "order"}) + "\n"
                               + json.dumps({"id": "a1", "station_id": "s", "line": "M1"}) + "\n")
    monkeypatch.setattr(AN, "ROOT", tmp_path)
    assert [r["id"] for r in AN._read()] == ["a1"]


# ---------- le lot ----------

@pytest.fixture(scope="module")
def built():
    return OE.build(write=False)


def test_batch_identifiers_and_type(built):
    batch = built["batch"]
    assert batch, "lot vide"
    ids = [o["id"] for o in batch]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"or_\d{3}", i) for i in ids)
    assert all(o["type"] == "order" and o["status"] == "candidate" for o in batch)


def test_batch_written_facts_exist(built):
    facts = OE.read_facts()
    for o in built["batch"]:
        assert o["facts"]
        for k in o["facts"]:
            assert k in facts, k
            assert facts[k].get("quote"), k


WEAK = {"layer_osm", "layer_osm_contradictory", "class_osm", "depth_type"}
FIXED_NON = WEAK | {"undetermined", "retire:layer_osm", "retire:profondeur_type", "retire:classe_osm"}


def test_batch_only_contradicted_or_layer(built):
    """Candidate: the model contradicts the order; or the model's order is not fixed (undetermined, withdrawn); or it
    rests on a `layer`, a class or a typical depth only. Never an agreement supported by a text or by
    supports, never an agreement that contains an « indetermine » source."""
    for o in built["batch"]:
        m, src = o["model"], set(o["model"]["sources"])
        assert m["n_crossings"] > 0, o["id"]
        if m["state"] == "contradiction":
            continue
        assert "text" not in src and "anchors" not in src, o["id"]
        if m["state"] == "agreement":
            assert src <= WEAK, o["id"]
        else:
            assert m["state"] == "undetermined" and src <= FIXED_NON, o["id"]
    # « accord + ancrages » case (absent from the real inventory): exercised on the rule itself
    for src in (["anchors"], ["layer_osm", "anchors"], ["text"], ["layer_osm", "text"]):
        assert not OE.candidate({"n_crossings": 2, "state": "agreement", "sources": src}), src
    assert OE.candidate({"n_crossings": 2, "state": "agreement", "sources": ["layer_osm", "depth_type"]})
    assert OE.candidate({"n_crossings": 2, "state": "contradiction", "sources": ["anchors"]})
    for r in built["inventory"]:        # and the converse: an agreement based on a text is not a candidate
        if r["model"]["state"] == "agreement" and "text" in r["model"]["sources"]:
            assert r["key"] not in {o["key"] for o in built["batch"]}


def test_stable_identifiers(built):
    """A candidate already written (and perhaps judged) keeps its identifier; the new ones follow."""
    if not OE.BATCH.exists():
        pytest.skip("lot absent")
    before = {json.loads(l)["id"]: json.loads(l)["key"] for l in OE.BATCH.read_text().splitlines() if l.strip()}
    after = {o["id"]: o["key"] for o in built["batch"]}
    for i, key in before.items():
        if key in after.values():
            assert after.get(i) == key, i


def test_honest_location_on_real_batch(built):
    """On the real batch: the radius does not cut a group of crossings of the two lines (no crossing between the
    radius and the radius + 50 m); the retained crossings form a single group (150 m linkage), except for a written
    section (justified « troncon »), where they stay within the described section."""
    import networkx as nx
    from scipy.spatial import cKDTree
    cross = pd.read_parquet(OE.MOD / "crossings.parquet")
    for o in built["batch"]:
        h, b = o["above"]["line"], o["below"]["line"]
        lp, lq = cross.line_p.str.split(";").apply(set), cross.line_q.str.split(";").apply(set)
        m = (lp.apply(lambda s: s <= {h}) & lq.apply(lambda s: s <= {b})) | \
            (lq.apply(lambda s: s <= {h}) & lp.apply(lambda s: s <= {b}))
        c = cross[m]
        d = np.hypot(c.x - o["xy_l93"][0], c.y - o["xy_l93"][1])
        assert not ((d >= o["radius_m"]) & (d < o["radius_m"] + 50)).any(), f"{o['id']}: the radius cuts a group"
        if o.get("tracks"):        # section fixed by its tracks: only their crossings are constrained
            mv = (c.fid_p.isin(set(o["tracks"])) | c.fid_q.isin(set(o["tracks"]))).to_numpy()
            c, d = c[mv], d[mv]
        inside = c[d < o["radius_m"]][["x", "y"]].to_numpy()
        assert len(inside) == o["model"]["n_crossings"], o["id"]
        g = nx.Graph()
        g.add_nodes_from(range(len(inside)))
        g.add_edges_from(cKDTree(inside).query_pairs(150.0))
        if nx.number_connected_components(g) > 1:
            assert o.get("span"), f"{o['id']}: several separate crossings within the radius without a written section"
            # the section is fixed by its OSM tracks: the constrained crossings are exactly those of the cited tracks
            assert o.get("tracks"), f"{o['id']}: section without tracks, constrained crossings cannot be checked"
        if o.get("span"):
            assert o.get("tracks"), f"{o['id']}: written section without tracks"
        if o.get("tracks"):
            v = set(o["tracks"])
            cd = c[d < o["radius_m"]]
            expected = {int(k) for k, r in cd.iterrows() if r.fid_p in v or r.fid_q in v}
            assert {r["crossing"] for r in o["model"]["crossings"]} == expected, o["id"]


def test_or_062_loop_only(built):
    """or_062: the sentence only speaks of « la boucle » of line 13; only its crossings (327, 328) are
    constrained; the section repeats the words of the source."""
    o = next(o for o in built["batch"] if o["key"] == "porte_de_clichy_m13_m14")
    assert {r["crossing"] for r in o["model"]["crossings"]} == {327, 328}
    sentence = " ".join(str(c.get("sentence_reread_in_cache") or c["quote"]) for c in o["quotes"])
    assert o["span"] in sentence


def test_or_060_quote_carries_the_order(built):
    o = next(o for o in built["batch"] if o["key"] == "porte_maillot_rer_c_m1")
    c = o["quotes"][0]
    assert "plongent" in c["quote"] and "Petite Ceinture" in c["quote"]
    assert "même profondeur" not in c["quote"]


def test_order_limited_to_its_tracks(monkeypatch):
    """An order that cites its tracks only applies to the crossings of those tracks."""
    nd, seg, zn = _crossed_network()
    monkeypatch.setattr(A, "files_topologist", lambda: [])
    other = {**_order(top="M8", bottom="M12"), "tracks": ["osm:way:99"]}
    assert _above(A.crossings(nd, seg, zn, orders=[other])) == "M12"
    good = {**_order(top="M8", bottom="M12"), "tracks": ["osm:way:8"]}
    assert _above(A.crossings(nd, seg, zn, orders=[good])) == "M8"


def test_written_order_keeps_previous_state():
    """Applying a written order keeps the order and the source it replaces (ordre_source_avant, dessus_avant):
    the batch is judged on the model without its own orders."""
    c = _cross()
    A.written_orders_verified(c, [_order()])
    assert c.order_source.iloc[0] == "text" and c.above.iloc[0] == "q"
    assert c.order_source_before.iloc[0] == "layer_osm" and c.above_before.iloc[0] == "p"


def _cross_applied(before=True, written_order="or_t", source="text"):
    c = _cross()
    c["written_order"] = [written_order]
    c.loc[0, ["above", "order_source"]] = ["q", source]
    c["zp"], c["zq"] = [20.0], [26.0]          # M8 (q) above, held
    if before:
        c["order_source_before"], c["above_before"] = ["layer_osm"], ["p"]
    return c


def test_batch_does_not_erase_itself():
    """An order of the batch in force at the crossing (source « texte », ordre_ecrit) is not a Topologist order: the state
    of the model is the one before the order (*_avant columns, otherwise the state written in the batch for this crossing, otherwise
    undetermined). A Topologist text (empty ordre_ecrit) or a suspended order do not change."""
    c = OE.before_orders_of_batch(_cross_applied())
    m = OE.state_model(c, (0.0, 0.0), 100, "M8", "M12")
    assert m["state"] == "contradiction" and m["sources"] == ["layer_osm"] and OE.candidate(m)
    assert m["crossings"][0]["written_order"] == "or_t"
    # without *_avant columns: state written in the batch for this crossing
    written = {"or_t": {"above": {"line": "M8"}, "model": {"crossings": [
        {"crossing": 0, "source": "layer_osm", "order": "agreement"}]}}}
    m = OE.state_model(OE.before_orders_of_batch(_cross_applied(before=False), written), (0.0, 0.0), 100, "M8", "M12")
    assert m["state"] == "agreement" and m["sources"] == ["layer_osm"] and OE.candidate(m)
    # neither columns nor written state: undetermined, never « texte »
    m = OE.state_model(OE.before_orders_of_batch(_cross_applied(before=False), {}), (0.0, 0.0), 100, "M8", "M12")
    assert m["state"] == "undetermined" and m["sources"] == ["undetermined"] and OE.candidate(m)
    # Topologist text: unchanged, not a candidate
    m = OE.state_model(OE.before_orders_of_batch(_cross_applied(before=False, written_order="")), (0.0, 0.0), 100, "M8",
                       "M12")
    assert m["sources"] == ["text"] and not OE.candidate(m)
    # order suspended or lifted (source other than « texte »): the present state is already the one without the order
    c = OE.before_orders_of_batch(_cross_applied(source="leve:layer_osm"))
    assert c.order_source.iloc[0] == "leve:layer_osm" and c.above.iloc[0] == "q"


def test_judged_orders_stay_in_batch(built):
    """An order already in the batch and judged « accord » by the Verifier stays in the batch, under its identifier, as long as its
    crossings exist: applying it in the computation does not take it out (otherwise rewriting the batch would remove it,
    and the next computation would no longer apply it)."""
    if not OE.BATCH.exists():
        pytest.skip("lot absent")
    from pipeline.inference.anchors import _verdicts
    v = _verdicts()
    written = [json.loads(l) for l in OE.BATCH.read_text().splitlines() if l.strip()]
    after = {o["id"]: o for o in built["batch"]}
    for o in written:
        if v.get(o["id"], {}).get("verdict") != "agreement":
            continue
        assert o["id"] in after and after[o["id"]]["key"] == o["key"], o["id"]
        before = {r["crossing"] for r in o["model"]["crossings"]}
        assert before <= {r["crossing"] for r in after[o["id"]]["model"]["crossings"]}, o["id"]


def test_complete_inventory(built):
    inv = {(r["station_id"], r["above"], r["below"]) for r in built["inventory"]}
    for p in [("madeleine", "M8", "M12"), ("denfert_rochereau", "M4", "M6"), ("republique", "M3", "M11"),
              ("bastille", "M1", "M5"), ("gare_de_l_est", "M5", "M4"), ("place_de_clichy", "M2", "M13"),
              ("saint_lazare", "RER A", "M14"), ("strasbourg_saint_denis", "M8", "M9"), ("arts_et_metiers", "M3", "M11"),
              ("porte_maillot", "RER C", "M1"), ("porte_de_clichy", "RER C", "M14")]:
        assert p in inv, p


def test_batch_without_machine_path(built):
    txt = "".join(json.dumps(o, ensure_ascii=False) for o in built["batch"])
    assert "/Users/" not in txt and "/private/" not in txt
