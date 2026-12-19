"""Sorting of the retained facts from the contributions read by Antigravity (D-031) for the hub interiors.

    uv run python -m pipeline.export.contributions_agy_sorting

Inputs: data/interim/document-reader/apports_agy_retenus.jsonl (facts retained by the Verifier), the hub tables
(data/interim/hubs/*.yaml), KNOWN_ORDERS, data/interim/hubs/hubs.json (exported hubs).
Output: data/interim/interior-modeler/contributions_agy_sorting.json: for each fact, the retained station (the fact's own,
or a reliable attachment based on the station name written in the fact), the hub, and either the table entries that cite it
(« integrated »), or the reason why it is not. Nothing is modified in the facts themselves.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import yaml

from pipeline.export import hub_interiors as P

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/interior-modeler/contributions_agy_sorting.json"
TABLES = {"documented_annotations.yaml": "annotations", "documented_halls.yaml": "halls",
          "documented_connections.yaml": "connections", "written_floor_levels.yaml": "floor_levels",
          "written_checks.yaml": "checks", "vertical_links_written.yaml": "links"}

# Reliable attachments of facts without station_id: the written name designates a single model station. Names that designate
# two (Gare du Nord - Gare de l'Est link, Champs-Élysées - Invalides tunnel) or a whole line remain without a station.
ATTACHMENTS = {
    "Paris Gare de Lyon": "gare_de_lyon",
    "La Défense": "la_defense_grande_arche",
    "Paris-Est": "gare_de_l_est",
    "Gare de l’Est": "gare_de_l_est",
    "Paris-Austerlitz": "paris_austerlitz_rer",
    "Paris Austerlitz": "paris_austerlitz_rer",
    "Montparnasse–Bienvenüe": "montparnasse_bienvenue",
    "Charles de Gaulle–Étoile": "charles_de_gaulle_etoile",
    "La Motte-Picquet–Grenelle": "la_motte_picquet_grenelle",
    "Place d’Italie": "place_d_italie",
    "Sèvres–Lecourbe": "sevres_lecourbe",
    "Palais Royal–Musée du Louvre": "palais_royal_musee_du_louvre",
    "Chaussée d'Antin–La Fayette": "chaussee_d_antin_la_fayette",
    "Censier–Daubenton": "censier_daubenton",
    "Villejuif–Louis Aragon": "villejuif_louis_aragon",
    "Créteil - Pointe du Lac": "pointe_du_lac",
}
# reasons specific to a few facts (the others follow the rules of `rationale`)
RATIONALES = {
    "agy_ap_0024": "escalator towards the platform end « direction Paris »: line and platform not identifiable",
    "agy_ap_0517": "« niveau -2, Gare RER »: numbering of an SNCF plan whose floor 0 is not written as the street",
    "agy_ap_0403": "« niveau -5 » (Haussmann-Saint-Lazare): numbering whose floor 0 is not written as the street",
    "agy_ap_0404": "« niveau -5 » (Haussmann-Saint-Lazare): numbering whose floor 0 is not written as the street",
    "agy_ap_0561": "Pyramides: hub not exported (OSM does not describe the interior there); floor 1 / floor 0 relative to the lift",
    "agy_ap_0336": "rotunda at the crossing of lines 12 and 13: no OSM space that can be reliably matched",
    "agy_ap_0437": "exit 1 « dans la salle d'échanges » of Madeleine: hall not identifiable among the halls of the hub",
    "agy_ap_0438": "station under the Madeleine church: order relative to a surface building, nothing to check",
    "agy_ap_0240": "lift from the northern RER B platform to exit 4: absent from OSM, missing link (not invented)",
    "agy_ap_0198": "escalator of exit 4: absent from OSM, missing link (not invented)",
}
RAIL = "rail altitudes: listed in the report, not integrated (full recomputation judged against a criterion)"


def facts():
    return [json.loads(l) for l in P.CONTRIBUTIONS_AGY.read_text().splitlines() if l.strip()]


def quotes():
    """fact -> list of the entries that cite it (« table:id »)."""
    out = {}
    for f, key in TABLES.items():
        fp = ROOT / "data/interim/hubs" / f
        for e in (yaml.safe_load(fp.read_text()) or {}).get(key, []) if fp.exists() else []:
            for x in set(P._facts_of(e)) | ({x for x in e.get("facts") or []}):
                out.setdefault(x, []).append(f"{f.split('.')[0]}:{e['id']}")
    for o in P.KNOWN_ORDERS:
        for x in o["source"].replace("(", " ").replace(")", " ").replace(",", " ").split():
            if P._batch(x):
                out.setdefault(x, []).append(f"ORDRES_CONNUS:{o['hub']}:{o['below']}<{o['above']}")
    for o in P.WRITTEN_OVERHANGS:
        for x in o["source"].replace("(", " ").replace(")", " ").replace(",", " ").split():
            if P._batch(x):
                out.setdefault(x, []).append(f"SURPLOMBS_ECRITS:{o['hub']}:{o['station']}:level {o['level']}")
    return out


def rationale(f, hub):
    if f["id"] in RATIONALES:
        return RATIONALES[f["id"]]
    if f["state"] != "existing":
        return f"{f['state']}: a project or a variant is not the existing state"
    if "oublon" in (f.get("verification") or ""):
        return "duplicate: same page published under another address, counted once"
    if f["type"] in ("depth", "height_difference") or (f["type"] == "height" and f.get("bound")):
        return RAIL
    if f.get("station_id") == "chatelet_les_halles" or f.get("kept_station") == "chatelet_les_halles":
        return "Châtelet-Les Halles: pilot, pilot table not modified; layout checked in the report"
    c = f.get("quote") or ""
    if c in ("Quai en courbe", "Ascenseur", "Escaliers et escalators") or f["source_id"].startswith("apport_ratp_livret"):
        return "presence of equipment or platform shape (accessibility booklet), without position: nothing to place"
    if f["type"] in ("length", "width", "height") and not hub:
        return "dimension of a tunnel or of a line structure, outside the hub interiors"
    if not f.get("kept_station"):
        return "no reliable station (link between two stations, whole line or ambiguous name)"
    if not hub:
        return "station without an exported interior (hub missing: OSM does not describe the interior there)"
    if f["source_id"].startswith(("apport_garesetconnexions", "apport_gares_sncf", "apport_sncf")) or "ESC.MEC" in c or "Hall" in c:
        return "inventory of SNCF equipment (halls, surface tracks) without a position or an OSM object that can be matched"
    return "no OSM object that can be reliably matched and no mechanism to place it (link or reported layout)"


def sort(write=True):
    hubs = json.loads(P.OUTPUT_HUBS.read_text())["hubs"]
    hub_of = {s: p["id"] for p in hubs for s in p["station_ids"]}
    cit = quotes()
    out = []
    for f in facts():
        st = f.get("station_id") or ATTACHMENTS.get(f.get("station"))
        f2 = dict(f, kept_station=st)
        hub = hub_of.get(st)
        e = {"id": f["id"], "status": f["status"], "type": f["type"], "state": f["state"], "written_station": f.get("station"),
             "station_id": f.get("station_id"), "kept_station": st,
             "attachment": (None if f.get("station_id") or not st else "reliable: the written name designates a single model station"),
             "hub": hub, "cited_by": sorted(cit.get(f["id"], []))}
        e["decision"] = "integrated" if e["cited_by"] else "not integrated"
        e["rationale"] = None if e["cited_by"] else rationale(f2, hub)
        out.append(e)
    if write:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps({"generated_by": "pipeline.export.contributions_agy_sorting", "facts": out}, ensure_ascii=False, indent=1) + "\n")
    return out


if __name__ == "__main__":
    t = sort()
    print(f"{len(t)} faits : " + ", ".join(f"{k} {v}" for k, v in Counter(x["decision"] for x in t).items()))
    print(f"attached: {sum(1 for x in t if x['attachment'])} out of {sum(1 for x in t if not x['station_id'])} without station_id")
    for k, v in Counter(x["rationale"] for x in t if x["rationale"]).most_common():
        print(f"  {v:4d}  {k}")
