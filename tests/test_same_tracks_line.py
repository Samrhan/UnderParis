"""Tracks of the same line in the same station: same altitude, unless a written arrangement says otherwise (section F).

Defect fixed: the support of a station was only placed on one node (`k0`); when OSM gives two `layer` values to the two
directions of the same line (the whole of line 11), `groups_station` turned them into two platform levels and the track that did not
carry `k0` came out free (Rambuteau: 6,2 m between the two tracks). Rules checked here:
- in a station, each group of main tracks of the line is linked to the group of `k0` (same altitude, within
  SIGMA_TIE), whether the station has a support or not;
- service tracks alone are not linked;
- a versioned table of exceptions (tracks really stacked, facts cited) removes the link;
- the link is not a support: withdrawing a station in cross-validation withdraws its support, not the link;
- `--no-link` turns the mechanism off (attribution computation); the report says how many stations are linked;
- on the real network: the line 11 stations concerned are linked, Nanterre-Préfecture RER A is not;
  a supplied solution (UNDERPARIS_Z_RAIL variable) has no station x line linked by more than 0,5 m.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline.inference import altitudes as A
from pipeline.inference import station_tracks as V

ROOT = Path(__file__).resolve().parents[1]


def _network(layer2=-4.0, service2=None):
    """M1 in two parallel directions, 4 m apart: track 1 a1-b1-c1-d1 (layer -3), track 2 a2-b2-c2-d2 (layer `layer2`).
    Station s1 on a..c of both tracks (support 20 on k0 = a1); support point at 30 on d2, 300 m further."""
    xs = [0.0, 50.0, 100.0, 400.0]
    nd = pd.DataFrame({"id": [f"{c}1" for c in "abcd"] + [f"{c}2" for c in "abcd"],
                       "x": xs + xs, "y": [0.0] * 4 + [4.0] * 4, "ground": 45.0})
    nd["smoothed_ground"] = nd.ground
    seg = pd.DataFrame({"i": [0, 1, 2, 4, 5, 6], "j": [1, 2, 3, 5, 6, 7], "length": [50.0, 50.0, 300.0] * 2,
                        "cl": "underground", "layer_num": [-3.0] * 3 + [layer2] * 3, "level": None,
                        "line": "M1", "mode": "metro", "fid": [1, 1, 1, 2, 2, 2],
                        "service": [None] * 3 + [service2] * 3})
    zn, seg = A.naive(nd, seg)
    stl = pd.DataFrame({"station_id": ["s1"], "line": ["M1"], "nodes": [["a1", "b1", "c1", "a2", "b2", "c2"]],
                        "ground": [45.0], "x": [50.0], "y": [2.0]})
    idx = pd.Series(np.arange(len(nd)), index=nd.id.values)
    cross = pd.DataFrame(columns=["p", "q", "tp", "tq", "above", "guard", "order_source"])
    water = pd.DataFrame(columns=["k", "ceiling"])
    anc = pd.DataFrame({"station_id": ["s1", "point:d2"], "line": ["M1", "M1"], "z": [20.0, 30.0],
                        "sigma": [0.2, 0.2], "k0": [0, 7], "nodes": [[0, 1, 2, 4, 5, 6], [7]],
                        "anchor": ["x1", "x2"], "source_id": ["docX", "docY"], "method": ["cited", "cited"]})
    return nd, seg, zn, stl, idx, cross, water, anc


@pytest.fixture
def isolated(monkeypatch):
    monkeypatch.setitem(A._MEMO, "ground", (np.full(8, 45.0), np.full(8, 45.0)))
    monkeypatch.setattr(A, "bounds_stairs", lambda *a, **k: pd.DataFrame())


def _ties(nd, seg, zn, stl, idx, table=None):
    lay = A.layer_by_node(seg, len(nd))
    return V.links(stl, idx, lay, zn.category.values, V.main_nodes(seg, len(nd)), table=table)


def test_exceptions_table_cites_its_facts():
    assert "nanterre_prefecture|RER A" in V.TRACKS_SUPERPOSED
    assert "la_motte_picquet_grenelle|M8" in V.TRACKS_SUPERPOSED
    for key, e in V.TRACKS_SUPERPOSED.items():
        assert key == f"{e['station_id']}|{e['line']}"
        assert e["rationale"] and len(e["facts"]) >= 2
        for f in e["facts"]:
            file, fid = f.rsplit(":", 1)
            ids = {json.loads(l).get("id") for l in (ROOT / file).read_text().splitlines() if l.strip()}
            assert fid in ids, f


def test_link_between_layer_groups():
    nd, seg, zn, stl, idx, *_ = _network()
    li = _ties(nd, seg, zn, stl, idx)
    assert len(li) == 1
    r = li.iloc[0]
    assert (r.station_id, r.line, r.k0, r.n_groups) == ("s1", "M1", 0, 2)
    assert r.k in (4, 5, 6)


def test_single_group_no_link():
    nd, seg, zn, stl, idx, *_ = _network(layer2=-3.0)
    assert len(_ties(nd, seg, zn, stl, idx)) == 0


def test_service_track_alone_not_linked():
    nd, seg, zn, stl, idx, *_ = _network(service2="siding")
    assert len(_ties(nd, seg, zn, stl, idx)) == 0


def test_written_exception_not_linked():
    nd, seg, zn, stl, idx, *_ = _network()
    table = {"s1|M1": {"station_id": "s1", "line": "M1", "facts": ["a:b", "c:d"], "rationale": "trial"}}
    assert len(_ties(nd, seg, zn, stl, idx, table=table)) == 0


def test_solution_links_both_directions(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    z0, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc, link_tracks=False).solve(penalty=A.PENALTY)
    z1, _ = A.system(nd, seg, zn, stl, idx, cross, water, anc).solve(penalty=A.PENALTY)
    assert abs(z0[5] - z0[1]) > 0.5                  # defect: track 2 comes out free
    assert abs(z1[5] - z1[1]) < 0.1                  # linked
    assert abs(z1[1] - 20.0) < 1.0


def test_link_stays_in_cross_validation(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    S_ = A.system(nd, seg, zn, stl, idx, cross, water, anc, no="s1")
    tags = list(S_._tag)
    assert "voies_meme_ligne" in tags
    assert tags.count("anchor") == 1                # only point d2 remains


def test_no_link_no_term(isolated):
    nd, seg, zn, stl, idx, cross, water, anc = _network()
    assert "voies_meme_ligne" not in list(A.system(nd, seg, zn, stl, idx, cross, water, anc, link_tracks=False)._tag)


def test_options_and_production_setting():
    assert A.settings([])["link_tracks"] is True
    assert A.settings(["--no-link"])["link_tracks"] is False


def test_text_report():
    li = pd.DataFrame({"station_id": ["s1", "s1", "s2"], "line": ["M1", "M1", "M2"], "k0": [0, 0, 3],
                       "k": [4, 5, 6], "n_groups": [3, 3, 2]})
    t = V.text_report(li)
    assert "2 station x line pairs" in t
    for e in V.TRACKS_SUPERPOSED.values():
        assert e["station_id"] in t
    assert V.text_report(li, active=False).startswith("- Tracks of the same line") and "disabled" in V.text_report(li, active=False)


@pytest.fixture(scope="module")
def real():
    if not (A.MOD / "rail_stations.parquet").exists():
        pytest.skip("graph missing")
    nd, seg, tracks, stl, idx = A.load()
    zn, seg = A.naive(nd, seg)
    return nd, seg, zn, stl, idx


def test_real_network_linked_stations(real):
    nd, seg, zn, stl, idx = real
    li = _ties(nd, seg, zn, stl, idx)
    keys = set(li.station_id + "|" + li.line)
    for s in ("rambuteau", "goncourt", "jourdain", "place_des_fetes", "belleville", "pyrenees", "republique"):
        assert f"{s}|M11" in keys, s
    assert "saint_lazare|M13" in keys
    assert "nanterre_prefecture|RER A" not in keys
    assert (li.k != li.k0).all()
    first = {f"{r.station_id}|{r.line}": int(idx[r.nodes[0]]) for r in stl.itertuples() if len(r.nodes)}
    assert all(first[f"{r.station_id}|{r.line}"] == r.k0 for r in li.itertuples())   # k0: support node


def test_no_two_level_exception_provides_support(real):
    """A station with stacked tracks drawn on two levels has no single support: if a support arrives there, one
    must decide at which level it applies (today `k0`, arbitrary). La Motte-Picquet M8 has a support
    (gc42_a_006) but only one M8 platform track in the graph: a single group, the support holds this track."""
    f = ROOT / "data/interim/anchors.parquet"
    if not f.exists():
        pytest.skip("no anchors")
    nd, seg, zn, stl, idx = real
    a = pd.read_parquet(f)
    keys = set(a.station_id.astype(str) + "|" + a.line.astype(str)) & set(V.TRACKS_SUPERPOSED)
    lay = A.layer_by_node(seg, len(nd))
    for r in stl.itertuples():
        if f"{r.station_id}|{r.line}" in keys:
            assert len(A.groups_station(r, idx, lay, zn.category.values)) == 1, r.station_id


def test_real_network_solution_provided(real):
    """Runs on a supplied solution: UNDERPARIS_Z_RAIL=<path of z_rail.parquet> (production computation)."""
    path = os.environ.get("UNDERPARIS_Z_RAIL")
    if not path:
        pytest.skip("UNDERPARIS_Z_RAIL not given")
    nd, seg, zn, stl, idx = real
    z = pd.read_parquet(path).set_index("id").z.reindex(nd.id.values).to_numpy(dtype=float)
    deviations = V.deviations_solution(z, stl, idx, V.main_nodes(seg, len(nd)))
    too = deviations[(deviations.extent > 0.5) & ~deviations.exception]
    assert too.empty, too.to_string()
