"""Altitude of a platform: which rail it is drawn from (pipeline/export/network.py, `platform_rail`).

Defect found at Place d'Italie: the line 5 platform took the nearest node whose lines contain
M5, here the « M5;M7 » connection track of the lower level (47,46 m), instead of the station tracks (53,26 m).
Rule, in order:
1. rail at the station node (first node, flat station) of a station of the same line one of whose nodes is within
   40 m of the platform geometry;
2. otherwise, nearest node whose lines are exactly those of the platform, service track excluded;
3. otherwise, previous rule (same line first, otherwise any track).
The export outputs are not rerun by these tests.
"""
from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from pipeline.export import network as R


def _context():
    # nodes: 0-3 M5 station (rail 53), 4 shared M5;M7 track (47) very close to the platform, 5 M5 service track,
    # 6 M5 track outside the station, 7 M7 track
    zr = pd.DataFrame({"id": [10, 11, 12, 13, 14, 15, 16, 17],
                       "x": [0.0, 20.0, 40.0, 60.0, 30.0, 300.0, 330.0, 30.0],
                       "y": [5.0, 5.0, 5.0, 5.0, 1.0, 0.0, 0.0, 10.0],
                       "z": [53.0, 53.0, 53.0, 53.0, 47.0, 40.0, 41.0, 46.0],
                       "line_dom": ["M5", "M5", "M5", "M5", "M5;M7", "M5", "M5", "M7"]}).set_index("id")
    stl = pd.DataFrame({"station_id": ["pi"], "line": ["M5"], "nodes": [[11, 10, 12, 13]]})
    seg = pd.DataFrame({"u": [10, 11, 12, 15, 16], "v": [11, 12, 13, 99, 98], "service": [None, None, None, "siding", None]})
    return R.context_platforms(zr, stl, seg), zr


def test_rule_1_station_node():
    ctx, zr = _context()
    platform = shapely.LineString([(0, 0), (60, 0)])
    k, rule = R.platform_rail(platform, {"M5"}, ctx)
    assert zr.index[k] in {10, 11, 12, 13} and rule == "station"   # a node of the station, not the M5;M7 track


def test_rule_2_exactly_same_lines_out_of_service():
    ctx, zr = _context()
    platform = shapely.LineString([(290, 3), (310, 3)])            # far from the station; node 15 service, 16 normal
    k, rule = R.platform_rail(platform, {"M5"}, ctx)
    assert zr.index[k] == 16 and rule == "meme_lignes"


def test_rule_3_previous_rule():
    ctx, zr = _context()
    platform = shapely.LineString([(25, 12), (35, 12)])            # M7 platform: no M7 station, node 17 the only exact one
    k, rule = R.platform_rail(platform, {"M7"}, ctx)
    assert zr.index[k] == 17 and rule == "meme_lignes"
    k, rule = R.platform_rail(platform, {"M9"}, ctx)               # unknown line: any nearby track
    assert rule == "regle_d_avant" and k is not None


def test_no_node():
    ctx, zr = _context()
    assert R.platform_rail(shapely.LineString([(5000, 0), (5010, 0)]), {"M5"}, ctx) == (None, None)


# ---------- real data (without rerunning the export) ----------

def _real():
    fz, fs = R.MOD / "z_rail.parquet", R.MOD / "rail_stations.parquet"
    fq, fg = R.OSM / "network_platforms.parquet", R.MOD / "rail_segments.parquet"
    if not all(f.exists() for f in (fz, fs, fq, fg)):
        pytest.skip("model data missing")
    zr = pd.read_parquet(fz).set_index("id")
    stl = pd.read_parquet(fs)
    ctx = R.context_platforms(zr, stl, pd.read_parquet(fg))
    return ctx, zr, stl, gpd.read_parquet(fq)


@pytest.mark.parametrize("osm_id,station,line", [("1123450010", "place_d_italie", "M5"),
                                                   ("804580153", "nation", "M2"),
                                                   ("13729137", "la_defense_grande_arche", "RER A")])
def test_real_platforms(osm_id, station, line):
    ctx, zr, stl, platforms = _real()
    q = platforms[platforms.osm_id.astype(str) == osm_id].iloc[0]
    k, rule = R.platform_rail(q.geometry, set(str(q.lines).split(";")), ctx)
    k0 = stl[(stl.station_id == station) & (stl.line == line)].iloc[0].nodes[0]
    nodes = set(stl[(stl.station_id == station) & (stl.line == line)].iloc[0].nodes)
    assert rule == "station" and zr.index[k] in nodes
    assert abs(zr.z.iloc[k] - zr.z[k0]) < 0.05                 # flat underground station: same rail as at node k0


def test_ambiguous_multiline_platform_previous_rule():
    """Platform labelled with two lines whose neighbouring stations are at different altitudes (more than 1,5 m):
    nothing establishes which one carries the platform; the previous rule is kept (no unestablished correction)."""
    zr = pd.DataFrame({"id": [1, 2, 3, 4], "x": [0.0, 50.0, 0.0, 50.0], "y": [2.0, 2.0, -2.0, -2.0],
                       "z": [31.0, 31.0, 28.0, 28.0], "line_dom": ["M8", "M8", "M9", "M9"]}).set_index("id")
    stl = pd.DataFrame({"station_id": ["rep", "rep"], "line": ["M8", "M9"], "nodes": [[1, 2], [3, 4]]})
    seg = pd.DataFrame({"u": [1, 3], "v": [2, 4], "service": [None, None]})
    ctx = R.context_platforms(zr, stl, seg)
    k, rule = R.platform_rail(shapely.LineString([(0, 0), (50, 0)]), {"M8", "M9"}, ctx)
    assert rule == "regle_d_avant"
    # same altitudes within 1,5 m: the nearest station
    zr2 = zr.assign(z=[31.0, 31.0, 30.0, 30.0])
    k, rule = R.platform_rail(shapely.LineString([(0, 1), (50, 1)]), {"M8", "M9"}, R.context_platforms(zr2, stl, seg))
    assert rule == "station" and zr2.index[k] == 1


# ---------- the fix only changes the altitude (chain rerun: platform station changed at BFM) ----------

def _old_rule(geom, ql, zr):
    from scipy.spatial import cKDTree
    tree = cKDTree(zr[["x", "y"]].values)
    lines_n = zr.line_dom.fillna("").values
    c = geom.representative_point() if geom.geom_type != "LineString" else geom.interpolate(0.5, normalized=True)
    d, ks = tree.query([c.x, c.y], k=40, distance_upper_bound=40.0)
    ks = [k for k, dd in zip(ks, d) if np.isfinite(dd)]
    good = [k for k in ks if ql & set(lines_n[k].split(";"))] or ks
    return good[0] if good else None


def test_attachment_unchanged_across_the_whole_network():
    """Station, layer, class, line and presence of the platform come from the node of the previous rule."""
    ctx, zr, stl, platforms = _real()
    n = 0
    for q in platforms.itertuples():
        if q.geometry is None or q.geometry.is_empty:
            continue
        ql = set(str(q.lines).split(";")) if isinstance(q.lines, str) else set()
        assert R.attachment_platform(q.geometry, ql, ctx) == _old_rule(q.geometry, ql, zr)
        n += 1
    assert n > 700


def test_platform_loop_attached_by_the_old_rule():
    import inspect
    src = inspect.getsource(R.build)
    assert "st_node.get(int(zr.index[k_att]))" in src
    assert 'za["mode"]' in src and "za.category" in src
    assert "if k_att is None:" in src
