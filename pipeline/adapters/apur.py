"""Apur open data (ArcGIS REST, carto2.apur.org, ODbL).

Usage: uv run python -m pipeline.adapters.apur
Outputs (GeoParquet EPSG:2154):
  data/interim/apur/stations.parquet, lignes.parquet, voies_ferrees.parquet,
  type_reseau_eau.parquet, infra_transports.parquet
  data/interim/roads/spans.parquet (Paris intra-muros, TRONCON_VOIE_PARIS)
"""
from __future__ import annotations

from . import arcgis
from .download import INTERIM

BASE = "https://carto2.apur.org/apur/rest/services/OPENDATA/"
SID = "apur"
# local name -> (service/layer, filter on the project footprint, output)
LAYERS = {
    "STATION_TRANSPORT": ("STATION_TRANSPORT/MapServer/0", False, "apur/stations.parquet"),
    "LIGNE_TRANSPORT": ("LIGNE_TRANSPORT/MapServer/0", False, "apur/lines.parquet"),
    "VOIE_FERREE": ("VOIE_FERREE/MapServer/0", True, "apur/railway_tracks.parquet"),
    "TRONCON_VOIE_PARIS": ("TRONCON_VOIE_PARIS/MapServer/0", False, "roads/spans.parquet"),
    "TYPE_RESEAU_EAU": ("TYPE_RESEAU_EAU/MapServer/0", False, "apur/type_network_water.parquet"),
    "PONCTUEL_INFRA_TRANSPORTS": ("EQUIPEMENT_PONCTUEL/MapServer/11", True, "apur/infra_transports.parquet"),
}


def main(names=None):
    for display_name, (path, bound, exit) in LAYERS.items():
        if names and display_name not in names:
            continue
        files = arcgis.pages(BASE + path, SID, display_name, footprint=arcgis.FOOTPRINT if bound else None)
        g = arcgis.read(files)
        g.columns = [c.lower() if c != "geometry" else c for c in g.columns]
        for c in g.columns:  # ArcGIS dates in milliseconds: left as they are
            if g[c].dtype == object and c != "geometry":
                g[c] = g[c].astype("string")
        out = INTERIM / exit
        out.parent.mkdir(parents=True, exist_ok=True)
        g.to_parquet(out)
        print(f"{display_name}: {len(g)} objects, {len(files)} page(s) -> {out}")
        print("   colonnes:", list(g.columns))


if __name__ == "__main__":
    import sys

    main(sys.argv[1:] or None)
