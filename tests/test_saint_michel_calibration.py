"""Saint-Michel - Notre-Dame, fitting of the levels on written heights (RATP review Études-Projets 1987 and 1988).

- level -3 (exchange hall, station saint_michel_notre_dame) = model RER B platforms + 12,50 m (escalator
  shafts of 12,50 m, smn_eq_015, smn_eq_068);
- level -1 (Petit Pont ticket hall, same station) = model RER C platform + 4,45 m (Billets (32.70) - Quai (28.25),
  same figure, smn_eq_054, smn_eq_052);
- reference ground of the station's scale = ground (35.15) written on figure 12 (smn_eq_044, elevation taken as NGF by
  a written cross-check, verified). Without it, the fitted level -1 (33,1 m) would be above the IGN reference ground
  (32,7 m, pulled down by the river banks) and the scale would discard it.
The NGF elevations remain checks (deviation reported); nothing else moves."""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
LVL = ROOT / "data/interim/hubs/written_floor_levels.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
ZP = ROOT / "data/interim/parts/z_hubs.parquet"
HUB = ST = "saint_michel_notre_dame"
HALL, PETIT_PONT, HARPE = "osm:relation:13760536", "osm:way:421837399", "osm:way:1488525718"


def _table():
    return yaml.safe_load(LVL.read_text())


def _zq(line):
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    q = c[(c.station == ST) & (c["type"] == "platform") & (c.line == line) & (c.floor_level < 0)]
    return float(pd.Series([shapely.get_coordinates(g, include_z=True)[0, 2] for g in q.geometry]).median())


def test_levels_and_ground_table():
    n = {x["id"]: x for x in _table()["floor_levels"] if x["hub"] == HUB}
    a = n["smn_level_salle_echanges"]
    assert a["level"] == -3 and a["dz"] == 12.5 and a["from"] == {"station": ST, "line": "RER B"}
    assert {"smn_eq_015", "smn_eq_068"} <= set(a["facts"]) and "suppos" in a["matching"]
    b = n["smn_level_petit_pont"]
    assert b["level"] == -1 and b["dz"] == 4.45 and b["applied"] is False and b["rationale"] and {"smn_eq_054", "smn_eq_052"} <= set(b["facts"])
    s = {x["id"]: x for x in _table()["grounds"]}["smn_sol_figure_12"]
    assert s["station"] == ST and s["ngf"] == 35.15 and "smn_eq_044" in s["facts"] and "recoupement" in s["text_ngf"]


def test_written_ground_mechanism_unit():
    """The written ground replaces the IGN reference ground of the scale of a named station; without an entry, nothing changes."""
    from pipeline.export import hub_interiors as P
    assert P.written_ground("pole_inconnu", "station_inconnue") is None
    s = P.written_ground(HUB, ST)
    assert s and s["ngf"] == 35.15
    e = P.Scale("t", 35.15, {}, 5.0, "pieton_osm_level_hauteur_grand_pole", HUB, lib_ground="sol écrit (35.15)")
    assert "sol écrit" in e.z(0).r and e.z(0).z == 35.15


@pytest.fixture(scope="module")
def hub():
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_levels_applied(hub):
    s = {x["id"]: x for x in hub["written_floor_levels"]}
    assert s["smn_level_salle_echanges"]["status"].startswith("applied")
    assert s["smn_level_salle_echanges"]["z"] == pytest.approx(_zq("RER B") + 12.5, abs=0.02)
    # relaxed on 2026-12-14: the level -1 fit creates a niveaux_ordonnes violation (guard not forced); it is kept
    # in the table, not applied, with its reason
    assert s["smn_level_petit_pont"]["status"].startswith("not applied") and "niveaux_ordonnes" in s["smn_level_petit_pont"]["status"]
    grounds = {x["id"]: x for x in hub["written_grounds"]}
    assert grounds["smn_sol_figure_12"]["status"].startswith("applied")


def test_floors_fitted_and_checks(hub):
    z = pd.read_parquet(ZP)
    z = z[z.vertex_idx <= 0].drop_duplicates("feature_id").set_index("feature_id")
    r = z.loc[f"poles:{HUB}:{HALL}"]
    assert r.z == pytest.approx(_zq("RER B") + 12.5, abs=0.02) and r.method == "floor_level_converted"
    assert "written offset added to the model platform" in r.rule
    p = z.loc[f"poles:{HUB}:{PETIT_PONT}"]
    assert "écart écrit" not in p.rule, "level -1 not fitted (guard)"
    # rue de la Harpe corridor: other scale (station cluny_la_sorbonne), not fitted
    assert "écart écrit" not in z.loc[f"poles:{HUB}:{HARPE}"].rule
    t = {x["id"]: x for x in hub["documented_annotations"]}
    c = [x for x in t["smn_salle_echanges"]["checks"] if x["written_dz"] == 12.5][0]
    assert abs(c["deviation_m"]) < 0.05
    ground = [x for x in t["smn_salle_echanges"]["checks_ngf"] if "ground" in x["object"]][0]
    assert abs(ground["deviation_m"]) < 0.01 and all(x["corrected"] is False for x in t["smn_salle_echanges"]["checks_ngf"])
