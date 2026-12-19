"""Name of the street above (or below) the railway tracks, for the long-profile tooltip.

Single rule: pipeline.export.street_profile. Two families of tests:
  1. constructed cases (always run): close parallel under the roadway, crossing, viaduct, nothing certain, articles;
  2. known cases (on the real data): line 1 under rue de Rivoli and under avenue des Champs-Élysées, line 4
     under boulevard de Sébastopol, line 6 above boulevard de Grenelle, line 1 at La Défense without mention,
     line 7 under the Jussieu campus (former Halle aux vins, between Sully - Morland and Jussieu) without mention.
The known cases read the Filaire de voies and the Plan de voirie of the Ville de Paris (data/raw/apport_utilisateur/,
outside Git, D-022) and the exported layers of the map (viewer/public/data/, outside Git): without them, they are skipped
with the reason.
"""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely
from pyproj import Transformer

from pipeline.export import street_profile as R

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "viewer/public/data"
TO_L93 = Transformer.from_crs(4326, 2154, always_xy=True)


# ---------------------------------------------------------------------------------------------- 1. cas construits
def _tracks(rows):
    """rows: (long name, c_desi, L93 geometry)"""
    return gpd.GeoDataFrame({"l_longmin": [r[0] for r in rows], "c_desi": [r[1] for r in rows]},
                            geometry=[r[2] for r in rows], crs=2154)


def _roadways(polys):
    return gpd.GeoDataFrame({"objectid": range(len(polys))}, geometry=polys, crs=2154)


X0, Y0 = 651000.0, 6862000.0   # centre of Paris, Lambert-93
RAIL = np.array([[X0 + i * 12.0, Y0] for i in range(-10, 11)])          # east-west street, one vertex every 12 m
PARIS = shapely.box(X0 - 5000, Y0 - 5000, X0 + 5000, Y0 + 5000)


def _rule(tracks, roadways):
    return R.Rule(tracks, roadways, paris=PARIS)


def test_parallel_under_the_roadway():
    v = _tracks([("Rue de Rivoli", "RUE", shapely.LineString([(X0 - 400, Y0 + 3), (X0 + 400, Y0 + 3)]))])
    c = _roadways([shapely.box(X0 - 400, Y0 - 4, X0 + 400, Y0 + 10)])
    m = _rule(v, c).mentions(RAIL, "underground")
    assert all(x == "sous la rue de Rivoli" for x in m), m


def test_crossing_single_vertex():
    v = _tracks([("Rue de Rivoli", "RUE", shapely.LineString([(X0 - 400, Y0 + 3), (X0 + 400, Y0 + 3)])),
                ("Boulevard de Sébastopol", "BD", shapely.LineString([(X0 + 2, Y0 - 300), (X0 + 2, Y0 + 300)]))])
    c = _roadways([shapely.box(X0 - 400, Y0 - 4, X0 + 400, Y0 + 10), shapely.box(X0 - 13, Y0 - 300, X0 + 17, Y0 + 300)])
    m = _rule(v, c).mentions(RAIL, "underground")
    with_ = [x for x in m if x and "croise" in x]
    assert with_ == ["sous la rue de Rivoli, croise le boulevard de Sébastopol"], m
    assert m[10] == with_[0]          # the vertex closest to the crossing (x = X0)


def test_crossing_without_parallel():
    v = _tracks([("Avenue de l'Opéra", "AV", shapely.LineString([(X0 + 28, Y0 - 300), (X0 + 28, Y0 + 300)]))])
    c = _roadways([shapely.box(X0 + 20, Y0 - 300, X0 + 40, Y0 + 300)])
    m = _rule(v, c).mentions(RAIL, "underground")
    assert [x for x in m if x] == ["croise l'avenue de l'Opéra"], m


def test_viaduct_above():
    # viaduct on the central reservation: two side roadways 12 m on either side
    v = _tracks([("Boulevard de Grenelle", "BD", shapely.LineString([(X0 - 400, Y0 + 12), (X0 + 400, Y0 + 12)])),
                ("Boulevard de Grenelle", "BD", shapely.LineString([(X0 - 400, Y0 - 13), (X0 + 400, Y0 - 13)]))])
    c = _roadways([shapely.box(X0 - 400, Y0 + 7, X0 + 400, Y0 + 17), shapely.box(X0 - 400, Y0 - 18, X0 + 400, Y0 - 8)])
    m = _rule(v, c).mentions(RAIL, "elevated")
    assert all(x == "au-dessus du boulevard de Grenelle" for x in m), m


