"""A landing or a corridor drawn at the ARRIVAL level of a documented link carries the level of its arrival (platform or
space reached), not that of the departure hall; « niveaux ordonnés » check on the hub outputs."""
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
import shapely

from pipeline import checks

ROOT = Path(__file__).resolve().parents[1]
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
NODES = ROOT / "data/interim/parts/nodes_hubs.parquet"


@pytest.fixture(scope="module")
def f():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    return gpd.read_parquet(FEATS)


def test_arrival_landings_at_platform_level(f):
    for fid in ("etoile_carnot_rer_proche:2", "etoile_carnot_rer_proche:3", "etoile_wagram_rer_oppose:3",
                "etoile_friedland_rer_proche:3"):
        r = f[f.id == f"poles:charles_de_gaulle_etoile:supp:corridor:doc:{fid}"]
        assert len(r) == 1, fid
        assert r.iloc[0].floor_level != -1.0, f"{fid}: landing at RER A platform level, not at the hall's level -1"


def test_documented_corridors_at_level_of_nodes_with_same_elevation(f):
    # a horizontal documented corridor carries the level of a non-assumed node of the hub located at its height (start or end)
    nds = pd.read_parquet(NODES)
    nds = nds[~nds.assumed.astype(bool) & nds.floor_level.notna()]
    d = f[f.id.str.contains(":supp:corridor:doc:") & f.floor_level.notna()]
    seen = 0
    for r in d.itertuples():
        hub = r.id.split(":")[1]
        z = shapely.get_coordinates(r.geometry, include_z=True)[:, 2].mean()
        same = nds[nds.id.str.startswith(f"poles:{hub}:") & ((nds.z - z).abs() < 0.05)]
        if not len(same):
            continue
        seen += 1
        assert r.floor_level in set(same.floor_level), (r.id, r.floor_level, round(z, 2), sorted(set(same.floor_level)))
    assert seen >= 4


def test_levels_ordered_across_hubs(f):
    assert checks.floor_levels_ordered(f) == []
