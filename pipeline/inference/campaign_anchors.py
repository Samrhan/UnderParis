"""Batch of « campagne_nuit » anchors: candidates taken from the facts of the night campaign (D-021).

Preparation only: this script runs neither `pipeline.inference.anchors` nor `altitudes`. It writes
  data/interim/depth-hunter/campagne_nuit.jsonl   one candidate per line, in the format of the Hunters' batches
  reports/campaign_anchors.md                            candidates, comparisons, discarded with reason, unclassified facts
The batch enters the model only after the Verifier's verdicts (reports/verification/ancrages_campagne_nuit.json):
without a verdict, `pipeline.inference.anchors` reads it but keeps no row (« non vérifié »).

Principle: the TABLE below, written by hand, gives for each candidate the station, the line, the object, the computation
rule and the original facts (« fichier:id »). The values are re-read from the fact files on each run:
no value is copied here. Computation rules:
  profondeur   published depth (clear object, reference « below the roadway / the ground / the public road »);
  difference   ground elevation − object elevation, two elevations written on the same figure or the same profile, in an
               unstated old datum: the difference does not depend on the datum; no old elevation is converted to NGF;
  altitude     altitude whose NGF datum is written (mean if there are several elevations of the same object).
Sigma (m): floor of the table (0.5 two clear elevations; 1 doubtful figure, ground more than 40 m away, « environ »; 2 round
value or imprecise object), + 0.5 for a « projected » state; at least the Readers' sigma_lecture (quadratic sum);
for a published depth, at least the sigma of the fact. Never the « +10 % of the value » applied to an altitude.

User contributions (D-022, files `lecteur-documents/apport_*.jsonl`): « ap_ » candidates, written separately in
  data/interim/depth-hunter/campagne_apports.jsonl  same format, batch `campagne_apports` (separate verdicts)
so that the night batch and its verdicts stay unchanged. The `sigma` field of the Eole 2018 facts follows « +10 % for a
projected state »: it is read neither for an altitude nor for a difference (only `sigma_reading` is). A fact marked
`duplicate_batch` (same chapter read in another batch) is never used.
Second wave of contributions (AVP of the Société du Grand Paris, lines 14 Nord and 15 Sud; Génie civil of 1921):
candidates « ap_008 » and following, written in a third batch
  data/interim/depth-hunter/campagne_apports2.jsonl  same format, batch `campagne_apports2` (separate verdicts)
so that `campagne_apports` and its verdicts stay identical (see `exit_of`).

Replay (when new batches of facts arrive): `uv run python -m pipeline.inference.campaign_anchors`.
The « examinable » facts (numbered depths, rail, platform or ground elevations) that are neither in the TABLE nor
in ECARTES are listed at the end of the report (« unclassified »): this is the list to sort by hand.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/depth-hunter/campagne_nuit.jsonl"
OUTPUT_CONTRIBUTIONS = ROOT / "data/interim/depth-hunter/campagne_apports.jsonl"
OUTPUT_APPORTS2 = ROOT / "data/interim/depth-hunter/campagne_apports2.jsonl"
LAST_AP_VAGUE1 = 7  # ap_001 to ap_007: batch `campagne_apports` (verified); ap_008 and following: `campagne_apports2`
REPORT = ROOT / "reports/campaign_anchors.md"
BATCH_ORIGIN = {"cn_": "night campaign (D-021)", "ap_": "user contributions (D-022)"}
FILES = [  # patterns relative to ROOT; future batches (lines 12-14, histolab_*, genie_civil_*) are picked up automatically
    "data/interim/documentalist/campagne_*_faits.jsonl",
    "data/interim/documentalist/auber_couloirs_faits.jsonl",
    "data/interim/documentalist/etoile_interieur_faits.jsonl",
    "data/interim/document-reader/gpe_*.jsonl",
    "data/interim/document-reader/eole_coupes.jsonl",
    "data/interim/document-reader/genie_civil_*.jsonl",
    "data/interim/document-reader/hervieu_*.jsonl",
    "data/interim/document-reader/histolab_*.jsonl",
    "data/interim/document-reader/rer_a_*.jsonl",
    "data/interim/document-reader/apport_*.jsonl",
]
OBJECTS = ("rail", "platform", "vault", "invert", "unknown")


def exit_of(id_: str) -> Path:
    """Output batch of a candidate: `cn_` → campagne_nuit; `ap_001`-`ap_007` → campagne_apports; beyond →
    campagne_apports2. A batch already verified never receives a new candidate."""
    if id_.startswith("cn_"):
        return OUTPUT
    if id_.startswith("ap_"):
        return OUTPUT_CONTRIBUTIONS if int(id_[3:]) <= LAST_AP_VAGUE1 else OUTPUT_APPORTS2
    raise ValueError(f"unexpected candidate identifier: {id_}")


PROJECTED_INCREASE = 0.5
THRESHOLD_DISAGREEMENT = 3.0
THRESHOLD_CONFIRMATION = 1.0  # same source as a kept anchor and agreement within 1 m: confirmation, nothing refined

# ----------------------------------------------------------------------------------------------- candidate table
HL, M4F, M5F, M6F, M8F, M11F = ("campagne_histolab_faits", "campagne_m4_faits", "campagne_m5_faits", "campagne_m6_faits",
                                "campagne_m8_faits", "campagne_m10_m11_faits")
GC06, GC98, HGC, EOLE, VGR = ("genie_civil_1906_m4", "genie_civil_1898_rer_c", "hervieu_genie_civil_1900_m1",
                              "eole_coupes", "gpe_plaquette_vgr")
NOTE_GC06 = ("Le Génie civil t. XLVIII (1906), long profile (pl. {pl}): rail and terrain written on the same plate{pos}. "
             "1906 design; station built at this location (opened in {ouv}).")
TABLE: list[dict] = []


def _added(id_, sta, ln, object, rule, facts, sigma, rationale_sigma, note, cross_check=()):
    TABLE.append(dict(id=id_, station_id=sta, line=ln, object=object, rule=rule, facts=facts, sigma_min=sigma,
                      rationale_sigma=rationale_sigma, note=note, cross_check=list(cross_check)))


def P(id_, sta, ln, object, fact, sigma, rationale, note="", cross_check=()):
    _added(id_, sta, ln, object, "depth", {"value": fact}, sigma, rationale, note, cross_check)


def D(id_, sta, ln, object, f_object, f_ground, sigma, rationale, note="", cross_check=()):
    _added(id_, sta, ln, object, "difference", {"object": f_object, "ground": f_ground}, sigma, rationale, note, cross_check)


def R(id_, sta, ln, object, f_ngf, f_ref, f_object, sigma, rationale, note="", cross_check=()):
    """NGF altitude from a written NGF elevation (f_ngf) and the object − reference difference from the same figure (f_ref = same
    object as f_ngf, same value within 5 cm)."""
    _added(id_, sta, ln, object, "altitude_relative", {"ngf": f_ngf, "ref": f_ref, "object": f_object}, sigma, rationale, note,
            cross_check)


def A(id_, sta, ln, object, facts, sigma, rationale, note="", cross_check=()):
    _added(id_, sta, ln, object, "altitude", {"values": list(facts)}, sigma, rationale, note, cross_check)


# Published depths (RATP bulletins on Histolab, RATP dossiers, Wikipédia)
P("cn_001", "auber", "RER A", "platform", f"{HL}:hl_001", 0.5, "value to the decimetre",
  "RATP bulletin 1971: platforms below street level. The invert (36 m, hl_080) is not used: see discarded.")
P("cn_003", "charles_de_gaulle_etoile", "RER A", "rail", f"{HL}:hl_018", 2.0, "valeur ronde (25 m)",
  "RATP brochure 1971: rail below the ground of the square; no RER A anchor at Étoile.")
P("cn_004", "mabillon", "M10", "platform", f"{HL}:hl_077", 0.5, "value to the centimetre",
  "RATP bulletin 1974: platforms below ground level.")
P("cn_005", "champs_elysees_clemenceau", "M13", "platform", f"{HL}:hl_085", 1.0, "« environ » written",
  "RATP bulletin 1975: M13 platforms below ground level (« environ »).")
P("cn_006", "abbesses", "M12", "platform", f"{HL}:hl_101", 1.0, "integer value",
  "RATP bulletin 1971: platforms below ground level; contradicts the 36 m from Wikipédia (existing anchor).")
P("cn_007", "porte_de_vanves", "M13", "platform", f"{HL}:hl_102", 0.5, "value to the decimetre",
  "RATP bulletin 1969: platforms below ground level (line 14 of the time, today 13).")
P("cn_008", "saint_germain_en_laye", "RER A", "platform", f"{HL}:hl_068", 2.0, "valeur ronde (15 m)",
  "RATP bulletin 1972: platforms of the terminal station below ground level.")
P("cn_009", "richelieu_drouot", "M8", "platform", f"{M8F}:m8_120", 2.0, "round value and « moyenne »",
  "RATP bulletin 1973: M8 and M9 platforms at an average depth of 10 m below the public road.")
P("cn_010", "richelieu_drouot", "M9", "platform", f"{M8F}:m8_120", 2.0, "round value and « moyenne »",
  "RATP bulletin 1973: M8 and M9 platforms at an average depth of 10 m below the public road.")
P("cn_011", "bobigny_pablo_picasso", "M5", "unknown", f"{M5F}:campagne_m5_022", 2.0, "round value, object not stated",
  "Wikipédia: « huit mètres sous la voirie »; object not stated, reference stated (street).")
P("cn_012", "charles_de_gaulle_etoile", "M2", "unknown", f"{HL}:hl_053", 2.0, "round value, object not stated",
  "RATP bulletin 1967: M2 station 15 m below ground level; object not stated.")
P("cn_013", "romainville_carnot", "M11", "unknown", f"{M11F}:campagne_m10_m11_044", 2.0, "object not stated",
  "RATP dossier 2024: station at 26 m relative to street level.")
P("cn_014", "chevilly_larue", "M14", "platform", "campagne_m12_m13_m14_faits:m121314_064", 2.0, "valeur ronde, « environ »",
  "Public inquiry M14 south (2015): platform level at about 20 m; station built (opened in 2024).")
P("cn_015", "opera", "M8", "platform", "campagne_m3_faits:m3_133", 2.0, "valeur ronde (15 m)",
  "Le Génie civil 1903: platforms of the lower station (line 8) 15 m below ground; design, station built.")
# DUP 2013 long profile of the line 11 extension (vertical ground-to-rail-line dimension, written on the profile)
for cid, sta, n in (("cn_020", "serge_gainsbourg", "025"), ("cn_021", "romainville_carnot", "026"),
                    ("cn_022", "montreuil_hopital", "027"), ("cn_023", "rosny_bois_perrier", "029")):
    P(cid, sta, "M11", "rail", f"{M11F}:campagne_m10_m11_{n}", 2.0, "object interpreted (dash-dot line = rail)",
      "DUP 2013 long profile (part E, p. 10): vertical dimension from the terrain to the dash-dot line interpreted as the rail. "
      "Design; station built at this location (opened in 2024).")
# Altitudes whose NGF datum is written
R("cn_030", "gare_de_lyon", "RER A", "platform", "histolab_rer_a_coupes:hlra_048", "histolab_rer_a_coupes:hlra_057",
  "histolab_rer_a_coupes:hlra_051", 0.5, "elevations written to the centimetre",
  "RATP article 1977: invert of the RER station « (12.64) » NGF (fig. 1 p. 87 and text p. 86); the section p. 18 carries the "
  "same invert 12.64 and the platforms 14.90: platform = NGF invert + (platform − invert) from the same section.",
  cross_check=[f"{HL}:hl_040"])
R("cn_032", "gare_de_lyon", "RER D", "platform", f"{HL}:hl_041", "histolab_rer_a_coupes:hlra_056",
  "histolab_rer_a_coupes:hlra_052", 1.0, "identity « plancher SNCF 19,70 NGF » = « dalle 19.70 » of the section, interpreted",
  "RATP article 1977: floor of the SNCF suburban station (current RER D) at 19,70 NGF (text p. 86); the section p. 18 "
  "carries the slab between the RER and SNCF stations at 19.70 and the SNCF platforms at 21.10: platform = 19,70 NGF + (21.10 − 19.70).")
A("cn_031", "la_defense_grande_arche", "RER E", "platform", [f"{EOLE}:eole_coupes_029", f"{EOLE}:eole_coupes_030"], 0.5,
  "two concordant written elevations",
  "IESF 2020, slide 21: « Niveau L » (top of the platform slab), sections A and B of the eastern station approach; "
  "NGF written on the same section (« Eaux basses +26.2 NGF »). Design; station built (opened in 2024).")
# Differences of two elevations written on the same figure (unstated old datum, never converted)
for cid, sta, r, s, sig, word, pos, ouv in (
        ("cn_040", "porte_de_clignancourt", "001", "002", 0.5, "two clear elevations", ", terrain sur l'axe", "1908"),
        ("cn_041", "chateau_rouge", "005", "006", 0.5, "two clear elevations", ", terrain ~27 m away", "1908"),
        ("cn_042", "barbes_rochechouart", "008", "009", 0.5, "two clear elevations", ", terrain ~20 m away", "1908"),
        ("cn_043", "gare_du_nord", "010", "011", 0.5, "two clear elevations", ", terrain ~25 m away", "1908"),
        ("cn_044", "gare_de_l_est", "013", "014", 0.5, "two clear elevations", ", terrain sur l'axe", "1908"),
        ("cn_045", "chateau_d_eau", "016", "017", 1.0, "terrain more than 40 m away", ", terrain ~50 m away", "1908"),
        ("cn_046", "reaumur_sebastopol", "020", "021", 1.0, "terrain more than 40 m away", ", terrain ~58 m away", "1908"),
        ("cn_047", "etienne_marcel", "022", "023", 0.5, "two clear elevations", ", terrain ~25 m away", "1908"),
        ("cn_048", "chatelet", "026", "027", 0.5, "two clear elevations", ", terrain ~35 m away", "1908"),
        ("cn_049", "cited", "028", "029", 0.5, "two clear elevations", ", terrain ~15 m away", "1910"),
        ("cn_050", "saint_michel", "030", "031", 1.0, "two written terrain values (35,32 and 33,82)", ", terrain ~40 m away", "1910"),
        ("cn_051", "odeon", "033", "034", 0.5, "two clear elevations", ", terrain ~25 m away", "1910"),
        ("cn_052", "saint_sulpice", "037", "038", 1.0, "rail read as 28.32 or 28.39", ", terrain ~37 m away", "1910"),
        ("cn_053", "saint_placide", "039", "040", 1.0, "terrain more than 40 m away", ", terrain ~45 m away", "1910"),
        ("cn_054", "vavin", "043", "044", 1.0, "terrain ~40 m away", ", terrain ~40 m away", "1910"),
        ("cn_055", "raspail", "045", "046", 0.5, "two clear elevations", ", terrain ~30 m away", "1909"),
        ("cn_056", "denfert_rochereau", "047", "048", 1.0, "first digit of the terrain faint", ", terrain sur l'axe", "1909"),
        ("cn_057", "alesia", "050", "051", 1.0, "terrain ~40 m away", ", terrain ~40 m away", "1909"),
        ("cn_058", "porte_d_orleans", "052", "053", 0.5, "two clear elevations", ", terrain ~25 m away", "1909")):
    D(cid, sta, "M4", "rail", f"{GC06}:gc06_m4_{r}", f"{GC06}:gc06_m4_{s}", sig, word,
      NOTE_GC06.format(pl="XXVI", pos=pos, ouv=ouv),
      cross_check=[f"{M4F}:campagne_m4_051", f"{M4F}:campagne_m4_052", f"{M4F}:campagne_m4_054"] if sta == "gare_du_nord"
      else [f"{M4F}:campagne_m4_058"] if sta == "gare_de_l_est" else [])
for cid, sta, r, s, sig, word, pos, ouv in (
        ("cn_060", "oberkampf", "078", "079", 1.0, "rail read as 26.68 (26 or 25)", ", terrain ~15 m away", "1907"),
        ("cn_061", "breguet_sabin", "081", "082", 0.5, "two clear elevations", ", terrain sur l'axe", "1906"),
        ("cn_062", "quai_de_la_rapee", "084", "085", 0.5, "two clear elevations", ", terrain ~10 m away; open-air station", "1906"),
        ("cn_063", "gare_d_austerlitz", "086", "087", 0.5, "two clear elevations",
         ", terrain ~30 m away; station on a viaduct: rail ABOVE the terrain, negative depth", "1906")):
    D(cid, sta, "M5", "rail", f"{GC06}:gc06_m4_{r}", f"{GC06}:gc06_m4_{s}", sig, word, NOTE_GC06.format(pl="XXVII", pos=pos, ouv=ouv),
      cross_check=[f"{M5F}:campagne_m5_006"] if sta == "gare_d_austerlitz" else [f"{M5F}:campagne_m5_010"] if sta == "quai_de_la_rapee" else [])
D("cn_064", "gare_du_nord", "M5", "rail", f"{M4F}:campagne_m4_053", f"{M4F}:campagne_m4_051", 1.0,
  "point of the M5 loop under the M4 station, position relative to the M5 platforms not stated",
  "Le Génie civil t. XLVIII (1906), fig. 10 (section AA'B): M5 rail and ground written on the same section. Design; loop built (1907).")
D("cn_070", "gare_de_lyon", "M1", "rail", f"{HGC}:hgc1900_m1_063", f"{HGC}:hgc1900_m1_064", 1.0,
  "meaning of the elevation in brackets (ground) not stated",
  "Hervieu 1903, fig. 8 (section AB): « Rails 28.25 » and « (34.80) » above the roadway of the boulevard Diderot. "
  "Station rebuilt in 1903 (tracks and platforms), 1900 infrastructure retained according to Hervieu p. 39.",
  cross_check=[f"{HGC}:hgc1900_m1_065"])
D("cn_071", "saint_jacques", "M6", "platform", f"{M6F}:m6_099", f"{M6F}:m6_101", 1.5,
  "ground of the entrance kiosk, not the roadway; terrain at 54,96 on fig. 12 of the Génie civil (1.5 m lower)",
  "Hervieu 1903, fig. 17 (entrance of the Place Saint-Jacques station, plan at 1/250): platform and kiosk ground written on the same plan.",
  cross_check=["genie_civil_1903_m3_m6:gc03_m3m6_010"])
D("cn_080", "musee_d_orsay", "RER C", "rail", f"{GC98}:gc98_rerc_048", f"{GC98}:gc98_rerc_049", 1.0,
  "two written roadways (quai d'Orsay, rue de Lille); current rail level not verified",
  "Le Génie civil t. XXXIV (1899), fig. 2-3: « Rail 28.20 » (plan, repeated on the section fig. 3) and roadway of the quai d'Orsay. "
  "Design; 1900 station, RER C tracks since 1979 in the same basement.", cross_check=[f"{GC98}:gc98_rerc_050", f"{GC98}:gc98_rerc_052"])
D("cn_081", "saint_michel_notre_dame", "RER C", "rail", f"{GC98}:gc98_rerc_073", f"{GC98}:gc98_rerc_074", 1.0,
  "roadway or pavement of the quay; box widened in 1979-1988",
  "Le Génie civil t. XXXIV (1899), fig. 7: « Rails (28.17) » and roadway of the quai Saint-Michel on the same section. "
  "Design; 1900 station, current RER C platforms in the same box.")
D("cn_082", "boulainvilliers", "RER C", "rail", f"{GC98}:gc98_rerc_008", f"{GC98}:gc98_rerc_009", 1.0,
  "position of profile P. 8 + 89 within the station inferred from the chainage",
  "Le Génie civil t. XXXIII (1898), fig. 6-11: rails and terrain of the cross profile P. 8 + 89 m (attachment corrected "
  "by the Reader). Design; station built (1900).", cross_check=[f"{GC98}:gc98_rerc_001", f"{GC98}:gc98_rerc_002"])
D("cn_083", "nation", "RER A", "rail", "histolab_rer_a_coupes:hlra_001", "histolab_rer_a_coupes:hlra_003", 1.0,
  "roadway followed by « ENV. » on the figure",
  "RATP brochure 1971, section « Station NATION »: « RAIL (24,09) » and place de la Nation « (49,38) ENV. » on the same "
  "figure; text of the same brochure: rail 25 m below the public road (hl_015).",
  cross_check=[f"{HL}:hl_015", "histolab_rer_a_coupes:hlra_002"])
D("cn_084", "nation", "M2", "rail", "histolab_rer_a_coupes:hlra_005", "histolab_rer_a_coupes:hlra_003", 1.0,
  "roadway followed by « ENV. » on the figure",
  "RATP brochure 1971, section « Station NATION »: « RAIL (43,58) » of line 2 (caisson under the square) and square "
  "« (49,38) ENV. » on the same figure.")
GC03 = "genie_civil_1903_m3_m6"
D("cn_085", "opera", "M3", "rail", f"{GC03}:gc03_m3m6_017", f"{GC03}:gc03_m3m6_016", 0.5, "two clear elevations",
  "Le Génie civil t. XLII (1903), fig. 8 (shared Opéra structure): « Rail (29,73) » of line 3 and « Sol (36,22) ». "
  "Design; station built (1904).")
D("cn_086", "reaumur_sebastopol", "M3", "rail", f"{GC03}:gc03_m3m6_027", f"{GC03}:gc03_m3m6_025", 0.5,
  "two clear elevations (24,28 kept, 24,08 on fig. 17)",
  "Le Génie civil t. XLII (1903), fig. 18: line 3 rail and « Sol (35,63) » at the crossing of lines 3 and 4. Design; built.")
D("cn_087", "reaumur_sebastopol", "M4", "rail", f"{GC03}:gc03_m3m6_026", f"{GC03}:gc03_m3m6_025", 0.5, "two clear elevations",
  "Le Génie civil t. XLII (1903), fig. 17-18: line 4 rail and « Sol (35,63) » at the crossing. Design; built (1908).")
D("cn_088", "passy", "M6", "rail", f"{GC03}:gc03_m3m6_001", f"{GC03}:gc03_m3m6_003", 1.0,
  "object of the « sol » (48,30) not named (foot of the entrance staircase)",
  "Le Génie civil t. XLII (1903), fig. 6: « Rail (43,00) » and (48,30) on the terrain line at the top of the staircase. "
  "Design; station built (1903).", cross_check=[f"{GC03}:gc03_m3m6_002"])
D("cn_089", "saint_jacques", "M6", "rail", f"{GC03}:gc03_m3m6_008", f"{GC03}:gc03_m3m6_010", 1.0,
  "two possible « sol » levels (54,96 terrain; 56,45 top of the structure)",
  "Le Génie civil t. XLII (1903), fig. 11-12: « Rail (51,46) » and terrain (54,96) on either side of the station. Design; built.",
  cross_check=[f"{GC03}:gc03_m3m6_009", f"{GC03}:gc03_m3m6_011"])
# Elevation below the « 0 » of the section (ground at the station), document supplied by the user (D-020)
P("cn_090", "villejuif_gustave_roussy", "M14", "platform", f"{VGR}:gpe_plaquette_vgr_p1_3", 1.0, "« 0 m » reference of the section interpreted as the ground",
  "SGP brochure 2020: « QUAIS LIGNE 14 / -36,77 m » below the 0 of the section (ground at the station). Design; station opened in 2024.",
  cross_check=[f"{VGR}:gpe_plaquette_vgr_p1_1"])

# Line 13 extension to Asnières (RATP bulletin of April 1977, dimensioned station plans, unstated datum)
CM13 = "campagne_complement_m12_m13_faits"
D("cn_091", "gabriel_peri", "M13", "rail", f"{CM13}:cm1213_070", f"{CM13}:cm1213_073", 1.0,
  "elevations read on a plan by the Documentalist, not reviewed by a Reader",
  "RATP bulletin 1977, plan of the « Asnières-Gennevilliers I » station: rail and ground of the south entrance written on the same "
  "plan. 1977 design; station opened in 1980 at this location.")
D("cn_092", "mairie_de_clichy", "M13", "platform", f"{CM13}:cm1213_077", f"{CM13}:cm1213_079", 1.0,
  "elevations read on a plan by the Documentalist, not reviewed by a Reader",
  "RATP bulletin 1977, plan of « Clichy-Centre »: platform and ground of an entrance written on the same plan. 1977 design; "
  "station opened in 1980 at this location.")

# ------------------------------------------------ user contributions (D-022): « ap_ » candidates, separate batch
EIA, GP = "apport_eole_eia_2018", "apport_gares_poles"
# Eole 2018 impact study, fig. 52 (section of the Porte Maillot station, 1/100, « SELON GC NGF + 20.00 » written)
A("ap_001", "porte_maillot", "RER E", "rail", [f"{EIA}:{EIA}_068"], 0.5, "clear elevation, NGF written on the figure",
  "Eole 2018 impact study, fig. 52 p. 29: « +10.85 Z Rail » on a section where the NGF datum is written. 2018 "
  "design; station opened in 2024 at this location. First written rail at Porte Maillot (the current support comes from round "
  "published depths).", cross_check=[f"{EIA}:{EIA}_069", f"{EIA}:{EIA}_078"])
A("ap_002", "porte_maillot", "M1", "platform", [f"{EIA}:{EIA}_077"], 0.5, "clear elevation, NGF written on the figure",
  "Eole 2018 impact study, fig. 52 p. 29: « +28.130 Quai Métro » in the vault of the line 1 station "
  "(existing), same section as ap_001.")
A("ap_003", "porte_maillot", "M1", "rail", [f"{EOLE}:eole_coupes_002"], 2.0,
  "attribution of the structure to line 1 inferred from its position, confirmed by the 2018 section (metro platform 28,13 "
  "1.09 m above); sigma of 2 m proposed by the night Verifier (ancrages_campagne_nuit_b.md)",
  "Opinion of the Autorité environnementale 2015, fig. 4 p. 8: « 27.04 IGN 69 » on the track line between the two platforms "
  "of the double-vault structure. Set aside during the night for lack of a reliable attribution; the Eole 2018 section (ap_002) "
  "names the line 1 platform in the same structure.")
# Eole 2018 impact study, fig. 94 p. 58 (table of CNIT / Eole levels, IGN 69 written)
A("ap_004", "la_defense_grande_arche", "RER E", "platform", [f"{EIA}:{EIA}_013"], 1.0,
  "schematic table with two internal errors (level D, G-H offset); 0.5 m disagreement with cn_031 (IESF 2020)",
  "Eole 2018 impact study, fig. 94 p. 58: « Niv L > QUAI EOLE +25.92 IGN 69 ». 2018 design; station opened in "
  "2024. Against 25,46 and 25,40 from the IESF 2020 section (cn_031), a more recent document closer to the structure "
  "as built: both are kept (rule for sources in disagreement).",
  cross_check=[f"{EIA}:{EIA}_001", f"{EIA}:{EIA}_029"])
A("ap_005", "la_defense_grande_arche", "RER A", "platform", [f"{EIA}:{EIA}_017"], 0.5, "elevation written in the text, to the centimetre",
  "Eole 2018 impact study, p. 48: RER A platform « +38.01 m NGF – niveau fini » (existing structure), arrival of the "
  "interchange with Eole. No current RER A support at La Défense.")
# Same study, fig. 47 p. 25 (chambers of the HSL west junction): datum not written, only the difference is used
D("ap_006", "saint_lazare", "M14", "rail", f"{EIA}:{EIA}_097", f"{EIA}:{EIA}_096", 2.0,
  "datum not written, « env », blurred reading (confidence 0,45); terrain written on the section of chamber D, the section "
  "of line 14 giving 31,83 env (not recorded as a fact)",
  "Eole 2018 impact study, fig. 47 p. 25: rail (dashed) of the line 14 Saint-Lazare station « +12,66env » "
  "and natural terrain « +31,84 env » on the same figure. Existing station.",
  cross_check=[f"{EIA}:{EIA}_098"])
D("ap_007", "saint_lazare", "M13", "unknown", f"{EIA}:{EIA}_099", f"{EIA}:{EIA}_096", 2.0,
  "object not stated (platform or track), datum not written, « env », 20,47 env on another section",
  "Eole 2018 impact study, fig. 47 p. 25: « +21,04 env » on the floor of the vault « METRO LIGNE 13 STATION "
  "SAINT-LAZARE » and natural terrain « +31,84 env » from the same section. Existing station.")

# ------------------------------- second wave of contributions (D-022): candidates ap_008 and following, batch campagne_apports2
L2A, L2B, L3, L15S, NAV = ("apport_avp_l14n_livret2_a", "apport_avp_l14n_livret2_b", "apport_avp_l14n_livret3",
                           "apport_avp_l15s_livret2", "apport_navigateur_divers")
NOTE_PLATFORM = ("Rail = platform − model platform height ({h}, conversion from `pipeline.inference.anchors`, uncertainty "
             "0.1 m; platform height not written by the document for this elevation).")
A("ap_008", "saint_denis_pleyel", "M14", "platform", [f"{L2B}:{L2B}_005"], 0.5, "elevation written to the centimetre, NGF written",
  "AVP of the Société du Grand Paris 2017, booklet 2, p. 154 (p. 348 of the booklet): « Niveau N -4 (+ 9,50 m NGF) - quais », "
  "level shared by the platforms of lines 14, 15, 16 and 17. 2017 design; station opened in 2024 at this location. "
  + NOTE_PLATFORM.format(h="line 14: 0,85 m") + " The current support (9,2) is not a platform elevation: it is the median of two "
  "published depths (Wikipédia 27 m to the rail, sortiraparis 28 m to the platform) applied to the model's IGN ground (37,2). "
  "Cross-checks: ground floor at +37,50 NGF (p. 153) and « quais à -28,00 m /TN » (p. 155), i.e. 37,50 − 28,00 = 9,50; "
  "« 28,0 m » from the deepest platform to the forecourt (booklet 3, p. 22); rail measured at 8,3 on the profile (booklet 3, p. 29, "
  "measurement on a drawing, D-015: cross-check only).",
  cross_check=[f"{L2B}:{L2B}_008", f"{L2B}:{L2B}_001", f"{L3}:{L3}_p22_1", f"{L3}:{L3}_p29_3", f"{L3}:{L3}_p29_4"])
A("ap_009", "sevran_beaudottes", "RER B", "rail", [f"{L2A}:{L2A}_039"], 1.0,
  "object interpreted: « Niveau S1 » named with the platforms, but the section p. 177 places it at the rail; value to the decimetre; "
  "if it were the top of the platform, the rail would be at 47,9 (deviation 1.1 m)",
  "AVP of the Société du Grand Paris 2017, booklet 2, p. 152: « deux quais du RER B (Niveau S1 – 49,0 m NGF) », existing RER B "
  "station in a box structure. Object chosen: the rail. Reason: p. 177, the invert of the projected under-track passage is at "
  "42.38, « 7.72 m sous les quais » and « 6,57 m du Z rail », hence platform 50,10 and rail 48,95 in the datum of p. 177 "
  "(not written; the SNCF passage is at 42,54 NGF p. 158, same order). The 49,0 is 0.05 m from the rail computed this way and "
  "1.1 m from the top of the platform (platform height 1,15 m, p. 175). Station entrance at +56,30 NGF (p. 150): rail 7.3 m "
  "below the entrance. Existing structure.",
  cross_check=[f"{L2A}:{L2A}_062", f"{L2A}:{L2A}_063", f"{L2A}:{L2A}_064", f"{L2A}:{L2A}_055", f"{L2A}:{L2A}_038",
               f"{L2A}:{L2A}_037"])
A("ap_010", "sevran_livry", "RER B", "platform", [f"{L2A}:{L2A}_011", f"{L2A}:{L2A}_012"], 1.0,
  "range across three platforms (56,25 to 57,67); unequal platform heights (0,55 to 1,15 m above the rail, p. 140): "
  "the model platform height is only an approximation",
  "AVP of the Société du Grand Paris 2017, booklet 2, p. 122: « altimétries des trois quais du RER B oscillent entre "
  "56,25 mètres NGF et 57,67 mètres NGF »; existing RER B station, at the surface. Value = middle of the range. "
  + NOTE_PLATFORM.format(h="RER B: 1,10 m") + " With the heights written on p. 140 and the platforms of figure 21 (p. 141, "
  "datum not written: 56,75; 57,32; 57,60), the rail would rather be around 56,2 to 56,5. Existing structure.",
  cross_check=[f"{L2A}:{L2A}_013", f"{L2A}:{L2A}_014", f"{L2A}:{L2A}_015", f"{L2A}:{L2A}_016", f"{L2A}:{L2A}_034",
               f"{L2A}:{L2A}_035", f"{L2A}:{L2A}_008"])
A("ap_011", "saint_maur_creteil", "RER A", "platform", [f"{L15S}:{L15S}_p64_1"], 0.5, "elevation written to the centimetre, NGF written",
  "AVP of line 15 Sud (Société du Grand Paris 2016), booklet 2, p. 64: RER A platforms « à 44.40NGF »; same elevation "
  "p. 62 (« +5.80m / 44.40 NGF » above the ground floor). Existing station (1969), on a viaduct. "
  + NOTE_PLATFORM.format(h="RER A: 1,10 m") + " Same value as the current support (v4_ra_004, Wikipédia): independent primary "
  "source, nothing changes if it enters.",
  cross_check=[f"{L15S}:{L15S}_p62_1", f"{L15S}:{L15S}_p56_1", f"{L15S}:{L15S}_p69_4"])
D("ap_012", "porte_de_saint_cloud", "M9", "rail", f"{NAV}:andd_gc1921_017", f"{NAV}:andd_gc1921_016", 1.0,
  "two grounds written on the section (36,200 on the left, 36,100 on the right); 1923 construction not compared with the design",
  "Le Génie civil t. LXXVIII (19 mars 1921), fig. 5 p. 248: cross section of the Porte de Saint-Cloud station, "
  "« R.(27,48) » under the tracks and ground « (36,200) » on the same figure (unstated old datum, no conversion). "
  "1921 design (five tracks and three platforms drawn); station later opened at this location (1923).",
  cross_check=[f"{NAV}:andd_gc1921_018"])

# ----------------------------------------------------------------------------------------------- discarded facts
# (category, reason, [facts]): examinable facts that do not enter, with the reason (report, « discarded » section).
DISCARDED: list[tuple[str, str, list[str]]] = [
    ("object not in the list", "invert of a cavern station 20 m high: invert-to-rail offset unknown (inverted vault), "
     "the +0.7 m rule does not apply; 4 m inconsistent with platform hl_001 if it is applied", [f"{HL}:hl_080"]),
    ("object not in the list", "excavation bottom, earthworks, foundation, diaphragm wall or shaft: not a rail object",
     [f"{HL}:hl_031", f"{HL}:hl_037", f"{HL}:hl_042", "campagne_m3_faits:m3_064", "campagne_m3_faits:m3_128",
      f"{M4F}:campagne_m4_027", f"{M4F}:campagne_m4_090", f"{M6F}:m6_112", "campagne_m7_faits:m7_071", "campagne_m7_faits:m7_075",
      "campagne_m7_faits:m7_078", "campagne_m9_faits:m9_036", "campagne_rer_a_faits:campagne_rer_a_043",
      "campagne_rer_c_faits:rer_c_c_012", "campagne_rer_c_faits:rer_c_c_013", "campagne_rer_c_faits:rer_c_c_023",
      "campagne_rer_d_e_faits:rer_de_004", "campagne_rer_d_e_faits:rer_de_007", "campagne_rer_d_e_faits:rer_de_022",
      "campagne_rer_d_e_faits:rer_de_023", "campagne_rer_d_e_faits:rer_de_024", "campagne_rer_d_e_faits:rer_de_034",
      "campagne_rer_d_e_faits:rer_de_038", f"{EOLE}:eole_coupes_014", f"{EOLE}:eole_coupes_040", f"{EOLE}:eole_coupes_041",
      f"{EOLE}:eole_coupes_042", f"{EOLE}:eole_coupes_043", f"{EOLE}:eole_coupes_047", f"{EOLE}:eole_coupes_048",
      f"{EOLE}:eole_coupes_049", f"{EOLE}:eole_coupes_050", f"{EOLE}:eole_coupes_051",
      "campagne_m12_m13_m14_faits:m121314_047", "campagne_m12_m13_m14_faits:m121314_048",
      "campagne_m12_m13_m14_faits:m121314_067", "campagne_m12_m13_m14_faits:m121314_069",
      f"{M11F}:campagne_m10_m11_048", "campagne_rer_b_faits:rer_b_c_001", f"{GC06}:gc06_m4_072",
      "campagne_rer_a_faits:campagne_rer_a_007", "campagne_rer_a_faits:campagne_rer_a_013"]),
    ("object not in the list", "interior level (hall, mezzanine, corridor, landing, entrance), not the platform or the rail",
     [f"{HL}:hl_002", f"{HL}:hl_097", "campagne_m2_faits:m2_114", "campagne_m2_faits:m2_115", "campagne_m2_faits:m2_116",
      f"{M6F}:m6_083", f"{M6F}:m6_084", f"{M6F}:m6_100", f"{EOLE}:eole_coupes_046", "campagne_rer_d_e_faits:rer_de_036",
      "auber_couloirs_faits:auber_c_024", "histolab_m7_villejuif:hm7_032", "histolab_m7_villejuif:hm7_033",
      "histolab_m7_villejuif:hm7_034", "histolab_m7_villejuif:hm7_006", "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_2",
      "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_7", "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_13"]),
    ("object and reference unknown", "object not stated and reference not stated (or whole volume, order of magnitude)",
     [f"{HL}:hl_028", f"{HL}:hl_039", f"{HL}:hl_095", f"{HL}:hl_103", "campagne_m7_faits:m7_031", "campagne_m7_faits:m7_032",
      "campagne_m9_faits:m9_001", "campagne_rer_d_e_faits:rer_de_025", "campagne_rer_d_e_faits:rer_de_029",
      f"{EOLE}:eole_coupes_025", "rer_a_gare_de_lyon_val_de_fontenay:rer_a_gdl_vdf_011",
      "campagne_m12_m13_m14_faits:m121314_062", f"{M4F}:campagne_m4_019", f"{M4F}:campagne_m4_028", f"{M4F}:campagne_m4_029",
      f"{M4F}:campagne_m4_089", "campagne_rer_c_faits:rer_c_c_002", "campagne_rer_c_faits:rer_c_c_001"]),
    ("bound", "bound (« plus de », « au moins », water table below the invert), not a value",
     [f"{M4F}:campagne_m4_013", f"{M4F}:campagne_m4_014", "auber_couloirs_faits:auber_c_013",
      "etoile_interieur_faits:etoile_int_f043", "campagne_rer_d_e_faits:rer_de_015", f"{EOLE}:eole_coupes_026",
      "campagne_m9_faits:m9_005", "campagne_rer_d_e_faits:rer_de_031"]),
    ("measured on an image", "value measured on a drawing, not a written elevation (D-015)",
     ["campagne_rer_d_e_faits:rer_de_005", "campagne_rer_d_e_faits:rer_de_006", f"{EOLE}:eole_coupes_021",
      f"{EOLE}:eole_coupes_022", f"{EOLE}:eole_coupes_023", f"{EOLE}:eole_coupes_052"]),
    ("viaduct", "height of the rail above the terrain (viaduct) given by a single vertical dimension, not by the rail AND the ground written",
     [f"{M11F}:campagne_m10_m11_018", f"{M11F}:campagne_m10_m11_030", "campagne_m8_faits:m8_133"]),
    ("line point", "tunnel point outside the station (ramp, branch, tunnel portal, depot)",
     ["campagne_m7_faits:m7_055", "campagne_m7_faits:m7_057", "campagne_m7_faits:m7_060", "campagne_m7_faits:m7_062",
      "campagne_m7_faits:m7_068", f"{M11F}:campagne_m10_m11_031", "histolab_m7_villejuif:hm7_007",
      "histolab_m7_villejuif:hm7_011", "histolab_m7_villejuif:hm7_013", "histolab_m7_villejuif:hm7_014",
      f"{GC98}:gc98_rerc_012", f"{GC98}:gc98_rerc_013", f"{GC98}:gc98_rerc_014", f"{GC98}:gc98_rerc_015",
      f"{GC98}:gc98_rerc_016", f"{GC98}:gc98_rerc_017", f"{GC98}:gc98_rerc_018", f"{GC98}:gc98_rerc_019",
      f"{GC98}:gc98_rerc_020", f"{GC98}:gc98_rerc_021", f"{GC98}:gc98_rerc_022", f"{GC98}:gc98_rerc_023",
      f"{GC98}:gc98_rerc_024", f"{GC98}:gc98_rerc_025", f"{GC98}:gc98_rerc_026", f"{GC98}:gc98_rerc_028",
      f"{GC98}:gc98_rerc_066", f"{GC98}:gc98_rerc_068", f"{GC98}:gc98_rerc_077", f"{GC98}:gc98_rerc_082",
      f"{GC06}:gc06_m4_059", f"{GC06}:gc06_m4_061"]),
    ("datum not written", "elevation without a ground written on the same figure, in an old or unstated datum: no difference possible, "
     "nor NGF altitude (never any conversion)",
     [f"{HL}:hl_081", f"{HL}:hl_096", f"{M4F}:campagne_m4_055", f"{M4F}:campagne_m4_056",
      f"{M4F}:campagne_m4_059", f"{M4F}:campagne_m4_060",
      f"{M5F}:campagne_m5_007", f"{M5F}:campagne_m5_012", f"{M5F}:campagne_m5_013",
      f"{M5F}:campagne_m5_015", f"{M6F}:m6_081", f"{M6F}:m6_082", "auber_couloirs_faits:auber_c_026",
      "auber_couloirs_faits:auber_c_027", "histolab_m7_villejuif:hm7_001",
      f"{GC06}:gc06_m4_003", f"{GC06}:gc06_m4_004", f"{GC06}:gc06_m4_049", f"{GC06}:gc06_m4_054", f"{GC06}:gc06_m4_055",
      f"{GC06}:gc06_m4_057", f"{GC06}:gc06_m4_058", f"{GC06}:gc06_m4_064", f"{GC06}:gc06_m4_080", f"{GC06}:gc06_m4_083",
      f"{GC06}:gc06_m4_092", "campagne_m3_faits:m3_131", f"{HGC}:hgc1900_m1_070", "campagne_m1_faits:campagne_m1_029",
      "campagne_m2_faits:m2_105", "campagne_m1_faits:campagne_m1_021"]),
    ("ground too far away or doubtful", "terrain written more than 60 m from the station, or doubtful terrain or rail figure "
     "(« partiel » opinion of the Reader)",
     [f"{GC06}:gc06_m4_018", f"{GC06}:gc06_m4_019", f"{GC06}:gc06_m4_035", f"{GC06}:gc06_m4_036", f"{GC06}:gc06_m4_041",
      f"{GC06}:gc06_m4_042", f"{GC06}:gc06_m4_076", f"{GC06}:gc06_m4_077", f"{GC06}:gc06_m4_088", f"{GC06}:gc06_m4_089",
      f"{GC06}:gc06_m4_090", f"{GC06}:gc06_m4_091", f"{GC06}:gc06_m4_007", f"{GC06}:gc06_m4_012", f"{GC06}:gc06_m4_015",
      f"{GC06}:gc06_m4_032"]),
    ("structure modified", "Les Halles station (M4) rebuilt and moved in 1977: the 1906 elevation no longer describes the structure",
     [f"{GC06}:gc06_m4_024", f"{GC06}:gc06_m4_025"]),
    ("structure modified", "station designed in 2013 then moved (La Boissière, Ae opinion 2016)", [f"{M11F}:campagne_m10_m11_028",
                                                                                                f"{M11F}:campagne_m10_m11_023"]),
    ("station missing or closed", "closed station without an identifier (Arsenal) or structure not built",
     [f"{GC06}:gc06_m4_093", f"{GC06}:gc06_m4_094", "campagne_m1_faits:campagne_m1_118", "campagne_m1_faits:campagne_m1_119",
      "campagne_m1_faits:campagne_m1_120", "campagne_m1_faits:campagne_m1_127"]),
    ("station missing or closed", "line missing from the model (Grand Paris Express L15, L16, L17, L18) or generic value "
     "sans station", [f"{M4F}:campagne_m4_025", f"{M4F}:campagne_m4_026", "campagne_rer_b_faits:rer_b_c_039",
                      "gpe_plaquette_vgr:gpe_plaquette_vgr_p1_2", "gpe_plaquette_vgr:gpe_plaquette_vgr_p1_4",
                      "gpe_plaquette_vgr:gpe_plaquette_vgr_p2_1", "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_9",
                      "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_5", "gpe_avpm_l18_livret2:gpe_avpm_l18_livret2_p29_47",
                      "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p40_1",
                      "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_1", "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_2",
                      "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_3", "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_4",
                      "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_5", "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p43_6",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p2_1", "gpe_portfolio_2021:gpe_portfolio_2021_p2_2",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p5_1", "gpe_portfolio_2021:gpe_portfolio_2021_p6_1",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p7_1", "gpe_portfolio_2021:gpe_portfolio_2021_p11_1",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p12_1", "gpe_portfolio_2021:gpe_portfolio_2021_p13_1",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p8_1", "gpe_portfolio_2021:gpe_portfolio_2021_p9_1",
                      "gpe_portfolio_2021:gpe_portfolio_2021_p10_1"]),
    ("corrected by a Reader", "fact corrected or contradicted by a Reader (field `correction`): the Reader's version is used, "
     "or nothing", ["campagne_rer_c_faits:rer_c_c_007", "campagne_rer_c_faits:rer_c_c_008", "campagne_rer_c_faits:rer_c_c_011",
                 "campagne_rer_c_faits:rer_c_c_019", "campagne_rer_d_e_faits:rer_de_001", "campagne_rer_d_e_faits:rer_de_002",
                 "campagne_rer_d_e_faits:rer_de_003"]),
    ("doubt", "« parvis » reference of La Défense (artificial slab) with unpublished altitude; the model ground is the "
     "IGN terrain: the NGF elevation of the platform (cn_031) is kept instead", ["campagne_rer_d_e_faits:rer_de_014"]),
    ("doubt", "Étoile - Dauphine branch under the M1 and M6 tracks, crossing point not specified",
     ["etoile_interieur_faits:etoile_int_f036"]),
    ("doubt", "rounded 2013 design values (20 or 25 m); the profile elevation from the same document (cn_020 to cn_023) replaces them",
     [f"{M11F}:campagne_m10_m11_020", f"{M11F}:campagne_m10_m11_021", f"{M11F}:campagne_m10_m11_022"]),
    ("doubt", "ground of the Orsay station: rue de Lille and rue de Bellechasse, cross-check only (cn_080 counts from the platform)",
     [f"{GC98}:gc98_rerc_051"]),
    ("object not in the list", "length, gallery, water table, screed, top of structure, deck, floor or volume: not a rail object",
     [f"{HL}:hl_032", "campagne_m3_faits:m3_139", "campagne_m8_faits:m8_123",
      f"{GC98}:gc98_rerc_054", f"{GC98}:gc98_rerc_069", f"{GC98}:gc98_rerc_075", f"{GC06}:gc06_m4_065", f"{GC06}:gc06_m4_067",
      "histolab_m7_villejuif:hm7_012", "rer_a_gare_de_lyon_val_de_fontenay:rer_a_gdl_vdf_014",
      "genie_civil_1903_m3_m6:gc03_m3m6_018", "genie_civil_1903_m3_m6:gc03_m3m6_033", "histolab_rer_a_coupes:hlra_058",
      "campagne_m2_faits:m2_108"]),
    ("object not in the list", "interior level (hall, concourse, technical level) of a section of Gare de Lyon or Nation",
     ["histolab_rer_a_coupes:hlra_053", "histolab_rer_a_coupes:hlra_054", "histolab_rer_a_coupes:hlra_055",
      "histolab_rer_a_coupes:hlra_044"]),
    ("dimension type", "dimension of a 1900 station type (rail - invert, rail - girders), not a station",
     ["campagne_m1_faits:campagne_m1_023", "campagne_m1_faits:campagne_m1_033", f"{HGC}:hgc1900_m1_041",
      f"{HGC}:hgc1900_m1_053", "gpe_avp_l15sud_livret1:gpe_avp_l15sud_livret1_p41_1"]),
    ("sol seul", "ground or roadway elevation without a usable rail or platform elevation on the same figure",
     ["campagne_rer_d_e_faits:rer_de_037", f"{EOLE}:eole_coupes_001", f"{EOLE}:eole_coupes_044", f"{GC98}:gc98_rerc_079",
      f"{GC98}:gc98_rerc_080", "histolab_m7_villejuif:hm7_030", "histolab_m7_villejuif:hm7_031"]),
    ("datum not written", "level without a written datum or ground on the same figure (Miromesnil, Champs-Élysées M13, Opéra, relative "
     "offset between two structures)", [f"{HL}:hl_069", f"{HL}:hl_070", f"{HL}:hl_082", "campagne_m3_faits:m3_110",
                                      "histolab_rer_a_coupes:hlra_039", "histolab_rer_a_coupes:hlra_040",
                                      "histolab_rer_a_coupes:hlra_042"]),
    ("datum not written", "Auber: elevations in a local datum of the section (rail 1,70, platform 2,80), without a written ground: no "
     "anchor without arbitration", ["histolab_rer_a_coupes:hlra_017", "histolab_rer_a_coupes:hlra_018"]),
    ("datum not written", "Corvisart: rail and platform written, no ground on the figure", ["genie_civil_1903_m3_m6:gc03_m3m6_013",
     "genie_civil_1903_m3_m6:gc03_m3m6_014", "genie_civil_1903_m3_m6:gc03_m3m6_015"]),
    ("line point", "service connection or tunnel point outside a station (Nation, Auber - Scribe)",
     ["histolab_rer_a_coupes:hlra_006", "histolab_rer_a_coupes:hlra_007", "genie_civil_1903_m3_m6:gc03_m3m6_031",
      "genie_civil_1903_m3_m6:gc03_m3m6_032"]),
    ("doubt", "line 3 rail at Réaumur read as 24,08 on fig. 17 versus 24,28 on fig. 18: the Reader keeps 24,28 (cn_086)",
     ["genie_civil_1903_m3_m6:gc03_m3m6_028"]),
    ("bound", "ticket hall more than 8 m above the M2 platform (bound)", ["etoile_interieur_faits:etoile_int_f044"]),
    ("station missing or closed", "line missing from the model (line 15 station at Les Agnettes)",
     ["campagne_complement_m12_m13_faits:cm1213_039"]),
    ("object not in the list", "distance from the tunnel vault to the périphérique, control room of an elevated station: "
     "not a rail object of a station", ["campagne_complement_m12_m13_faits:cm1213_063",
                                            "campagne_complement_m12_m13_faits:cm1213_064"]),
    ("line point", "former terminal loop under the parc Monceau, outside the station",
     ["campagne_complement_m12_m13_faits:cm1213_081"]),
    ("confirmation", "Gabriel Péri platform (21,43): same plan as the kept rail (cn_091), 0.85 m above, consistent",
     ["campagne_complement_m12_m13_faits:cm1213_071"]),
    # ---------------------------------------------------------------- user contributions (D-022)
    ("object not in the list", "contributions: written interior level (levels K, M, N and mezzanine J of La Défense, sunken courtyard "
     "of the CNIT, Transilien corridor, intermediate finished floors and walkways of Porte Maillot, N-2 of Magenta, Alsace hall "
     "and 50 rue d'Alsace, intermediate level of the Eole stations): material for the interiors, not a rail support",
     [f"{EIA}:{EIA}_{n}" for n in ("012", "014", "015", "016", "018", "019", "021", "026", "055",
                                   "071", "072", "073", "074", "075")]
     + [f"{GP}:{GP}_bip_002", f"{GP}:{GP}_bip_003", f"{GP}:{GP}_bip_004",
        "apport_divers:apport_divers_003", "apport_divers:apport_divers_008"]),
    ("object not in the list", "contributions: water table, drawdown, cover above a structure, exploratory shaft, "
     "foundation, cables under the rail, smoke extraction shaft, vault extrados: not a rail object of a station",
     [f"{EIA}:{EIA}_{n}" for n in ("063", "111", "112", "125", "128")]
     + [f"{GP}:{GP}_bip_{n}" for n in ("010", "013", "014", "015", "016")]
     + [f"{GP}:{GP}_hsl_014", f"{GP}:{GP}_hsl_015", "apport_divers:apport_divers_015", "apport_divers:apport_divers_043"]),
    ("line point", "western junction of Haussmann - Saint-Lazare (dismantling chambers, under line 14, B, D): the "
     "track descends towards the station (3,72 to 2,48), chamber D is not the station; datum not written. Ground − rail of "
     "chamber D = 29,4 m: cross-check of the current support (rail at 1,1), which stays below as expected",
     [f"{EIA}:{EIA}_{n}" for n in ("092", "093", "094", "095")]),
    ("line point", "low point of the track plan of the Nanterre site (« environ 37 m NGF »), position not stated; surface "
     "station lowered by 3.5 m", [f"{EIA}:{EIA}_118"]),
    ("datum not written", "Magenta: « 27.47 » on the platforms (schematic section), datum not written, no ground on the "
     "figure; if it were NGF, rail around 26,3 to 26,6 versus 26,0 ± 2,4 (current support): cross-check only",
     [f"{EIA}:{EIA}_106"]),
    ("bound", "contributions: « plus de 35 m sous le parvis » (La Défense), « plus de 30 mètres sous la voirie » (Auber)",
     [f"{EIA}:{EIA}_028", f"{GP}:{GP}_ao_001"]),
    ("object and reference unknown", "contributions: round value without a clear object (« à 30 m au-dessous de la ville » for the "
     "Eole stations; « about 20 m below » for the HSL junction, not the station); the 30 m are already in the supports "
     "of Magenta and HSL", ["apport_divers:apport_divers_001", "apport_divers:apport_divers_006", f"{GP}:{GP}_hsl_008"]),
    ("sol seul", "natural terrain « ZTN +32.27 NGF » above the western end of HSL, without a rail on the same figure "
     "(a hint that the datum of fig. 47 of Eole 2018, terrain 31,84, is NGF)", [f"{GP}:{GP}_hsl_016"]),
    ("station missing or closed", "unused platform of tramway T2 at La Défense (55,70 NGF): line missing from the model",
     [f"{EIA}:{EIA}_020"]),
    ("duplicate", "fact marked `duplicate_batch`: same chapter as in apport_gares_poles, counted only once "
     "(bip_002, bip_003, bip_010)", ["apport_divers:apport_divers_050", "apport_divers:apport_divers_051",
                                     "apport_divers:apport_divers_054"]),
    # ---------------------------------------------------------------- second wave of contributions (D-022)
    ("line point", "line 14 tunnel outside the Saint-Denis Pleyel station: rail at OA 631 (−1,690 NGF, "
     "low point of the profile −1,685), rail and technical « QUAI » of shaft OA 332 (5,680 and 6,780 NGF), Cachin shaft "
     "(rail 6,40 and TN 35,72 without datum, difference 29,3 m), shaft depths from the text (32,7 m; 29,5 m at "
     "OA 631, L14 / L15 labels swapped according to the Reader, confidence 0,4): not a station support",
     [f"{L3}:{L3}_p90_10", f"{L3}:{L3}_p29_1", f"{L3}:{L3}_p75_8", f"{L3}:{L3}_p75_7", f"{L3}:{L3}_p74_2",
      f"{L3}:{L3}_p89_1", f"{L3}:{L3}_p93_1", f"{L3}:{L3}_p93_2", f"{L3}:{L3}_p93_3"]),
    ("station missing or closed", "contributions 2: line missing from the model (stations of lines 15, 16 and 17: Sevran-Livry, "
     "Sevran-Beaudottes, Le Bourget, Saint-Maur - Créteil, Créteil - L'Échat, Le Vert de Maisons, Les Ardoines; L15 rail "
     "at OA 631; L16/17 profile at 30 m) or generic value without a station",
     [f"{L2A}:{L2A}_{n}" for n in ("018", "021", "026", "040", "042", "044", "046", "048", "051", "052", "053")]
     + [f"{L2B}:{L2B}_037", f"{L3}:{L3}_p32_1", f"{L3}:{L3}_p90_8"]
     + [f"{L15S}:{L15S}_{n}" for n in ("p59_1", "p59_2", "p62_2", "p70_1", "p90_1", "p90_4", "p105_2", "p106_1",
                                         "p111_2", "p107_1", "p127_3", "p127_5", "p130_1")]),
    ("object and reference unknown", "contributions 2: average depth of the Grand Paris Express stations (27,5 m), object "
     "not specified, without a station", [f"{L2A}:{L2A}_005"]),
    ("bound", "contributions 2: « tous les quais à moins de 30 mètres » (line 16 section); Alma-Marceau rail « plus "
     "de 2 mètres » below the water table", [f"{L2A}:{L2A}_006", f"{NAV}:andd_gc1921_029"]),
    ("object not in the list", "contributions 2: interior level or passage (underground passages of Sevran-Livry, interchange "
     "entrance of Le Bourget, projected corridor under the RER D platform at Le Vert de Maisons): not the platform or the rail; "
     "Le Vert de Maisons: 28,45 + 8,40 ≈ 36,85 for the RER D platform if the 8,40 m count from the corridor floor "
     "(inference, cross-check only)",
     [f"{L2A}:{L2A}_009", f"{L2A}:{L2A}_024", f"{L2A}:{L2A}_033", f"{L2B}:{L2B}_038", f"{L15S}:{L15S}_p111_3"]),
    ("object not in the list", "contributions 2: elevated interchange footbridge with the RER D (Saint-Denis Pleyel, Stade de "
     "France), foundations and lean concrete of the Saint-Maur viaduct, sewer invert (Montreuil), rail of the Auteuil line "
     "under line 9 at La Muette (another line): not a rail object of a model station",
     [f"{L2B}:{L2B}_{n}" for n in ("023", "024", "025", "026")]
     + [f"{L15S}:{L15S}_p69_1", f"{L15S}:{L15S}_p69_2", f"{NAV}:andd_ark_003", f"{NAV}:andd_gc1921_022"]),
    ("sol seul", "contributions 2: terrain or street without a usable rail or platform elevation (projected streets of Saint-Denis "
     "Pleyel, terrain of Le Bourget, terrain of Saint-Maur, Créteil - L'Échat and Le Vert de Maisons, ground of the section of "
     "Saint-Augustin in 1921, without a rail on the figure)",
     [f"{L2B}:{L2B}_029", f"{L2B}:{L2B}_030", f"{L2B}:{L2B}_039", f"{L15S}:{L15S}_p68_1", f"{L15S}:{L15S}_p90_5",
      f"{L15S}:{L15S}_p101_1", f"{NAV}:andd_gc1921_028"]),
    ("datum not written", "contributions 2: Les Ardoines (RER C), « voies » 34,89 and 34,12 of fig. 213: datum not written, "
     "pointed object interpreted (confidence 0,5-0,55), no ground on the figure; cross-check: mezzanine 28,32 NGF + "
     "height difference 7,28 m (p. 127, 134) ≈ platform 35,6, rail ≈ 34,5 versus 34,8 in the model",
     [f"{L15S}:{L15S}_p133_1", f"{L15S}:{L15S}_p133_2"]),
    ("datum not written", "contributions 2: Alma-Marceau (Génie civil 1921), rail at the low point « (20,03) » without a ground on the "
     "figure, and « 6m45 en contre-bas du niveau d'étiage de la Seine » (reference = low-water level, not the ground; never converted); "
     "threshold « cote 26,50 » of the Trocadéro - Opéra section (printed meaning doubtful, no station)",
     [f"{NAV}:andd_gc1921_001", f"{NAV}:andd_gc1921_002", f"{NAV}:andd_gc1921_011"]),
    ("doubt", "contributions 2: typo reported by the Reader (Sevran-Livry underpass at 59,92 instead of 52,92, "
     "confidence 0,15; Saint-Denis Pleyel under-platforms printed +13,20 instead of +7,20, confidence 0,3)",
     [f"{L2A}:{L2A}_010", f"{L2B}:{L2B}_006"]),
    ("doubt", "contributions 2: Croix de Chavaux (1937 section), 1st line of the title block (56,80) attributed to the rail without "
     "a legend on the sheet, ground illegible or doubtful, confidence 0,4: neither difference nor altitude",
     [f"{NAV}:andd_ark_001"]),
]


# ----------------------------------------------------------------------------------------------- lecture
def read_facts() -> dict[str, dict]:
    """All the facts from the campaign files, indexed by « fichier:id » (fichier = name without .jsonl)."""
    out = {}
    for rationale in FILES:
        for f in sorted(ROOT.glob(rationale)):
            for line in f.read_text().splitlines():
                if not line.strip():
                    continue
                d = json.loads(line)
                if "id" in d:
                    d["_file"] = str(f.relative_to(ROOT))
                    out[f"{f.stem}:{d['id']}"] = d
    return out


def _num(d):
    v = d.get("value")
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def examinable(d) -> bool:
    """Fact to sort: numbered depth, or rail, platform, ground or invert elevation."""
    if _num(d) is None or not str(d.get("unit") or "").startswith("m") or str(d.get("unit")).startswith(("mm", "tread")):
        return False
    if d.get("type") == "depth":
        return True
    txt = f"{d.get('measured_object') or ''} {d.get('quantity') or ''}".lower()
    return d.get("type") == "floor_level" and bool(re.search(r"\brail|quai|\bsol\b|terrain|chauss|radier|voie", txt))


def datum_written_ngf(d) -> bool:
    """Is the NGF datum written (unit or quantity)? An elevation « repère non dit », « 1898 », « Lallemand » is not."""
    u = f"{d.get('unit') or ''} {d.get('quantity') or ''}"
    return "NGF" in u and not re.search(r"non dit|repère non|cote 1[89]\d\d|Lallemand", u)


def _quote(facts):
    return " / ".join(str(f.get("quote") or "").strip() for f in facts)[:160]


def _pages(facts):
    return " ; ".join(sorted({str(f.get("page")) for f in facts if f.get("page") is not None}))


def build_candidate(c, facts):
    """Batch row for a TABLE entry (without the station or duplicate checks)."""
    refs = [r for v in c["facts"].values() for r in (v if isinstance(v, list) else [v])]
    missing = [r for r in refs + c["cross_check"] if r not in facts]
    if missing:
        raise KeyError(f"{c['id']} : faits introuvables {missing}")
    fs = [facts[r] for r in refs]
    corrected = [r for r in refs if facts[r].get("correction")]
    if corrected:
        raise ValueError(f"{c['id']}: fact corrected by a Reader used {corrected}")
    duplicates = [r for r in refs if facts[r].get("duplicate_batch")]
    if duplicates:
        raise ValueError(f"{c['id']}: duplicate from another batch used {duplicates}")
    if c["object"] not in OBJECTS:
        raise ValueError(f"{c['id']} : objet {c['object']}")
    sources = sorted({str(f.get("source_id")) for f in fs})
    state = "projected" if any(f.get("state") == "projected" for f in fs) else "existing"
    sl = [float(f["sigma_reading"]) for f in fs if isinstance(f.get("sigma_reading"), (int, float))]
    sigma = float(c["sigma_min"]) + (PROJECTED_INCREASE if state == "projected" else 0.0)
    if sl:
        sigma = max(sigma, math.sqrt(sum(s * s for s in sl)))
    res = max([float(f.get("resolution") or 0.0) for f in fs] + [0.005])
    line = {"id": c["id"], "station_id": c["station_id"], "line": c["line"], "measured_object": c["object"]}
    if c["rule"] == "depth":
        f = fs[0]
        val = _num(f)
        if isinstance(f.get("sigma"), (int, float)):
            sigma = max(sigma, float(f["sigma"]))
        line["depth_m"] = val
        evidence = f.get("evidence") or "text"
        computation = f"published depth ({val:g} m)"
    elif c["rule"] == "difference":
        if len(sources) != 1:
            raise ValueError(f"{c['id']}: difference between two sources {sources}")
        fo, fsol = facts[c["facts"]["object"]], facts[c["facts"]["ground"]]
        o, s = _num(fo), _num(fsol)
        val = round(s - o, 3)
        line["depth_m"] = val
        evidence = "elevation_on_plan"
        computation = (f"ground − {c['object']} = {s:.2f} − {o:.2f} = {val:.2f} m (two written elevations, unstated datum, "
                  f"no conversion; facts {c['facts']['ground']} and {c['facts']['object']})")
    elif c["rule"] == "altitude":
        if not all(datum_written_ngf(f) for f in fs):
            raise ValueError(f"{c['id']}: altitude without a written NGF datum")
        vals = [_num(f) for f in fs]
        val = round(float(np.mean(vals)), 3)
        if len(vals) > 1:
            sigma = max(sigma, 0.5 * (max(vals) - min(vals)))
        line["altitude_ngf_m"] = val
        evidence = fs[0].get("evidence") or "text"
        computation = (f"written NGF altitude {val:.2f}" if len(vals) == 1 else
                  f"mean of the written NGF altitudes {', '.join(f'{v:.3f}' for v in vals)} = {val:.3f}")
    elif c["rule"] == "altitude_relative":
        fn, fr, fo = (facts[c["facts"][k]] for k in ("ngf", "ref", "object"))
        if not datum_written_ngf(fn):
            raise ValueError(f"{c['id']}: reference without a written NGF datum")
        if fr.get("source_id") != fo.get("source_id") or str(fr.get("page")) != str(fo.get("page")):
            raise ValueError(f"{c['id']}: reference and object not on the same figure")
        if abs(_num(fr) - _num(fn)) > 0.05:
            raise ValueError(f"{c['id']}: the reference of the figure does not match the written NGF elevation")
        val = round(_num(fn) + (_num(fo) - _num(fr)), 3)
        line["altitude_ngf_m"] = val
        evidence = "elevation_on_plan"
        computation = (f"{_num(fn):.2f} NGF ({c['facts']['ngf']}) + ({_num(fo):.2f} − {_num(fr):.2f}) from the same figure "
                  f"= {val:.2f} NGF")
    else:
        raise ValueError(c["rule"])
    note = (f"{c['note']} Computation: {computation}. Sigma {sigma:.2f} m: {c['rationale_sigma']}"
            f"{' + 0,5 (projected state)' if state == 'projected' else ''}{'; reading sigma carried over' if sl else ''}."
            f" Original facts: {', '.join(refs)}"
            f"{' ; recoupement : ' + ', '.join(c['cross_check']) if c['cross_check'] else ''}.")
    line.update({"resolution": res, "sigma": round(sigma, 3), "evidence": evidence, "quote": _quote(fs),
                  "source_id": ";".join(sources), "source_url": next((f.get("source_url") for f in fs if f.get("source_url")), None),
                  "state": state, "note": note, "page": _pages(fs), "file": fs[0].get("file"),
                  "rule": c["rule"], "computation": computation, "facts_origin": refs, "cross_check": c["cross_check"],
                  "batch_origin": BATCH_ORIGIN[c["id"][:3]]})
    return line


# ----------------------------------------------------------------------------------------------- comparaisons
def _context():
    from pipeline.inference.anchors import _to_rail
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    z = pd.read_parquet(ROOT / "data/interim/model/z_rail.parquet").set_index("id")
    model = {}
    for r in stl.itertuples():
        ids = [i for i in r.nodes if i in z.index]
        zz = z.loc[ids] if ids else None
        model[(r.station_id, r.line)] = {
            "ground": float(r.ground), "z_model": float(zz.z.mean()) if ids else np.nan,
            "category": zz.category.mode().iat[0] if ids else None}
    fa, fd = ROOT / "data/interim/anchors.parquet", ROOT / "data/interim/anchors_detail.parquet"
    anc = pd.read_parquet(fa) if fa.exists() else pd.DataFrame(columns=["station_id", "line", "z_rail", "anchor_id"])
    det = pd.read_parquet(fd) if fd.exists() else pd.DataFrame(columns=["station_id", "line", "source_id", "kept", "id"])
    anc = {(r.station_id, r.line): r for r in anc.itertuples()}
    return model, anc, det, _to_rail


def compare(line, model, anc, det, to_rail):
    key = (line["station_id"], line["line"])
    m = model[key]
    dz, _ = to_rail(line["measured_object"], line["line"])
    if "altitude_ngf_m" in line:
        z = line["altitude_ngf_m"] + dz
    else:
        z = m["ground"] - line["depth_m"] + dz
    # Current support WITHOUT the candidate itself: once the batch is verified and integrated, the candidate is in the anchors;
    # comparing it to itself would make it look like a « confirmation » and drop it from the batch (replaying must give back the batch).
    all_ = det[(det.station_id == key[0]) & (det.line == key[1]) & det.kept.astype(bool)]
    same = all_[all_.id.astype(str) != line["id"]]
    a = anc.get(key)
    if len(same) < len(all_):          # the candidate is already in the support: support recomputed without it (median)
        za = float(np.median(same.z_rail)) if len(same) else np.nan
        aid = "+".join(same.id.astype(str))
    else:
        za = float(a.z_rail) if a is not None else np.nan
        aid = a.anchor_id if a is not None else ""
    sources_exist = {s for x in same.source_id.astype(str) for s in x.split(";")}
    return {"z_candidat": z, "ground": m["ground"], "category": m["category"], "z_model": m["z_model"], "z_ancrage": za,
            "anchor_id": aid, "ecart_ancrage": z - za, "ecart_modele": z - m["z_model"],
            "meme_source": sorted(sources_exist & set(line["source_id"].split(";")))}


# ----------------------------------------------------------------------------------------------- programme
def build(write=True):
    facts = read_facts()
    model, anc, det, to_rail = _context()
    ids = [c["id"] for c in TABLE]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate candidate identifiers")
    kept, discarded = [], []
    for c in TABLE:
        line = build_candidate(c, facts)
        key = (c["station_id"], c["line"])
        if key not in model:
            discarded.append({"categorie": "station missing or closed", "facts": line["facts_origin"], "candidate": c["id"],
                            "rationale": f"{key[0]} x {key[1]} missing from rail_stations.parquet"})
            continue
        cmp_ = compare(line, model, anc, det, to_rail)
        if cmp_["meme_source"] and abs(cmp_["ecart_ancrage"]) <= THRESHOLD_CONFIRMATION:
            discarded.append({"categorie": "confirmation", "facts": line["facts_origin"], "candidate": c["id"],
                            "rationale": f"same source as an existing kept anchor, agreement within {THRESHOLD_CONFIRMATION:g} m ({', '.join(cmp_['meme_source'])}, "
                                     f"{cmp_['anchor_id']}): deviation {cmp_['ecart_ancrage']:+.1f} m on the rail", **cmp_})
            continue
        if line["measured_object"] == "unknown" and not np.isnan(cmp_["z_ancrage"]):
            discarded.append({"categorie": "confirmation", "facts": line["facts_origin"], "candidate": c["id"],
                            "rationale": f"object not stated on a station already anchored ({cmp_['anchor_id']}): nothing refined, "
                                     f"deviation {cmp_['ecart_ancrage']:+.1f} m on the rail", **cmp_})
            continue
        kept.append((line, cmp_))
    used = {r for c in TABLE for v in c["facts"].values() for r in (v if isinstance(v, list) else [v])}
    used |= {r for c in TABLE for r in c["cross_check"]}
    for cat, rationale, refs in DISCARDED:
        for r in refs:
            if r not in facts:
                raise KeyError(f"discarded item not found: {r}")
            if r in used:
                raise ValueError(f"{r} both in the TABLE and in ECARTES")
        discarded.append({"categorie": cat, "facts": refs, "candidate": "", "rationale": rationale})
    categories = used | {r for _, _, refs in DISCARDED for r in refs}
    non_classes = sorted(k for k, d in facts.items() if examinable(d) and k not in categories)
    if write:
        for exit in (OUTPUT, OUTPUT_CONTRIBUTIONS, OUTPUT_APPORTS2):
            exit.write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l, _ in kept
                                      if exit_of(l["id"]) == exit))
        REPORT.write_text(report(kept, discarded, non_classes, facts))
    return kept, discarded, non_classes


def _f(x, n=1):
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{n}f}" if n < 0 else f"{x:.{n}f}"


def report(kept, discarded, non_classes, facts):
    from collections import Counter
    by_line = Counter(l["line"] for l, _ in kept)
    cat = Counter()
    for e in discarded:
        cat[e["categorie"]] += 1 if e["candidate"] else len(e["facts"])
    t = ["# Candidate anchors from the night campaign (batch `campagne_nuit`) and from the contributions (batch `campagne_apports`)", "",
         "Produced by `uv run python -m pipeline.inference.campaign_anchors` (replayable). Preparation only: neither "
         "`pipeline.inference.anchors` nor `altitudes` was run; the batch awaits the Verifier's verdicts "
         "(`reports/verification/ancrages_campagne_nuit.json`). The `ap_` candidates (user contributions, D-022) "
         "are written separately in `data/interim/chasseur-profondeurs/campagne_apports.jsonl` (`ap_001` to `ap_007`) and "
         "`campagne_apports2.jsonl` (`ap_008` and following, second wave) and await their own verdicts.", "",
         f"- Candidates kept: **{len(kept)}** (of which `ap_`: {sum(l['id'].startswith('ap_') for l, _ in kept)}); "
         "by line: "
         + ", ".join(f"{k} {v}" for k, v in sorted(by_line.items())) + ".",
         f"- Discarded (facts or candidates): {sum(cat.values())}; by reason: "
         + ", ".join(f"{k} {v}" for k, v in cat.most_common()) + ".",
         f"- Unclassified examinable facts (to be sorted): {len(non_classes)}.", "",
         "Rules: published depth (clear object, ground / roadway / public road reference); difference of two elevations "
         "written on the same figure (unstated old datum, never converted); altitude only if « NGF » is written. "
         "Implicit rail = conversion from `pipeline.inference.anchors` (platform: − platform height; invert: + 0.7 m; "
         "unknown: like a platform) applied to the model's IGN ground. Deviation = candidate's implicit rail − reference.", "",
         "## Candidats", "",
         "| Id | Station | Line | Object | Value | Sigma | State | Computation | Facts | Implicit rail | Existing anchor (deviation) | "
         "Model (deviation) | IGN ground | Written ground − IGN |", "|" + "---|" * 14]
    for l, c in sorted(kept, key=lambda x: (x[0]["line"], x[0]["station_id"])):
        val = (f"{l['altitude_ngf_m']:.2f} NGF" if "altitude_ngf_m" in l else f"{l['depth_m']:.2f} m")
        written_ground = ""
        if l["rule"] == "difference":
            written_ground = _f(_num(facts[l["facts_origin"][1]]) - c["ground"], 1)
        t.append(f"| {l['id']} | {l['station_id']} | {l['line']} | {l['measured_object']} | {val} | {l['sigma']:.2f} | "
                 f"{l['state']} | {l['rule']} | {', '.join(r.split(':')[1] for r in l['facts_origin'])} | "
                 f"{c['z_candidat']:.1f} | {_f(c['z_ancrage'])} ({_f(c['ecart_ancrage'])}) | {_f(c['z_model'])} "
                 f"({_f(c['ecart_modele'])}) | {c['ground']:.1f} | {written_ground} |")
    t += ["", "« Written ground − IGN » (differences only): deviation between the ground of the old figure and the model's IGN "
          "ground; it mixes the offset of the old datum and changes to the street. It is not used anywhere.", "",
          f"## Strong disagreements (more than {THRESHOLD_DISAGREEMENT:g} m): to be looked at first", ""]
    fort = []
    for l, c in kept:
        for display_name, e in (("existing anchor", c["ecart_ancrage"]), ("model", c["ecart_modele"])):
            if not np.isnan(e) and abs(e) > THRESHOLD_DISAGREEMENT:
                fort.append((abs(e), l, display_name, e, c))
    fort.sort(key=lambda x: -x[0])
    t += ["| Id | Station | Line | Against | Deviation (m) | Value | Sources |", "|---|---|---|---|---|---|---|"]
    for _, l, display_name, e, c in fort:
        val = f"{l['altitude_ngf_m']:.2f} NGF" if "altitude_ngf_m" in l else f"{l['depth_m']:.2f} m"
        ref = c["anchor_id"] if display_name == "existing anchor" else "mean z_rail of the platform nodes"
        t.append(f"| {l['id']} | {l['station_id']} | {l['line']} | {display_name} ({ref}) | {e:+.1f} | {val} | {l['source_id']} |")
    if not fort:
        t.append("Aucun.")
    t += ["", "## Discarded, with reason", ""]
    t += ["### Table candidates discarded at the check", "", "| Candidate | Reason | Facts |", "|---|---|---|"]
    t += [f"| {e['candidate']} | {e['categorie']} : {e['rationale']} | {', '.join(e['facts'])} |" for e in discarded if e["candidate"]]
    t += ["", "### Facts discarded at selection", ""]
    for e in discarded:
        if e["candidate"]:
            continue
        details = ", ".join(f"{r.split(':')[1]} ({facts[r].get('station_id') or '?'})" for r in e["facts"])
        t.append(f"- **{e['categorie']}** : {e['rationale']}. {details}.")
    t += ["", "## Unclassified examinable facts", ""]
    if non_classes:
        t += ["Numbered depths or rail, platform or ground elevations that are neither in the TABLE nor in ECARTES of "
              "`pipeline/inference/campaign_anchors.py` (new batches, usually): to be sorted before verification.", "",
              "| Fact | Station | Line | Quantity | Value |", "|---|---|---|---|---|"]
        for k in non_classes:
            d = facts[k]
            t.append(f"| {k} | {d.get('station_id')} | {d.get('line')} | {str(d.get('quantity'))[:80]} | "
                     f"{d.get('value')} {d.get('unit')} |")
    else:
        t.append("None: all the examinable facts of the files read are classified.")
    t += ["", "## Fact files read", ""] + [f"- `{m}`" for m in FILES]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    r, e, n = build()
    print(f"{len(r)} candidates kept; {len(e)} groups of discarded items; {len(n)} unclassified facts")
    print(f"written: {OUTPUT.relative_to(ROOT)}, {OUTPUT_CONTRIBUTIONS.relative_to(ROOT)}, "
          f"{OUTPUT_APPORTS2.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")
