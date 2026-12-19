"""D-029: assumed typical platforms where the model has no platform for an underground station × line.

Written before the code. The trials on the real network call the export functions in memory: they write
nothing in data/.
"""
import json

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from pipeline import schema
from pipeline.checks import dimensions, horizontal_platforms
from pipeline.export import network as R
from pipeline.gauges import G

LABEL = "typical platform, assumed position and layout"


def _zr(rows):
    """rows: (id, x, y, z, line, class)."""
    d = pd.DataFrame(rows, columns=["id", "x", "y", "z", "line_dom", "category"])
    d["sigma"], d["mode"] = 1.2, ["rer" if l.startswith("RER") else "metro" for l in d.line_dom]
    d["method"], d["source_id"], d["anchor"], d["rule"] = "interpolated", "osm+ign_rge_alti", None, "interpolated rail"
    return d.set_index("id")


def _track(ids, x0, y, line, category="underground", step=10.0):
    return [(i, x0 + k * step, y, 20.0, line, category) for k, i in enumerate(ids)]


def _network(leads, category="underground", line="M4", tags=None):
    """pistes: list of (ids, y). A station covers all the nodes; each track is an OSM way."""
    rows, segs, tracks, nodes = [], [], [], []
    for j, (ids, y) in enumerate(leads):
        rows += _track(ids, 0.0, y, line, category)
        fid = f"osm:way:{100 + j}"
        segs += [{"u": a, "v": b, "fid": fid, "service": None} for a, b in zip(ids[:-1], ids[1:])]
        tracks.append({"fid": fid, "tags": json.dumps((tags or [{}] * len(leads))[j]), "nodes": list(ids)})
        nodes += list(ids)
    zr = _zr(rows)
    stl = pd.DataFrame({"station_id": ["sta"], "line": [line], "nodes": [nodes]})
    return zr, stl, pd.DataFrame(segs), pd.DataFrame(tracks)


def _call(zr, stl, seg, tracks, platforms_osm=()):
    feats, zrows, excluded = R.assumed_platforms(zr, stl, seg, tracks, list(platforms_osm))
    return feats, zrows, excluded


TWO = [(list(range(1, 10)), 0.0), (list(range(11, 20)), 2.9)]      # two tracks with 2,9 m between centres, 80 m


def test_sourced_typical_platform_table():
    """Typical length per line, height and width: values from data/interim/estimator/gauges.yaml."""
    t = R.platform_type("M4")
    assert t["length"] == G("metro_quai_longueur_m4") == 90 and t["g_longueur"] == "metro_quai_longueur_m4"
    assert R.platform_type("M14")["length"] == 120 and R.platform_type("M7bis")["g_longueur"] == "metro_quai_longueur_m7b"
    assert R.platform_type("M3bis")["g_longueur"] == "metro_quai_longueur_m3b"
    assert R.platform_type("M8")["height"] == G("metro_quai_hauteur_au_dessus_rail")
    assert R.platform_type("RER A")["height"] == G("rer_quai_hauteur_a_b")
    assert R.platform_type("RER C")["height"] == G("rer_quai_hauteur_sncf")
    assert R.platform_type("RER E")["length"] == G("rer_quai_longueur")
    assert R.platform_type("M4")["width"] == G("metro_quai_largeur")


