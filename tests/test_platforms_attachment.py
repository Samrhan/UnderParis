"""Attachment of a platform to a track: rules that complement the old one (pipeline/export/network.py, `attachment_final`).

A platform named, referenced or located for one line must not be attached to another. In order:
1. « surface »: platform at `level` >= 0, line drawn from proximity alone, nearest track underground (`layer`
   <= -2): platform of a surface track missing from the model (main lines of Saint-Lazare, Gare de l'Est, Gare de
   Lyon, Austerlitz, surface suburban lines of Gare du Nord); it is discarded;
2. « ligne absente »: platform whose line comes from a relation or a stop area, nearest track of another
   line: node of its line within 40 m of its geometry, otherwise the platform is discarded (Pont de Rungis: RER C platform,
   branch missing from the model, attached to line 14);
3. « ref »: platform `ref` equal to the number of a model line present within 40 m, line drawn from proximity
   alone; if the nearest track belongs to another line, the platform `level` must also contradict it;
   the platform's line becomes that of the `ref` (Porte de Clichy, « 14 » platforms at `level` -5, taken on line 13 at
   `level` -2);
4. `layer` and `level` tags (`attachment_by_layers`, unchanged).
"""
from __future__ import annotations

import json

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from pipeline.export import network as R


def _context():
    # 10-11: M13 (layer -3, level -2); 12-13: M14 (layer -3, no level), lower; 14-15: RER A (layer -4)
    zr = pd.DataFrame({"id": [10, 11, 12, 13, 14, 15], "x": [0.0, 60.0, 0.0, 60.0, 500.0, 560.0],
                       "y": [3.0, 3.0, 12.0, 12.0, 0.0, 0.0], "z": [23.0, 23.0, 6.0, 6.0, 14.0, 14.0],
                       "line_dom": ["M13", "M13", "M14", "M14", "RER A", "RER A"]}).set_index("id")
    stl = pd.DataFrame({"station_id": ["pcy", "pcy", "gl"], "line": ["M13", "M14", "RER A"],
                        "nodes": [[10, 11], [12, 13], [14, 15]]})
    seg = pd.DataFrame({"u": [10, 12, 14], "v": [11, 13, 15], "service": [None, None, None],
                        "layer_num": [-3.0, -3.0, -4.0], "fid": ["osm:way:1", "osm:way:2", "osm:way:3"]})
    tracks = pd.DataFrame({"fid": ["osm:way:1", "osm:way:2", "osm:way:3"], "level": ["-2", None, "-4"]})
    return R.context_platforms(zr, stl, seg, tracks), zr


PLATFORM = shapely.LineString([(0, 5), (60, 5)])
FAR = shapely.LineString([(500, 5), (560, 5)])


def test_line_ref_and_contrary_level():
    ctx, zr = _context()
    r = R.attachment_final(PLATFORM, {"M13"}, {"ref": "14", "level": "-5", "layer": "-2"}, "proximity", ctx)
    assert zr.index[r["k"]] in (12, 13) and r["line"] == "M14" and r["rule"] == "ref" and not r["ecarte"]


def test_ref_without_contrary_level_nothing():
    ctx, zr = _context()
    r = R.attachment_final(PLATFORM, {"M13"}, {"ref": "14", "level": "-2"}, "proximity", ctx)
    assert zr.index[r["k"]] in (10, 11) and r["rule"] is None
    r = R.attachment_final(PLATFORM, {"M13"}, {"ref": "14", "level": "-5"}, "relation", ctx)   # line from a relation
    assert zr.index[r["k"]] in (10, 11) and r["rule"] is None


def test_ref_on_the_right_track_corrects_the_label():
    ctx, zr = _context()
    quai14 = shapely.LineString([(0, 11), (60, 11)])
    r = R.attachment_final(quai14, {"M13", "M14"}, {"ref": "14", "level": "-5"}, "proximity", ctx)
    assert zr.index[r["k"]] in (12, 13) and r["line"] == "M14" and r["rule"] == "ref"


def test_surface_platform_on_underground_track_discarded():
    ctx, zr = _context()
    r = R.attachment_final(FAR, {"RER A"}, {"name": "Voies I et J", "level": "1"}, "proximity", ctx)
    assert r["ecarte"] and r["rule"] == "surface"
    r = R.attachment_final(FAR, {"RER A"}, {"level": "1"}, "stop_area+proximite", ctx)    # not proximity alone
    assert not r["ecarte"]


