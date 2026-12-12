"""Plausibility checks of the terrain (data/interim/terrain/dem.tif).

The ranges come from public reference points, independent of the DEM:
- normal retained level of the Seine in Paris (Suresnes reach): about 26,7 m NGF;
- top of the butte Montmartre: 130,5 m (cimetière du Calvaire, next to Saint-Pierre);
- high point of Belleville: 128,5 m, at 40 rue du Télégraphe;
- parvis de Notre-Dame: about 35 m.
The addresses were placed with the Géoplateforme geocoder (BAN).
"""
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from pipeline.adapters import terrain
from tests.conftest import need


@pytest.fixture(scope="module")
def dem():
    return need(terrain.DEM)


def z(lat, lon):
    return float(terrain.altitude_lonlat(lon, lat))


# ---------------------------------------------------------------- the file
def test_file_compliant(dem):
    with rasterio.open(dem) as ds:
        assert ds.crs.to_epsg() == 2154
        assert ds.count == 1 and ds.dtypes[0] == "float32"
        assert ds.res[0] == ds.res[1] and ds.res[0] <= 25
        g = ds.bounds
    x0, y0, x1, y1 = terrain.footprint_l93()
    assert g.left <= x0 and g.bottom <= y0 and g.right >= x1 and g.top >= y1


def test_geographic_footprint_covered(dem):
    lon0, lat0, lon1, lat1 = terrain.FOOTPRINT_GEO
    lon, lat = np.meshgrid(np.linspace(lon0, lon1, 41), np.linspace(lat0, lat1, 23))
    alt = terrain.altitude_lonlat(lon, lat)
    assert alt.shape == lon.shape
    assert np.isfinite(alt).all()


def test_no_aberrant_value(dem):
    with rasterio.open(dem) as ds:
        a = ds.read(1)
    finished = np.isfinite(a)
    assert finished.mean() > 0.999, "holes in the footprint"
    assert (a[finished] != terrain.NODATA_IGN).all()
    # Île-de-France: from the downstream Seine (around 20 m) to the south-west plateaus (around 180 m).
    assert 10 < a[finished].min() < 30
    assert 150 < a[finished].max() < 200


def test_no_nan_in_paris(dem):
    xa, ya, xb, yb = terrain.box_l93(terrain.PARIS_BBOX_GEO)
    x, y = np.meshgrid(np.arange(xa, xb, 20.0), np.arange(ya, yb, 20.0))
    alt = terrain.altitude(x, y)
    assert not np.isnan(alt).any()
    assert 20 < alt.min() and alt.max() < 135  # Paris: 26 m (Seine) to 130,5 m (Montmartre)


# ---------------------------------------------------------------- the reference points
def test_seine_at_pont_neuf(dem):
    # Middle of the main arm, under the bridge. The DEM gives the water surface (bridges open).
    # The brief said 27 to 35 m; the normal retained level is 26,7 m, hence the lower bound at 26.
    alt = z(48.8580, 2.3418)
    assert 26.0 <= alt <= 35.0
    assert alt == pytest.approx(26.7, abs=0.5)


def test_seine_descends_downstream(dem):
    # Water surface (DEM minimum within 200 m of the bridge), from upstream to downstream:
    # Bercy, Sully, pont Neuf, Concorde, Mirabeau. A single reach: less than one metre of deviation.
    bridges = [(48.8383, 2.3745), (48.8500, 2.3585), (48.8571, 2.3413), (48.8634, 2.3195),
             (48.8465, 2.2757)]
    dx, dy = np.meshgrid(np.arange(-200, 201, 10.0), np.arange(-200, 201, 10.0))
    water = []
    for lat, lon in bridges:
        x, y = terrain._TO_L93.transform(lon, lat)
        water.append(float(terrain.altitude(x + dx, y + dy).min()))
    assert all(26.0 <= e <= 27.5 for e in water), water
    assert all(a >= b - 0.05 for a, b in zip(water, water[1:])), water


def test_butte_montmartre(dem):
    # Top of the butte: parvis of Saint-Pierre de Montmartre, 2 rue du Mont-Cenis (130,5 m).
    assert 125.0 <= z(48.886708, 2.341507) <= 131.0
    # Highest point of the DEM within 150 m of the Sacré-Cœur.
    x, y = terrain._TO_L93.transform(2.3431, 48.8867)
    dx, dy = np.meshgrid(np.arange(-150, 151, 5.0), np.arange(-150, 151, 5.0))
    assert 129.0 <= np.nanmax(terrain.altitude(x + dx, y + dy)) <= 131.0


def test_sacre_coeur_at_the_brief_point(dem):
    # At the point 48,8867 N 2,3431 E, the brief expected 125 to 131 m. The DEM gives 119 m there:
    # it is the ground at the foot of the basilica (it is built on a base, below the
    # summit located 100 m to the west). The IGN altimetry API returns the same value.
    assert 116.0 <= z(48.8867, 2.3431) <= 125.0


