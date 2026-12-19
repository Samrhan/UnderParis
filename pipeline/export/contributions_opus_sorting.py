"""Sorting of the retained facts from the contributions read by Opus (second batch, D-031) for the hub interiors.

    uv run python -m pipeline.export.contributions_opus_sorting

Inputs: data/interim/document-reader/apports_opus_retenus.jsonl (506 facts retained by the Verifier), the hub tables
(data/interim/hubs/*.yaml), KNOWN_ORDERS and WRITTEN_OVERHANGS, data/interim/hubs/hubs.json (exported hubs).
Output: data/interim/interior-modeler/contributions_opus_sorting.json: for each fact, the retained station, the hub, the entries
that cite it (« integrated ») or the reason why it is not, and `rail`: fact useful for the RAIL altitudes (Verifier's
list), listed separately and never integrated as a support (at most compared by a written check, which corrects nothing).
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from pipeline.export import contributions_agy_sorting as T
from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/interior-modeler/contributions_opus_sorting.json"


def _ids(prefix, *nums):
    return {f"opus_{prefix}_{n:03d}" for n in nums}


# Facts useful for the rail altitudes (reports/verification/apports_opus.md, « Faits utiles aux altitudes du rail »):
# group -> identifiers. Listed in the Modeler's report, never supports nor fitted levels.
RAIL_OPUS = {
    "L3 / L9 / L12 crossing under bd Haussmann (Génie civil 1921, fig. 18 to 20)": _ids("anciens_a", 17, 18, 19, 20, 22, 23, 24, 25, 26),
    "Créteil-L'Échat M8 (délib. 256, fig. 71: platform, hall, street NGF written; rails « env. » without NGF written)": _ids("projets_correspondances", 80, 81, 82, 83, 84),
    "Val de Fontenay (schéma de principe 2019, fig. 65; NGF not written)": _ids("m1_val_de_fontenay", 12, 13, 14),
    "depths of the northern M14 platforms (press kit 2020)": _ids("projets_correspondances", 139, 142, 145, 148),
    "Nationale M6 (viaduct; 2 escalators of 8,67 m, contradicts the model by about 6 m)": _ids("anciens_b", 12),
    "Villejuif-Louis Aragon M7 (street/platform ≈ 8 m; 4.3 m deviation) and zrail L15 (project)": _ids("projets_correspondances", 70, 111),
    "Bagneux M4 (platforms at 6 m, project value; 3.1 m deviation)": _ids("projets_correspondances", 53),
    "Assemblée nationale M12 (booklet: medium depth; 4.3 m deviation)": _ids("travaux_livrets", 114),
    "depth classes of the M12 booklets (Saint-Georges, Rennes, Falguière, Pasteur, Volontaires)": _ids("travaux_livrets", 95, 124, 132, 133, 136, 137, 140, 141),
    "Pont de Sèvres M9 (7 m); Saint-Maur-Créteil RER A (6.5 m above)": _ids("projets_correspondances", 32, 90),
    "Châtillon-Montrouge M13 and Arcueil-Cachan RER B (platforms above the street; not judged)": _ids("projets_correspondances", 46, 47, 62),
    "Nanterre-Préfecture RER A (track 20 m below the 1972 surface; ≈ 5 m deviation)": _ids("projets_correspondances", 137),
    "Auber RER A (excavation bottom at 36 m: bound)": _ids("projets_correspondances", 130),
    "Château de Vincennes M1 tail tracks (2, 5 and 8 m: three probable objects)": _ids("m1_val_de_fontenay", 1, 2, 3),
    "inverts of line 11 in 1936 (Bulletin du Muséum)": _ids("anciens_b", 2, 3, 4, 5, 6, 7, 8, 9),
}
RAIL_OF = {i: g for g, ids in RAIL_OPUS.items() for i in ids}
ATTACHMENTS = {**T.ATTACHMENTS, "Gare de l'Est": "gare_de_l_est", "Paris-Est": "gare_de_l_est"}
RATIONALES = {
    "opus_projets_correspondances_014": "Magenta, niveau -1 (48,00): OSM numbers the levels of Magenta -4, -5 and -7; no reliable match",
    "opus_projets_correspondances_015": "Magenta, niveau -2 (43,50): OSM numbers the levels of Magenta -4, -5 and -7; no reliable match",
    "opus_projets_correspondances_008": "Magenta, RER E platforms at niveau -4: numbering whose floor 0 is not written as the street",
    "opus_travaux_livrets_057": None,
    "opus_anciens_b_023": "order relative to the baggage hall (surface building): nothing to check",
    "opus_anciens_b_018": "connecting corridor 3 - 13 at Saint-Lazare (1988): position not written, OSM corridors already present",
    "opus_anciens_b_017": "corridor and entrance towards the Opéra Bastille: position not written, nothing to match",
    "opus_projets_correspondances_016": "« 39.00 / 43.50 : RER »: attachment to Gare du Nord assumed by the reader (imprecise)",
}
RATIONALE_ELEVATION = ("elevation without a model object that can be matched: an elevation enters only through the difference of two elevations of the same figure, "
              "between two model objects; never converted to NGF")


def facts():
    return [json.loads(l) for l in P.CONTRIBUTIONS_OPUS.read_text().splitlines() if l.strip()]


def rationale(f, hub):
    if RATIONALES.get(f["id"]):
        return RATIONALES[f["id"]]
    if f["id"] in RAIL_OF:
        return f"{T.RAIL} ; groupe : {RAIL_OF[f['id']]}"
    if f["state"] != "existing":
        return f"{f['state']}: a project, a variant or a former state is not the existing state"
    if f["type"] in ("elevation", "altitude"):
        return RATIONALE_ELEVATION
    if f["type"] == "link" and f["source_id"].startswith("apport_ratp_livret") or (f.get("quote") or "").startswith(("Escaliers", "Ascenseur", "Présence d'ascenseur")):
        return "presence of equipment or platform shape (accessibility booklet), without position: nothing to place"
    return T.rationale(dict(f, id="-"), hub)


def sort(write=True):
    hubs = json.loads(P.OUTPUT_HUBS.read_text())["hubs"]
    hub_of = {s: p["id"] for p in hubs for s in p["station_ids"]}
    cit = T.quotes()
    out = []
    for f in facts():
        st = f.get("station_id") or ATTACHMENTS.get(f.get("station"))
        hub = hub_of.get(st)
        e = {"id": f["id"], "status": f["status"], "type": f["type"], "state": f["state"], "unit": f.get("unit"),
             "written_station": f.get("station"), "station_id": f.get("station_id"), "kept_station": st,
             "attachment": (None if f.get("station_id") or not st else "reliable: the written name designates a single model station"),
             "hub": hub, "cited_by": sorted(cit.get(f["id"], [])), "rail": f["id"] in RAIL_OF, "rail_group": RAIL_OF.get(f["id"])}
        e["decision"] = "integrated" if e["cited_by"] else "not integrated"
        if e["rail"] and e["cited_by"]:
            e["note"] = "rail fact: compared by a written check (nothing is corrected), never a rail support"
        e["rationale"] = None if e["cited_by"] else rationale(dict(f, kept_station=st), hub)
        if e["rationale"] and e["rationale"].startswith(T.RAIL):       # depth or height difference outside the Verifier's groups
            e["rail"], e["rail_group"] = True, e["rail_group"] or "other depths and height differences (general rule)"
        out.append(e)
    if write:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps({"generated_by": "pipeline.export.contributions_opus_sorting", "facts": out}, ensure_ascii=False, indent=1) + "\n")
    return out


if __name__ == "__main__":
    t = sort()
    print(f"{len(t)} faits : " + ", ".join(f"{k} {v}" for k, v in Counter(x["decision"] for x in t).items()))
    print(f"rail: {sum(x['rail'] for x in t)} facts listed separately (of which {sum(x['rail'] and bool(x['cited_by']) for x in t)} compared by a check)")
    print(f"attached: {sum(1 for x in t if x['attachment'])} out of {sum(1 for x in t if not x['station_id'])} without station_id")
    for k, v in Counter(x["rationale"] for x in t if x["rationale"]).most_common(12):
        print(f"  {v:4d}  {k[:150]}")
