"""Acceptance criteria of V0 (section 13). Never weaken these tests."""
import json
import subprocess

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import pytest
import shapely

from pipeline import schema
from tests.conftest import CANON, ROOT, need


@pytest.fixture(scope="module")
def features():
    return gpd.read_parquet(need(CANON / "features.parquet"))


@pytest.fixture(scope="module")
def zvals():
    return pd.read_parquet(need(CANON / "z_values.parquet"))


@pytest.fixture(scope="module")
def nodes():
    return pd.read_parquet(need(CANON / "topology_nodes.parquet"))


@pytest.fixture(scope="module")
def edges():
    return pd.read_parquet(need(CANON / "topology_edges.parquet"))


# 1. Lambert-93 avec altitude
def test_c1_lambert93_and_elevation(features):
    assert features.crs is not None and features.crs.to_epsg() == schema.EPSG
    assert len(features) > 1000
    assert shapely.has_z(features.geometry.values).all()
    z = shapely.get_coordinates(features.geometry.values, include_z=True)[:, 2]
    assert np.isfinite(z).all()
    xmin, ymin, xmax, ymax = features.total_bounds
    assert 620_000 < xmin and xmax < 690_000 and 6_830_000 < ymin and ymax < 6_900_000
    assert set(features.layer) <= set(schema.LAYERS)
    assert set(features["type"]) <= set(schema.TYPES)


# 2. Method, uncertainty, source or rule
def test_c2_method_sigma_source(features, zvals):
    assert set(zvals.method) <= set(schema.METHODS)
    assert zvals.sigma.notna().all() and (zvals.sigma > 0).all()
    src = zvals.source_id.fillna("").astype(str).str.len() > 0
    rule = zvals.rule.fillna("").astype(str).str.len() > 0
    assert (src | rule).all()
    assert set(features.id) <= set(zvals.feature_id), "feature without a documented altitude"
    assert features.method.isin(schema.METHODS).all()
    assert (features.sigma > 0).all()


# 3. Graph connected line by line, 95 % of stations matched
def test_c3_graph_connected_per_line(edges):
    rail = edges[edges.graph == "rail"]
    lines = sorted(l for l in rail.line.dropna().unique() if ";" not in l)
    expected = {f"M{i}" for i in list(range(1, 15)) + ["3bis", "7bis"]} | {f"RER {c}" for c in "ABCDE"}
    assert expected <= set(lines), expected - set(lines)
    for l in expected:
        sub = rail[rail.line.fillna("").str.split(";").apply(lambda xs: l in xs)]
        g = nx.from_pandas_edgelist(sub, "u", "v")
        assert nx.is_connected(g), f"{l} : {nx.number_connected_components(g)} composantes"


def test_c3_station_matching():
    j = pd.read_parquet(need(ROOT / "data/interim/station_join.parquet"))
    assert len(j) > 300
    assert j.osm_id.notna().mean() >= 0.95


# 4. No realism rule violated
def test_c4_realism():
    from pipeline.checks import run_all
    violations = run_all()
    assert not violations, f"{len(violations)} violations, ex. {violations[:5]}"


# 5. Cross-validation better than the naive baseline
def test_c5_cross_validation():
    r = json.loads(need(ROOT / "reports/cross_validation.json").read_text())
    assert r["n_anchors"] >= 20
    assert r["median_error_fitted"] < r["median_error_naive"]


# 6. Pilote
def _pilot(df):
    return df[df.station == schema.PILOT]


