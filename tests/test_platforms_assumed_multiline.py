"""Multi-line platforms and assumed platforms (D-029) in hub interiors.

1. A platform labelled with several lines (« RER B;RER D ») counts for each of its lines when looking for the platform
   of a line (checks, fitted levels « quai + dénivelée écrite »).
2. An assumed platform (rule `regle:quai_type_suppose`) does not serve as a fixed point of the level scale; a fitted level
   or a check against it says so; the altitude sentence counts separately what is placed relative to it.
The assumed platforms do not exist in the outputs yet: they are built here."""
from types import SimpleNamespace

import geopandas as gpd
import shapely

from pipeline.export import hub_interiors as pi


def _platforms():
    rows = [
        # shared OSM platform, no single-line platform of its lines in the station
        {"id": "osm:way:1", "station": "gn", "line": "RER B;RER D", "zq": 10.0, "floor_level": -2.0, "assumed": False, "source_id": "osm"},
        # shared platform resolved on RER A (neighbouring single RER A platform), RER D without a single platform
        {"id": "osm:way:2", "station": "gl", "line": "RER A", "zq": 5.0, "floor_level": -3.0, "assumed": False, "source_id": "osm"},
        {"id": "osm:way:3", "station": "gl", "line": "RER A;RER D", "zq": 5.2, "floor_level": -3.0, "assumed": False, "source_id": "osm"},
        # assumed platform (D-029): RER E at gl, level fabricated to check that it does not become a fixed point
        {"id": "sup:quai:gl:RER E:1", "station": "gl", "line": "RER E", "zq": 1.0, "floor_level": -5.0, "assumed": True,
         "source_id": "regle:quai_type_suppose"},
    ]
    for r in rows:
        r.update(sigma=1.0, anchor_z=None, method="interpolated", link_kind="platform",
                 geometry=shapely.LineString([(0, 0, r["zq"]), (100, 0, r["zq"])]))
    return gpd.GeoDataFrame(rows, geometry="geometry")


def test_multiline_platform_counts_for_each_line():
    q = _platforms()
    ln = pi.effective_lines(q)
    assert set(pi.platforms_line(q, ln, "gn", "RER B").id) == {"osm:way:1"}
    assert set(pi.platforms_line(q, ln, "gn", "RER D").id) == {"osm:way:1"}
    # resolved platform: the effective line keeps its platforms; the other line finds the shared platform again
    assert set(pi.platforms_line(q, ln, "gl", "RER A").id) == {"osm:way:2", "osm:way:3"}
    assert set(pi.platforms_line(q, ln, "gl", "RER D").id) == {"osm:way:3"}
    assert not len(pi.platforms_line(q, ln, "gn", "M4"))


def test_assumed_platform_not_a_fixed_point():
    pts, _ = pi.fixed_points(_platforms(), "p")
    assert -5.0 not in pts and -3.0 in pts
    assert all("sup:quai" not in i for p in pts.values() for i in p["platforms"])


def test_level_fitted_to_assumed_platform_says_so(monkeypatch):
    monkeypatch.setattr(pi, "written_floor_levels", lambda: [
        {"id": "t1", "hub": "p", "station": "gl", "level": -1, "dz": 6.0, "from": {"station": "gl", "line": "RER E"},
         "facts": ["f"], "object": "test"},
        {"id": "t2", "hub": "p", "station": "gn", "level": -1, "dz": 4.0, "from": {"station": "gn", "line": "RER D"},
         "facts": ["f"], "object": "test"}])
    pts_st, pts_hub = {}, {}
    s = {t["id"]: t for t in pi.written_points("p", _platforms(), pts_st, pts_hub)}
    assert s["t1"]["z"] == 7.0 and "assumed platform" in s["t1"]["status"]
    p1 = pts_st["gl"][-1.0]
    assert "assumed platform" in p1["caption"] and "assumed platform" in p1["written"] and p1["poids_lignes"] < 10
    # shared platform RER B;RER D: found for RER D, ordinary written point
    assert s["t2"]["z"] == 14.0 and "assumed" not in s["t2"]["status"]


def test_check_against_assumed_platform_says_so(monkeypatch):
    q = _platforms()
    monkeypatch.setattr(pi, "documented_annotations", lambda: [
        {"id": "a1", "hub": "p", "objects": ["osm:way:9"], "text": "t", "facts": ["f"], "checks_dz": [
            {"top": {"osm": "osm:way:9"}, "bottom": {"platform": "RER E", "station": "gl"}, "dz": 8.0},
            {"top": {"osm": "osm:way:9"}, "bottom": {"platform": "RER D", "station": "gn"}, "dz": 0.0}]}])
    feats = [{"id": "poles:p:osm:way:9", "type": "hall", "display_name": "x",
              "geometry": shapely.Polygon([(0, 0, 10), (5, 0, 10), (5, 5, 10), (0, 5, 10)])}]
    m = SimpleNamespace(hub="p", scales={}, ech_hub=None)
    c = pi.annotate_doc(m, feats, q)[0]["checks"]
    assert c[0]["dz_model"] == 9.0 and c[0]["assumed_platform"] is True and "assumed platform" in c[0]["bottom"]
    assert c[1]["dz_model"] == 0.0 and c[1]["assumed_platform"] is False


def test_sentence_counts_assumed_platform_relative_separately():
    feats = [{"id": "a", "method_caption": pi.RELATIVE_LIB_ASSUMED_PLATFORM, "method": "floor_level_converted", "assumed": True, "type": "hall"},
             {"id": "b", "method_caption": pi.RELATIVE_LIB_PLATFORM, "method": "floor_level_converted", "assumed": True, "type": "hall"},
             {"id": "c", "assumed": True, "type": "corridor"}]
    zrows = [("c", 0, 1.0, "floor_level_converted", 1.0, None, "s", "written level: assumed platform RER E of gl + 3 m written (x)")]
    c = pi.parts_altitudes(feats, zrows)
    assert c["relative_assumed_platform"] == 2 and c["relative_platform"] == 1
    assert "relative to an assumed platform" in pi.sentence_altitudes(c)
    assert pi.assumed_platform(_platforms().iloc[[3]]) and not pi.assumed_platform(_platforms().iloc[[0, 3]])