def test_two_tracks_two_side_platforms():
    zr, stl, seg, tracks = _network(TWO)
    feats, zrows, excluded = _call(zr, stl, seg, tracks)
    assert len(feats) == 2 and not excluded
    t = R.platform_type("M4")
    for f in feats:
        assert f["type"] == "platform" and f["assumed"] is True and f["method"] == "heuristic"
        assert f["source_id"] == "regle:quai_type_suppose" and f["line"] == "M4" and f["station"] == "sta"
        assert LABEL in f["display_name"]
        g = f["geometry"]
        z = shapely.get_coordinates(g, include_z=True)[:, 2]
        assert np.ptp(z) < 1e-9 and abs(z[0] - (20.0 + t["height"])) < 1e-9      # rail + hauteur type
        assert f["sigma"] == pytest.approx(float(np.hypot(1.2, 0.15)))
        # along the track: typical length, typical width
        rect = shapely.minimum_rotated_rectangle(shapely.force_2d(g))
        c = shapely.get_coordinates(rect)
        elevations = sorted({round(float(np.hypot(*(c[i + 1] - c[i]))), 1) for i in range(4)})
        assert elevations == [round(t["width"], 1), round(t["length"], 1)]
    ys = sorted(shapely.force_2d(f["geometry"]).centroid.y for f in feats)
    nose = (G("metro_station_entre_nez_de_quais") - G("metro_entraxe_voies")) / 2
    assert ys[0] == pytest.approx(0.0 - nose - t["width"] / 2, abs=0.05)        # each platform on the outside of its track
    assert ys[1] == pytest.approx(2.9 + nose + t["width"] / 2, abs=0.05)
    for zrow in zrows:
        fid, vi, z, meth, sig, anc, src, reg = zrow
        assert meth == "heuristic" and meth in schema.METHODS and sig > 0 and reg.startswith(LABEL)
        assert "metro_quai_hauteur_au_dessus_rail" in reg and "metro_quai_longueur_m4" in reg
    assert len({f["id"] for f in feats}) == 2 and all(f["id"].startswith("suppose:quai:sta:M4:") for f in feats)


def test_osm_line_without_oneway_is_a_two_track_axis():
    """A single way, without oneway: axis of a two-track station (the typical layout): two symmetrical platforms."""
    zr, stl, seg, tracks = _network([(list(range(1, 10)), 0.0)])
    feats, _, _ = _call(zr, stl, seg, tracks)
    ys = sorted(shapely.force_2d(f["geometry"]).centroid.y for f in feats)
    t = R.platform_type("M4")
    d = G("metro_entraxe_voies") / 2 + (G("metro_station_entre_nez_de_quais") - G("metro_entraxe_voies")) / 2 + t["width"] / 2
    assert len(feats) == 2 and ys == pytest.approx([-d, d], abs=0.05)


def test_oneway_track_single_platform():
    zr, stl, seg, tracks = _network([(list(range(1, 10)), 0.0)], tags=[{"oneway": "yes"}])
    feats, zrows, _ = _call(zr, stl, seg, tracks)
    assert len(feats) == 1 and len(zrows) == 1
    assert "assumed side" in zrows[0][7]


def test_no_assumed_platform_if_an_osm_platform_of_the_line_exists():
    zr, stl, seg, tracks = _network(TWO)
    q = {"geometry": shapely.LineString([(10, -4), (70, -4)]), "line": "M4", "z": 20.85}
    feats, _, excluded = _call(zr, stl, seg, tracks, [q])
    assert feats == [] and not excluded
    q2 = {**q, "line": "M4;M6"}                       # shared platform: counts too
    assert _call(zr, stl, seg, tracks, [q2])[0] == []


def test_other_line_platform_does_not_block_but_does_not_overlap():
    zr, stl, seg, tracks = _network(TWO)
    t = R.platform_type("M4")
    y = -(G("metro_station_entre_nez_de_quais") - G("metro_entraxe_voies")) / 2 - t["width"] / 2
    same_floor_level = {"geometry": shapely.box(0, y - 1, 80, y + 1), "line": "M9", "z": 20.9}
    feats, _, excluded = _call(zr, stl, seg, tracks, [same_floor_level])
    assert len(feats) == 1 and shapely.force_2d(feats[0]["geometry"]).centroid.y > 0     # the platform on the free side only
    assert any("overlaps" in e["rationale"] for e in excluded)
    below = {**same_floor_level, "z": 5.0}                 # other line, other level: not an overlap
    assert len(_call(zr, stl, seg, tracks, [below])[0]) == 2


def test_nothing_for_an_elevated_or_surface_station():
    for category in ("elevated", "surface"):
        zr, stl, seg, tracks = _network(TWO, category=category)
        assert _call(zr, stl, seg, tracks)[0] == []


def test_service_tracks_ignored():
    zr, stl, seg, tracks = _network(TWO)
    seg.loc[seg.fid == "osm:way:101", "service"] = "siding"
    feats, _, _ = _call(zr, stl, seg, tracks)
    assert len(feats) == 1


