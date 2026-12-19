"""Batch « ecarts_entre_lignes »: written offsets between two lines of the same hub (difference of two elevations of the same figure).

Preparation only: this script runs neither `pipeline.inference.anchors` nor `altitudes`. It writes
  data/interim/depth-hunter/ecarts_entre_lignes.jsonl   one offset per line (« type »: « ecart »)
  reports/modeler/ecarts_entre_lignes.md                   candidates, comparison with the model, discarded items, trial
An offset enters the fit only with an « accord » verdict from the Verifier in
reports/verification/ancrages_<lot>.json (read by `pipeline.inference.altitudes.read_deviations`); without a verdict, nothing.

Rules:
- Two elevations written on the same figure (or the same page, the same table) of the same document: their difference does not
  depend on the datum. No elevation in an old datum is converted; no measurement on a drawing (D-015).
- Value = z_A − z_B at the rail: a platform is brought to the rail by the typical platform height (`anchors._hq`).
- A figure with n objects gives at most n − 1 offsets: one object serves as the reference (no triangle counted twice).
- A tunnel end is never a station: it is placed at the crossing of the two lines (« croisement ») or on the
  point of the track nearest to the station placed on it (« voisin »).
- An offset between two elevations of the same figure is proposed even if each elevation also serves as a support (decision of
  the coordinator, 2026-12-14, after the verdicts): both supports carry the uncertainty of the ground or the datum, common
  to both; the offset does not carry it and expresses this correlation. Same rule everywhere (Étoile, Nation, Gare de Lyon).
Sigma (m) = sqrt(floor² + reading half-spread² + 0,1² per platform + position²), floor = 0,5 (two clear
elevations) or 1 (« env », round value, blurred reading), + 0,5 if a « projeté » state is not confirmed by a
later document; position = uncertainty of the location of the section along a sloping track, or of the crossing.

Rerun: `uv run python -m pipeline.inference.line_offsets` (option `--essai DOSSIER`: reads the result of a trial
of `pipeline.inference.altitudes --trial-deviations --output DOSSIER` for the report).
"""
from __future__ import annotations

import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.inference.anchors import _hq
from pipeline.inference.etoile_anchors import read_value

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/depth-hunter/ecarts_entre_lignes.jsonl"
REPORT = ROOT / "reports/modeler/ecarts_entre_lignes.md"
RATIONALES_FACTS = ["data/interim/document-reader/*.jsonl", "data/interim/documentalist/*_faits.jsonl"]
FLOOR_NET, FLOOR_FUZZY, PROJECTED_MAJ, S_PLATFORM = 0.5, 1.0, 0.5, 0.1
LABEL = ("inferred offset: difference of two elevations written on the same figure of the same document, brought to the rail "
             "by the typical platform height where applicable; datum not used, no elevation converted")
ER, LU, HR, GC03, M4F, EIA = ("etoile_rer_1965_1967", "etoile_lupiac_1966", "histolab_rer_a_coupes",
                              "genie_civil_1903_m3_m6", "campagne_m4_faits", "apport_eole_eia_2018")
GC06 = "genie_civil_1906_m4"
ET = "charles_de_gaulle_etoile"

TABLE: list[dict] = []
# offsets taken from two depths below ground written together (same sentence): similar rule, separate file
# (ecarts_profondeurs.jsonl, also read by `altitudes.read_deviations`); the value there is not a difference of elevations
TABLE_P: list[dict] = []
OUTPUT_P = ROOT / "data/interim/depth-hunter/ecarts_profondeurs.jsonl"


def E(id_, place, a, b, floor, rationale_floor, note, confirmation=(), confirmation_project=(), position=None,
      near_of=None, radius_m=None, distance_max_m=None, disagreement=None, quote=None, depth=False, ground=None):
    """a, b: (station_id or None, line, object « rail » or « quai », fact « fichier:id »). `depth`: both
    values are depths below ground written together (z = ground − depth); `ground` = (sigma, reason): possible
    deviation between the two ground points."""
    (TABLE_P if depth else TABLE).append(dict(id=id_, place=place, a=dict(zip(("station_id", "line", "object", "fact"), a)),
                      b=dict(zip(("station_id", "line", "object", "fact"), b)), floor=floor,
                      rationale_floor=rationale_floor, note=note, confirmation=list(confirmation),
                      confirmation_project=list(confirmation_project), position=position, near_of=near_of,
                      radius_m=radius_m, distance_max_m=distance_max_m, disagreement=disagreement, quote=quote,
                      depth=depth, ground=ground))


