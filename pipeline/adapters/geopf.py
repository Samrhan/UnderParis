"""IGN Géoplateforme (WFS data.geopf.fr, no key, no robots.txt):

- GPU (Géoportail de l'urbanisme), PLU of Paris: area prescriptions
  « Zones d'anciennes carrières souterraines » and « Zones comportant des poches de
  gypse antéludien » -> data/interim/quarries/zones.parquet
- BD TOPO v3, railway track sections within the project footprint (field
  position_par_rapport_au_sol) -> data/interim/ign/railway_tracks.parquet

Usage: uv run python -m pipeline.adapters.geopf [gpu] [bdtopo]
"""
from __future__ import annotations

import json
import sys

import geopandas as gpd
import pandas as pd

from .arcgis import FOOTPRINT
from .download import INTERIM, download

WFS = "https://data.geopf.fr/wfs/ows"
STEP = 5000


def wfs(typename: str, source_id: str, display_name: str, *, cql: str | None = None, bbox=None) -> list:
    """Downloads all pages of a WFS layer (GeoJSON, EPSG:4326)."""
    base = {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "TYPENAMES": typename,
            "outputFormat": "application/json", "count": STEP, "sortBy": "gid" if typename.startswith("wfs_du") else "cleabs"}
    if cql:
        base["CQL_FILTER"] = cql
    if bbox:  # lon_min, lat_min, lon_max, lat_max -> lat,lon order required by urn:EPSG:4326
        base["BBOX"] = f"{bbox[1]},{bbox[0]},{bbox[3]},{bbox[2]},urn:ogc:def:crs:EPSG::4326"
    files, start = [], 0
    while True:
        p = download(WFS, source_id, f"{display_name}.{start:07d}.geojson", params={**base, "startIndex": start}, delay=1.0)
        files.append(p)
        n = len(json.loads(p.read_text()).get("features", []))
        if n < STEP:
            return files
        start += n


def read(files) -> gpd.GeoDataFrame:
    parts = []
    for f in files:
        d = json.loads(f.read_text())
        if d.get("features"):
            parts.append(gpd.GeoDataFrame.from_features(d["features"], crs=4326))
    g = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs=4326)
    return g.to_crs(2154)


def gpu_quarries():
    exits = []
    for key, type_zone in (("carri", "old_quarries"), ("gypse", "gypse_anteludien")):
        fs = wfs("wfs_du:prescription_surf", "gpu_plu_paris", f"prescription_surf_{key}",
                 cql=f"partition='DU_75056' AND libelle ILIKE '%{key}%'")
        g = read(fs)
        g["type_zone"] = type_zone
        exits.append(g)
    g = pd.concat(exits, ignore_index=True)
    g = g[["gid", "type_zone", "libelle", "typepsc", "stypepsc", "idurba", "datvalid", "gpu_timestamp", "geometry"]]
    g["source_id"] = "gpu_plu_paris"
    g["surface_m2"] = g.geometry.area.round(1)
    out = INTERIM / "quarries" / "zones.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.to_parquet(out)
    print(f"carrieres/zones.parquet: {len(g)} objects")
    print(g.groupby(["type_zone", "libelle"]).agg(n=("gid", "size"), km2=("surface_m2", lambda s: round(s.sum() / 1e6, 2))))


def bdtopo_railway_tracks():
    fs = wfs("BDTOPO_V3:troncon_de_voie_ferree", "ign_bdtopo", "troncon_de_voie_ferree", bbox=FOOTPRINT)
    g = read(fs)
    keep = ["cleabs", "nature", "position_par_rapport_au_sol", "etat_de_l_objet", "electrifie", "width",
              "nombre_de_voies", "usage", "vitesse_maximale", "cpx_toponyme", "date_modification",
              "precision_planimetrique", "precision_altimetrique", "geometry"]
    g = g[[c for c in keep if c in g.columns]]
    g["source_id"] = "ign_bdtopo"
    out = INTERIM / "ign" / "railway_tracks.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.to_parquet(out)
    print(f"ign/voies_ferrees.parquet: {len(g)} objects")
    print(g.groupby(["nature", "position_par_rapport_au_sol"]).size())


if __name__ == "__main__":
    what = sys.argv[1:] or ["gpu", "bdtopo"]
    if "gpu" in what:
        gpu_quarries()
    if "bdtopo" in what:
        bdtopo_railway_tracks()
