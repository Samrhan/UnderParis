"""Tracks of the same line in the same station: same altitude, unless a written arrangement says otherwise.

`groups_station` (altitudes) sorts the nodes of the platform zone of a station x line by OSM `layer`, for
two-level stations. But OSM often gives two `layer` values to the two directions of the same line without there being two
levels (the whole of line 11: Goncourt -3 and -4); and the station support is placed on a single node, `k0`. The
track that does not carry `k0` came out free, up to 6 m from the other (Rambuteau).

Remedy: each group of main tracks (excluding groups of service tracks only) is tied to the group of `k0`, to within
SIGMA_TIE (term « voies_meme_ligne »), with or without a support. The tie is a model rule, not a support:
cross-validation removes the support of a station, not its tie. Stations for which a text says the tracks of the same
line are stacked or at different levels are listed in TRACKS_SUPERPOSED, with their facts: they are
not tied. An offset in plan (Liège, République, Brochant) is not an exception.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SIGMA_TIE = 0.05     # m: two directions of the same line in a station (strong penalty, not an exact equality)
THRESHOLD_CHECK = 0.5  # m: maximum spread allowed between tied tracks in a solution

# Versioned table: tracks of the same line actually at different levels in the station (verifiable text).
TRACKS_SUPERPOSED: dict[str, dict] = {
    "nanterre_prefecture|RER A": {
        "station_id": "nanterre_prefecture", "line": "RER A",
        "facts": ["data/interim/depth-hunter/rer_faits.jsonl:chasseur_rer_f21",
                  "data/interim/depth-hunter/rer_faits.jsonl:chasseur_rer_f22"],
        "rationale": "Wikipédia: tracks 2 and 2C at level -2, tracks 1 and 1C at level -3 (the two directions stacked); "
                 "OSM: layer -2 and -3.",
    },
    "la_motte_picquet_grenelle|M8": {
        "station_id": "la_motte_picquet_grenelle", "line": "M8",
        "facts": ["data/interim/depth-hunter/v4_m08_m10_faits.jsonl:v4_f021",
                  "data/interim/depth-hunter/v4_m08_m10_faits.jsonl:v4_f022",
                  "data/interim/documentalist/deux_lignes_c_equipements_faits.jsonl:dlc_eq_019",
                  "data/interim/documentalist/campagne_m6_faits.jsonl:m6_035"],
        "rationale": "M8 platform towards Balard on the lower level, under the M10 track towards Boulogne; platform towards Créteil "
                 "above. In the current graph a single M8 track is at a platform (a single group): no effect "
                 "today, keeps the station out of the tie if OSM draws the two levels there.",
    },
}


def main_nodes(seg, n):
    """True for a node touched by at least one segment that is not a service track (nor a crossover)."""
    sv = seg["service"] if "service" in seg else pd.Series([None] * len(seg))
    princ_seg = ~sv.fillna("").astype(str).str.len().gt(0).to_numpy()
    out = np.zeros(n, bool)
    out[seg.i.values[princ_seg]] = True
    out[seg.j.values[princ_seg]] = True
    return out


def links(stl, idx, lay_node, cl, main, table=None):
    """One row per group to tie: (station_id, line, k0, k, n_groups). `k`: first main node of the group;
    `k0`: first node of the station (the one with the support). Stations of `table` (TRACKS_SUPERPOSED) excluded."""
    from pipeline.inference.altitudes import groups_station
    table = TRACKS_SUPERPOSED if table is None else table
    rows = []
    for r in stl.itertuples():
        if len(r.nodes) == 0 or f"{r.station_id}|{r.line}" in table:
            continue
        grs = groups_station(r, idx, lay_node, cl)
        if len(grs) < 2:
            continue
        k0 = int(idx[r.nodes[0]])
        other = [g for g in grs if k0 not in set(g.tolist())]
        for g in other:
            p = g[main[g]]
            if len(p):
                rows.append({"station_id": r.station_id, "line": r.line, "k0": k0, "k": int(p[0]),
                             "n_groups": len(grs)})
    return pd.DataFrame(rows, columns=["station_id", "line", "k0", "k", "n_groups"])


def deviations_solution(z, stl, idx, main, table=None):
    """Altitude spread of the main nodes of each station x line in a solution `z` (indexed like the nodes)."""
    table = TRACKS_SUPERPOSED if table is None else table
    rows = []
    for r in stl.itertuples():
        if len(r.nodes) == 0:
            continue
        ks = idx.loc[list(r.nodes)].to_numpy()
        ks = ks[main[ks]]
        v = z[ks] if len(ks) else np.array([np.nan])
        v = v[np.isfinite(v)]
        rows.append({"station_id": r.station_id, "line": r.line,
                     "extent": float(np.ptp(v)) if len(v) else np.nan,
                     "exception": f"{r.station_id}|{r.line}" in table})
    return pd.DataFrame(rows)


def text_report(li, active=True, table=None):
    """Line of the fit report: tied stations and written exceptions."""
    table = TRACKS_SUPERPOSED if table is None else table
    exc = "; ".join(f"{e['station_id']} {e['line']} ({', '.join(f.rsplit(':', 1)[1] for f in e['facts'])})"
                    for e in table.values())
    if not active:
        return ("- Tracks of the same line in a station: tie disabled (--no-link); "
                f"{li[['station_id', 'line']].drop_duplicates().shape[0]} station x line pairs would have been tied.\n")
    n = li[["station_id", "line"]].drop_duplicates().shape[0]
    return (f"- Tracks of the same line in a station, at different OSM `layer` values, tied to the same altitude "
            f"(± {SIGMA_TIE:g} m, with or without a support): {n} station x line pairs, {len(li)} ties. "
            f"Written exceptions (stacked tracks, not tied): {exc}.\n")
