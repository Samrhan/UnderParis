"""Join of the station reference (Apur + Wikidata, D-006) with the OSM stations.

Since the IDFM reference is inaccessible (D-005), the substitute reference takes its role.
Order of the matching: common Wikidata identifier, then normalised name within 400 m, then nearest
station of the same mode within 150 m. Output: data/interim/station_join.parquet, one row per
reference station located in the footprint; empty `osm_id` = not matched.
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from pipeline.inference.rail_graph import norm

ROOT = Path(__file__).resolve().parents[2]


def join():
    ref = gpd.read_parquet(ROOT / "data/interim/reference_substitute/stations.parquet")
    ref = ref[ref.in_footprint].reset_index(drop=True)
    osm = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    osm = osm.groupby(["station_id", "mode"], as_index=False).agg(
        display_name=("display_name", "first"), osm_type=("osm_type", "first"), osm_id=("osm_id", "first"), x=("x", "mean"), y=("y", "mean"),
        wikidata=("wikidata", "first"), lines=("line", lambda s: ";".join(sorted(set(s)))))
    tree = cKDTree(osm[["x", "y"]].values)
    by_qid = {q: k for k, q in enumerate(osm.wikidata) if isinstance(q, str)}
    lines = []
    for r in ref.itertuples():
        k, meth = None, None
        if isinstance(r.qid, str) and r.qid in by_qid:
            k, meth = by_qid[r.qid], "wikidata"
        if k is None:
            d, ks = tree.query([r.geometry.x, r.geometry.y], k=8, distance_upper_bound=400.0)
            cand = [(dd, kk) for dd, kk in zip(d, ks) if np.isfinite(dd)]
            names = {norm(r.display_name)} | ({norm(r.name_wikidata)} if isinstance(r.name_wikidata, str) else set())
            for dd, kk in cand:
                if osm.station_id[kk] in names:
                    k, meth = kk, "display_name"
                    break
            if k is None:
                for dd, kk in cand:
                    if dd <= 150 and osm["mode"][kk] == r.mode:
                        k, meth = kk, "proximity"
                        break
        o = osm.iloc[k] if k is not None else None
        lines.append({
            "ref_id": int(r.id_apur), "display_name": r.display_name, "mode": r.mode, "lines_ref": r.lines, "qid": r.qid,
            "x": r.geometry.x, "y": r.geometry.y,
            "osm_id": None if o is None else f"{o.osm_type}/{o.osm_id}", "station_id": None if o is None else o.station_id,
            "name_osm": None if o is None else o.display_name, "lines_osm": None if o is None else o.lines,
            "distance_m": None if o is None else float(np.hypot(o.x - r.geometry.x, o.y - r.geometry.y)),
            "pairing": meth, "source_id": r.source_id})
    j = pd.DataFrame(lines)
    j.to_parquet(ROOT / "data/interim/station_join.parquet")
    non = j[j.osm_id.isna()]
    osm_non = osm[~osm.station_id.isin(j.station_id.dropna())]
    txt = ["# Station join (substitute reference ↔ OSM)", "",
           "Produced by `uv run python -m pipeline.inference.station_join`. The IDFM reference is inaccessible (D-005);",
           "the Apur + Wikidata reference replaces it (D-006).", "",
           f"- Reference stations in the footprint: {len(j)}; matched: {j.osm_id.notna().sum()} ({j.osm_id.notna().mean():.1%}).",
           f"- By method: {j.pairing.value_counts().to_dict()}.",
           f"- Median distance {j.distance_m.median():.0f} m; beyond 200 m: {(j.distance_m > 200).sum()}.",
           f"- OSM stations without a reference station: {len(osm_non)}.", "", "## Not matched (reference)", ""]
    txt += [f"- {r.display_name} ({r.mode}, lignes {r.lines_ref})" for r in non.itertuples()]
    txt += ["", "## OSM stations absent from the reference", ""] + [f"- {r.display_name} ({r.lines})" for r in osm_non.itertuples()]
    (ROOT / "reports/station_join.md").write_text("\n".join(txt) + "\n")
    print("\n".join(txt[4:9]))
    print("not matched:", non.display_name.tolist()[:40])


if __name__ == "__main__":
    join()