def test_missing_line_discarded_or_attached_to_its_line():
    ctx, zr = _context()
    r = R.attachment_final(FAR, {"RER C"}, {"level": "-1"}, "stop_area+proximite", ctx)
    assert r["ecarte"] and r["rule"] == "ligne_absente"
    # 100 m platform: M1 track in the middle, RER A track at the end (10 m from the geometry, 50 m from the platform point)
    zr2 = pd.DataFrame({"id": [20, 21], "x": [50.0, 0.0], "y": [0.0, 10.0], "z": [30.0, 14.0],
                        "line_dom": ["M1", "RER A"]}).set_index("id")
    ctx2 = R.context_platforms(zr2, pd.DataFrame({"station_id": [], "line": [], "nodes": []}),
                            pd.DataFrame({"u": [], "v": [], "service": []}))
    long_ = shapely.LineString([(0, 0), (100, 0)])
    assert zr2.index[R.attachment_platform(long_, {"RER A"}, ctx2)] == 20          # old rule: M1
    r = R.attachment_final(long_, {"RER A"}, {}, "relation", ctx2)
    assert zr2.index[r["k"]] == 21 and r["rule"] == "ligne_absente" and not r["ecarte"]
    r = R.attachment_final(long_, {"RER A"}, {}, "proximity", ctx2)         # proximity: old rule
    assert zr2.index[r["k"]] == 20 and r["rule"] is None


def test_no_rule_old_rule():
    ctx, zr = _context()
    r = R.attachment_final(PLATFORM, {"M13"}, {}, "proximity", ctx)
    assert r["k"] == R.attachment_platform(PLATFORM, {"M13"}, ctx) and r["rule"] is None and r["line"] is None


# ---------- real network ----------

