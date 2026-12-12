"""Approximate secondary layers: extruded quarry zones and assumed sewers along streets.

Nothing here is a measurement. The quarry zones are regulatory sectors of the PLU (where quarries
may exist), extruded to a typical depth. The sewers are assumed under the centreline of every street in Paris,
for lack of an open route: `assumed` = true, method « heuristique ».
Outputs: data/interim/parts/{features,z}_secondaires.parquet
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

from pipeline import schema
from pipeline.adapters.terrain import altitude
from pipeline.gauges import G, S, rule

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "data/interim/parts"
CELL = 125.0


def quarries():
    z = gpd.read_parquet(ROOT / "data/interim/quarries/zones.parquet")
    feats, zrows = [], []
    for r in z.itertuples():
        gypse = r.type_zone == "gypse_anteludien"
        depth = G("carrieres_gypse_profondeur_type" if gypse else "carrieres_calcaire_profondeur_type")
        sig = S("carrieres_gypse_profondeur_type" if gypse else "carrieres_calcaire_profondeur_type")
        top = G("carrieres_gypse_hauteur_vides" if gypse else "carrieres_calcaire_galerie_hauteur")
        rg = rule("carrieres_gypse_profondeur_type" if gypse else "carrieres_calcaire_profondeur_type")
        x0, y0, x1, y1 = r.geometry.bounds
        xs = np.arange(np.floor(x0 / CELL) * CELL, x1, CELL)
        ys = np.arange(np.floor(y0 / CELL) * CELL, y1, CELL)
        cells = [shapely.box(x, y, x + CELL, y + CELL) for x in xs for y in ys]
        shapely.prepare(r.geometry)
        for k, c in enumerate(cells):
            if not r.geometry.intersects(c):
                continue
            g = r.geometry.intersection(c)
            if g.is_empty or g.area < 400:
                continue
            for j, poly in enumerate(g.geoms if g.geom_type == "MultiPolygon" else [g]):
                if poly.geom_type != "Polygon" or poly.area < 400:
                    continue
                pt = poly.representative_point()
                xyc = shapely.get_coordinates(poly)
                ground = altitude(np.append(xyc[:, 0], pt.x), np.append(xyc[:, 1], pt.y))
                if not np.isfinite(ground).any():
                    continue
                roof = float(np.nanmin(ground) - depth)        # below the lowest ground point of the cell
                fid = f"carrieres:{r.gid}:{k}:{j}"
                feats.append({"id": fid, "layer": "quarries", "type": "zone", "geometry": shapely.force_3d(poly, roof - top),
                              "width": None, "height": top, "floor_level": None, "station": None, "line": None, "ref_track": None,
                              "entity": None, "source_id": r.source_id, "assumed": True, "elevated": False,
                              "method": "heuristic", "sigma": sig, "category": "underground", "service": None,
                              "display_name": ("Antéludien gypsum zone (PLU sector)" if gypse
                                      else "Former quarries zone (PLU sector)")})
                zrows.append((fid, -1, roof - top, "heuristic", sig, None, r.source_id,
                              f"extruded regulatory sector: floor at the typical depth below ground ({rg}), height {top} m; "
                              "the footprint is that of the risk, not of the voids"))
    return feats, zrows


def sewers():
    t = gpd.read_parquet(ROOT / "data/interim/roads/spans.parquet")
    t = t[(t.c_niveau == 0) & (t.geometry.length > 5)]
    depth, sig = G("egouts_elementaire_profondeur_radier"), S("egouts_elementaire_profondeur_radier")
    larg, top = G("egouts_elementaire_largeur"), G("egouts_elementaire_hauteur")
    rg = rule("egouts_elementaire_profondeur_radier")
    feats, zrows = [], []
    geoms = t.geometry.segmentize(40.0)
    for r, g in zip(t.itertuples(), geoms):
        xy = shapely.get_coordinates(g)
        ground = altitude(xy[:, 0], xy[:, 1])
        if not np.isfinite(ground).all():
            continue
        zz = ground - depth
        fid = f"egouts:{r.n_sq_tv}"
        feats.append({"id": fid, "layer": "sewers", "type": "tunnel", "geometry": shapely.LineString(np.column_stack([xy, zz])),
                      "width": larg, "height": top, "floor_level": None, "station": None, "line": None, "ref_track": None,
                      "entity": None, "source_id": "paris_troncon_voie", "assumed": True, "elevated": False,
                      "method": "heuristic", "sigma": float(np.hypot(sig, 0.5)), "category": "underground", "service": None,
                      "display_name": "Assumed basic sewer under the street centreline"})
        zrows.append((fid, -1, float(zz.mean()), "heuristic", float(np.hypot(sig, 0.5)), None, "paris_troncon_voie",
                      f"sewer assumed under the street centreline, invert at the typical depth below ground ({rg}); no public route"))
    return feats, zrows


def build():
    PARTS.mkdir(parents=True, exist_ok=True)
    fc, zc = quarries()
    fe, ze = sewers()
    f = gpd.GeoDataFrame(fc + fe, geometry="geometry", crs=schema.EPSG)
    f.to_parquet(PARTS / "features_secondary.parquet")
    pd.DataFrame(zc + ze, columns=schema.Z_COLS).to_parquet(PARTS / "z_secondary.parquet")
    print(f"quarries: {len(fc)} cells ({sum(x['geometry'].area for x in fc) / 1e6:.1f} km²); "
          f"assumed sewers: {len(fe)} sections ({sum(x['geometry'].length for x in fe) / 1000:.0f} km)")


if __name__ == "__main__":
    build()