def test_under_buildings_nothing():
    # parallel street at 20 m, but 14 m of buildings between the track and the roadway: no mention
    v = _tracks([("Rue Marsoulan", "RUE", shapely.LineString([(X0 - 400, Y0 + 20), (X0 + 400, Y0 + 20)]))])
    c = _roadways([shapely.box(X0 - 400, Y0 + 16, X0 + 400, Y0 + 24)])
    assert _rule(v, c).mentions(RAIL, "underground") == [None] * len(RAIL)


def test_close_oblique_street_nothing():
    # axis at 5 m but at 30° to the track: neither parallel nor a clear crossing
    v = _tracks([("Rue Oblique", "RUE", shapely.LineString([(X0 - 400, Y0 + 5 - 400 * np.tan(np.radians(30))),
                                                            (X0 + 400, Y0 + 5 + 400 * np.tan(np.radians(30)))]))])
    c = _roadways([v.geometry.iloc[0].buffer(6)])
    m = _rule(v, c).mentions(RAIL, "underground")
    assert not any(x and "sous" in x for x in m), m


def test_surface_and_outside_paris_nothing():
    v = _tracks([("Rue de Rivoli", "RUE", shapely.LineString([(X0 - 400, Y0 + 3), (X0 + 400, Y0 + 3)]))])
    c = _roadways([shapely.box(X0 - 400, Y0 - 4, X0 + 400, Y0 + 10)])
    assert _rule(v, c).mentions(RAIL, "surface") == [None] * len(RAIL)
    outside = R.Rule(v, c, paris=shapely.box(X0 + 5000, Y0, X0 + 6000, Y0 + 1000))
    assert outside.mentions(RAIL, "underground") == [None] * len(RAIL)


@pytest.mark.parametrize("rel,desi,display_name,expected", [
    ("sous", "RUE", "Rue de Rivoli", "sous la rue de Rivoli"),
    ("sous", "BD", "Boulevard de Sébastopol", "sous le boulevard de Sébastopol"),
    ("sous", "AV", "Avenue des Champs Élysées", "sous l'avenue des Champs Élysées"),
    ("sous", "PL", "Place de la Concorde", "sous la place de la Concorde"),
    ("sous", "QU", "Quai de la Rapée", "sous le quai de la Rapée"),
    ("sous", "ALL", "Allée Samuel Beckett", "sous l'allée Samuel Beckett"),
    ("sous", "XYZ", "Arcades des Champs Élysées", "sous Arcades des Champs Élysées"),
    ("au-dessus", "BD", "Boulevard de Grenelle", "au-dessus du boulevard de Grenelle"),
    ("au-dessus", "RUE", "Rue de Lyon", "au-dessus de la rue de Lyon"),
    ("au-dessus", "AV", "Avenue de Saxe", "au-dessus de l'avenue de Saxe"),
    ("au-dessus", "XYZ", "Arcades des Champs Élysées", "au-dessus d'Arcades des Champs Élysées"),
    ("croise", "BD", "Boulevard de Sébastopol", "croise le boulevard de Sébastopol"),
    ("croise", "AV", "Avenue de l'Opéra", "croise l'avenue de l'Opéra"),
])
def test_articles(rel, desi, display_name, expected):
    assert R.sentence(rel, desi, display_name) == expected