def test_written_layouts():
    """D-029.2: a written layout takes precedence. La Motte-Picquet (M8): stacked platforms, not representable on a
    single drawn track: no typical platform, justified exclusion. Liège (M13): platforms offset in plan."""
    assert R.WRITTEN_LAYOUTS[("la_motte_picquet_grenelle", "M8")]["layout"] == "superposes"
    assert R.WRITTEN_LAYOUTS[("liege", "M13")]["layout"] == "decales"
    zr, stl, seg, tracks = _network(TWO, line="M8")
    stl["station_id"] = "la_motte_picquet_grenelle"
    feats, _, excluded = _call(zr, stl, seg, tracks)
    assert feats == [] and excluded and "v4_f021" in excluded[0]["rationale"]
    zr, stl, seg, tracks = _network(TWO, line="M13")
    stl["station_id"] = "liege"
    feats, zrows, _ = _call(zr, stl, seg, tracks)
    xs = sorted(shapely.force_2d(f["geometry"]).centroid.x for f in feats)
    assert len(feats) == 2 and xs[1] - xs[0] > 0.5 * R.platform_type("M13")["length"]
    assert all("v4_m13_f007" in z[7] and "offset" in z[7] for z in zrows)


def test_realism_checks_pass():
    """The assumed platforms are horizontal and within the ranges: `pipeline.checks` does not flag them."""
    zr, stl, seg, tracks = _network(TWO)
    feats, _, _ = _call(zr, stl, seg, tracks)
    f = gpd.GeoDataFrame(feats, geometry="geometry", crs=2154)
    for col in ("width", "height", "floor_level", "category"):
        if col not in f:
            f[col] = None
    assert horizontal_platforms(f) == [] and dimensions(f) == []


# --- real network, in memory -------------------------------------------------------------------------------------

def _real():
    fz, fs, fg, fv = (R.MOD / n for n in ("z_rail.parquet", "rail_stations.parquet", "rail_segments.parquet",
                                          "rail_tracks.parquet"))
    fq = R.OSM / "network_platforms.parquet"
    if not all(f.exists() for f in (fz, fs, fg, fv, fq)):
        pytest.skip("model data missing")
    zr = pd.read_parquet(fz).set_index("id")
    stl, seg, tracks = pd.read_parquet(fs), pd.read_parquet(fg), gpd.read_parquet(fv)
    ctx = R.context_platforms(zr, stl, seg, tracks)
    qosm = R.platforms_drawn_osm(gpd.read_parquet(fq), ctx, zr)
    feats, zrows, excluded = R.assumed_platforms(zr, stl, seg, tracks, qosm)
    return zr, stl, qosm, feats, zrows, excluded


@pytest.fixture(scope="module")
def real():
    return _real()


def test_real_no_underground_station_without_platform_left(real):
    zr, stl, qosm, feats, zrows, excluded = real
    q_lines = [(shapely.force_2d(q["geometry"]), set(str(q["line"]).split(";"))) for q in qosm]
    q_lines += [(shapely.force_2d(f["geometry"]), {f["line"]}) for f in feats]
    excluded_pairs = {(e["station"], e["line"]) for e in excluded if e.get("station_entiere")}
    gap = []
    for r in stl.itertuples():
        ids = [int(i) for i in r.nodes if int(i) in zr.index]
        if not ids or zr.loc[ids, "category"].mode().iloc[0] in ("elevated", "surface"):
            continue
        pts = shapely.multipoints(zr.loc[ids, ["x", "y"]].to_numpy())
        if any(r.line in l and g.distance(pts) < R.RADIUS_STATION_PLATFORM for g, l in q_lines):
            continue
        if (r.station_id, r.line) not in excluded_pairs:
            gap.append((r.station_id, r.line))
    assert gap == []
    # justified exclusions: written layout not representable; assumed platforms all on a platform of another line
    # at the same level (Miromesnil: M13 0,96 m below M9 in the model, 5,96 m written by ec_012); more than two
    # tracks in the station (junctions with stacked platforms, station with two track levels); track of another line
    # crossing the station at rail level (Marcadet-Poissonniers: M12 5 cm from the M4 rail in the model)
    assert excluded_pairs <= {("la_motte_picquet_grenelle", "M8"), ("miromesnil", "M13"), ("la_fourche", "M13"),
                       ("louis_blanc", "M7"), ("nanterre_prefecture", "RER A"), ("marcadet_poissonniers", "M4")}