# platforms whose attachment changes (rules 1 to 4), with their reason; every other platform follows the old rule.
# Value: « écarté » or the line of the retained track.
SURFACE = "level >= 0, line by proximity, underground track: surface platform of a track missing from the model"
CHANGES = {
    # rule 1, surface
    "way:86199266": ("écarté", "Gare de l'Est, « Voies 29 & 30 », level 0; M7 track layer -2; " + SURFACE),
    "way:119527434": ("écarté", "Saint-Lazare, « Voies 25 & 26 », level 1; M14 track layer -6; " + SURFACE),
    "way:119527446": ("écarté", "Saint-Lazare, « Voie 27 », level 1; M14 track layer -6; " + SURFACE),
    "way:111413901": ("écarté", "Gare du Nord, surface suburban line, « Voie 33 »; " + SURFACE),
    "relation:18272921": ("écarté", "Gare du Nord, surface suburban line, « Voie 36 »; " + SURFACE),
    "relation:18272922": ("écarté", "Gare du Nord, surface suburban line, « Voies 34 & 35 »; " + SURFACE),
    "relation:18272923": ("écarté", "Gare du Nord, surface suburban line, « Voie 32 »; " + SURFACE),
    "relation:18272924": ("écarté", "Gare du Nord, surface suburban line, « Voies 30 & 31 »; " + SURFACE),
    "way:129299896": ("écarté", "Gare de Lyon, « Voies I et J », level 1; " + SURFACE),
    "way:129299899": ("écarté", "Gare de Lyon, « Voies M et N », level 1; " + SURFACE),
    "way:436245078": ("écarté", "Gare de Lyon, level 1; " + SURFACE),
    "relation:5444317": ("écarté", "Gare de Lyon, level 1; " + SURFACE),
    "relation:5444318": ("écarté", "Gare de Lyon, level 1; " + SURFACE),
    "relation:5444319": ("écarté", "Gare de Lyon, « Voies K et L », level 1; " + SURFACE),
    "way:402641685": ("écarté", "Austerlitz, « Voies 14 et 15 », level 0; RER C track layer -2; " + SURFACE),
    "way:402641686": ("écarté", "Austerlitz, « Voies 16 et 17 », level 0; " + SURFACE),
    "way:1392271671": ("écarté", "Austerlitz, « Voies 18 et 19 », level 0; " + SURFACE),
    "relation:13910797": ("écarté", "Val de Fontenay, « Voies D et E », level 0; RER A track layer -2; " + SURFACE),
    "relation:13910798": ("écarté", "Val de Fontenay, « Voies F et G », level 0; " + SURFACE),
    # rule 2, missing line
    "way:423096374": ("écarté", "Pont de Rungis, RER C platform (stop area): RER C 3 km away in the model, "
                                "line 14 at 2 m; must not be taken on line 14"),
    "relation:13729137": ("RER A", "La Défense, RER A platform (stop area) taken on the RER E track: RER A track at 0 m"),
    "relation:13729138": ("RER A", "La Défense, M1;RER A platform taken on the RER E: nearest RER A track"),
    "relation:13729139": ("M1", "La Défense, M1 platform taken on the RER E: M1 track"),
    # rule 3, ref
    "way:896218531": ("M14", "Porte de Clichy, ref 14, level -5, taken on line 13 (level -2): line 14"),
    "way:896218532": ("M14", "Porte de Clichy, ref 14, level -5, already on line 14, labelled M13;M14: M14"),
    # rule 4, layer and level tags (tests/test_platforms_layers.py)
    "way:319644590": ("M14", "Bibliothèque: layer -2 and level -3 versus RER C -1/-1"),
    "way:319644591": ("M14", "Bibliothèque: same case"),
    "way:406470899": ("RER D", "Gare de Lyon, RER A;RER D: layer and level -3 versus RER A -4"),
    "way:588798771": ("M4", "Gare du Nord, M4 platform: layer and level -2 versus the M2;M4;M5 track -3"),
    "way:150234284": ("M8", "Balard: other M8 track, layer consistent"),
    "way:150234286": ("M2", "Père Lachaise: other M2 track, layer consistent"),
    "way:576362743": ("M3;M7", "Chaussée d'Antin: M3;M7 track, layer consistent"),
    "way:576362745": ("M3;M7", "Chaussée d'Antin: same case"),
    "way:756383638": ("M1", "Gare de Lyon: M1 track, layer consistent"),
    "way:996904313": ("M11", "Place des Fêtes: other M11 track"),
    "way:998384378": ("M7bis", "Pré-Saint-Gervais: M7bis track"),
    "way:1000539926": ("M11", "Porte des Lilas: other M11 track"),
    "way:1123450010": ("M5", "Place d'Italie: M5 track instead of the M5;M7 connection"),
    # D-029, rule 5, etiquette: RER D platforms (ref « 1;M », « 2;M ») labelled M14 by proximity alone
    "relation:13255590": ("RER D", "Stade de France: RER D platform placed on its track, M14 below outside the station"),
    "relation:13255591": ("RER D", "Stade de France: same case"),
    # D-029, rule 0, geometrie: wide platforms whose point is more than 40 m from the track, without level
    "way:121702956": ("RER A", "Boissy-Saint-Léger, « quai des voies 2 et 4 »: RER A track within 40 m of its geometry"),
    "way:127065394": ("RER A", "Boissy-Saint-Léger, « quai de la voie 1 »: same case"),
    # D-029, rule 6, hors_station: proximity line on a track outside a station, station of another line within reach
    "way:135681354": ("M8", "stop area « Concorde (8) »: M8 platform labelled M1 (the M1 passes above, outside the station)"),
    "way:135681363": ("M8", "Concorde (8): same case"),
    "way:313420198": ("M9", "stop area « République (8, 9) », layer -2: labelled M3 (M3 track below, outside the "
                            "station); M9 station at 2,9 m, layer -2 consistent"),
    # D-029, rule 7, ligne_unique (only rule applied to this platform)
    "way:406470900": ("RER D", "Gare de Lyon, « Voies 2 et 4 », layer/level -3: RER D platform labelled RER A;RER D"),
}

# rule 7: multi-line labels reduced to the line of the track (stop area or proximity only)
REDUCED_LABELS = {
    "way:406470899": ("RER D", "Gare de Lyon, « Voies 1 et 3 », level -3; RER A at level -4, without a platform in OSM"),
    "way:406470900": ("RER D", "Gare de Lyon, « Voies 2 et 4 », same case"),
}
# not settled: La Défense relation:13729138 « Voies 2 et 4 », M1;RER A, layer/level -1: the retained RER A track does not
# match either (layer -3 or -5, level -4; M1: -3/-3); Châtelet « Cité » ways 330993920/922, M4;M7: same situation


