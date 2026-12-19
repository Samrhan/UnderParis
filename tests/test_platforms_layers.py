"""Attachment of a platform by its OpenStreetMap `layer` and `level` tags (pipeline/export/network.py).

Defect found at Bibliothèque François Mitterrand: the platforms osm:way:319644590 and 319644591 (`layer=-2`,
`level=-3`, without a line tag; `ref:FR:STIF` 21955 and 463112, stops of type « metro » in the IDFM reference data)
are those of line 14. The nearest-node rule took the RER C track that passes above (`layer=-1`,
`level=-1`): line RER C, about 14 m too high.
Rule (`attachment_by_layers`): the node of the old rule disagrees on ALL the tags the platform
carries (layer, level), and a node within reach (40 m, excluding service tracks) agrees on all of them: the platform is attached
to this node (a line of the platform first). Otherwise the old rule, unchanged. The platform's line becomes that of the track
when it came from proximity or from the stop area, not from a line relation.
"""
from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from pipeline.export import network as R


def _context(level_m14=-3.0):
    # nodes 10-11: RER C (layer -1, level -1), closer to the platform; 12-13: M14 (layer -2, level -3); 14: M14 service
    zr = pd.DataFrame({"id": [10, 11, 12, 13, 14], "x": [0.0, 60.0, 0.0, 60.0, 30.0], "y": [2.0, 2.0, 15.0, 15.0, 8.0],
                       "z": [37.0, 37.0, 23.0, 23.0, 23.0],
                       "line_dom": ["RER C", "RER C", "M14", "M14", "M14"]}).set_index("id")
    stl = pd.DataFrame({"station_id": ["bfm_c", "bfm"], "line": ["RER C", "M14"], "nodes": [[10, 11], [12, 13]]})
    seg = pd.DataFrame({"u": [10, 12, 14], "v": [11, 13, 99], "service": [None, None, "siding"],
                        "layer_num": [-1.0, -2.0, -2.0], "fid": ["osm:way:1", "osm:way:2", "osm:way:3"]})
    tracks = pd.DataFrame({"fid": ["osm:way:1", "osm:way:2", "osm:way:3"], "level": ["-1", str(level_m14), "-3"]})
    return R.context_platforms(zr, stl, seg, tracks), zr


PLATFORM = shapely.LineString([(0, 5), (60, 5)])


def test_discordant_platform_attached_to_concordant_track():
    ctx, zr = _context()
    k_att = R.attachment_platform(PLATFORM, {"RER C"}, ctx)
    assert zr.index[k_att] in (10, 11)                       # old rule: RER C, closer
    k, rationale = R.attachment_by_layers(PLATFORM, {"RER C"}, "-2", "-3", ctx, k_att)
    assert zr.index[k] in (12, 13) and "layer" in rationale and "level" in rationale


def test_partial_match_old_rule():
    ctx, zr = _context(level_m14=-2.0)                      # M14 consistent on layer only
    k_att = R.attachment_platform(PLATFORM, {"RER C"}, ctx)
    assert R.attachment_by_layers(PLATFORM, {"RER C"}, "-2", "-3", ctx, k_att) == (None, None)


def test_no_label_or_already_concordant_old_rule():
    ctx, zr = _context()
    k_att = R.attachment_platform(PLATFORM, {"RER C"}, ctx)
    assert R.attachment_by_layers(PLATFORM, {"RER C"}, None, None, ctx, k_att) == (None, None)
    assert R.attachment_by_layers(PLATFORM, {"RER C"}, "-1", "-1", ctx, k_att) == (None, None)
    assert R.attachment_by_layers(PLATFORM, {"RER C"}, "-1", "-3", ctx, k_att) == (None, None)   # layer concorde


def test_single_label_no_line_change():
    """A `layer` alone is not enough to change line (platform `layer` conventions vary: Richelieu -
    Drouot, M9 platform at -2 on an M9 track at -3, does not switch to line 8); it can change track within the same line."""
    ctx, zr = _context()
    k_att = R.attachment_platform(PLATFORM, {"RER C"}, ctx)
    assert R.attachment_by_layers(PLATFORM, {"RER C"}, "-2", None, ctx, k_att) == (None, None)
    k, rationale = R.attachment_by_layers(PLATFORM, {"M14"}, None, "-3", ctx, k_att)       # M14 platform, RER C track
    assert zr.index[k] in (12, 13)