# ---------------------------------------------------------------------------------------------- 2. cas connus
def _no_accents(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return t.replace("-", " ")


@pytest.fixture(scope="module")
def real():
    gap = [p for p in (R.FILE_TRACKS, R.FILE_ROADWAYS, DATA / "stations.json", DATA / "layers/metro.json")
              if not p.exists()]
    if gap:
        pytest.skip("inputs outside Git missing: " + ", ".join(p.name for p in gap))
    rule = R.Rule.from_files()
    stations = {s["id"]: s for s in json.loads((DATA / "stations.json").read_text())}
    objects = []
    for c in ("metro", "rer"):
        d = json.loads((DATA / f"layers/{c}.json").read_text())
        objects += [{**d.get("common", {}), **o} for o in d["objects"]]
    return rule, stations, objects


def _l93(lon, lat):
    x, y = TO_L93.transform(np.asarray(lon), np.asarray(lat))
    return np.c_[x, y]


def _between(real, line, a, b, larg=80.0):
    """Mentions of the vertices of the `line` tracks in the corridor between stations a and b (10 % to 90 % of the way)."""
    rule, stations, objects = real
    A, B = _l93(stations[a]["lon"], stations[a]["lat"])[0], _l93(stations[b]["lon"], stations[b]["lat"])[0]
    u = B - A
    out = []
    for o in objects:
        if o.get("t") != "track" or line not in (o.get("li") or "").split(";"):
            continue
        c = np.asarray(o["c"], float).reshape(-1, 3)
        xy = _l93(c[:, 0], c[:, 1])
        t = ((xy - A) @ u) / (u @ u)
        d = np.abs(u[0] * (xy[:, 1] - A[1]) - u[1] * (xy[:, 0] - A[0])) / np.hypot(*u)
        keep = (t > 0.1) & (t < 0.9) & (d < larg)
        if keep.any():
            m = rule.mentions(xy, o.get("cl") or "")
            out += [m[k] for k in np.flatnonzero(keep)]
    assert out, f"no vertex of {line} between {a} and {b}"
    return out


def _part(mentions, expected):
    a = _no_accents(expected)
    return sum(1 for m in mentions if m and a in _no_accents(m)) / len(mentions)


def test_m1_rivoli(real):
    m = _between(real, "M1", "louvre_rivoli", "hotel_de_ville")
    assert _part(m, "sous la rue de Rivoli") >= 0.8, Counter(m).most_common(5)


def test_m1_champs_elysees(real):
    m = _between(real, "M1", "george_v", "franklin_d_roosevelt")
    assert _part(m, "sous l'avenue des Champs-Élysées") >= 0.8, Counter(m).most_common(5)


def test_m4_sebastopol(real):
    m = _between(real, "M4", "etienne_marcel", "strasbourg_saint_denis")
    assert _part(m, "sous le boulevard de Sébastopol") >= 0.6, Counter(m).most_common(5)
    under = Counter(x.split(",")[0] for x in m if x and x.startswith("sous"))
    assert under.most_common(1)[0][0] == "sous le boulevard de Sébastopol", under


def test_m6_grenelle_above(real):
    m = _between(real, "M6", "dupleix", "la_motte_picquet_grenelle")
    assert _part(m, "au-dessus du boulevard de Grenelle") >= 0.8, Counter(m).most_common(5)
    assert not any(x and x.startswith("sous") for x in m)


def _at_point(real, line, lon, lat, radius=30.0):
    rule, _, objects = real
    p = _l93(lon, lat)[0]
    out = []
    for o in objects:
        if o.get("t") != "track" or line not in (o.get("li") or "").split(";"):
            continue
        c = np.asarray(o["c"], float).reshape(-1, 3)
        xy = _l93(c[:, 0], c[:, 1])
        close = np.hypot(*(xy - p).T) < radius
        if close.any():
            m = rule.mentions(xy, o.get("cl") or "")
            out += [(o.get("cl"), m[k]) for k in np.flatnonzero(close)]
    assert out, f"no vertex of {line} within {radius} m of ({lon}, {lat})"
    return out


def test_suburbs_la_defense_nothing(real):
    # line 1 under the esplanade of La Défense (Puteaux): outside Paris, no mention
    out = _at_point(real, "M1", 2.2506, 48.8878, radius=150)
    assert all(m is None for _, m in out), out


def test_m7_under_the_jussieu_campus_nothing(real):
    # line 7 between Sully - Morland and Jussieu: under the campus buildings (former Halle aux vins), more than
    # 50 m from any roadway
    out = _at_point(real, "M7", 2.3591761, 48.8466521)
    assert all(cl == "underground" for cl, _ in out), out
    assert all(m is None for _, m in out), out