def test_belleville_rue_du_telegraphe(dem):
    # 40 rue du Télégraphe (cimetière de Belleville), high point of eastern Paris: 128,5 m.
    assert 125.0 <= z(48.874437, 2.399272) <= 129.0


def test_parvis_notre_dame(dem):
    assert 33.0 <= z(48.8534, 2.3488) <= 37.0


def test_announced_accuracy(dem):
    need(terrain.DEM_SOURCE)
    x, y = terrain._TO_L93.transform([2.3470, 2.3431], [48.8584, 48.8867])
    assert (terrain.code_source(x, y) == 1).all()          # LiDAR in central Paris
    assert np.allclose(terrain.emq_announced(x, y), 0.3)
    assert np.isnan(terrain.emq_announced(0.0, 0.0))        # outside the footprint


def test_agreement_with_the_altimetry_api(dem):
    # 200 points drawn at random in the footprint, requested from the IGN altimetry API
    # (same product, point value at a 1 m step). The raw data are not versioned.
    check = terrain.RAW / terrain.SOURCE_ID / f"controle_api_altimetrie_{terrain.N_CHECK}pts.json"
    if not check.exists():
        pytest.skip("control points missing: rerun pipeline.adapters.terrain")
    deviations = terrain.compare_api(check)
    assert deviations["points_compared"] >= 0.95 * deviations["points"]
    assert abs(deviations["mean_deviation_m"]) < 0.3      # no bias
    assert deviations["deviation_median_abs_m"] < 0.5
    assert deviations["part_under_1m"] > 0.8            # the rest: embankments, quays, cuttings


# ---------------------------------------------------------------- la fonction
def test_vectorised_elevation_and_nan_outside_footprint(dem):
    x0, y0, x1, y1 = terrain.footprint_l93()
    x = np.array([[x0 - 1.0, (x0 + x1) / 2], [x1 + 1.0, np.nan]])
    y = np.full_like(x, (y0 + y1) / 2)
    alt = terrain.altitude(x, y)
    assert alt.shape == (2, 2) and alt.dtype == np.float64
    assert np.isnan(alt[0, 0]) and np.isnan(alt[1, 0]) and np.isnan(alt[1, 1])
    assert np.isfinite(alt[0, 1])
    # numpy broadcasting: a vector of x against a scalar y
    assert terrain.altitude(np.array([x0 + 500.0, x0 + 900.0]), y0 + 500.0).shape == (2,)
    # two scalars give a scalar
    assert np.ndim(terrain.altitude(x0 + 500.0, y0 + 500.0)) == 0
    assert np.isnan(terrain.altitude(x0 + 500.0, y1 + 0.01))


def test_bilinear_interpolation(tmp_path):
    # Synthetic grid: an inclined plane is reproduced exactly between the cell centres.
    step, x0, y1 = 10.0, 1000.0, 2000.0
    col, ln = np.meshgrid(np.arange(6), np.arange(5))
    xc, yc = x0 + (col + 0.5) * step, y1 - (ln + 0.5) * step
    plan = (0.3 * xc - 0.2 * yc + 7.0).astype("float32")
    plan[4, 5] = np.nan  # a cell without data, in the south-east corner
    path = tmp_path / "plan.tif"
    with rasterio.open(path, "w", driver="GTiff", height=5, width=6, count=1, dtype="float32",
                       crs="EPSG:2154", transform=from_origin(x0, y1, step, step),
                       nodata=float("nan")) as ds:
        ds.write(plan, 1)
    x = np.array([1005.0, 1012.5, 1031.0, 1049.9])
    y = np.array([1995.0, 1987.5, 1971.0, 1968.2])
    assert np.allclose(terrain.altitude(x, y, path), 0.3 * x - 0.2 * y + 7.0, atol=1e-3)
    # on a cell centre: the cell's value
    assert terrain.altitude(1025.0, 1975.0, path) == pytest.approx(float(plan[2, 2]), abs=1e-4)
    # border half-cell: value of the edge cell extended
    assert terrain.altitude(1000.0, 2000.0, path) == pytest.approx(float(plan[0, 0]), abs=1e-4)
    # outside the footprint
    assert np.isnan(terrain.altitude(999.9, 1990.0, path))
    assert np.isnan(terrain.altitude(1030.0, 1949.9, path))
    # neighbourhood of a cell without data: NaN, unless its weight is zero
    assert np.isnan(terrain.altitude(1052.0, 1957.0, path))
    assert terrain.altitude(1045.0, 1965.0, path) == pytest.approx(float(plan[3, 4]), abs=1e-4)