def test_context_without_tracks_unchanged():
    zr = pd.DataFrame({"id": [1], "x": [0.0], "y": [0.0], "z": [1.0], "line_dom": ["M1"]}).set_index("id")
    ctx = R.context_platforms(zr, pd.DataFrame({"station_id": [], "line": [], "nodes": []}),
                           pd.DataFrame({"u": [], "v": [], "service": []}))
    assert R.attachment_by_layers(shapely.Point(0, 0), {"M1"}, "-2", "-3", ctx, 0) == (None, None)


# ---------- real data ----------

# platforms whose attachment changes, with their reason (diagnosis of 2026-12-14); every other platform is unchanged
CHANGES = {
    "way:319644590": ("M14", "Bibliothèque: layer -2 and level -3 versus RER C -1/-1; line 14 -2/-3; ref:FR:STIF "
                             "21955 of type « metro » in the IDFM reference data"),
    "way:319644591": ("M14", "Bibliothèque: same case; ref:FR:STIF 463112 of type « metro »"),
    "way:406470899": ("RER D", "Gare de Lyon, platform labelled RER A;RER D: layer -3 and level -3 versus RER A -4; "
                               "RER D -3/-3"),
    "way:588798771": ("M4", "Gare du Nord, M4 platform (relation): layer -2 and level -2 versus the M2;M4;M5 track -3; "
                            "M4 track of the station -2/-2"),
    # layer alone: same line, other track (platform layer conventions vary; no change of line)
    "way:150234284": ("M8", "Balard: platform layer -2, nearest M8 track -5, other M8 track -2"),
    "way:150234286": ("M2", "Père Lachaise: platform layer -1, M2 track -3, neighbouring M2 track -3/-1"),
    "way:576362743": ("M3;M7", "Chaussée d'Antin: M7 platform layer -1, M7 track -2, M3;M7 track -2/-1"),
    "way:576362745": ("M3;M7", "Chaussée d'Antin: same case"),
    "way:756383638": ("M1", "Gare de Lyon: M1 platform layer -2, M1;M5 track -1, M1 track -2"),
    "way:996904313": ("M11", "Place des Fêtes: M11 platform layer -2, M11 track -3, other M11 track -2"),
    "way:998384378": ("M7bis", "Pré-Saint-Gervais: M7bis platform layer -2, M3bis;M7bis track -3, M7bis track -2"),
    "way:1000539926": ("M11", "Porte des Lilas: M11 platform layer -2, M11 track -4, other M11 track -2"),
    "way:1123450010": ("M5", "Place d'Italie: M5 platform layer -1, M5;M7 connection track -2, M5 track -1"),
}


def _real():
    fz, fs = R.MOD / "z_rail.parquet", R.MOD / "rail_stations.parquet"
    fq, fg, fv = R.OSM / "network_platforms.parquet", R.MOD / "rail_segments.parquet", R.MOD / "rail_tracks.parquet"
    if not all(f.exists() for f in (fz, fs, fq, fg, fv)):
        pytest.skip("model data missing")
    zr = pd.read_parquet(fz).set_index("id")
    ctx = R.context_platforms(zr, pd.read_parquet(fs), pd.read_parquet(fg), gpd.read_parquet(fv))
    return ctx, zr, gpd.read_parquet(fq)


def test_changes_listed_across_the_whole_network():
    ctx, zr, platforms = _real()
    seen = {}
    for q in platforms.itertuples():
        if q.geometry is None or q.geometry.is_empty:
            continue
        ql = set(str(q.lines).split(";")) if isinstance(q.lines, str) else set()
        k_att = R.attachment_platform(q.geometry, ql, ctx)
        if k_att is None:
            continue
        k, rationale = R.attachment_by_layers(q.geometry, ql, q.layer, q.level, ctx, k_att)
        if k is not None:
            seen[f"{q.osm_type}:{q.osm_id}"] = ctx["lines"][k]
    assert seen == {o: l for o, (l, _) in CHANGES.items()}


def test_bibliotheque_in_the_canonical_model():
    """After the export: the two line 14 platforms are M14, metro layer, line 14 station, around 24 m."""
    f = R.ROOT / "data/canonical/features.parquet"
    if not f.exists():
        pytest.skip("canonical model absent")
    fe = gpd.read_parquet(f)
    for osm in ("osm:way:319644590", "osm:way:319644591"):
        r = fe[fe.id == osm].iloc[0]
        assert r.line == "M14" and r.layer == "metro" and r.station == "bibliotheque_francois_mitterrand", osm
        assert float(shapely.get_coordinates(r.geometry, include_z=True)[:, 2].mean()) < 30.0, osm
