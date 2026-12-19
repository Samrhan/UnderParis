"""Rail supports taken from the documents submitted by the user (batches apports_agy and apports_opus).

Single source of truth: the retained facts and the Verifier's verdicts. The `TRANSLATION` table carries only
the interpretation (mechanism, station, object, direction, uncertainty of the document); each value is read from the fact.

Inputs (read only):
  data/interim/document-reader/apports_{agy,opus}_retenus.jsonl   facts
  reports/verification/apports_{agy,opus}.json                      Verifier's verdicts
  data/interim/model/                                               graph and stations
Output (D-032, default pipeline):
  station anchors       added by `pipeline.inference.anchors` (ancrages_station) to ancrages_detail/ancrages
  open-line points      data/interim/anchors_points_documents.parquet (written by `pipeline.inference.anchors`)
  offsets               read by default by `pipeline.inference.altitudes` (ecarts_documents)
  bounds                never by default: trial only (`altitudes --bounds`)
Trial folder (`python -m pipeline.inference.document_supports DOSSIER`): supports in place without the batch, plus the batch;
  ancrages.parquet, ancrages_points.parquet, ancrages_detail.parquet, ecarts.jsonl, bornes.jsonl, traduction.csv.

Each fact marked "rail" receives a written translation (TRADUCTION):
  ancrage       depth below the ground of the station, or elevation for which "NGF" is written, referred to the rail;
  point         depth below the ground of a figure, at a crossing of two lines (open-line anchor);
  ecart         difference of two elevations of the same figure (z_A − z_B), rule D-027;
  borne         range or "more than X m": soft bound, nothing inside (a range is not a point anchor);
  dans_ancrage  elevation used only by difference in an anchor of another row of the table;
  confirmation  same value as a support in place (probably a common source) or duplicate;
  ecarte        with its reason.
Rule for old datums: no elevation in an unwritten datum enters as an altitude; only the difference of two
elevations written on the same figure or page enters. Platform -> rail: typical platform height (`anchors._hq`), typical value.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.inference.anchors import _hq, _sigma_ground, _to_rail

ROOT = Path(__file__).resolve().parents[2]
BATCH = "apports_documents"
SOURCE_HAUSSMANN = "apport_le_genie_civil_t78_n13_1921_bpt6k6490073j"     # source of facts a_022 to a_026 (checked by a test)
FILE_POINTS = "data/interim/anchors_points_documents.parquet"     # written by ancrages.construire (D-032)
DATUM_HAUSSMANN = "bd_haussmann_1921_fig18"
# Legend of the RATP accessibility booklets: height difference from the street to the platform (m)
CATEGORIES_BOOKLET = {"peu_profonde": (None, 6.0), "mean": (6.0, 7.5), "tres_profonde": (7.5, None)}
SIGMA_STREET = 0.25        # entrance street versus street directly above the station (Verifier, apports_agy.md)
SIGMA_HQ = 0.1          # typical platform height (same value as ancrages._vers_rail)

_DISCARDED_L11 = ("line 11 in 1936 (paragraph from the Bulletin du Muséum): nothing is taken. The three cited stations "
               "(Châtelet, Hôtel de Ville, République) are already anchored to ± 0,5 m by the rail elevations of the profile of "
               "1935; the 1936 elevations refer to different objects (invert of an inspection pit, invert lowered "
               "locally under line 1, base of the structure, gable of the extension), whose offset from the rail of a "
               "station is not written; unnamed datum")

TRANSLATION: dict[str, dict] = {
    # ---------------- station anchors ----------------
    "opus_anciens_b_012": {
        "mecanisme": "anchor", "station_id": "nationale", "line": "M6", "object": "platform", "sens": "above",
        "sigma_doc": 1.0, "method": "cited",
        "rationale": "elevated station (line 6 on a viaduct, class « aerien » in the model): two escalators with "
                 "8,67 m height difference, one per platform, from the street to the platform; platform = ground + 8,67; rail = platform − typical "
                 "platform height; document sigma 1,0 m (bottom of the escalator not written; fixed staircase of 18 steps in "
                 "addition, opus_anciens_b_013)"},
    "opus_projets_correspondances_070": {
        "mecanisme": "anchor", "station_id": "villejuif_louis_aragon", "line": "M7", "object": "platform",
        "sigma_doc": 1.0, "method": "cited",
        "rationale": "underground station: street/platform height difference « de l'ordre de 8 m »; the street is the one above "
                 "the station (DEM ground); sigma 1,0 m (Verifier)"},
    "opus_projets_correspondances_032": {
        "mecanisme": "anchor", "station_id": "pont_de_sevres", "line": "M9", "object": "platform",
        "sigma_doc": 1.0, "method": "cited",
        "rationale": "underground station: street/platform height difference « environ 7 m »; sigma 1,0 m (Verifier)"},
    "agy_ap_0246": {
        "mecanisme": "anchor", "station_id": "gare_d_austerlitz", "line": "M10", "object": "unknown",
        "sigma_doc": 2.0, "method": "cited",
        "rationale": "« en souterrain à 10 mètres de profondeur » (interchange and station; platform or rail not stated): "
                 "unknown object treated as a platform; sigma 3 m (Verifier)"},
    "opus_projets_correspondances_053": {
        "mecanisme": "anchor", "station_id": "bagneux_lucie_aubrac", "line": "M4", "object": "platform",
        "sigma_doc": 1.5, "method": "cited",
        "rationale": "« quais ... vis-à-vis de la surface sera de 6 m »: project value (2015), sigma 1,5 m; two "
                 "sources disagreeing with the support in place (8 m): all kept, median, widened sigma (rule 5.2)"},
    "opus_m1_val_de_fontenay_015": {
        "mecanisme": "anchor", "station_id": "val_de_fontenay_rer_a", "line": "RER A", "object": "platform",
        "sigma_doc": 0.3, "method": "elevation_document",
        "rationale": "« Dh=5,7m » between the outside of the West passenger building and platform 1 of RER A (fig. 65, "
                 "difference of two elevations of the same figure): platform depth; sigma 0,3 m (« environ »)"},
    "opus_projets_correspondances_080": {
        "mecanisme": "anchor", "station_id": "creteil_l_echat", "line": "M8", "object": "rail",
        "cote_ngf": True, "sigma_doc": 0.15,
        "method": "elevation_document",
        "faits_lies": ["opus_projets_correspondances_083", "opus_projets_correspondances_084"],
        "rationale": "platform +38,40 NGF (« NGF » written, fig. 71) minus the platform − rail difference of the same figure "
                 "(38,40 − median of rails 37,48 and 37,50 « env. », without NGF written) = 0,91 m; rail 37,49 ± 0,15"},
    # ---------------- point anchors (crossing under bd Haussmann, Génie civil 1921, fig. 18) ----------------
    "opus_anciens_a_022": {
        "mecanisme": "point", "line": "M3", "other": "M9", "near_of": ("havre_caumartin", "M9"), "radius_m": 160.0,
        "sigma_doc": 1.0,
        "rationale": "depth of the line 3 rail below the ground of bd Haussmann = 31,97 − 25,33 (two elevations of fig. 18) "
                 "; at the 3 × 9 crossing; sigma 1,0 m (schematic figure, ground elevation given at a single point)"},
    "opus_anciens_a_023": {
        "mecanisme": "point", "line": "M9", "other": "M3", "near_of": ("havre_caumartin", "M9"), "radius_m": 160.0,
        "sigma_doc": 1.0,
        "rationale": "depth of the line 9 rail = 31,97 − 20,109 (fig. 18); at the 3 × 9 crossing; sigma 1,0 m"},
    "opus_anciens_a_024": {
        "mecanisme": "point", "line": "M12", "other": "M9", "near_of": ("havre_caumartin", "M9"), "radius_m": 160.0,
        "sigma_doc": 1.0,
        "rationale": "depth of the Nord-Sud rail = 31,97 − 15,60 (fig. 18); at the 9 × 12 crossing; sigma 1,0 m"},
    # ---------------- offsets ----------------
    "opus_anciens_a_025": {
        "mecanisme": "deviation", "place": "crossing", "a": "M3", "b": "M9", "near_of": ("havre_caumartin", "M9"),
        "radius_m": 160.0, "sigma": 0.5,
        "rationale": "rail L3 − rail L9 = 25,33 − 20,109 (two elevations of fig. 18); sigma 0,5 m (schematic section, two "
                 "crossings a few metres apart); typical clearance reduced to the written value minus two sigmas (D-023.6)"},
    "opus_anciens_a_026": {
        "mecanisme": "deviation", "place": "crossing", "a": "M9", "b": "M12", "near_of": ("havre_caumartin", "M9"),
        "radius_m": 160.0, "sigma": 0.5,
        "rationale": "rail L9 − rail of the Nord-Sud = 20,109 − 15,60 (fig. 18); sigma 0,5 m"},
    "opus_m1_val_de_fontenay_014": {
        "mecanisme": "deviation", "place": "stations", "a": ("val_de_fontenay_rer_a", "RER E"),
        "b": ("val_de_fontenay_rer_a", "RER A"), "platforms": True, "sigma_quais": 0.3,
        "rationale": "« Dh=6,5m » between the RER E platforms and platform 1 of RER A (fig. 65); referred to the rails by the "
                 "typical platform heights (RER A 1,10; RER E 0,92: typical values); sigma 0,3 m plus 0,1 m per platform"},
    # ---------------- bounds (other than the booklets) ----------------
    "agy_ap_0267": {
        "mecanisme": "bound", "station_id": "stalingrad", "line": "M2", "sens": "rail_au_dessus_de_la_rue",
        "rationale": "viaduct « placé à plus de 5 mètres de hauteur »: lower bound, rail at least 5 m above the "
                 "street (the rail is above the deck)"},
    "opus_projets_correspondances_130": {
        "mecanisme": "bound", "station_id": "auber", "line": "RER A", "sens": "rail_au_dessus_du_fond",
        "rationale": "bottom of the excavation at 36 m below the roadway: the rail is above it (bound, not an anchor)"},
    "agy_ap_0043": {
        "mecanisme": "bound", "station_id": "porte_maillot", "line": "RER E", "sens": "rail_au_dessus_du_fond",
        "rationale": "open-cut box 35 m deep: the rail is above the bottom (bound, not an anchor)"},
    # ---------------- confirmations ----------------
    "agy_ap_0341": {"mecanisme": "confirmation", "rationale": "duplicate of agy_ap_0246 (same RATP text under another address)"},
    **{k: {"mecanisme": "confirmation",
           "rationale": f"platform depth {v} m: same value as the support in place ({a}, Wikipédia, rail = platform + 0,85); "
                    "probably a common source; kept as a cross-check, not counted twice"}
       for k, v, a in (("opus_projets_correspondances_139", "20", "cp_m10m14_053"),
                       ("opus_projets_correspondances_142", "26", "cp_m10m14_051"),
                       ("opus_projets_correspondances_145", "18,3", "cp_m10m14_049"),
                       ("opus_projets_correspondances_148", "21", "cp_m10m14_048"))},
    # ---------------- discarded ----------------
    "agy_ap_0039": {"mecanisme": "ecarte", "rationale": "« jusqu'à 43 m »: maximum of the Eole tunnel, location not written"},
    "agy_ap_0144": {"mecanisme": "ecarte", "rationale": "« some 30 meters »: order of magnitude for the whole worksite"},
    "agy_ap_0250": {"mecanisme": "ecarte", "rationale": "« à fleur de sol »: no value"},
    "agy_ap_0292": {"mecanisme": "ecarte", "rationale": "Corvisart: elevated station, platform above the street; the category "
                                                   "« peu profonde » does not translate into a depth"},
    "agy_ap_0330": {"mecanisme": "ecarte", "rationale": "« à plus de 20 mètres »: general sentence about the whole of line 14, "
                                                   "contradicted by a written platform depth (Saint-Ouen, 18,3 m)"},
    "agy_ap_0369": {"mecanisme": "ecarte", "rationale": "height difference of 1,3 m counted from the entrance street (place Mazas), whose "
                                                   "altitude is not written; the rail is anchored above the ground of the "
                                                   "model (Verifier): depth from an object that is not located"},
    "agy_ap_0012": {"mecanisme": "ecarte", "rationale": "« more than 36 metres below ground »: counted from the slab, object "
                                                   "« gare » not specified"},
    "agy_ap_0147": {"mecanisme": "ecarte", "rationale": "« more than 30 metres »: object « gare » not specified; the written NGF elevation "
                                                   "of the rail (ap_001) is in place"},
    "agy_ap_0098": {"mecanisme": "ecarte", "rationale": "« 30-metre underneath »: unknown reference, redundant with the verified support "
                                                   "of Auber"},
    "agy_ap_0413": {"mecanisme": "ecarte", "rationale": "excavation of the shared structure down to 23 m: line not written"},
    "agy_ap_0050": {"mecanisme": "ecarte", "rationale": "« plus de 50 m »: bottom of the station or line 15 (Verifier)"},
    "agy_ap_0053": {"mecanisme": "ecarte", "rationale": "nominal cover of a 2010 variant"},
    "opus_anciens_a_006": {"mecanisme": "ecarte", "rationale": "rail « à plus de 2 m » below the water table: elevation of the water table not written"},
    "opus_anciens_a_009": {"mecanisme": "ecarte", "rationale": "vault above the invert: dimension of the structure"},
    "opus_anciens_a_017": {"mecanisme": "ecarte", "rationale": "ground elevation, unnamed datum: only its difference with the "
                                                          "rails of the same figure enters (a_022 to a_024)"},
    "opus_anciens_a_018": {"mecanisme": "ecarte", "rationale": "elevation of the L3 rail, unnamed datum: enters by difference (a_022, a_025)"},
    "opus_anciens_a_019": {"mecanisme": "ecarte", "rationale": "elevation of the L9 rail, unnamed datum: enters by difference (a_023, a_025, a_026)"},
    "opus_anciens_a_020": {"mecanisme": "ecarte", "rationale": "elevation of the L12 rail, unnamed datum: enters by difference (a_024, a_026)"},
    "opus_anciens_a_027": {"mecanisme": "ecarte", "rationale": "sewer main above the extrados: not the rail"},
    **{f"opus_anciens_b_{k:03d}": {"mecanisme": "ecarte", "rationale": _DISCARDED_L11} for k in (2, 3, 6, 7, 8, 9)},
    "opus_anciens_b_004": {"mecanisme": "ecarte", "rationale": "written order (line 11 under line 1): already held by the model "
                                                          "(Modeler's check); a written order goes through the batch "
                                                          "ordres_ecrits and its verdict, outside this trial"},
    "opus_anciens_b_005": {"mecanisme": "ecarte", "rationale": "written order (line 11 under the four lines of République): "
                                                          "already held by the model; outside this trial"},
    "opus_anciens_b_010": {"mecanisme": "ecarte", "rationale": "average depth of 20 to 25 m between two kilometre points "
                                                          "of 1936: average over a section, chainage not located"},
    "opus_anciens_b_013": {"mecanisme": "ecarte", "rationale": "18 steps of a fixed staircase: taken into account in the sigma of "
                                                          "Nationale (b_012), not a support"},
    "opus_m1_val_de_fontenay_001": {"mecanisme": "ecarte", "rationale": "reversing sidings of Château de Vincennes: 2, 5 and 8 m for "
                                                                   "three probable objects; object and location not specified"},
    "opus_m1_val_de_fontenay_002": {"mecanisme": "ecarte", "rationale": "reversing sidings of Château de Vincennes: object "
                                                                   "« vraisemblablement le rail » (reading), not written"},
    "opus_m1_val_de_fontenay_003": {"mecanisme": "ecarte", "rationale": "reversing sidings of Château de Vincennes: object not specified"},
    "opus_m1_val_de_fontenay_012": {"mecanisme": "ecarte", "rationale": "64,4 m: « NGF » not written on fig. 65; only the "
                                                                   "difference with the RER A platform enters (014)"},
    "opus_m1_val_de_fontenay_013": {"mecanisme": "ecarte", "rationale": "57,9 m: « NGF » not written; enters by difference (014, 015)"},
    "opus_m1_val_de_fontenay_018": {"mecanisme": "ecarte", "rationale": "planned station of the line 1 extension: "
                                                                   "project, absent from the model"},
    "opus_m1_val_de_fontenay_021": {"mecanisme": "ecarte", "rationale": "planned station (Les Rigollots, line 1): project, "
                                                                   "absent from the model"},
    "opus_projets_correspondances_024": {"mecanisme": "ecarte", "rationale": "52 steps of a street staircase: not the rail"},
    "opus_projets_correspondances_046": {"mecanisme": "ecarte", "rationale": "platform above the street of an exit whose "
                                                                        "altitude is not written (79,21 without datum); "
                                                                        "the DEM directly above the tracks is not this street"},
    "opus_projets_correspondances_047": {"mecanisme": "ecarte", "rationale": "idem 046 (sortie 2)"},
    "opus_projets_correspondances_062": {"mecanisme": "ecarte", "rationale": "platform above the street of the exits, altitude "
                                                                        "of the street not written (station on an embankment)"},
    "opus_projets_correspondances_063": {"mecanisme": "ecarte", "rationale": "ticket hall − platform: not a rail depth"},
    "opus_projets_correspondances_078": {"mecanisme": "ecarte", "rationale": "2,40 m: reference street not specified "
                                                                        "(inconsistent with rue Einstein in fig. 71)"},
    "opus_projets_correspondances_081": {"mecanisme": "ecarte", "rationale": "NGF elevation of the hall: the rail support goes through "
                                                                        "the platform of the same figure (080)"},
    "opus_projets_correspondances_082": {"mecanisme": "ecarte", "rationale": "NGF elevation of the street: the rail support goes through the platform (080)"},
    "opus_projets_correspondances_083": {"mecanisme": "dans_ancrage", "rationale": "rail 37,48 « env. » without NGF written: enters "
                                                                              "only by difference with the platform (080)"},
    "opus_projets_correspondances_084": {"mecanisme": "dans_ancrage", "rationale": "rail 37,50 « env. » without NGF written: enters "
                                                                              "only by difference with the platform (080)"},
    "opus_projets_correspondances_090": {"mecanisme": "ecarte", "rationale": "Saint-Maur-Créteil: street not located; the station "
                                                                        "is anchored by a written NGF elevation of the platform"},
    "opus_projets_correspondances_095": {"mecanisme": "ecarte", "rationale": "Noisy-Champs: station absent from the model; platforms in a "
                                                                        "cutting (the street is not the DEM ground)"},
    "opus_projets_correspondances_111": {"mecanisme": "ecarte", "rationale": "rail of line 15 (project): line absent from the model"},
    "opus_projets_correspondances_137": {"mecanisme": "ecarte", "rationale": "Nanterre-Préfecture: stacked tracks "
                                                                        "(VOIES_SUPERPOSEES), the track at 20 m is not "
                                                                        "designated; worksite name identified outside the text"},
}

# ---------------- categories of the accessibility booklets: soft bounds ----------------
BOOKLETS = [
    ("agy_ap_0273", "kleber", "M6", "mean"), ("agy_ap_0274", "boissiere", "M6", "peu_profonde"),
    ("agy_ap_0284", "pasteur", "M6", "peu_profonde"), ("agy_ap_0286", "edgar_quinet", "M6", "mean"),
    ("agy_ap_0287", "raspail", "M6", "mean"), ("agy_ap_0290", "saint_jacques", "M6", "peu_profonde"),
    ("agy_ap_0301", "dugommier", "M6", "mean"), ("agy_ap_0303", "bel_air", "M6", "peu_profonde"),
    ("agy_ap_0304", "picpus", "M6", "peu_profonde"), ("agy_ap_0308", "felix_faure", "M8", "mean"),
    ("agy_ap_0310", "filles_du_calvaire", "M8", "mean"), ("agy_ap_0311", "saint_sebastien_froissart", "M8", "mean"),
    ("agy_ap_0312", "chemin_vert", "M8", "mean"), ("agy_ap_0314", "ledru_rollin", "M8", "mean"),
    ("agy_ap_0316", "montgallet", "M8", "mean"), ("agy_ap_0317", "porte_de_charenton", "M8", "tres_profonde"),
    ("agy_ap_0365", "jacques_bonsergent", "M5", "peu_profonde"), ("agy_ap_0366", "oberkampf", "M5", "tres_profonde"),
    ("agy_ap_0367", "richard_lenoir", "M5", "peu_profonde"), ("agy_ap_0368", "breguet_sabin", "M5", "peu_profonde"),
    ("agy_ap_0371", "saint_marcel", "M5", "peu_profonde"), ("agy_ap_0372", "campo_formio", "M5", "peu_profonde"),
    ("agy_ap_0374", "corentin_cariou", "M7", "mean"), ("agy_ap_0376", "cadet", "M7", "mean"),
    ("agy_ap_0377", "le_peletier", "M7", "mean"), ("agy_ap_0383", "pont_neuf", "M7", "mean"),
    ("agy_ap_0385", "pont_marie", "M7", "mean"), ("agy_ap_0386", "sully_morland", "M7", "mean"),
    ("agy_ap_0396", "danube", "M7bis", "mean"),
    ("opus_travaux_livrets_095", "saint_georges", "M12", "peu_profonde"),
    ("opus_travaux_livrets_114", "assemblee_nationale", "M12", "mean"),
    ("opus_travaux_livrets_124", "rennes", "M12", "tres_profonde"),
    ("opus_travaux_livrets_132", "falguiere", "M12", "mean"),
    ("opus_travaux_livrets_136", "pasteur", "M12", "mean"),
    ("opus_travaux_livrets_140", "volontaires", "M12", "mean"),
]
for _id, _sta, _ln, _cat in BOOKLETS:
    TRANSLATION[_id] = {
        "mecanisme": "bound", "station_id": _sta, "line": _ln, "categorie": _cat,
        "rationale": f"accessibility booklet: station « {_cat.replace('_', ' ')} » (street-platform "
                 + {"peu_profonde": "≤ 6 m", "mean": "6 to 7,5 m", "tres_profonde": "> 7,5 m"}[_cat]
                 + "); range, not a point anchor: soft bound on the rail (platform + typical platform height), sigma "
                   "of the reference ground, of the entrance street (0,25) and of the platform height (0,1)"}


# ---------------- lecture ----------------

def facts(root=None):
    """Retained facts of the batches apports_agy and apports_opus ({} if `root` does not have these batches)."""
    root = ROOT if root is None else Path(root)
    out = {}
    for batch in ("agy", "opus"):
        f = root / f"data/interim/document-reader/apports_{batch}_retenus.jsonl"
        if not f.exists():
            continue
        for l in f.read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                out[d["id"]] = d
    return out


def verdicts(root=None):
    root = ROOT if root is None else Path(root)
    out = {}
    for batch in ("agy", "opus"):
        f = root / f"reports/verification/apports_{batch}.json"
        if not f.exists():
            continue
        for r in json.loads(f.read_text()):
            if isinstance(r, dict) and "id" in r:
                out[r["id"]] = r
    return out


def group(det, ground):
    """Same rule as `anchors.build`: per station x line, median of the retained values; sigma = the smallest,
    widened to the half-spread if there are several values (section 5.2)."""
    rows = []
    d = det[det.kept.astype(bool)].reset_index(drop=True)
    for (sta, ln), g in d.groupby(["station_id", "line"]):
        z = float(np.median(g.z_rail))
        sig = float(g.sigma.min())
        if len(g) > 1:
            sig = float(max(sig, 0.5 * (g.z_rail.max() - g.z_rail.min())))
        best = g.loc[(g.z_rail - z).abs().idxmin()]
        rows.append({"station_id": sta, "line": ln, "z_rail": z, "sigma": sig, "method": best.method,
                     "source_id": ";".join(sorted({str(x) for x in g.source_id})), "anchor_id": "+".join(g.id.astype(str)),
                     "depth": float(ground[(sta, ln)] - z), "n_values": len(g),
                     "dispersion_m": float(g.z_rail.max() - g.z_rail.min())})
    return pd.DataFrame(rows)


def _check_verdicts(v):
    for i, t in TRANSLATION.items():
        if t["mecanisme"] in ("anchor", "point", "deviation", "bound"):
            for f in [i] + t.get("faits_lies", []):
                if v.get(f, {}).get("verdict") not in ("agreement", "imprecise"):
                    raise ValueError(f"{i}: fact {f} has no « accord » or « imprécis » verdict")


def _read(F=None, V=None, root=None):
    """Facts and verdicts; ({}, {}) if `root` does not have the batches (isolated test root): the batch is then absent."""
    F = facts(root) if F is None else F
    V = verdicts(root) if V is None else V
    if F or V:
        _check_verdicts(V)
    return F, V


def value(i, F, V):
    """Value read from the retained fact, corrected by the Verifier if it corrected it (single source of truth)."""
    c = V.get(i, {}).get("correction") or {}
    return float(c.get("value", F[i]["value"]))


def _sigma_doc(i, t, V):
    """Uncertainty of the document: the one from the table, never reduced by a correction from the Verifier."""
    c = V.get(i, {}).get("correction") or {}
    return float(max(float(t["sigma_doc"]), float(c.get("sigma") or 0.0)))


def _stations():
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    return stl, {(r.station_id, r.line): r.ground for r in stl.itertuples()}


def anchors_station(stl=None, s_ground=None, F=None, V=None, root=None):
    """Station anchor values of the batch, in the format of data/interim/anchors_detail.parquet (retained).

    Depth, or elevation for which « NGF » is written, read from the fact; referred to the rail by `anchors._to_rail`
    (typical platform height: typical value); sigma as in `anchors.build` (document, platform -> rail, reference ground).
    """
    F, V = _read(F, V, root)
    if not F:
        return pd.DataFrame()
    if stl is None:
        stl, _ = _stations()
    ground = {(r.station_id, r.line): r.ground for r in stl.itertuples()}
    ids = [i for i, t in TRANSLATION.items() if t["mecanisme"] == "anchor"]
    if s_ground is None:
        need = {(TRANSLATION[i]["station_id"], TRANSLATION[i]["line"]) for i in ids}
        s_ground = _sigma_ground(stl[[(r.station_id, r.line) in need for r in stl.itertuples()]])
    rows = []
    for i in ids:
        t, f = TRANSLATION[i], F[i]
        sta, ln, object = t["station_id"], t["line"], t["object"]
        if (sta, ln) not in ground:
            raise ValueError(f"{i}: {sta} {ln} absent from the model")
        dz, ds = _to_rail(object, ln)
        s0 = _sigma_doc(i, t, V)
        if object == "unknown":
            s0 = max(s0, 2.0)
        depth = alt = None
        if t.get("cote_ngf"):
            if "NGF" not in str(f.get("unit")):
                raise ValueError(f"{i}: « NGF » is not written, the elevation cannot enter as an altitude")
            q = value(i, F, V)
            rails = [value(j, F, V) for j in t["faits_lies"]]       # same figure, datum not written
            alt = q - (q - float(np.median(rails)))                  # NGF elevation − difference from the same figure
            z = alt + dz
            sig = float(np.hypot(s0, ds))
            p = ground[(sta, ln)] - z
        else:
            depth = value(i, F, V) * (-1.0 if t.get("sens") == "above" else 1.0)
            z = ground[(sta, ln)] - depth + dz
            sig = float(np.sqrt(s0**2 + ds**2 + s_ground[(sta, ln)]**2))
            p = depth - dz
        rows.append({"id": i, "batch": BATCH, "station_id": sta, "line": ln, "object": object, "depth_m": depth,
                     "altitude_ngf_m": alt, "sigma_source": s0, "evidence": f.get("inside"), "quote": f.get("quote"),
                     "source_id": f.get("source_id"), "state": "existing", "kept": True, "rationale": "",
                     "z_rail": float(z), "sigma": sig, "depth_rail": float(p), "method": t["method"]})
    return pd.DataFrame(rows)


def points_documents(F=None, V=None, root=None):
    """Open-line anchors of the batch (boulevard Haussmann) in the format of data/interim/anchors_points.parquet.

    The point is the node of the line nearest to its crossing in plan with the other line of the figure,
    within `radius_m` of the reference station (graph crossings, `altitudes.crossings`).
    """
    from pipeline.inference import altitudes as A
    F, V = _read(F, V, root)
    if not F:
        return pd.DataFrame()
    nd, seg, tracks, stl, idx = A.load()
    zn, seg = A.naive(nd, seg)
    cross = A.crossings(nd, seg, zn.z_naive.values)
    rows = []
    for i, t in TRANSLATION.items():
        if t["mecanisme"] != "point":
            continue
        ref = stl[(stl.station_id == t["near_of"][0]) & (stl.line == t["near_of"][1])].iloc[0]
        s_, tt, kc = _crossing(cross, t["line"], t["other"], float(ref.x), float(ref.y), t["radius_m"])
        k = int(seg.i.values[s_] if tt < 0.5 else seg.j.values[s_])
        so = float(nd.ground.values[k])
        ss = _sigma_ground(pd.DataFrame({"station_id": ["p"], "line": [t["line"]], "x": [nd.x.values[k]],
                                      "y": [nd.y.values[k]], "ground": [so]}))[("p", t["line"])]
        depth = value(i, F, V)
        rows.append({"anchor_id": i, "line": t["line"], "datum": DATUM_HAUSSMANN, "node": nd.id.values[k],
                     "x": float(nd.x.values[k]), "y": float(nd.y.values[k]), "z_rail": so - depth,
                     "sigma": float(np.hypot(_sigma_doc(i, t, V), ss)), "depth": depth, "method": "elevation_document",
                     "source_id": F[i].get("source_id"), "n_values": 1})
    return pd.DataFrame(rows)


def deviations_documents(F=None, V=None):
    """Offsets of the batch in the format of the batch `ecarts_entre_lignes` (read by `altitudes.read_deviations` and D-023.6 clearances)."""
    F, V = _read(F, V)
    out = []
    for i, t in TRANSLATION.items():
        if t["mecanisme"] != "deviation":
            continue
        src = F[i].get("source_id")
        if t["place"] == "crossing":
            e = {"id": i, "type": "deviation", "status": "verified", "place": "crossing",
                 "a": {"line": t["a"]}, "b": {"line": t["b"]},
                 "near_of": {"station_id": t["near_of"][0], "line": t["near_of"][1]}, "radius_m": t["radius_m"],
                 "value_m": value(i, F, V), "sigma": t["sigma"], "source_id": src}
        else:
            (sa, la), (sb, lb) = t["a"], t["b"]
            d = value(i, F, V) + _hq(lb) - _hq(la)      # platform A − platform B -> rail A − rail B (typical platform heights)
            e = {"id": i, "type": "deviation", "status": "verified", "place": "stations",
                 "a": {"station_id": sa, "line": la}, "b": {"station_id": sb, "line": lb},
                 "value_m": round(d, 4), "sigma": round(float(np.sqrt(t["sigma_quais"]**2 + 2 * SIGMA_HQ**2)), 4),
                 "source_id": src}
        e["note"] = t["rationale"]
        e["kept_by"] = "verdict"
        out.append(e)
    return out


def bounds_list(stl=None, s_ground=None, F=None, V=None):
    """Soft bounds of the batch (trial only: `altitudes --bounds`). Rail between ground − prof_max and ground − prof_min."""
    F, V = _read(F, V)
    if stl is None:
        stl, _ = _stations()
    ground = {(r.station_id, r.line): r.ground for r in stl.itertuples()}
    ids = [i for i, t in TRANSLATION.items() if t["mecanisme"] == "bound"]
    if s_ground is None:
        need = {(TRANSLATION[i]["station_id"], TRANSLATION[i]["line"]) for i in ids}
        s_ground = _sigma_ground(stl[[(r.station_id, r.line) in need for r in stl.itertuples()]])
    out = []
    for i in ids:
        t = TRANSLATION[i]
        sta, ln = t["station_id"], t["line"]
        if (sta, ln) not in ground:
            raise ValueError(f"{i}: {sta} {ln} absent from the model")
        if t.get("categorie"):
            lo, hi = CATEGORIES_BOOKLET[t["categorie"]]
            pmin = None if lo is None else lo + _hq(ln)
            pmax = None if hi is None else hi + _hq(ln)
            sig = float(np.sqrt(s_ground[(sta, ln)]**2 + SIGMA_STREET**2 + SIGMA_HQ**2))
        else:
            v = value(i, F, V)
            pmin = None
            pmax = -v if t["sens"] == "rail_au_dessus_de_la_rue" else v
            sig = float(s_ground[(sta, ln)])
        so = float(ground[(sta, ln)])
        out.append({"id": i, "station_id": sta, "line": ln, "categorie": t.get("categorie"),
                    "prof_rail_min": pmin, "prof_rail_max": pmax, "ground": so,
                    "zmin": None if pmax is None else so - pmax, "zmax": None if pmin is None else so - pmin,
                    "sigma": sig, "source_id": F[i].get("source_id"), "note": t["rationale"]})
    return out


def _crossing(cross, line, other, x0, y0, radius):
    """The crossing of lines `line` and `other` within `radius` of the point (x0, y0): (segment of `line`, t, no.)."""
    gate = lambda v, l: l in str(v).split(";")
    m = []
    for k, r in cross.iterrows():
        if np.hypot(r.x - x0, r.y - y0) > radius:
            continue
        if gate(r.line_p, line) and gate(r.line_q, other):
            m.append((int(r.p), float(r.tp), k))
        elif gate(r.line_q, line) and gate(r.line_p, other):
            m.append((int(r.q), float(r.tq), k))
    if len(m) != 1:
        raise ValueError(f"crossing {line} x {other}: {len(m)} found within {radius} m")
    return m[0]


def build(exit, base=None):
    """Trial folder `exit`: supports from `base` (default data/interim) WITHOUT the batch, plus the batch, plus the bounds.

    Writes ancrages.parquet, ancrages_detail.parquet, ancrages_points.parquet (base points + batch points),
    ecarts.jsonl, bornes.jsonl, traduction.csv. Nothing is written outside `exit`.
    """
    exit = Path(exit)
    exit.mkdir(parents=True, exist_ok=True)
    base = Path(base) if base is not None else ROOT / "data/interim"
    F, V = _read()
    stl, ground = _stations()
    det0 = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    det0 = det0[det0.batch != BATCH].reset_index(drop=True)
    pts0 = pd.read_parquet(base / "anchors_points.parquet")
    new = anchors_station(stl, F=F, V=V)
    points = points_documents(F, V)
    deviations = deviations_documents(F, V)
    bounds = bounds_list(stl, F=F, V=V)
    det = pd.concat([det0, new], ignore_index=True)
    anc = group(det, ground)
    anc.to_parquet(exit / "anchors.parquet")
    det.to_parquet(exit / "anchors_detail.parquet")
    pd.concat([pts0, points], ignore_index=True).to_parquet(exit / "anchors_points.parquet")
    (exit / "deviations.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in deviations))
    (exit / "bounds.jsonl").write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in bounds))
    translation().to_csv(exit / "translation.csv", index=False)
    resume = {"anchors": len(anc), "nouvelles_valeurs": len(new), "points": len(points), "deviations": len(deviations),
              "bounds": len(bounds),
              "par_mecanisme": pd.Series([t["mecanisme"] for t in TRANSLATION.values()]).value_counts().to_dict()}
    print(json.dumps(resume, ensure_ascii=False))
    return resume


def translation(F=None, V=None):
    """One row per fact of the table: mechanism, verdict, reason, source."""
    F, V = _read(F, V)
    return pd.DataFrame([{"id": i, "mecanisme": t["mecanisme"], "verdict": V.get(i, {}).get("verdict"),
                          "station_id": t.get("station_id"), "line": t.get("line"), "categorie": t.get("categorie"),
                          "rationale": t["rationale"], "source_id": F.get(i, {}).get("source_id")} for i, t in TRANSLATION.items()])


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        sys.exit("usage: python -m pipeline.inference.document_supports TRIAL_FOLDER")
    build(sys.argv[1])