def test_c6_tracks_and_platforms(features):
    p = _pilot(features)
    tracks = p[(p.layer == "rer") & (p["type"] == "track") & p.ref_track.isin(schema.TRACKS_PILOT)]
    assert sorted(tracks.ref_track.unique()) == sorted(schema.TRACKS_PILOT)
    platforms = p[(p.layer == "rer") & (p["type"] == "platform")]
    assert platforms.entity.nunique() == 4
    # order from east to west, measured perpendicular to the mean axis of the tracks
    lines = tracks.dissolve("ref_track").geometry
    c = np.array([[g.centroid.x, g.centroid.y] for g in lines])
    coords = shapely.get_coordinates(lines.values)
    _, _, vt = np.linalg.svd(coords - coords.mean(0), full_matrices=False)
    axis = vt[0]
    perp = np.array([axis[1], -axis[0]])
    if perp[0] < 0:
        perp = -perp  # perp points east
    order = [r for _, r in sorted(zip(c @ perp, lines.index), reverse=True)]
    assert order == schema.TRACKS_PILOT, order
    # the platforms alternate with the tracks: 1A q1 1B | 3 q3 Z q4 4 | 2B q2 2A
    qc = platforms.dissolve("entity").geometry.centroid
    pos = sorted([(np.array([g.x, g.y]) @ perp, "q") for g in qc]
                 + list(zip(c @ perp, lines.index)), reverse=True)
    assert [t for _, t in pos] == ["1A", "q", "1B", "3", "q", "Z", "q", "4", "2B", "q", "2A"]


def test_c6_crossovers_b_d(nodes, edges):
    rail = edges[edges.graph == "rail"]
    n = nodes.set_index("id")
    platform = rail[(rail.station == schema.PILOT) & rail.ref_track.isin(schema.TRACKS_PILOT)]
    cx, cy = n.loc[pd.concat([platform.u, platform.v]), ["x", "y"]].mean()
    d = np.hypot(n.x - cx, n.y - cy)
    close = set(n.index[d < 1200])
    outside = rail[~rail.id.isin(platform.id) & rail.u.isin(close) & rail.v.isin(close)]
    g = nx.from_pandas_edgelist(outside, "u", "v")
    tips = lambda refs: set(pd.concat([platform[platform.ref_track.isin(refs)].u, platform[platform.ref_track.isin(refs)].v]))
    b, dd = tips(["1A", "1B", "2A", "2B"]), tips(["3", "Z", "4"])
    comps = [c for c in nx.connected_components(g) if c & b and c & dd]
    assert len(comps) >= 2, "a B/D crossover is needed on entry and one on exit"


def test_c6_five_metro_lines(features):
    p = _pilot(features)
    m = p[(p.layer == "metro") & (p["type"] == "track")]
    assert {"M1", "M4", "M7", "M11", "M14"} <= set(m.line)


def test_c6_hall_connected(features, nodes, edges):
    p = _pilot(features)
    assert ((p["type"] == "hall") & (p.entity == "clh_salle_echanges")).any()
    pie = edges[edges.graph == "pedestrian"]
    g = nx.from_pandas_edgelist(pie, "u", "v")
    n = nodes[(nodes.graph == "pedestrian") & (nodes.station == schema.PILOT)]
    hall = n[n.type == "hall"].id.tolist()
    assert hall and hall[0] in g
    comp = nx.node_connected_component(g, hall[0])
    platforms = set(n[n.type == "platform_rer"].id)
    access = set(n[n.type == "access"].id)
    assert len(platforms) >= 4 and platforms <= comp
    assert len(access & comp) >= 3


# 7. Carte
def test_c7_map_built_and_screenshots():
    v = ROOT / "viewer"
    r = subprocess.run(["npm", "run", "build"], cwd=v, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    chk = json.loads(need(ROOT / "reports/viewer_check.json").read_text())
    for mode in ["overview", "station", "tracks"]:
        assert chk["modes"][mode]["errors"] == [], chk["modes"][mode]
        assert (ROOT / "reports" / "captures" / f"{mode}.png").stat().st_size > 10_000
    for layer in schema.LAYERS:
        assert chk["layers"][layer] >= 1, layer


# 8. Rapports
def test_c8_reports():
    assert (ROOT / "reports/final.md").stat().st_size > 2000
    assert (ROOT / "V1_BACKLOG.md").stat().st_size > 500
