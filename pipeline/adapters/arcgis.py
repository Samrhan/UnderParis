"""ArcGIS REST layers (MapServer / FeatureServer): paginated download + GeoParquet.

Each raw page is kept in data/raw/<source_id>/ with its hash.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .download import download

# Project footprint: Paris + inner ring (WGS84)
FOOTPRINT = (2.17, 48.74, 2.57, 48.96)  # lon_min, lat_min, lon_max, lat_max


def info(url_layer: str, source_id: str, display_name: str) -> dict:
    p = download(url_layer, source_id, f"{display_name}.info.json", params={"f": "json"})
    return json.loads(p.read_text())


def pages(url_layer: str, source_id: str, display_name: str, *, footprint=None, where="1=1", step: int | None = None) -> list[Path]:
    meta = info(url_layer, source_id, display_name)
    step = step or min(int(meta.get("maxRecordCount", 1000)), 2000)
    oid = next((f["name"] for f in meta.get("fields", []) if f["type"] == "esriFieldTypeOID"), "OBJECTID")
    base = {"where": where, "outFields": "*", "f": "geojson", "outSR": 4326,
            "orderByFields": oid, "resultRecordCount": step}
    if footprint:
        base.update(geometry=",".join(map(str, footprint)), geometryType="esriGeometryEnvelope",
                    inSR=4326, spatialRel="esriSpatialRelIntersects")
    res, offset = [], 0
    while True:
        p = download(url_layer + "/query", source_id, f"{display_name}.{offset:07d}.geojson",
                        params={**base, "resultOffset": offset}, delay=1.0)
        res.append(p)
        d = json.loads(p.read_text())
        if "error" in d:
            raise RuntimeError(f"{display_name}: {d['error']}")
        n = len(d.get("features", []))
        exceeds = d.get("exceededTransferLimit") or d.get("properties", {}).get("exceededTransferLimit")
        if n == 0 or (n < step and not exceeds):
            break
        offset += n
    return res


def read(files: list[Path]) -> gpd.GeoDataFrame:
    """Assembles the GeoJSON pages (WGS84) and reprojects to Lambert-93."""
    pieces = []
    for f in files:
        d = json.loads(f.read_text())
        if d.get("features"):
            pieces.append(gpd.GeoDataFrame.from_features(d["features"], crs=4326))
    if not pieces:
        return gpd.GeoDataFrame(geometry=[], crs=2154)
    g = pd.concat(pieces, ignore_index=True)
    return gpd.GeoDataFrame(g, geometry="geometry", crs=4326).to_crs(2154)