def test_labels_reduced_across_the_whole_network():
    """Gare du Nord (RER B;RER D, tracks 41-44) and République (M8;M9) keep their double label; Châtelet
    (« Cité », M4;M7) and La Défense (M1;RER A) too, since the retained track does not match."""
    ctx, zr, platforms = _real()
    seen = {}
    for q in platforms.itertuples():
        if q.geometry is None or q.geometry.is_empty or not isinstance(q.lines, str) or ";" not in q.lines:
            continue
        tags = json.loads(q.tags) if isinstance(q.tags, str) else {}
        r = R.attachment_final(q.geometry, set(q.lines.split(";")), tags, q.lines_source, ctx)
        if r is not None and not r["ecarte"] and r["line"] and r["line"] != q.lines:
            seen[f"{q.osm_type}:{q.osm_id}"] = r["line"]
    expected = {o: v for o, (v, _) in REDUCED_LABELS.items()}
    expected["way:896218532"] = "M14"                 # Porte de Clichy, rule 3 (ref « 14 »), unchanged
    assert seen == expected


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
        tags = json.loads(q.tags) if isinstance(q.tags, str) else {}
        r = R.attachment_final(q.geometry, ql, tags, q.lines_source, ctx)
        if r is None or r["rule"] is None:
            continue
        seen[f"{q.osm_type}:{q.osm_id}"] = "écarté" if r["ecarte"] else ctx["lines"][r["k"]]
    assert seen == {o: v for o, (v, _) in CHANGES.items()}


def test_porte_de_clichy_exit_and_surface():
    """After the export: the « 14 » platforms of Porte de Clichy are M14, around 7 m; the surface platforms are missing."""
    f = R.ROOT / "data/interim/parts/features_network.parquet"
    if not f.exists():
        pytest.skip("export absent")
    fe = gpd.read_parquet(f).set_index("id")
    for osm in ("osm:way:896218531", "osm:way:896218532"):
        r = fe.loc[osm]
        assert r.line == "M14" and float(shapely.get_coordinates(r.geometry, include_z=True)[:, 2].mean()) < 12, osm
    for osm in ("osm:way:86199266", "osm:way:119527434", "osm:way:119527446", "osm:way:423096374"):
        assert osm not in fe.index, osm


def test_proximity_label_without_its_line_in_range():
    """Rule 5: line drawn from proximity alone, platform attached to a track of another line: the platform's line becomes that of its
    track (Stade de France: RER D platforms labelled M14)."""
    ctx, zr = _context()
    r = R.attachment_final(FAR, {"M14"}, {"ref": "1;M", "level": "-1"}, "proximity", ctx)
    assert zr.index[r["k"]] in (14, 15) and r["line"] == "RER A" and r["rule"] == "label"
    r = R.attachment_final(FAR, {"M14"}, {}, "relation", ctx)        # written line: rule 2, not rule 5
    assert r["rule"] == "ligne_absente" and r["ecarte"]


def test_large_platform_attached_by_its_geometry():
    """Rule 0: no node within 40 m of the platform point (very wide platform): node of its line within 40 m of its geometry."""
    zr2 = pd.DataFrame({"id": [20], "x": [0.0], "y": [0.0], "z": [50.0], "line_dom": ["RER A"]}).set_index("id")
    ctx2 = R.context_platforms(zr2, pd.DataFrame({"station_id": [], "line": [], "nodes": []}),
                            pd.DataFrame({"u": [], "v": [], "service": []}))
    large = shapely.Polygon([(5, -10), (150, -10), (150, 10), (5, 10)])
    assert R.attachment_platform(large, {"RER A"}, ctx2) is None
    r = R.attachment_final(large, {"RER A"}, {}, "stop_area+proximite", ctx2)
    assert r is not None and zr2.index[r["k"]] == 20 and r["rule"] == "geometry"
    assert R.attachment_final(large, set(), {}, "proximity", ctx2) is None


def test_large_surface_platform_stays_discarded():
    """D-029.4: a surface platform (level ≥ 0) of the main lines is not attached by its geometry."""
    zr2 = pd.DataFrame({"id": [20], "x": [0.0], "y": [0.0], "z": [50.0], "line_dom": ["RER A"]}).set_index("id")
    ctx2 = R.context_platforms(zr2, pd.DataFrame({"station_id": [], "line": [], "nodes": []}),
                            pd.DataFrame({"u": [], "v": [], "service": []}))
    large = shapely.Polygon([(5, -10), (150, -10), (150, 10), (5, 10)])
    assert R.attachment_final(large, {"RER A"}, {"level": "1"}, "proximity", ctx2) is None


