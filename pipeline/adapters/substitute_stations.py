"""Substitute station reference (metro + RER), for lack of access to the IDFM reference.

Base: Apur STATION_TRANSPORT (one row per station and per mode, with its lines).
Enrichment: Wikidata (QID, OSM node P11693, UIC code P722, Wikipedia titles), by
proximity (< 400 m, same mode), preferring the same normalised name.
This is NOT the IDFM reference: no ZdA / ZdC / ref:FR:STIF identifier.

Usage: uv run python -m pipeline.adapters.substitute_stations
Output: data/interim/reference_substitute/stations.parquet (GeoParquet EPSG:2154)
"""
from __future__ import annotations

import re
import unicodedata

import geopandas as gpd
from shapely.geometry import box

from .arcgis import FOOTPRINT
from .download import INTERIM

RADIUS = 400.0


def norm(x) -> str:
    x = unicodedata.normalize("NFD", str(x)).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"\(.*?\)", "", x)
    x = re.sub(r"[^a-z0-9]+", " ", x)
    return " ".join(x.split())


def main():
    a = gpd.read_parquet(INTERIM / "apur" / "stations.parquet")
    a = a[a.c_nature.isin(["MET", "RER"])].copy()
    a["mode"] = a.c_nature.map({"MET": "metro", "RER": "rer"})
    a["geometry"] = a.geometry.centroid
    a["k"] = a.l_station.map(norm)
    w = gpd.read_parquet(INTERIM / "wikidata" / "stations.parquet")
    w = w[w.is_station].copy()
    w["k"] = w.caption_fr.map(norm)
    exits = []
    for mode in ("metro", "rer"):
        aa = a[a["mode"] == mode]
        ww = w[w[mode]][["qid", "caption_fr", "k", "p11693", "p722", "frwiki", "enwiki", "date_opening", "geometry"]]
        j = gpd.sjoin_nearest(aa, ww, how="left", max_distance=RADIUS, distance_col="distance_m")
        # all candidates within the radius, to prefer the one with the same name
        buffer = aa[["n_sq_stc", "k", "geometry"]].copy()
        buffer["geometry"] = buffer.geometry.buffer(RADIUS)
        c = gpd.sjoin(buffer, ww[["qid", "k", "geometry"]], predicate="intersects", how="inner")
        same = c[c.k_left == c.k_right].drop_duplicates("n_sq_stc").set_index("n_sq_stc")["qid"]
        j = j.sort_values("distance_m").drop_duplicates("n_sq_stc")
        j["same_qid_name"] = j.n_sq_stc.map(same)
        choice = j.same_qid_name.fillna(j.qid)
        ref = ww.set_index("qid")
        pts = aa.set_index("n_sq_stc").geometry
        res = aa[["n_sq_stc", "l_station_min", "mode", "c_numligne", "c_corresp", "geometry"]].copy()
        res["qid"] = res.n_sq_stc.map(dict(zip(j.n_sq_stc, choice)))
        for col in ("caption_fr", "p11693", "p722", "frwiki", "enwiki", "date_opening"):
            res[col] = res.qid.map(ref[col].to_dict())
        geo = ref.geometry.to_dict()
        res["distance_m"] = [round(pts[i].distance(geo[q]), 1) if q in geo else None for i, q in zip(res.n_sq_stc, res.qid)]
        res["same_name"] = [norm(n) == norm(l) if isinstance(l, str) else False for n, l in zip(res.l_station_min, res.caption_fr)]
        exits.append(res)
    import pandas as pd

    g = gpd.GeoDataFrame(pd.concat(exits, ignore_index=True), geometry="geometry", crs=2154)
    g = g.rename(columns={"n_sq_stc": "id_apur", "l_station_min": "display_name", "c_numligne": "lines", "c_corresp": "connection",
                          "caption_fr": "name_wikidata", "p11693": "osm_nodes", "p722": "uic"})
    emp = gpd.GeoSeries([box(*FOOTPRINT)], crs=4326).to_crs(2154).iloc[0]
    g["in_footprint"] = g.intersects(emp)
    g["source_id"] = "apur_station_transport+wikidata_qlever"
    out = INTERIM / "reference_substitute" / "stations.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.to_parquet(out)
    for mode, d in g.groupby("mode"):
        e = d[d.in_footprint]
        print(f"{mode}: {len(d)} stations ({len(e)} in the footprint); QID {int(d.qid.notna().sum())}; same name {int(d.same_name.sum())}; "
              f"OSM node {int(d.osm_nodes.notna().sum())}; UIC {int(d.uic.notna().sum())}; footprint: QID {int(e.qid.notna().sum())}, "
              f"OSM node {int(e.osm_nodes.notna().sum())}, UIC {int(e.uic.notna().sum())}")
    return g


if __name__ == "__main__":
    main()
