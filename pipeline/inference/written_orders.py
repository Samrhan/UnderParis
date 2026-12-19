"""Batch `written_orders`: written vertical orders between two lines of the model, compared with the model's order.

Reading: `uv run python -m pipeline.inference.written_orders` writes
- data/interim/depth-hunter/ordres_ecrits.jsonl (candidates, type « ordre », ids or_NNN);
- reports/modeler/written_orders.md (inventory, state of the model, candidates, discarded orders).
Nothing is recomputed: the state of the model is read from data/interim/model/crossings.parquet (order and altitudes at the
crossing from the last run).

Rules:
- a written order is a sentence that places one line above or below another; an elevation read on a drawing
  is not a written order (D-015), nor is an interpretation by the extractor (the word in the quote counts);
- the order applies at the written location: centre of the cited stations, radius given by the sentence (station, junction or section);
  it does not apply to another crossing of the same lines;
- without a crossing in plan of the two lines within this radius, it creates no constraint (stacked platforms of the same
  station, for example): a written offset between the two rails (batch ecarts_entre_lignes) or two elevations would be needed;
- candidate only if the model contradicts it, or if the model's order rests only on an OSM `layer`, a class
  or a typical depth; an order already written by the Topologist (source « texte ») is not taken again;
- a candidate enters the computation only with an « accord » verdict from the Verifier
  (pipeline.inference.altitudes.read_orders).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "data/interim/model"
BATCH = ROOT / "data/interim/depth-hunter/ordres_ecrits.jsonl"
REPORT = ROOT / "reports/modeler/written_orders.md"
FOLDERS_FACTS = ("data/interim/documentalist", "data/interim/depth-hunter", "data/interim/document-reader")

# (key, stations of the location, upper line, lower line, facts, written location, radius in m)
INVENTORY = [
    ("madeleine_m8_m12", ["madeleine"], "M8", "M12", ["cma_eq_011", "cma_eq_018", "cma_eq_038", "v4_f020"],
     "Madeleine, boulevard de la Madeleine", 250),
    ("madeleine_m12_m14", ["madeleine"], "M12", "M14", ["v4_f_036"], "Madeleine", 250),
    ("madeleine_m8_m14", ["madeleine"], "M8", "M14", ["cp_m10m14_f111"], "after Madeleine towards Pyramides", 400),
    ("concorde_m1_m12", ["concorde"], "M1", "M12", ["v4_f_001", "v4_f_020", "cma_eq_039"], "place de la Concorde", 250),
    ("pasteur_m6_m12", ["pasteur"], "M6", "M12", ["v4_f_021"], "boulevard Pasteur (line 5 of 1911 = M6)", 250),
    ("montparnasse_m4_m12", ["montparnasse_bienvenue", "notre_dame_des_champs"], "M4", "M12",
     ["v4_f_022", "v4_f_033"], "boulevard du Montparnasse, between Montparnasse and Notre-Dame-des-Champs", 300),
    ("montparnasse_m6_m13", ["montparnasse_bienvenue"], "M6", "M13", ["v4_m13_f020"], "Montparnasse", 250),
    ("montparnasse_m12_m13", ["montparnasse_bienvenue"], "M12", "M13", ["v4_f_035"], "Montparnasse", 300),
    ("sevres_babylone_m12_m10", ["sevres_babylone"], "M12", "M10", ["v4_f_034"], "Sèvres - Babylone", 250),
    ("saint_lazare_m12_rer_a", ["saint_lazare"], "M12", "RER A", ["v4_f_037"], "Saint-Lazare", 300),
    ("saint_lazare_m12_rer_e", ["saint_lazare"], "M12", "RER E", ["v4_f_037"], "Saint-Lazare", 300),
    ("saint_lazare_m3_m13", ["saint_lazare"], "M3", "M13", ["m01_m04_f091"], "Saint-Lazare", 250),
    ("haussmann_m3_m12", ["havre_caumartin"], "M3", "M12", ["v4_f_023"], "boulevard Haussmann", 300),
    ("haussmann_m3_m9", ["havre_caumartin"], "M3", "M9", ["v4_f018"], "boulevard Haussmann, vers Havre-Caumartin", 300),
    ("haussmann_m9_m12", ["havre_caumartin"], "M9", "M12", ["v4_f018"], "boulevard Haussmann, vers Havre-Caumartin", 300),
    ("haussmann_m9_rer_a", ["saint_augustin", "havre_caumartin", "chaussee_d_antin_la_fayette"], "M9", "RER A",
     ["v4_f017"], "boulevard Haussmann, from Saint-Augustin to Chaussée d'Antin", 650,
     {"span": "sentence about the section of boulevard Haussmann from Saint-Augustin to Chaussée d'Antin (note of the fact)",
      "tracks": ["osm:way:539777645", "osm:way:1153299770", "osm:way:1153299772"]}),
    ("chaussee_d_antin_m7_m9", ["chaussee_d_antin_la_fayette"], "M7", "M9", ["v4_f_039", "v4_f_042"],
     "rue Halévy, Chaussée d'Antin - La Fayette", 250),
    ("opera_m3_m7", ["opera"], "M3", "M7", ["hl_058"], "Opéra", 250),
    ("opera_m3_m8", ["opera"], "M3", "M8", ["hl_058"], "Opéra", 250),
    ("opera_m7_m8", ["opera"], "M7", "M8", ["hl_058"], "Opéra", 250),
    ("strasbourg_m4_m8", ["strasbourg_saint_denis"], "M4", "M8", ["v4_f015"], "Strasbourg - Saint-Denis", 250),
    ("strasbourg_m4_m9", ["strasbourg_saint_denis"], "M4", "M9", ["v4_f015"], "Strasbourg - Saint-Denis", 250),
    ("grands_boulevards_m8_m9", ["richelieu_drouot", "grands_boulevards", "bonne_nouvelle", "strasbourg_saint_denis"],
     "M8", "M9", ["v4_f011", "v4_f012", "v4_f013", "v4_f014", "v4_f016"],
     "shared structure of the Grands Boulevards, from Richelieu - Drouot to Strasbourg - Saint-Denis", 1000,
     {"span": "shared structure written from Richelieu - Drouot to République",
      "tracks": ["osm:way:1244001806", "osm:way:916789600"]}),
    ("reaumur_m4_m3", ["reaumur_sebastopol"], "M4", "M3", ["m01_m04_f095", "bvd_eq_031", "bvd_eq_030"],
     "Réaumur - Sébastopol", 250),
    ("republique_m5_m3", ["republique"], "M5", "M3", ["rep_eq_017", "m3_094", "m3_106"], "place de la République", 300),
    ("republique_m8_m3", ["republique"], "M8", "M3", ["m3_106", "rep_eq_038"], "place de la République", 300),
    ("republique_m9_m3", ["republique"], "M9", "M3", ["m3_106", "rep_eq_038", "v4_f019"], "place de la République", 300),
    ("republique_m3_m11", ["republique"], "M3", "M11", ["rep_eq_012", "m3_106", "v4_f019"], "place de la République", 300),
    ("republique_m5_m11", ["republique"], "M5", "M11", ["rep_eq_012", "rep_eq_037"], "place de la République", 300),
    ("republique_m8_m11", ["republique"], "M8", "M11", ["rep_eq_012"], "place de la République", 300),
    ("republique_m9_m11", ["republique"], "M9", "M11", ["rep_eq_012", "v4_f019"], "place de la République", 300),
    ("republique_m5_m9", ["republique"], "M5", "M9", ["v4_f019"], "place de la République", 300),
    ("bastille_m1_m5", ["bastille"], "M1", "M5", ["bas_eq_022", "campagne_m1_114"], "boulevard Bourdon, Bastille", 300),
    ("bastille_m5_m8", ["bastille"], "M5", "M8", ["bas_eq_051", "m05_m09_f020", "bas_eq_057"], "immediately west of the M8 station", 300),
    ("denfert_m4_m6", ["denfert_rochereau"], "M4", "M6",
     ["den_eq_030", "den_eq_033", "den_eq_036", "campagne_m4_077", "den_eq_038"], "place Denfert-Rochereau", 300),
    ("denfert_rer_b_m6", ["denfert_rochereau"], "RER B", "M6", ["den_eq_025", "den_eq_028", "den_eq_029"],
     "place Denfert-Rochereau", 300),
    ("gare_de_l_est_m5_m4", ["gare_de_l_est"], "M5", "M4", ["gde_eq_050", "campagne_m4_062", "gde_eq_003"],
     "gare de l'Est", 250),
    ("gare_de_l_est_m7_m4", ["gare_de_l_est"], "M7", "M4", ["campagne_m4_062", "gde_eq_003"],
     "gare de l'Est", 250),
    ("stalingrad_m7_m5", ["stalingrad"], "M7", "M5", ["v4_f_040"], "Stalingrad", 250),
    ("jussieu_m10_m7", ["jussieu"], "M10", "M7", ["v4_f_043"], "under the Jussieu campus", 250),
    ("place_de_clichy_m2_m13", ["place_de_clichy"], "M2", "M13", ["v4_m13_f005", "v4_m13_f012"], "place de Clichy", 250),
    ("miromesnil_m9_m13", ["miromesnil"], "M9", "M13", ["v4_m13_f019", "m9_031"], "Miromesnil", 250),
    ("michel_ange_auteuil_m10_m9", ["michel_ange_auteuil"], "M10", "M9", ["v4_f023", "m9_026"],
     "line 10 loop, Michel-Ange - Auteuil", 300),
    ("michel_ange_molitor_m10_m9", ["michel_ange_molitor"], "M10", "M9", ["m9_027"],
     "line 10 loop, Michel-Ange - Molitor", 300),
    ("champs_elysees_m1_m13", ["champs_elysees_clemenceau"], "M1", "M13", ["hl_086"], "Champs-Élysées - Clemenceau", 250),
    ("louvre_m1_m7", ["louvre_rivoli"], "M1", "M7", ["campagne_m1_090"], "near the Louvre", 300),
    ("reuilly_m1_m8", ["reuilly_diderot"], "M1", "M8", ["campagne_m1_115"], "Reuilly - Diderot", 250),
    ("hotel_de_ville_m1_m11", ["hotel_de_ville"], "M1", "M11", ["campagne_m1_128"], "Hôtel de Ville", 300),
    ("pigalle_m2_m12", ["pigalle"], "M2", "M12", ["m2_057"], "Pigalle", 250),
    ("villiers_m2_m3", ["villiers", "malesherbes"], "M2", "M3", ["m3_113"], "between Villiers and Malesherbes", 450),
    ("pereire_rer_c_m3", ["pereire"], "RER C", "M3", ["m3_114"], "after Pereire, Auteuil line (RER C)", 400),
    ("javel_rer_c_m10", ["javel_andre_citroen"], "RER C", "M10", ["cp_m10m14_f084"], "before Javel - André Citroën", 300),
    ("invalides_m13_m8", ["invalides"], "M13", "M8", ["m05_m09_f017"], "esplanade des Invalides, before the M8 station", 300),
    ("pyramides_m7_m14", ["pyramides"], "M7", "M14", ["m7_044"], "Pyramides", 250),
    ("chatelet_m7_m14", ["chatelet"], "M7", "M14", ["v4_f_041"], "Châtelet", 250),
    ("etoile_m1_m2", ["charles_de_gaulle_etoile"], "M1", "M2", ["etoile_int_f042"], "Étoile", 250),
    ("gare_de_lyon_rer_d_rer_a", ["gare_de_lyon"], "RER D", "RER A", ["v4_f_026", "v4_f_027", "v4_f_031", "v4_f_032"],
     "underground station of Gare de Lyon", 300,
     {"span": "structure of the underground station (lower level RER A, upper level RER D), on either side "
                 "of the station",
      "tracks": ["osm:way:115929851", "osm:way:115978599", "osm:way:115980121", "osm:way:115980135",
                "osm:way:432805255"]}),
    ("saint_michel_rer_c_rer_b", ["saint_michel_notre_dame"], "RER C", "RER B", ["v4_f_044"],
     "Saint-Michel Notre-Dame", 250),
    # batches of facts from the night of 14 December (candidats_nuit)
    ("strasbourg_m8_m9", ["strasbourg_saint_denis"], "M8", "M9", ["bvd_eq_009", "bvd_eq_012", "bvd_eq_010"],
     "Strasbourg - Saint-Denis, stations stacked directly above each other", 250),
    ("arts_et_metiers_m3_m11", ["arts_et_metiers"], "M3", "M11", ["bvd_eq_036"], "Arts et Métiers", 250),
    ("saint_lazare_rer_a_m14", ["saint_lazare"], "RER A", "M14", ["slo_eq_051"],
     "south of Saint-Lazare, line 14 sloping down towards the south", 250),
    ("saint_lazare_m9_m14", ["saint_lazare"], "M9", "M14", ["slo_eq_051"],
     "south of Saint-Lazare, line 14 sloping down towards the south", 250),
    ("saint_lazare_m3_m14", ["saint_lazare"], "M3", "M14", ["slo_eq_052"], "after Saint-Lazare station", 250),
    ("saint_lazare_m13_m14", ["saint_lazare"], "M13", "M14", ["slo_eq_052"], "after Saint-Lazare station", 250),
    ("saint_lazare_m14_rer_e", ["saint_lazare"], "M14", "RER E", ["slo_eq_055"],
     "west bellmouth of Haussmann - Saint-Lazare, under line 14", 250),
    ("porte_maillot_rer_c_m1", ["porte_maillot"], "RER C", "M1", ["mcl_eq_035"],
     "Porte Maillot, new 1937 tracks under the former Petite Ceinture", 250),
    ("porte_de_clichy_rer_c_m14", ["porte_de_clichy"], "RER C", "M14", ["mcl_eq_074"],
     "Porte de Clichy, line 14 tunnel under the RER C structures", 300),
    ("porte_de_clichy_m13_m14", ["porte_de_clichy"], "M13", "M14", ["mcl_eq_074"],
     "Porte de Clichy, under the line 13 loop", 250,
     {"span": "sous la boucle de la ligne 13", "tracks": ["osm:way:550499889"],
      "correction": "after verdict, at the Verifier's request (ancrages_ordres_ecrits_nuit): limited to the "
                    "crossings of the loop (327, 328), the only ones described by the sentence; section cited in the words "
                    "of the source"}),
    ("bastille_m1_m8", ["bastille"], "M1", "M8", ["bas_eq_057"], "Bastille (deepest M8 station)", 300),
]

# sentences read and discarded: not an order between two lines of the model, or lines not named
DISCARDED = [
    (["nat_eq_042"], "Nation: the RER station is « sous deux lignes de métro » that are not named; the order cannot be placed."),
    (["gde_eq_051"], "Gare de l'Est: 1910 project (line 7 under lines 5 and 9), not confirmed for the built "
                     "structure; line 9 does not pass through the gare de l'Est."),
    (["campagne_m4_053"], "Gare du Nord: elevation read on a section (Ligne N°5 rail 39,17); « sous la ligne 4 » comes from "
                          "the extractor, not from a sentence (D-015)."),
    (["etoile_int_f042"], "Étoile, line 6 above line 2: the quote names only line 1; the M6 "
                          "loop comes from the note (p. 409), not quoted. Only M1 above M2 is kept."),
    (["m3_089", "m3_134", "gde_eq_053", "campagne_m4_061"], "Crossing under a hall, metal floors, interrupted "
                                                           "vault, neighbouring station: not a written order."),
    (["v4_f_028"], "Gare du Nord « conçu comme celui de Gare de Lyon »: analogy, not an order."),
    (["v4_f_038", "v4_f_046"], "Louis Blanc: two levels (M7 and M7bis) without saying which one is above in these "
                               "citations."),
    (["v4_f021", "v4_f022", "v4_f024", "v4_m13_f033", "m7_061"], "Orders between tracks or platforms of the same line."),
    (["aus_eq_003", "aus_eq_042"], "Austerlitz: RER station under the surface tracks and interchange hall; not two "
                                   "underground lines of the model."),
    (["bas_eq_061", "hl_094", "gdl_eq_029"], "Staircase, halls or concourses: not two lines."),
]


# truncated quotes in the fact: rest of the sentence reread from the cached file (data/raw), without network
# quote that carries the order when the fact's quote does not state it (Verifier's correction, after verdict)
QUOTE_ORDER = {
    "mcl_eq_035": "De nouvelles voies plongent donc en ligne droite juste après les accès à la boucle sous son tunnel "
                  "qui est conservé, puis sous l'ancienne Petite Ceinture, où circulent les trains de la ligne C du RER",
}
QUOTE_ORDER_RATIONALE = {
    "mcl_eq_035": "the fact's quote (« même profondeur ») is about the loop and does not state the order; sentence about the "
                  "new tracks, reread by the Verifier (ancrages_ordres_ecrits_nuit)",
}

SENTENCES = {
    "v4_f018": "passe sous la ligne 3, puis au-dessus du tunnel de la ligne 12",
    "v4_f019": "La ligne passe au-dessus des lignes 3 et 11, puis sous la ligne 5",
    "cp_m10m14_f084": "après être passée sous les voies de la ligne C du RER",
    "m05_m09_f017": "pour passer sous les voies de garage, puis les voies principales de la ligne 13",
    "campagne_m4_062": "présence au-dessus de la station des deux autres lignes",
    "cp_m10m14_f111": "plonge ensuite par une rampe de 40 ‰ sous la ligne 8",
    "slo_eq_051": "la ligne passe sous les lignes 3 et 13 puis se dirige en pente vers le sud, en tréfonds "
                  "d'immeubles, sous les tunnels de la ligne A du RER et de la ligne 9 du métro",
    "slo_eq_052": "Après avoir desservi cette station, la ligne passe sous les lignes 3 et 13",
    "mcl_eq_035": "De nouvelles voies plongent [...] sous son tunnel qui est conservé, puis sous l'ancienne Petite "
                  "Ceinture, où circulent les trains de la ligne C du RER",
    "mcl_eq_074": "Sa profondeur est imposée par le passage du tunnel sous les ouvrages de la ligne du RER C au sud, "
                  "et sous la boucle de la ligne 13",
    "bvd_eq_030": "entre les niveaux des rails des deux lignes est égale à 4,50 (28,78 m. — 24,28 m.)",
}
# truncated quotes whose rest comes from the note of the fact, without rereading the file here
SUITE_NOTE = {"rep_eq_012", "gde_eq_003", "den_eq_025"}


def read_facts():
    """All the facts of the batches (id -> fact)."""
    out = {}
    for d in FOLDERS_FACTS:
        for f in sorted((ROOT / d).glob("*.jsonl")):
            for l in f.read_text().splitlines():
                try:
                    x = json.loads(l)
                except ValueError:
                    continue
                if isinstance(x, dict) and "id" in x and x["id"] not in out:
                    out[x["id"]] = {**x, "_file": str(f.relative_to(ROOT))}
    return out


def center(stl, stations, lines):
    s = stl[stl.station_id.isin(stations)]
    t = s[s.line.isin(lines)]
    s = t if len(t) else s
    return float(s.x.mean()), float(s.y.mean())


def final_altitudes(cross):
    """Fitted altitudes (z_rail.parquet) at the two tracks of each crossing, in place of zp/zq from the crossings
    file (naive altitudes, written before the fit)."""
    from pipeline.inference.altitudes import load
    nd, seg, *_ = load()
    zr = pd.read_parquet(MOD / "z_rail.parquet").set_index("id").z
    z = zr.reindex(nd.id.values).to_numpy(float)
    zi, zj = z[seg.i.values], z[seg.j.values]
    c = cross.copy()
    c["zp"] = (1 - c.tp) * zi[c.p.values] + c.tp * zj[c.p.values]
    c["zq"] = (1 - c.tq) * zi[c.q.values] + c.tq * zj[c.q.values]
    return c


def written_batch():
    """Batch already written (id -> order), for the state before its orders were applied."""
    if not BATCH.exists():
        return {}
    return {d["id"]: d for d in (json.loads(l) for l in BATCH.read_text().splitlines() if l.strip())}


def before_orders_of_batch(cross, written=None):
    """Model without the orders of the batch. A crossing fixed by an order of the batch in force (source « texte » and
    `written_order`) takes back the order and source it had before: columns `above_before` / `order_source_before`
    written by altitudes.ordres_ecrits_verifies; failing that (file from an earlier run), the state written in the batch
    for this crossing (stable numbers); failing that, undetermined. Without this, an applied order reads as an
    « accord fondé sur un texte », leaves the batch, and rewriting the batch would remove it from the next computation.
    A Topologist text (empty `written_order`) and a suspended or lifted order (source other than « texte ») do not
    change. The `written_order` column is kept for the inventory."""
    c = cross.copy()
    if "written_order" not in c:
        return c
    oe = c.written_order.fillna("").astype(str)
    in_force = (oe != "") & (c.order_source == "text")
    if not in_force.any():
        return c
    written = written_batch() if written is None else written
    col = "order_source_before" in c and "above_before" in c
    c["above"] = c.above.astype(object)
    for k in c.index[in_force]:
        src, d = None, None
        if col and str(c.order_source_before[k] or ""):
            src = str(c.order_source_before[k])
            d = c.above_before[k] if c.above_before[k] in ("p", "q") else None
        else:
            o = written.get(oe[k])
            rec = next((r for r in (o or {}).get("model", {}).get("crossings", []) if r["crossing"] == k), None)
            if rec is not None:
                src = rec["source"]
                elevation_h = "p" if o["above"]["line"] in str(c.line_p[k]).split(";") else "q"
                d = {"agreement": elevation_h, "contradiction": "q" if elevation_h == "p" else "p"}.get(rec["order"])
        c.at[k, "order_source"] = src or "undetermined"
        c.at[k, "above"] = d
    return c


def state_model(cross, xy, radius, top, bottom, tracks=None):
    """Crossings of the two lines near the location (and of the cited tracks, if any), order and altitudes of the model."""
    x, y = xy
    m = np.hypot(cross.x - x, cross.y - y) < radius
    if tracks:
        m &= cross.fid_p.isin(set(tracks)) | cross.fid_q.isin(set(tracks))
    rows = []
    for k, r in cross[m].iterrows():
        lp, lq = set(str(r.line_p).split(";")), set(str(r.line_q).split(";"))
        if lp <= {top} and lq <= {bottom}:
            z_h, z_b, elevation_h = r.zp, r.zq, "p"
        elif lq <= {top} and lp <= {bottom}:
            z_h, z_b, elevation_h = r.zq, r.zp, "q"
        else:
            continue
        if r.above in ("p", "q"):
            order = "agreement" if r.above == elevation_h else "contradiction"
        else:
            order = "undetermined"
        oe = r.get("written_order", "")
        oe = "" if oe is None or (isinstance(oe, float) and np.isnan(oe)) else str(oe)
        rows.append({"crossing": int(k), "source": str(r.order_source), "order": order,
                     "z_top": round(float(z_h), 2), "z_bottom": round(float(z_b), 2),
                     "dist_m": round(float(np.hypot(r.x - x, r.y - y))), **({"written_order": oe} if oe else {})})
    if not rows:
        return {"n_crossings": 0, "state": "no crossing in plan", "sources": [], "crossings": []}
    contr = [r for r in rows if r["order"] == "contradiction" or r["z_top"] < r["z_bottom"]]
    state = "contradiction" if contr else ("agreement" if all(r["order"] == "agreement" for r in rows) else "undetermined")
    return {"n_crossings": len(rows), "state": state, "sources": sorted({r["source"] for r in rows}),
            "crossings": rows}


WEAK = {"layer_osm", "layer_osm_contradictory", "class_osm", "depth_type"}
FIXED_NON = WEAK | {"undetermined", "retire:layer_osm", "retire:profondeur_type", "retire:classe_osm"}


def candidate(m):
    """The model contradicts the order; or its order is not fixed (undetermined, removed); or it rests only on a
    `layer`, a class or a typical depth. An agreement based on a text or on supports is not taken again."""
    if not m["n_crossings"]:
        return False
    src = set(m["sources"])
    if m["state"] == "contradiction":
        return True
    if m["state"] == "agreement":
        return src <= WEAK
    return src <= FIXED_NON


def build(write=True):
    # state of the model without the orders of the batch (an applied order is not judged against itself)
    cross = before_orders_of_batch(final_altitudes(pd.read_parquet(MOD / "crossings.parquet")))
    stl = pd.read_parquet(MOD / "rail_stations.parquet")
    facts = read_facts()
    inventory, batch = [], []
    for key, stations, top, bottom, ids, place, radius, *opt in INVENTORY:
        opt = opt[0] if opt else {}
        xy = center(stl, stations, [top, bottom])
        m = state_model(cross, xy, radius, top, bottom, opt.get("tracks"))
        cit = [{"fact": i, "source_id": facts[i].get("source_id"), "page": facts[i].get("page"),
                "quote": QUOTE_ORDER.get(i, facts[i].get("quote")), "state": facts[i].get("state"),
                "file": facts[i]["_file"],
                **({"fact_quote": facts[i].get("quote"), "corrected_quote": QUOTE_ORDER_RATIONALE[i]}
                   if i in QUOTE_ORDER else {}),
                **({"sentence_reread_in_cache": SENTENCES[i]} if i in SENTENCES else {}),
                **({"suite": "from the note of the fact, not reread"} if i in SUITE_NOTE else {})}
               for i in ids if i in facts]
        r = {"key": key, "station_id": stations[0], "above": top, "below": bottom, "place": place, "radius_m": radius,
             "xy_l93": [round(xy[0]), round(xy[1])], "facts": ids, "quotes": cit, "model": m, **opt}
        inventory.append(r)
        if candidate(m):
            batch.append(r)
    # stable identifiers: a candidate already written (and possibly judged) keeps its own; new ones follow
    already = {}
    if BATCH.exists():
        for l in BATCH.read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                already[d["key"]] = d["id"]
    next_ = max([int(i[3:]) for i in already.values()] or [0])
    out = []
    for r in batch:
        if r["key"] in already:
            id_ = already[r["key"]]
        else:
            next_ += 1
            id_ = f"or_{next_:03d}"
        out.append({"id": id_, "type": "order", "status": "candidate", "key": r["key"],
                    "station_id": r["station_id"], "above": {"line": r["above"]}, "below": {"line": r["below"]},
                    "place": r["place"], "xy_l93": r["xy_l93"], "radius_m": r["radius_m"],
                    **({"span": r["span"]} if r.get("span") else {}),
                    **({"tracks": r["tracks"]} if r.get("tracks") else {}),
                    **({"correction": r["correction"]} if r.get("correction") else {}), "facts": r["facts"],
                    "quotes": r["quotes"], "evidence": "text",
                    "method": "written order; applies to the crossings in plan of the two lines within the radius",
                    "model": {k: r["model"][k] for k in ("n_crossings", "state", "sources", "crossings")},
                    "republishable": "no" if any(c["source_id"] and "cartometro" in str(c["source_id"])
                                                for c in r["quotes"]) else "selon source"})
    out.sort(key=lambda o: o["id"])
    res = {"inventory": inventory, "batch": out}
    if write:
        BATCH.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out))
        REPORT.write_text(report(res))
    return res


def _cit(r):
    return " ; ".join(f"{c['fact']} « {c.get('sentence_reread_in_cache') or c['quote']} »({c['source_id']}{', p. ' + str(c['page']) if c['page'] not in (None, 'None') else ''}"
                      f"{', projet' if c['state'] == 'projected' else ''})" for c in r["quotes"])


def report(res):
    inv, batch = res["inventory"], res["batch"]
    by = {}
    for r in inv:
        by.setdefault(r["model"]["state"], []).append(r)
    L = ["# Batch ordres_ecrits: written vertical orders between two lines", "",
         "Produced by `uv run python -m pipeline.inference.written_orders`. The state of the model is read from "
         "data/interim/model/crossings.parquet (last run), without recomputation.", "",
         "## Rules", "",
         "- A written order is a sentence. An elevation read on a drawing is not one (D-015).",
         "- The order applies at the written location (centre of the cited stations, given radius), not elsewhere.",
         "- Without a crossing in plan of the two lines within this radius: no constraint. A written offset between "
         "the two rails, or two elevations, would be needed.",
         "- Candidate only if the model contradicts the order, or if the model's order rests only on a `layer`, a "
         "class or a typical depth. A crossing already fixed by a Topologist text is not taken again.",
         "- A candidate enters the computation only with an « accord » verdict from the Verifier.",
         "- Contradiction: opposite model order, or fitted altitudes (z_rail) at the crossing in the opposite order.",
         "- Truncated quote: the rest is reread from the cached file (field phrase_relue_en_cache); for "
         + ", ".join(sorted(SUITE_NOTE)) + ", the rest comes from the note of the fact and was not reread here.", "",
         f"## Bilan", "",
         f"- Inventoried orders: {len(inv)}. State of the model: "
         + ", ".join(f"{k} {len(v)}" for k, v in sorted(by.items())) + ".",
         f"- Candidats : {len(batch)} ({', '.join(o['id'] + ' ' + o['key'] for o in batch)}).", "",
         "## Inventaire", "",
         "| Location | Written | Model (crossings: source, order, z above / z below) | State | Facts |",
         "|---|---|---|---|---|"]
    for r in inv:
        m = r["model"]
        cr = "; ".join(f"{c['crossing']}: {c['source']}, {c['order']}, {c['z_top']:.2f}/{c['z_bottom']:.2f}"
                       for c in m["crossings"]) or "no crossing in plan"
        L.append(f"| {r['place']} ({r['radius_m']} m) | {r['above']} above {r['below']} | {cr} | {m['state']} | "
                 f"{', '.join(r['facts'])} |")
    L += ["", "## Candidats", ""]
    for o in batch:
        L.append(f"- {o['id']} ({o['key']}): {o['above']['line']} above {o['below']['line']}, {o['place']}, "
                 f"radius {o['radius_m']} m; model: {o['model']['state']} ({', '.join(o['model']['sources'])}). "
                 f"Written: {_cit(o)}.")
    L += ["", "## Orders without a crossing in plan (no constraint)", ""]
    for r in by.get("no crossing in plan", []):
        L.append(f"- {r['key']}: {r['above']} above {r['below']}, {r['place']}. A written offset "
                 f"between the two rails, or an elevation for each line, would be needed to constrain the model.")
    L += ["", "## Sentences read and discarded", ""]
    for ids, rationale in DISCARDED:
        L.append(f"- {', '.join(ids)} : {rationale}")
    L += ["", "## Limites", "",
          "- The inventory follows a word search (« sous la ligne », « au-dessus », « ordre vertical », "
          "« unterquert »…) in the batches of facts; a sentence phrased differently may have been missed.",
          "- The altitudes at the crossing are those of the last run of the model (z_rail.parquet), not of a "
          "trial; the order and its source are those of the crossings file of that run.",
          "- An order fixed by a text can still be reversed by two opposing supports of more than 3 m "
          "(`orders_by_anchors`), like those of the Topologist.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    res = build(write="--no-write" not in sys.argv)
    print(f"{len(res['inventory'])} orders, {len(res['batch'])} candidates")