def test_proximity_platform_outside_station_goes_to_neighbouring_station():
    """Rule 6: line drawn from proximity alone, track outside any station, no station of this line within 40 m,
    a station of another line within 40 m: the platform is that of this station (Concorde: M8 platforms labelled M1)."""
    zr2 = pd.DataFrame({"id": [30, 31, 40, 41], "x": [0.0, 70.0, 0.0, 70.0], "y": [1.0, 1.0, 4.0, 4.0],
                        "z": [26.0, 26.0, 17.0, 17.0], "line_dom": ["M1", "M1", "M8", "M8"]}).set_index("id")
    stl2 = pd.DataFrame({"station_id": ["concorde"], "line": ["M8"], "nodes": [[40, 41]]})
    seg2 = pd.DataFrame({"u": [30, 40], "v": [31, 41], "service": [None, None]})
    ctx2 = R.context_platforms(zr2, stl2, seg2)
    q = shapely.LineString([(0, 0), (70, 0)])
    r = R.attachment_final(q, {"M1"}, {"layer": "-1"}, "proximity", ctx2)
    assert r["rule"] == "hors_station" and zr2.index[r["k"]] in (40, 41) and r["line"] == "M8"
    assert R.attachment_final(q, {"M1"}, {}, "relation", ctx2)["rule"] is None      # written line: unchanged
    stl3 = pd.DataFrame({"station_id": ["concorde", "x"], "line": ["M8", "M1"], "nodes": [[40, 41], [30, 31]]})
    ctx3 = R.context_platforms(zr2, stl3, seg2)                                           # M1 track in a station: unchanged
    assert R.attachment_final(q, {"M1"}, {}, "proximity", ctx3)["rule"] is None


def _ctx_two_floor_levels(layer_a=-4.0, level_a="-4"):
    """Track D (layer -3, level -3, z 22,8) along the platform; track A below (z 13,7), same plan."""
    zr2 = pd.DataFrame({"id": [60, 61, 70, 71], "x": [0.0, 80.0, 0.0, 80.0], "y": [2.0, 2.0, 0.5, 0.5],
                        "z": [22.8, 22.8, 13.7, 13.7], "line_dom": ["RER D", "RER D", "RER A", "RER A"]}).set_index("id")
    stl2 = pd.DataFrame({"station_id": ["gl", "gl"], "line": ["RER D", "RER A"], "nodes": [[60, 61], [70, 71]]})
    seg2 = pd.DataFrame({"u": [60, 70], "v": [61, 71], "service": [None, None], "layer_num": [-3.0, layer_a],
                         "fid": ["osm:way:5", "osm:way:6"]})
    voies2 = pd.DataFrame({"fid": ["osm:way:5", "osm:way:6"], "level": ["-3", level_a]})
    return R.context_platforms(zr2, stl2, seg2, voies2), zr2


def test_double_label_reduced_to_the_line_of_its_track():
    """Rule 7: multi-line label drawn from a stop area or from proximity; platform attached to the track
    of a single line; no track of the other lines within reach that matches its layer/level: the label becomes
    this line (Gare de Lyon: RER D platforms, level -3, labelled RER A;RER D, the RER A at level -4)."""
    ctx, zr2 = _ctx_two_floor_levels()
    q = shapely.LineString([(0, 4), (80, 4)])
    t = {"layer": "-3", "level": "-3"}
    r = R.attachment_final(q, {"RER A", "RER D"}, t, "stop_area+proximite", ctx)
    assert zr2.index[r["k"]] in (60, 61) and r["line"] == "RER D" and "RER A" in r["rationale"]
    assert R.attachment_final(q, {"RER A", "RER D"}, t, "relation", ctx)["line"] is None    # written line
    # the two lines at the same level, along the platform (Gare du Nord, RER B;RER D): double label kept
    ctx2, _ = _ctx_two_floor_levels(layer_a=-3.0, level_a="-3")
    assert R.attachment_final(q, {"RER A", "RER D"}, t, "stop_area+proximite", ctx2)["line"] is None
    # platform without layer or level: the line is kept if its rail is within 3 m of the platform's
    assert R.attachment_final(q, {"RER A", "RER D"}, {}, "stop_area+proximite", ctx)["line"] == "RER D"


def test_double_label_kept_if_selected_track_does_not_match():
    """Rule 7: if the retained track does not match the platform's layer/level either, nothing is settled
    (Châtelet, « Cité » platforms M4;M7: neither the M4 track nor the M7 track carries its labels)."""
    ctx, zr2 = _ctx_two_floor_levels()
    q = shapely.LineString([(0, 4), (80, 4)])
    r = R.attachment_final(q, {"RER A", "RER D"}, {"layer": "-2", "level": "-1"}, "stop_area+proximite", ctx)
    assert r["line"] is None
