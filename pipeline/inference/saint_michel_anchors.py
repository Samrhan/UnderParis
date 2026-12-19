"""Batch « saint_michel_1987 »: direct supports taken from the elevations in the RATP journal « Études-Projets » of 1987
(histolab_ratp_per003_198701, RER B station Saint-Michel - Notre-Dame and its entrances), surveyed by the Documentalist
(data/interim/documentalist/saint_michel_notre_dame_equipements_faits.jsonl, facts smn_eq_…).

Preparation only: writes
  data/interim/depth-hunter/saint_michel_1987.jsonl   one support per line (format of the support batches)
  reports/modeler/saint_michel_1987.md                   candidates, objects, datum, comparison with the model
No support enters the fit without an « accord » verdict from the Verifier (`pipeline.inference.anchors`).

Rules:
- The written elevation is taken as it is (altitude_ngf_m): no conversion, no measurement on the drawing (D-015).
- Datum: the figures do not write « NGF ». Written chain: the article writes « 26,50 NGF » for the low-water level of the
  Seine and figures 11 and 12 carry « (26.50) » on the Seine; the figures share their elevations (ground 35.15, hall
  21.50, station B 8.90 on fig. 11 and 12); interchange hall 21.50 + shaft of 6,70 m (1988) = 28,20 versus
  « Quai (28.25) » of fig. 42. The datum is therefore taken as NGF by cross-check: the label says so and the sigma
  carries S_DATUM. (The IGN terrain is not a written cross-check: it is not cited.)
- Object: « Rail » or « Quai » written next to the elevation, or object inferred from a text or a named drawing
  convention (dash-dot line captioned « Voie »): wider floor for an inferred object.
- Sigma (m) = sqrt(floor² + S_REPERE² + other terms); the pipeline adds 0,1 for a platform brought to the rail.

Rerun: `uv run python -m pipeline.inference.saint_michel_anchors`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

from pipeline.inference.line_offsets import read_facts

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/depth-hunter/saint_michel_1987.jsonl"
REPORT = ROOT / "reports/modeler/saint_michel_1987.md"
FLOOR_NET, INFERRED_FLOOR, S_DATUM = 0.5, 1.0, 0.5
F = "saint_michel_notre_dame_equipements_faits"
DOC = "Études-Projets no. 1 of 1987 (RATP journal)"
LABEL = ("elevation written on a figure, taken as it is; datum taken as NGF by written cross-check (the text "
             "writes the low-water level « 26,50 NGF » and the figures carry « (26.50) » on the Seine); no conversion, no "
             "measurement on the drawing")
CROSS_CHECK_DATUM = ("written chain: low-water level « 26,50 NGF » (text, p. 22) and « (26.50) » on the Seine (fig. 11 and 12); "
                      "elevations shared between figures (ground 35.15, interchange hall 21.50, station B 8.90 on fig. 11 "
                      "and 12); hall 21.50 + 6,70 m of shaft to platform C (1988 article) = 28,20 versus « Quai "
                      "(28.25) » (fig. 42)")
INFERRED_LABEL = "; object inferred from the text (the word « quai » is not written next to the elevation)"

TABLE = [
    dict(id="sm_001", station_id="saint_michel_notre_dame", line="RER C", object="rail", fact=f"{F}:smn_eq_053",
         written_object=True, floor=FLOOR_NET, rationale_floor="clear elevation, « Rail » written next to it (0,5)",
         terms=[],
         note=f"{DOC}, PDF p. 38, fig. 42 « Accès est \"Petit Pont\" : coupe longitudinale »: « Rail (27.85) » and "
              "« Quai (28.25) » under the line C train. Line C station in service since 1979: existing "
              "state. Cross-checks: uncaptioned « (28.00) » in station C (fig. 12); interchange hall "
              "(21.50) + mechanised shaft to platform C of 6,70 m (1988 article) = 28,20, versus platform 28.25.",
         cross_check=[f"{F}:smn_eq_052", f"{F}:smn_eq_045", f"{F}:smn_eq_046", f"{F}:smn_eq_069"],
         replaces="cn_081"),
    dict(id="sm_002", station_id="saint_michel_notre_dame", line="RER B", object="platform", fact=f"{F}:smn_eq_047",
         written_object=False, floor=INFERRED_FLOOR,
         rationale_floor="object inferred from the text: the elevation is in the lower horizontal corridor into which the shafts open, "
                        "« relié au niveau des quais par des pénétrations » (1)",
         terms=[(0.3, "from platform to rail: platform height not written (0,3)")],
         note=f"{DOC}, PDF p. 22-24, fig. 11 and 12: « (8.90) » at the foot of the two shafts, in the horizontal corridor "
              "that runs along station B; the text (p. 22) says that the shafts open « dans un couloir horizontal "
              "relié au niveau des quais par des pénétrations de 3,50 m »: the corridor is at platform level. "
              "Station opened in 1988: the 1988 article confirms the shaft « de 12,50 m d'élévation » (21.50 − 12,50 = "
              "9,00) and the depth « de 26 m » (35.15 − 26 = 9,15, reference not written). The bottom of the shaft in the "
              "Seine « jusqu'à la cote 9,00 environ » (p. 28) is another object.",
         cross_check=[f"{F}:smn_eq_046", f"{F}:smn_eq_068", f"{F}:smn_eq_065", f"{F}:smn_eq_044", f"{F}:smn_eq_060"],
         replaces=None),
    dict(id="sm_003", station_id="cluny_la_sorbonne", line="M10", object="rail", fact=f"{F}:smn_eq_043",
         written_object=False, floor=INFERRED_FLOOR,
         rationale_floor="object inferred from a named drawing convention: the elevation is on the dash-dot line that carries "
                        "the captions « Voie 1 » and « Voie 2 » (running surface), « Rail » not written (1)",
         terms=[],
         note=f"{DOC}, PDF p. 40, fig. 46 « Salle des billets \"Cluny\" - Schéma de principe : plan et coupe »: "
              "« (25.15) » on the dash-dot line captioned « Voie 2 » and « Voie 1 » in the line 10 tunnel, under the "
              "ticket hall (31.70) and boulevard Saint-Germain (35.75). Line 10 tunnel existing (station "
              "reopened in 1988): existing state. The text places the hall and the section at the end of the station, in "
              "the three-track station throat (Cluny station-throat structure), not between the platforms: the centred elevation may "
              "refer to the connecting track (verdict: sigma raised to 1,5). Rail 10,6 m below the written ground, 6,5 m below the hall elevation: "
              "consistent with a hall resting on the tunnel vault (text p. 38).",
         cross_check=[f"{F}:smn_eq_041", f"{F}:smn_eq_042"], replaces=None),
]

DISCARDED = [
    ("saint_michel M4", "platforms « à près de 15 m sous le niveau du sol » (1976, smn_eq_084) and 15,50 m below the roadway "
     "(1905, smn_eq_105): round depths already taken by supports m01_m04_a008 to a010 (same 1905 value); "
     "kept as a cross-check, not a new support"),
    ("interchange hall (21.50), landing (20.50), north corridor (13.40), corridors and halls (28.00, 29.70, 31.70, "
     "32.70)", "objects absent from the track model (passenger spaces); for the Interior Modeler"),
    ("(28.00) of station C (fig. 12)", "uncaptioned, between the rail (27.85) and the platform (28.25) of fig. 42: "
     "cross-check of sm_001 only"),
    ("offsets between lines", "RER C − RER B and M10 − RER B: the elevations are already direct altitudes from the same "
     "document; an offset would count them twice. No written offset"),
    ("lot bastille", "no altitude or depth elevation (platform widths and lengths only)"),
    ("lot place_d_italie", "corridor CR 218 at +47,85 NGF and staircases of « 5 m » without a written link (see the batch "
     "ecarts_entre_lignes)"),
]


def build_support(c, facts):
    f = facts[c["fact"]]
    for k in [c["fact"]] + c["cross_check"]:
        if k not in facts:
            raise KeyError(f"{c['id']}: fact not found {k}")
    if f.get("evidence") != "elevation_on_plan" or f.get("correction"):
        raise ValueError(f"{c['id']}: not a written elevation")
    if c["written_object"] != (c["object"] in str(f.get("quote") or "").lower()):
        raise ValueError(f"{c['id']}: written object wrongly declared")
    terms = [c["floor"], S_DATUM] + [t for t, _ in c["terms"]]
    rationales = [c["rationale_floor"], f"datum taken as NGF by cross-check ({S_DATUM})"] + [m for _, m in c["terms"]]
    sigma = round(math.sqrt(sum(t * t for t in terms)), 3)
    a = {"id": c["id"], "station_id": c["station_id"], "line": c["line"], "measured_object": c["object"],
         "altitude_ngf_m": float(f["value"]), "sigma": sigma, "rationale_sigma": " ; ".join(rationales),
         "written_object": c["written_object"], "evidence": "elevation_on_plan",
         "label_evidence": LABEL + (INFERRED_LABEL if c["object"] == "platform" and not c["written_object"] else ""),
         "datum_altitude": "not written on the figure; taken as NGF by cross-check", "cross_check_datum": CROSS_CHECK_DATUM,
         "quote": str(f.get("quote") or "").strip(), "source_id": f["source_id"], "page": str(f.get("page")),
         "figure": f.get("figure") or f.get("quantity"), "state": "existing", "fact": c["fact"],
         "facts_origin": [c["fact"]], "cross_check": c["cross_check"], "note": c["note"],
         "republishable": "no", "batch_origin": "saint_michel_1987 (Modeler)"}
    if c["replaces"]:
        a["replaces"] = c["replaces"]
    return a


def _model(batch):
    from pipeline.inference import altitudes as A
    from pipeline.inference.anchors import _to_rail
    nd, seg, tracks, stl, idx = A.load()
    z = pd.read_parquet(A.MOD / "z_rail.parquet").z.to_numpy()
    det = pd.read_parquet(ROOT / "data/interim/anchors_detail.parquet")
    out = {}
    for a in batch:
        r = stl[(stl.station_id == a["station_id"]) & (stl.line == a["line"])].iloc[0]
        g = det[(det.station_id == a["station_id"]) & (det.line == a["line"]) & det.kept.astype(bool)]
        out[a["id"]] = dict(rail=a["altitude_ngf_m"] + _to_rail(a["measured_object"], a["line"])[0],
                            model=float(z[idx[r.nodes[0]]]), ground=float(r.ground),
                            supports=", ".join(f"{x.id} {x.z_rail:.2f} ± {x.sigma:.1f}" for x in g.itertuples()) or "none")
    return out


def build(write=True, compare=True):
    facts = read_facts()
    batch = [build_support(c, facts) for c in TABLE]
    if write:
        OUTPUT.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in batch))
        REPORT.write_text(report(batch, _model(batch) if compare else {}))
    return batch, DISCARDED


def report(batch, model):
    t = ["# Direct supports for Saint-Michel - Notre-Dame and Cluny - La Sorbonne (batch `saint_michel_1987`)", "",
         "Produced by `uv run python -m pipeline.inference.saint_michel_anchors` (rerunnable). The batch awaits the "
         "Verifier's verdicts; without a verdict, `pipeline.inference.anchors` retains nothing.", "",
         "## Candidats", "",
         "| Id | Station | Line | Object | Written elevation (m) | Rail (m) | Sigma (m) | Current model (m) | Current supports | Fact |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for a in batch:
        m = model.get(a["id"], {})
        rail = f"{m['rail']:.2f}" if m else "—"
        mod = f"{m['model']:.2f}" if m else "—"
        t.append(f"| {a['id']} | {a['station_id']} | {a['line']} | {a['measured_object']}"
                 f"{'' if a['written_object'] else ' (inferred)'} | {a['altitude_ngf_m']:.2f} | {rail} | {a['sigma']:.2f} | "
                 f"{mod} | {m.get('supports', '—')} | {a['fact'].split(':')[1]} |")
    t += ["", "Rail = written elevation for a rail; elevation − typical platform height for a platform (RER B: 1,10 m, + 0,1 of "
          "sigma added by the pipeline).", "", "### Details", ""]
    for a in batch:
        t.append(f"- **{a['id']}** — {a['note']} Sigma {a['sigma']:.2f} : {a['rationale_sigma']}."
                 + (f" Replaces support {a['replaces']} (table `REPLACEMENTS` in `pipeline/inference/anchors.py`, "
                    "effective only if this candidate is retained)." if a.get("replaces") else ""))
    t += ["", "## Datum", "", f"Taken as NGF by cross-check: {CROSS_CHECK_DATUM}. Datum uncertainty added to the "
          "sigma (0,5).", "", "## Verdicts (2026-12-14)", "",
          "sm_001 accord; sm_002 accord; sm_003 accord with sigma raised to 1,5 (elevation in the three-track station "
          "throat). The sigma correction of a verdict is applied by `pipeline.inference.anchors` (field "
          "`correction.sigma`, never downwards; tested). After the verdicts: labels without mention of the IGN terrain; "
          "sm_002 carries « object inferred from the text » and its own 0,3 m term for the unwritten platform height "
          "(sigma 1,12 → 1,16, upwards only).",
          "", "## Discarded or not retained", "", "| Object | Reason |", "|---|---|"]
    t += [f"| {o} | {r} |" for o, r in DISCARDED]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    batch, _ = build()
    print(f"{len(batch)} supports; written: {OUTPUT.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")