DOC133 = "Doc. 133 (RER notice, May-June 1965, PDF p. 13), cross-section of Étoile station"
CONF_RER_AND = [f"{LU}:etlup_011", f"{LU}:etlup_064", f"{LU}:etlup_087", f"{LU}:etlup_088", f"{LU}:etlup_089",
               f"{LU}:etlup_090"]
E("ec_001", "stations", (ET, "M1", "rail", f"{ER}:etrer_001"), (ET, "RER A", "rail", f"{ER}:etrer_004"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  f"{DOC133}: rail of the line 1 station (48,29 or 48,28, not decided) and rail of the RER station (32,08). "
  "RER rail planned in 1965, same elevation written six times by Lupiac in 1966, structural work completed: no increase "
  "(same choice as support et_003, verified). Reference of the figure: the RER rail.",
  confirmation_project=CONF_RER_AND)
E("ec_002", "stations", (ET, "M6", "rail", f"{ER}:etrer_002"), (ET, "RER A", "rail", f"{ER}:etrer_004"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  f"{DOC133}: rail of the line 6 station (48,25; 48,28; 48,29, not decided) and rail of the RER station. "
  "M1 − M6 (0,01 m written) follows from ec_001 and ec_002: not proposed (one reference per figure).",
  confirmation_project=CONF_RER_AND,
  quote="Rail [48 2?] (48,25 à 48,29, dernier chiffre masqué) / Rail [32 08]")
E("ec_003", "crossing", (None, "M2", "rail", f"{ER}:etrer_003"), (None, "RER A", "rail", f"{ER}:etrer_004"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  f"{DOC133}: rail of the line 2 TUNNEL « au droit de la coupe », resting on the vault of the RER station, and rail of the "
  "RER station. M2 end = crossing of the model M2 and RER A tracks (RER station flat); never the M2 station. "
  "Same elevations on fig. 2 (same section) and fig. 34 of Lupiac 1966 (confirmation).",
  confirmation=[f"{LU}:etlup_024", f"{LU}:etlup_025", f"{LU}:etlup_118"], confirmation_project=CONF_RER_AND,
  position=(0.35, "location of the section on line 2: ± 15 m (half-width of the RER station) × maximum gradient of "
                  "line 2 (40 ‰), extent 1,2 m"),
  near_of={"station_id": ET, "line": "RER A"}, radius_m=60.0)
E("ec_004", "voisin", ("saint_augustin", "M9", "rail", f"{ER}:etrer_034"), (None, "RER A", "rail", f"{ER}:etrer_033"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  "Doc. 137 (RER notice 1965, PDF p. 15; identical in 1967, PDF p. 21), « Sous la station Saint-Augustin, coupe "
  "transversale »: rail of the line 9 station (23,00, written twice) and rail of the RER tunnel below (6,40). "
  "No RER station: RER end = point of the RER A track nearest to the point of the M9 station.",
  position=(0.64, "location of the section along the M9 platform not written: ± 37 m (half of a 75 m platform) × 30 ‰ (maximum "
                  "gradient of RER A), extent 2,2 m"),
  distance_max_m=40.0)
E("ec_005", "stations", ("nation", "M2", "rail", f"{HR}:hlra_005"), ("nation", "RER A", "rail", f"{HR}:hlra_001"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  "RATP brochure 1971, section « Station NATION » (PDF p. 12): rail of the line 2 station (box above the "
  "RER vault) and rail of the RER station. Same drawing in the 1967 notice (Doc. 266), same values: confirmation.",
  confirmation=[f"{ER}:etrer_066", f"{ER}:etrer_063"])
E("ec_006", "crossing", ("reaumur_sebastopol", "M4", "rail", f"{GC03}:gc03_m3m6_026"),
  ("reaumur_sebastopol", "M3", "rail", f"{GC03}:gc03_m3m6_027"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  "Le Génie civil t. XLII (1903), fig. 18 (crossing of line no. 4): rail of line 4 (28,78) above the rail of "
  "line 3 (24,28) at the crossing; vertical dimensions written 2,07 + 2,43 = 4,50. 1903 project (line 4 opened in "
  "1908). Long profile of 1906: same elevations (confirmation, another article, not a confirmation of the built project).",
  confirmation=[f"{GC06}:gc06_m4_020", f"{GC06}:gc06_m4_057"],
  position=(0.3, "crossing placed by the OSM routes (a few metres)"),
  near_of={"station_id": "reaumur_sebastopol", "line": "M4"}, radius_m=120.0,
  disagreement=(0.1, "fig. 17: M3 rail read as 24,08 (4,70 m) versus 24,28 on fig. 18; value from fig. 18 (both "
                  "elevations are there, vertical dimensions consistent), sigma widened by the half-spread"))
E("ec_007", "stations", ("opera", "M3", "platform", f"{HR}:hlra_040"), ("opera", "M8", "platform", f"{HR}:hlra_039"),
  FLOOR_FUZZY, "round values to the metre on a diagram without scale (1)",
  "RATP article 1972 (PDF p. 30), « Stations Opéra lignes 3.7.8, schéma simplifié des accès »: levels « 30 » and "
  "« 20 » in half-circles to the right of the line 3 and line 8 platforms. Assignment of the half-circles to the "
  "platforms read by the Reader on the diagram (not a measurement).")
E("ec_008", "crossing", ("saint_lazare", "M14", "rail", f"{EIA}:{EIA}_097"), (None, "RER E", "rail", f"{EIA}:{EIA}_093"),
  FLOOR_FUZZY, "« env » written and blurred image, read at 600 dpi (1)",
  "Eole impact study 2018, fig. 47 p. 25, section of the chamber « sous la ligne 14 » of the Haussmann - "
  "Saint-Lazare bellmouth: rail of the line 14 Saint-Lazare station (+12,66 env) and rail of RER E in the chamber "
  "(+3,426). Datum not written: only the difference is used. RER E end = model M14 x RER E crossing.",
  position=(0.3, "crossing placed by the OSM routes (a few metres)"),
  near_of={"station_id": "saint_lazare", "line": "M14"}, radius_m=120.0)
for cid, ln in (("ec_009", "M5"), ("ec_010", "M7")):
    E(cid, "stations", ("gare_de_l_est", ln, "rail", f"{M4F}:campagne_m4_060"),
      ("gare_de_l_est", "M4", "platform", f"{M4F}:campagne_m4_058"),
      FLOOR_NET, "two clear elevations on the same figure (0,5)",
      f"Le Génie civil t. XLVIII (1906), fig. 14 (section ABCD, p. 417): « Rail (37,00) » of the stations of lines 5 and 7 "
      f"and « Quai (31,85) » of the line 4 station below. A single elevation for both rails M5 and M7: two "
      f"offsets with the same reference (the M4 platform). Long profile from the same article: M4 rail 31,00 at the station (platform − "
      f"0,85 = typical height) and M5/M7 rail 37,00 at the crossing (confirmations). Project under construction in 1906.",
      confirmation=[f"{GC06}:gc06_m4_013", f"{GC06}:gc06_m4_055"])

E("ec_011", "stations", ("gare_de_lyon", "RER D", "platform", f"{HR}:hlra_052"), ("gare_de_lyon", "RER A", "platform", f"{HR}:hlra_051"),
  FLOOR_NET, "two clear elevations on the same figure (0,5)",
  "RATP bulletin of September 1977 (PDF p. 18), section of the gare de Lyon: platforms of the SNCF suburban station (RER D, "
  "21.10) and platforms of the RER station (RER A, 14.90), same figure; 6,20 m from platform to platform, 6,38 m from rail to rail with the "
  "typical heights. Supports cn_030 and cn_032 are taken from the same elevations: offset proposed under the common rule "
  "(correlation of the two supports). The model currently imposes a clearance of 8,5 m at the RER A x RER D crossings "
  "voisins.")

DLA = "deux_lignes_a_equipements_faits"
E("ec_012", "stations", ("miromesnil", "M9", "platform", f"{DLA}:dla_eq_039"), ("miromesnil", "M13", "platform", f"{DLA}:dla_eq_036"),
  FLOOR_NET, "two clear elevations on the same sheet (0,5)",
  "RATP bulletin of May-July 1973 (PDF p. 10), sheet « Station MIROMESNIL, lignes nos 13 et 9, plan et coupes »: "
  "line 9 platform (25,31, section IJ) and line 13 platform (19,35, section GH, written twice), same sheet, same "
  "datum (not written, not converted). Written objects: the platforms. Elevations 24,48 and 18,50 (assumed « rail », under the "
  "train) give 5,98 m: consistent, not counted (object not established). Cross-check: 25,60 (interchange halls, section "
  "GH) − 19,35 = 6,25 m, the written rise of the escalators (hl_071).",
  disagreement=(0.29, "the text puts the M9 platforms « au niveau » of the interchange halls (25,60) versus 25,31 on section "
                   "IJ: 0,29 m kept (Documentalist's proposal)"))

DLC = "deux_lignes_c_equipements_faits"
E("ec_013", "stations", ("odeon", "M10", "platform", f"{DLC}:dlc_eq_002"), ("odeon", "M4", "platform", f"{DLC}:dlc_eq_001"),
  FLOOR_NET, "two clear depths written in the same sentence (0,5)",
  "RATP bulletin of June-July 1972 (PDF p. 15, bulletin p. 13), a single sentence: line 4 platforms « à 11,20 m "
  "sous le niveau du sol », line 10 platforms 6,37 m from the ground; line 10 is said to be shallower. Depths, "
  "not elevations: z = ground − depth; the difference depends only on the deviation between the two ground points, which the "
  "sentence does not specify (« le niveau du sol » of the station). Cross-checks, not counted: 1906 profile, rail of "
  "line 4 at 12,48 m below ground (gc06_m4_033, gc06_m4_034, project); staircases of 22 and 27 steps from the landing shared "
  "with the line 4 platforms (dlc_eq_005), not assigned.",
  depth=True,
  ground=(0.28, "« le sol » is not located; IGN DEM at the points of the two stations: 35,19 (M4) and 34,91 (M10), 0,28 m "
             "apart, flat junction (34,9 to 35,3 at the nodes of the two stations)"))

# ----------------------------------------------------------------------------------------------- discarded
DISCARDED: list[tuple[str, str, list[str]]] = [
    ("contradiction not resolved", "Auber: RER rail 1,20 (1965) versus 1,70 (1967); line 3 rail 22,18 (1965) "
     "versus 28,18 (1967), i.e. an offset of 20,98 or 26,48 m; line 3 is in a tunnel under rue Auber there. Not resolved "
     "(same choice as the Étoile batch)",
     [f"{ER}:etrer_036", f"{ER}:etrer_040", f"{ER}:etrer_056", f"{ER}:etrer_059"]),
    ("location not placed", "avenue de Neuilly (Doc. 256): M1 rail 22,62 and RER tunnel 12,08 without a position along "
     "the avenue; Nanterre (Doc. 242 to 244): locations not written; Doc. 245: SNCF Paris-Versailles line absent "
     "from the model", [f"{ER}:etrer_049", f"{ER}:etrer_050", f"{ER}:etrer_076", f"{ER}:etrer_077", f"{ER}:etrer_079",
                    f"{ER}:etrer_080"]),
    ("object not written", "Saint-Lazare, line 13 (fig. 47 of the Eole study): « +21,04 env » on the floor of the vault "
     "of the station, platform or track not stated, and +20,47 on another section of the same object; with the RER E rail of chambers "
     "B and D. Object and location too uncertain", [f"{EIA}:{EIA}_099", f"{EIA}:{EIA}_094", f"{EIA}:{EIA}_095"]),
    ("object not in the list", "Haussmann - Saint-Lazare: vaults of the halls at NGF 22 (hsl_j_001), neither rail nor platform; La Défense, "
     "Doc. 121: objects not written (slab, dash-dot line)",
     ["haussmann_auber_jonction_faits:hsl_j_001", f"{ER}:etrer_020", f"{ER}:etrer_021"]),
    ("long profile: crossing read on the drawing", "Génie civil 1906, long profiles of lines 4 and 5: one elevation "
     "directly at a station (level section) and the elevation of the other line at the crossing. That the crossing falls on the level section "
     "is read on the drawing (D-015); at Gare du Nord, the line 5 loop is on a gradient (39,02; 39,17; 38,83 at three "
     "points) and the M4 rail at the crossing is not written (deck 44,09)",
     [f"{GC06}:gc06_m4_010", f"{GC06}:gc06_m4_054", f"{GC06}:gc06_m4_067", f"{GC06}:gc06_m4_047",
      f"{GC06}:gc06_m4_058", f"{GC06}:gc06_m4_083", f"{GC06}:gc06_m4_092"]),
    ("only one line in the model", "Gare du Nord, 1976 article: rail (39,46) and platforms (40,46) of RER B and D, mezzanine "
     "(45,46), slab of the surface station (51,50), surface platforms of the SNCF suburban lines (51,51): the surface lines "
     "are not in the model. Depth below the slab (12,04 m): the reference is the level of the surface station, "
     "not the terrain ground (DEM 58,2 at the station point): not a support",
     ["campagne_histolab_faits:hl_096", "campagne_histolab_faits:hl_097", "gare_du_nord_equipements_faits:gdn_eq_011",
      "gare_du_nord_equipements_faits:gdn_eq_014"]),
    ("already supports", "Porte Maillot (Eole study, p. 29): RER E rail +10,85 NGF and M1 platform +28,13 NGF, two written NGF altitudes "
     "that are already supports (ap_001, ap_002); an offset would count them twice",
     [f"{EIA}:{EIA}_068", f"{EIA}:{EIA}_077"]),
    ("link not written", "Place d'Italie: corridor CR 218 at +47,85 NGF (Blanqui entrance, Tekla BIM Awards page) "
     "and escalators of « 5 m » (rounded caption read on an image) from the M6 platform to « le couloir de "
     "correspondance » of the Auriol entrance (RATP presentations 2021 and 2023). That this corridor is CR 218 is written "
     "nowhere: no M6 platform at 52,85. For information, this would be a rail at about 52,0, 0,3 m from the current support "
     "(52,28, gc42_a_017) : compatible",
     ["place_d_italie_equipements_faits:pit_eq_002", "place_d_italie_equipements_faits:pit_eq_001",
      "place_d_italie_equipements_faits:pit_eq_003", "place_d_italie_equipements_faits:pit_eq_010",
      "place_d_italie_equipements_faits:pit_eq_012"]),
    ("link not written", "République, 1974 escalators: 4,16 m to the L9 platform towards Pont de "
     "Sèvres (« des correspondances des lignes 3, 5, 8 et 11 ») and 5,12 m to the L5 platform towards Pantin (« de "
     "correspondance des autres lignes »): common starting point not written, no L5 − L9 offset",
     ["republique_equipements_faits:rep_eq_032", "republique_equipements_faits:rep_eq_033"]),
    ("unverifiable elevation", "République, long profile of line 3 (1903): « Ligne N°5 R.30.12 » at the crossing, "
     "« environ 40 m » from the axis of the M3 station (rail 23,52 on a level section): « invérifiable » verdict from the Verifier "
     "on the M5 elevation (candidate gc42_b_018 of batch gc42_m3, not a Reader fact), and the position of the crossing on the "
     "level section is read on the drawing", []),
    ("different pages", "Champs-Élysées - Clemenceau, RATP bulletin no. 1 of 1975: line 1 platforms « à la cote "
     "27,05 » (hl_081, PDF p. 15) and line 13 station « niveau 20,05 » (hl_082, PDF p. 16), i.e. 7,00 m. Same "
     "article, but not the same page in the facts: the batch rule is not met. P. 16 also carries 27,05 "
     "(quote of dlb_eq_002, a difference fact) and p. 15 also 20,05 (« ligne n° 3 », a typo): a fact with "
     "the elevation alone on the same page as the other would let the offset through",
     ["campagne_histolab_faits:hl_081", "campagne_histolab_faits:hl_082",
      "deux_lignes_b_equipements_faits:dlb_eq_002"]),
    ("offset written in words, without elevation", "Jussieu: « au même niveau de façon parallèle » (Wikipédia FR, without "
     "reference) and « in einer Ebene » (Wikipédia DE): zero offset written in words, not quantified, not a difference of "
     "two elevations; does not enter as an offset",
     ["deux_lignes_a_equipements_faits:dla_eq_008", "deux_lignes_a_equipements_faits:dla_eq_009"]),
]


# ----------------------------------------------------------------------------------------------- lecture
def read_facts() -> dict[str, dict]:
    out = {}
    for rationale in RATIONALES_FACTS:
        for f in sorted(glob.glob(str(ROOT / rationale))):
            p = Path(f)
            for line in p.read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    if "id" in d:
                        out[f"{p.stem}:{d['id']}"] = d
    return out


def _elevation(f):
    v, half = read_value(f)
    if v is None:
        v, half = float(str(f["value"]).replace(",", ".")), 0.0
    return v, half


def same_figure(fa, fb) -> bool:
    """Same figure: equal figures, or a common figure when the Reader names several (« fig. 17 et 18 »)."""
    import re
    a, b = fa.get("figure"), fb.get("figure")
    if not a or not b or a == b:
        return True
    na, nb = set(re.findall(r"\d+", str(a))), set(re.findall(r"\d+", str(b)))
    return bool(na & nb) and str(a).split()[0].lower() == str(b).split()[0].lower()


def build_deviation(c, facts):
    fa, fb = facts[c["a"]["fact"]], facts[c["b"]["fact"]]
    for k in [c["a"]["fact"], c["b"]["fact"]] + c["confirmation"] + c["confirmation_project"]:
        if k not in facts:
            raise KeyError(f"{c['id']}: fact not found {k}")
    if fa["source_id"] != fb["source_id"] or str(fa["page"]) != str(fb["page"]):
        raise ValueError(f"{c['id']}: not the same document or the same page")
    if not same_figure(fa, fb):
        raise ValueError(f"{c['id']}: not the same figure")
    for f in (fa, fb):
        if f.get("correction") or f.get("evidence") in ("measured_on_plan", "measured_image"):
            raise ValueError(f"{c['id']}: fact corrected or measured on a drawing")
    va, da = _elevation(fa)
    vb, db = _elevation(fb)
    if c.get("depth"):          # depths below the same ground: z = ground − depth, the ground cancels out
        va, vb = -va, -vb
    ha = _hq(c["a"]["line"]) if c["a"]["object"] == "platform" else 0.0
    hb = _hq(c["b"]["line"]) if c["b"]["object"] == "platform" else 0.0
    value = round((va - ha) - (vb - hb), 4)
    projected = any(f.get("state") == "projected" for f in (fa, fb))
    floor, rationales = c["floor"], [c["rationale_floor"]]
    if projected and not c["confirmation_project"]:
        floor += PROJECTED_MAJ
        rationales.append("planned state not confirmed (+0,5)")
    elif projected:
        rationales.append("planned state, same elevation written by a later document (structure under construction): no "
                      "majoration")
    terms = [floor]
    if da or db:
        terms.append(da + db)
        rationales.append(f"blurred digit: half-spread of the readings {da + db:.3f} m")
    n_platform = (c["a"]["object"] == "platform") + (c["b"]["object"] == "platform")
    if n_platform:
        terms += [S_PLATFORM] * n_platform
        rationales.append(f"platform brought to the rail by the typical height ({n_platform} x 0,1)")
    if c["position"]:
        terms.append(c["position"][0])
        rationales.append(f"position {c['position'][0]:.2f} : {c['position'][1]}")
    if c.get("ground"):
        terms.append(c["ground"][0])
        rationales.append(f"sol {c['ground'][0]:.2f} : {c['ground'][1]}")
    if c["disagreement"]:
        terms.append(c["disagreement"][0])
        rationales.append(f"disagreement {c['disagreement'][0]:.2f}: {c['disagreement'][1]}")
    sigma = round(math.sqrt(sum(t * t for t in terms)), 3)

    def txt(v, h, obj):
        return f"{v:.3f}" + (f" − {h:.2f} (quai)" if obj == "platform" else "")
    computation = (f"({txt(va, ha, c['a']['object'])}) − ({txt(vb, hb, c['b']['object'])}) = {value:.3f} m au rail "
              f"({c['a']['line']} − {c['b']['line']})")
    e = {"id": c["id"], "type": "deviation", "status": "candidate", "place": c["place"],
         "a": {k: v for k, v in c["a"].items() if v is not None} | {"written_elevation": va},
         "b": {k: v for k, v in c["b"].items() if v is not None} | {"written_elevation": vb},
         "value_m": value, "written_difference_m": round(va - vb, 4), "sigma": sigma, "rationale_sigma": " ; ".join(rationales),
         "computation": computation, "facts": [c["a"]["fact"], c["b"]["fact"]], "confirmation": c["confirmation"],
         "confirmation_project": c["confirmation_project"], "source_id": fa["source_id"],
         "page": str(fa["page"]), "figure": fa.get("figure") or fb.get("figure"),
         "quote": c["quote"] or f"{str(fa.get('quote') or '').strip()} / {str(fb.get('quote') or '').strip()}"[:160],
         "file": fa.get("file") if fa.get("file") == fb.get("file") else None,
         "state_facts": {c["a"]["fact"]: fa.get("state"), c["b"]["fact"]: fb.get("state")},
         "label_evidence": LABEL, "note": c["note"], "batch_origin": "ecarts_entre_lignes (Modeler)"}
    for k in ("near_of", "radius_m", "distance_max_m"):
        if c[k] is not None:
            e[k] = c[k]
    return e


def _model(batch):
    """Value of the current model for each offset (same placement of the ends as the fit)."""
    from pipeline.inference import altitudes as A
    nd, seg, tracks, stl, idx = A.load()
    cross = pd.read_parquet(A.MOD / "crossings.parquet")
    z = pd.read_parquet(A.MOD / "z_rail.parquet").z.to_numpy()
    eqs, non_places = A.equations_deviations(batch, nd, seg, stl, idx, cross)
    return {r["id"]: r for r in A.respect_deviations(eqs, z)}, non_places


def build(write=True, compare=True, trial=None):
    facts = read_facts()
    ids = [c["id"] for c in TABLE + TABLE_P]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate identifiers")
    batch = [build_deviation(c, facts) for c in TABLE]
    batch_p = batch_depths(facts)
    discarded = list(DISCARDED)
    for _, _, refs in discarded:
        for r in refs:
            if r not in facts:
                raise KeyError(f"discarded item not found: {r}")
    if write:
        for f, l in ((OUTPUT, batch), (OUTPUT_P, batch_p)):       # candidates only, never a verdict
            f.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in l))
        model, non_places = _model(batch + batch_p) if compare else ({}, [])
        REPORT.write_text(report(batch + batch_p, discarded, model, non_places, trial))
    return batch, discarded


def batch_depths(facts=None):
    """Offsets taken from two depths below ground written in the same sentence (z = ground − depth)."""
    facts = read_facts() if facts is None else facts
    return [build_deviation(c, facts) | {"rule": "two depths below ground written in the same sentence; "
                                                    "deviation between the two ground points added to the sigma"} for c in TABLE_P]


def _f(x, n=2, sign=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    return f"{x:+.{n}f}" if sign else f"{x:.{n}f}"


def report(batch, discarded, model, non_places, trial):
    t = ["# Written offsets between two lines (batch `ecarts_entre_lignes`, Modeler)", "",
         "Produced by `uv run python -m pipeline.inference.line_offsets` (rerunnable). The batch awaits the verdicts of the "
         "Verifier (`reports/verification/ancrages_ecarts_entre_lignes.json`); without a verdict, "
         "`pipeline.inference.altitudes` reads it and retains nothing from it. No elevation in an old datum converted; no "
         "measurement on a drawing.", "",
         "## Candidats", "",
         "| Id | Location | Offset | Placement of the ends | Written at the rail (m) | Current model (m) | Model − written | Sigma (m) | Facts | "
         "Document, page |", "|---|---|---|---|---|---|---|---|---|---|"]
    for e in batch:
        m = model.get(e["id"], {})
        sta = e["a"].get("station_id") or (e.get("near_of") or {}).get("station_id")
        t.append(f"| {e['id']} | {sta} | {e['a']['line']} − {e['b']['line']} | {e['place']} | {e['value_m']:.2f} | "
                 f"{_f(m.get('model'))} | {_f(m.get('model', np.nan) - e['value_m'], 2, True)} | {e['sigma']:.2f} | "
                 f"{', '.join(k.split(':')[1] for k in e['facts'])} | {e['source_id']}, p. {e['page']} |")
    if non_places:
        t += ["", f"Not placed in the model: {non_places}."]
    t += ["", "### Details", ""]
    for e in batch:
        t.append(f"- **{e['id']}** — {e['note']} Computation: {e['computation']}. Sigma {e['sigma']:.2f}: {e['rationale_sigma']}."
                 + (f" Confirmation : {', '.join(e['confirmation'])}." if e["confirmation"] else ""))
    t += ["", "## Discarded", "", "| Reason | Explanation | Facts |", "|---|---|---|"]
    t += [f"| {c} | {m} | {', '.join(r.split(':')[1] for r in refs) or '—'} |" for c, m, refs in discarded]
    if trial:
        t += ["", trial]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    trial = None
    if "--trial-text" in sys.argv:
        trial = Path(sys.argv[sys.argv.index("--trial-text") + 1]).read_text()
    batch, ec = build(trial=trial)
    print(f"{len(batch)} offsets; {len(ec)} groups of discarded items; written: {OUTPUT.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")
