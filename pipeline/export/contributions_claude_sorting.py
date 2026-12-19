"""Sorting of the retained facts from the contributions read by Claude (API) (third batch, D-031) for the hub interiors.

    uv run python -m pipeline.export.contributions_claude_sorting

Inputs: data/interim/document-reader/apports_claude_retenus.jsonl (78 new facts, absent from the Antigravity batch, all
checked by the Verifier), the hub tables, data/interim/hubs/hubs.json, data/canonical/features.parquet (tracks).
Output: data/interim/interior-modeler/contributions_claude_sorting.json: for each fact, the station, the hub, the entries that
cite it (« integrated ») or the reason. Châtelet-Les Halles: the written track order is compared with that of the model tracks
(the pilot is not modified). Nothing on the rail: the definitions and the typical cross-section are listed (`rail`), never integrated.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely

from pipeline.export import contributions_agy_sorting as T
from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/interior-modeler/contributions_claude_sorting.json"
WRITTEN_ORDER_CLH = ["1A", "1B", "3", "Z", "4", "2B", "2A"]      # cl_ap_0055 (Commons diagram, licence to be checked)

# Facts useful for the rail or the gauge (Verifier's report): listed, never integrated
RAIL_CLAUDE = {
    "typical cross-section of RER C left bank (gauge; CASTOR operation)": {"cl_ap_0123", "cl_ap_0124", "cl_ap_0125", "cl_ap_0126"},
    "definitions of the street-platform categories of the booklets (thresholds 6 and 7.5 m already used)":
        {"cl_ap_0234", "cl_ap_0235", "cl_ap_0236", "cl_ap_0273", "cl_ap_0338", "cl_ap_0339", "cl_ap_0340"},
}
RAIL_OF = {i: g for g, ids in RAIL_CLAUDE.items() for i in ids}
RATIONALES = {
    "cl_ap_0103": "Pyramides: hub not exported (OSM does not describe the interior there); 4 named levels (ticket hall, "
                  "interchange, intermediate landing, platform) without a written order",
    "cl_ap_0054": "Châtelet-Les Halles: pilot, pilot table not modified; 4 platforms written, the model has 4 (consistent)",
    "cl_ap_0120": "Nation: RER A station under a vault; general layout, no object of the hub carries the vault (platforms and tracks "
                  "are those of the rail model)",
    "cl_ap_0131": "Val de Fontenay: south platform towards Paris; the platforms are those of the rail model, not objects of the hub",
    "cl_ap_0132": "Val de Fontenay: ticket hall from a schematic plan, without written position or level",
    "cl_ap_0153": "Château-Landon tunnel: existence only, from Magenta to Château-Landon (two hubs); no named OSM object",
    "cl_ap_0002": "M13 - M14 interchange at Porte de Clichy: M13 and M14 already in the same component of the hub graph, nothing to add",
    "cl_ap_0004": "M13 - M14 interchange at Mairie de Saint-Ouen: M13 and M14 already in the same component of the hub graph, nothing to add",
    "cl_ap_0074": "M13 - M14 interchange at Mairie de Saint-Ouen: M13 and M14 already in the same component of the hub graph, nothing to add",
    "cl_ap_0005": "Pont Cardinet interchange (M14 - Transilien): read on a line plan, without a walkway",
    "cl_ap_0326": "Porte des Lilas: hub not exported; lift without written levels or position",
    "cl_ap_0204": None,
}


def order_tracks_chatelet():
    """Order of the RER tracks of Châtelet-Les Halles in the model, on a transverse line in the middle of the platforms, compared with
    the written order (cl_ap_0055). Reads the model, nothing is modified."""
    c = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    v = c[(c.station == "chatelet_les_halles") & (c["type"] == "track") & (c.layer == "rer")]
    q = c[(c.station == "chatelet_les_halles") & (c["type"] == "platform") & (c.layer == "rer")]
    Q = shapely.union_all([shapely.force_2d(g) for g in q.geometry])
    rr = shapely.get_coordinates(shapely.minimum_rotated_rectangle(Q))
    c1, c2 = rr[1] - rr[0], rr[2] - rr[1]
    u = c1 if np.hypot(*c1) >= np.hypot(*c2) else c2
    u = u / np.hypot(*u)
    n = np.array([-u[1], u[0]])
    c0 = np.asarray(Q.centroid.coords[0])
    trans = shapely.LineString([tuple(c0 - 200 * n), tuple(c0 + 200 * n)])
    hits = sorted({(round(float((pt - c0) @ n), 1), r.ref_track) for r in v.itertuples()
                   for pt in shapely.get_coordinates(shapely.force_2d(r.geometry).intersection(trans))})
    model = [h[1] for h in hits]
    verdict = ("agrees" if model == WRITTEN_ORDER_CLH else
               "agrees (read the other way)" if model == WRITTEN_ORDER_CLH[::-1] else "differs")
    return {"written": WRITTEN_ORDER_CLH, "model": model, "abscissas_m": [h[0] for h in hits], "platforms_model": len(q),
            "verdict": verdict}


def facts():
    return [json.loads(l) for l in P.CONTRIBUTIONS_CLAUDE.read_text().splitlines() if l.strip()]


def rationale(f, hub, clh):
    if f["id"] == "cl_ap_0055":
        return (f"Châtelet-Les Halles: pilot, pilot table not modified; written order {' '.join(clh['written'])}, "
                f"model {' '.join(clh['model'])}: {clh['verdict']} (Commons diagram: licence to be checked, reading of a drawing)")
    if RATIONALES.get(f["id"]):
        return RATIONALES[f["id"]]
    if f["id"] in RAIL_OF:
        return f"nothing on the rail: listed in the report, not integrated; group: {RAIL_OF[f['id']]}"
    if f["state"] != "existing":
        return f"{f['state']}: a project, a variant or a former state is not the existing state"
    return T.rationale(dict(f, id="-"), hub)


def sort(write=True):
    hubs = json.loads(P.OUTPUT_HUBS.read_text())["hubs"]
    hub_of = {s: p["id"] for p in hubs for s in p["station_ids"]}
    cit = T.quotes()
    clh = order_tracks_chatelet()
    out = []
    for f in facts():
        st = f.get("station_id") or T.ATTACHMENTS.get(f.get("station"))
        hub = hub_of.get(st)
        e = {"id": f["id"], "status": f["status"], "type": f["type"], "state": f["state"], "written_station": f.get("station"),
             "station_id": f.get("station_id"), "kept_station": st, "hub": hub, "cited_by": sorted(cit.get(f["id"], [])),
             "rail": f["id"] in RAIL_OF}
        e["decision"] = "integrated" if e["cited_by"] else "not integrated"
        e["rationale"] = None if e["cited_by"] else rationale(dict(f, kept_station=st), hub, clh)
        out.append(e)
    if write:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps({"generated_by": "pipeline.export.contributions_claude_sorting", "order_tracks_chatelet": clh,
                                      "facts": out}, ensure_ascii=False, indent=1) + "\n")
    return out


if __name__ == "__main__":
    t = sort()
    c = order_tracks_chatelet()
    print(f"{len(t)} faits : " + ", ".join(f"{k} {v}" for k, v in Counter(x["decision"] for x in t).items()))
    print(f"rail: {sum(x['rail'] for x in t)} facts listed separately, not integrated")
    print(f"Châtelet-Les Halles: written {' '.join(c['written'])}; model {' '.join(c['model'])}: {c['verdict']}")
    for k, v in Counter(x["rationale"] for x in t if x["rationale"]).most_common(10):
        print(f"  {v:4d}  {k[:150]}")