def test_real_no_assumed_platform_on_an_osm_platform_of_the_line(real):
    zr, stl, qosm, feats, zrows, excluded = real
    assert len(feats) > 300
    for f in feats:
        g = shapely.force_2d(f["geometry"])
        for q in qosm:
            if f["line"] in str(q["line"]).split(";"):
                assert g.distance(shapely.force_2d(q["geometry"])) > 0, (f["id"], q.get("id"))


def test_real_labels_elevation_and_duplicates(real):
    zr, stl, qosm, feats, zrows, excluded = real
    ids = [f["id"] for f in feats]
    assert len(ids) == len(set(ids)) and len(zrows) == len(feats)
    zf = {z[0]: z for z in zrows}
    for f in feats:
        assert f["assumed"] is True and f["method"] == "heuristic" and f["source_id"] == "regle:quai_type_suppose"
        z = shapely.get_coordinates(f["geometry"], include_z=True)[:, 2]
        assert np.ptp(z) < 1e-9 and zf[f["id"]][2] == pytest.approx(z[0]) and zf[f["id"]][7].startswith(LABEL)
        # typical height above the nearest station rail (nodes of the station × line)
        c = shapely.force_2d(f["geometry"]).centroid
        sid = f["id"].split(":")[2]
        nds = [int(i) for r in stl[(stl.station_id == sid) & (stl.line == f["line"])].itertuples() for i in r.nodes]
        d = zr.loc[[i for i in nds if i in zr.index]]
        k = int(np.argmin(np.hypot(d.x - c.x, d.y - c.y)))
        assert float(np.hypot(d.x.iloc[k] - c.x, d.y.iloc[k] - c.y)) < 30
        assert z[0] - d.z.iloc[k] == pytest.approx(R.platform_type(f["line"])["height"], abs=0.25)
    # two assumed platforms of the same station × line do not overlap
    by = {}
    for f in feats:
        by.setdefault((f["station"], f["line"]), []).append(shapely.force_2d(f["geometry"]))
    for k, gs in by.items():
        assert len(gs) <= 2, k
        if len(gs) == 2:
            assert gs[0].intersection(gs[1]).area < 1.0, k


def test_no_assumed_platform_crossed_by_another_line_track_on_same_level():
    zr, stl, seg, tracks = _network(TWO)
    t = R.platform_type("M4")
    y = -(G("metro_station_entre_nez_de_quais") - G("metro_entraxe_voies")) / 2 - t["width"] / 2
    other = _zr([(50, 40.0, y - 30, 20.5, "M12", "underground"), (51, 40.0, y + 2.5, 20.5, "M12", "underground")])
    zr2 = pd.concat([zr, other])
    seg2 = pd.concat([seg, pd.DataFrame([{"u": 50, "v": 51, "fid": "osm:way:900", "service": None}])])
    feats, _, excluded = _call(zr2, stl, seg2, tracks)
    assert len(feats) == 1 and shapely.force_2d(feats[0]["geometry"]).centroid.y > 0
    assert any("track M12" in e["rationale"] for e in excluded)
    zr2.loc[[50, 51], "z"] = 5.0                                    # M12 track much lower: no obstacle
    assert len(_call(zr2, stl, seg2, tracks)[0]) == 2


def test_real_gare_de_lyon_rer_a_has_its_assumed_platforms(real):
    """The RER D platforms (level -3) no longer carry the RER A label (rule 7): D-029 places the RER A platforms at
    the level of its rail (level -4), and none at the RER D level."""
    zr, stl, qosm, feats, zrows, excluded = real
    osm = {q["id"]: q for q in qosm}
    for i in ("osm:way:406470899", "osm:way:406470900"):
        assert osm[i]["line"] == "RER D"
    for i in ("osm:way:317018076", "osm:way:317018080"):            # Gare du Nord: platforms shared by B and D
        assert osm[i]["line"] == "RER B;RER D"
    ga = [f for f in feats if f["station"] == "gare_de_lyon" and f["line"] == "RER A"]
    assert len(ga) == 2
    nds = [int(i) for r in stl[(stl.station_id == "gare_de_lyon") & (stl.line == "RER A")].itertuples()
           for i in r.nodes if int(i) in zr.index]
    rail = float(zr.loc[nds, "z"].median())
    for f in ga:
        z = shapely.get_coordinates(f["geometry"], include_z=True)[0, 2]
        assert z == pytest.approx(rail + G("rer_quai_hauteur_a_b"), abs=0.3) and z < osm["osm:way:406470899"]["z"] - 5
