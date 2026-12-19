"""Batch of anchors « etoile_1965_1966 »: candidates taken from the RER notices of 1965 and 1967, from the article by Lupiac (1966)
and, as a complement requested by the main agent, from a few web pages read in the browser (batch `navigateur_pages`).

Preparation only: this script runs neither `pipeline.inference.anchors` nor `altitudes`. It writes
  data/interim/depth-hunter/etoile_1965_1966.jsonl   one candidate per line, in the format of the Hunters' batches
  reports/modeler/etoile_1965_1966.md                   candidates, comparisons, discarded items, doubts
Without a Verifier verdict (reports/verification/ancrages_etoile_1965_1966.json), `pipeline.inference.anchors` reads the
batch but retains none of its rows (« non vérifié »).

Rules (instruction from the main agent, D-021 "old elevations", D-015):
- The datum of the 1965-1967 elevations is written nowhere: no elevation is converted to NGF, none enters as an
  altitude. Only the difference between a written ground and a written rail on the SAME figure enters, as a depth below ground;
  `pipeline.inference.anchors` derives the altitude from it with the model ground at the station point.
- Blurred digit: the depth takes the middle of the possible readings and the sigma covers the half-spread (never decided).
- Ground followed by « env »: sigma floor of 1 m. Object not written: it is not a rail; « inconnu » object, floor 2 m.
- « projeté » state: + 0,5 m, unless the 1966 article (structure under construction) writes the same value: the list
  `confirmation` then carries the facts that confirm it and the candidate is written « existant » (recorded choice).
- The Readers' reading prevails over the older survey by the Documentalist (same documents); disagreements are
  noted in the `disagreements` field and in the report.
- Location identifiable without guessing: a model station crossed by the figure. A tunnel point is not a
  station: it is not proposed (the batch format anchors a station x line).
Sigma (m) = sqrt(floor² + reading half-spread²), floor = 0,5 (two clear elevations), 1 (« env »), 2 (object not
written), + 0,5 if planned and not confirmed. Published depth: at least the sigma of the fact.

Rerun: `uv run python -m pipeline.inference.etoile_anchors`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.inference import campaign_anchors as ac

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data/interim/depth-hunter/etoile_1965_1966.jsonl"
REPORT = ROOT / "reports/modeler/etoile_1965_1966.md"
LR, LL, DOC, NAV = "etoile_rer_1965_1967", "etoile_lupiac_1966", "etoile_cotes_faits", "navigateur_pages"
FILES = [f"data/interim/document-reader/{LR}.jsonl", f"data/interim/document-reader/{LL}.jsonl",
            f"data/interim/documentalist/{DOC}.jsonl", f"data/interim/document-reader/{NAV}.jsonl"]
FLOOR_NET, FLOOR_ENV, FLOOR_OBJECT, PROJECTED_MAJ = 0.5, 1.0, 2.0, 0.5
LABEL_DIFF = ("inferred depth: ground − rail difference of two elevations written on the same figure, datum not "
                  "written, no elevation converted to NGF")
LABEL_DEPTH = "published depth (text), reference and object written; no elevation converted"
ET = "charles_de_gaulle_etoile"
DOC133 = "Doc. 133 (RER notice, May-June 1965, PDF p. 13), cross-section of Étoile station"

# ----------------------------------------------------------------------------------------------- candidate table
TABLE: list[dict] = []


def D(id_, sta, ln, rail, ground, note, confirmation=(), cross_check=(), disagreements=()):
    TABLE.append(dict(id=id_, rule="difference", station_id=sta, line=ln, rail=f"{LR}:{rail}" if ":" not in rail else rail,
                      ground=f"{LR}:{ground}" if ":" not in ground else ground, note=note, confirmation=list(confirmation),
                      cross_check=list(cross_check), disagreements=list(disagreements)))


def P(id_, sta, ln, object, fact, sigma_min, rationale, note, cross_check=(), disagreements=()):
    TABLE.append(dict(id=id_, rule="depth", station_id=sta, line=ln, object=object, fact=fact, rail=fact, ground=fact,
                      sigma_min=sigma_min, rationale=rationale, note=note, confirmation=[], cross_check=list(cross_check),
                      disagreements=list(disagreements)))


D("et_001", ET, "M1", "etrer_001", "etrer_005",
  f"{DOC133}: « Rail » of the line 1 station (label « station \"ETOILE\" ») and ground of the square « [57 42] env » "
  "above the stations. Last digit of the rail blurred (48,29 or 48,28), not decided. Cross-check: Lupiac 1966 writes "
  "(48,17), object not written, in the line 1 section at the east end of the RER station (fig. 5), 0,1 m from the rail of "
  "the station; in fig. 2 of 1966 (same section) the rail is illegible.",
  cross_check=[f"{LL}:etlup_022", f"{LL}:etlup_021"],
  disagreements=["etoile_cotes_f011 (Documentalist) retains 48,29; the Reader reads 48,29 or 48,28: not decided",
              "etoile_cotes_f010 (Documentalist) gives « M1 est 9,2 m » from (48,17) and the ground at the middle of the square: "
              "no ground elevation lies directly above this section (Reader), not used"])
D("et_002", ET, "M6", "etrer_002", "etrer_005",
  f"{DOC133}: « Rail » of the line 6 station (label « station \"ETOILE\" ») and ground « [57 42] env ». Last "
  "digit of the rail covered by a line (48,25; 48,28; 48,29), not decided. Cross-checks: Lupiac 1966, « Rail (48,16) » "
  "of line 6 at ring 198 (fig. 16, west-side tunnel, without ground); (48,28) or (48,20) in the line 6 station "
  "and (48,28), (46,28) or (48,20) in the west-side section (fig. 5, objects not written).",
  cross_check=[f"{LL}:etlup_107", f"{LL}:etlup_008", f"{LL}:etlup_005", f"{LL}:etlup_023"],
  disagreements=["Documentalist's report: M6 « Rail [48 29] » on Doc. 133; the Reader reads [48 25], last digit "
              "5, 8 or 9: the Reader's reading retained, middle of the readings",
              "etoile_cotes_f012 (Documentalist) reads (48,28) in the M6 station of fig. 5 of 1966; the Reader reads 48,28 "
              "or 48,20 (cross-check only)"])
D("et_003", ET, "RER A", "etrer_004", "etrer_005",
  f"{DOC133}: « Rail » of the RER station (a project in 1965) and ground « [57 42] env ». Same rail (32,08) written six times by "
  "Lupiac in 1966 (elevation of the adopted project), structural work completed (junction of the last ring in September 1965) and invert "
  "built at elevation 31,39, rail 0,69 m above; the platforms (33,18 on the figures, 33,14 in the text) are "
  "not said to be built; station opened in 1970 at this location. Replaces support cn_003 (1971 brochure, « 25 m », probable "
  "rounding of the same elevation), which becomes a confirmation as soon as et_003 is retained (`REPLACEMENTS`, "
  "pipeline/inference/anchors.py). "
  "Cross-checks from 1966: fig. 2 (same section, Sol (57,42) env., RAIL (32,08) barely legible); fig. 5, rail 32,08 under "
  "the grounds (56,50), (57,42) and (56,39) written along the station (24,42; 25,34; 24,31 m); text « à une profondeur de "
  "25 m environ ».",
  confirmation=[f"{LL}:etlup_011", f"{LL}:etlup_064", f"{LL}:etlup_087", f"{LL}:etlup_088", f"{LL}:etlup_089",
                f"{LL}:etlup_090"],
  cross_check=[f"{LL}:etlup_021", f"{LL}:etlup_025", f"{LL}:etlup_001", f"{LL}:etlup_002", f"{LL}:etlup_003",
               f"{LL}:etlup_010", f"{LL}:etlup_120", f"{LL}:etlup_058", f"{LL}:etlup_062", f"{LL}:etlup_043",
               f"{LL}:etlup_048"],
  disagreements=["etoile_cotes_f015 (Documentalist) places Sol (57,42) of fig. 5 at the secondary shaft; the Reader sees it "
              "towards the middle of the profile, directly above line 2 (no effect: the candidate takes the ground from Doc. 133)",
              "etoile_cotes_f001/f002: platform 33,14 (text) versus 33,18 (figures), deviation kept (cross-check only)"])
D("et_004", "saint_augustin", "M9", "etrer_034", "etrer_035",
  "Doc. 137 (RER notice, 1965, PDF p. 15; identical in 1967), cross section « sous la station Saint-Augustin »: "
  "« Rail (23,00) » written twice (once per track) in the line 9 station (label « station \"St AUGUSTIN\" ») and "
  "« Sol(31,67) » of boulevard Haussmann directly above the station. Existing structure; only the RER tunnel below is planned "
  "(not used). No current anchor of line 9 at Saint-Augustin.")
P("et_010", "val_de_fontenay_rer_a", "RER A", "platform", f"{NAV}:navp_001", 0.5,
  "value to the centimetre; top of the staircase = street of entrance 6 (pavement or roadway not stated), whose IGN ground is at "
  "0,2 m from that of the station point",
  "RATP modernisation page for Val de Fontenay (read in the browser, D-025): the fixed staircase of the new entrance 6 « Place du "
  "Général-de-Gaulle », at street level on avenue du Val de Fontenay, « amène au quai 6,25 m plus bas » (platform towards Paris). "
  "Depth of the PLATFORM below the street of this entrance, not of the rail: object « quai », the model platform height gives the "
  "rail. No current anchor of RER A at Val de Fontenay (model: typical value).")
# ----------------------------------------------------------------------------------------------- discarded facts
L, R_ = (lambda *n: [f"{LL}:etlup_{k}" for k in n]), (lambda *n: [f"{LR}:etrer_{k}" for k in n])
DISCARDED: list[tuple[str, str, list[str]]] = [
    ("location: tunnel, not the station", "Étoile, line 2: Doc. 133 cuts through the line 2 TUNNEL above the RER vault "
     "(« ligne n°2 », without « station »). Ground − rail = 57,42 − 41,78 = 15,64 m below the square at the section. The point of the "
     "model M2 station (under avenue de Wagram) has an IGN ground 2,1 m lower than the crossing: the depth would put "
     "the rail there 2 m too low. Cross-check of the current support (see report). Same rails 41,78 without ground in Lupiac",
     R_("003") + L("024", "118", "119", "006")),
    ("line point", "Étoile, line 1 in tunnel on either side of the RER station (Lupiac, fig. 5): (45,84) on the west side and "
     "(48,17) on the east side, objects not written; (45,84) without ground directly above its section. These are not station points "
     "(placement discussed in the report)", L("004", "009")),
    ("line point", "RER tunnel outside a station: avenue de Friedland (Doc. 135), under Saint-Augustin (Doc. 137, no RER "
     "station), under the Seine (Doc. 127, no ground), avenue Courteline (Doc. 269), siding west of Nation (Doc. 268, "
     "location not written), under the SNCF Paris-Versailles line (Doc. 245, no ground)",
     R_("027", "028", "033", "024", "070", "071", "068", "069", "079", "080")),
    ("place not identifiable", "avenue de Neuilly (Doc. 256): RER - line 1 crossing without a position along the avenue; "
     "Nanterre (Doc. 242, 243): location not written; station « M » (Doc. 244): unnamed station, objects not written",
     R_("049", "050", "051", "072", "073", "074", "075", "076", "077", "078")),
    ("contradiction not resolved", "Auber: RER rail « Rail(120) » in 1965 (without ground) versus « RAIL (1,70) » in 1967; rail of "
     "line 3 22,18 (1965) versus 28,18 (1967); and line 3 is in a tunnel under rue Auber there, not in a station. The "
     "ground − platform of 1967 (34,20 − 2,80 = 31,40) is already support cn_001 (31,40 m, RATP bulletin)",
     R_("036", "037", "038", "040", "056", "057", "058", "059", "060", "048")),
    ("duplicate", "Nation (Doc. 266, 1967): same RATP drawing as the section in the 1971 brochure already retained (cn_083 RER A, "
     "cn_084 line 2), identical values: counting the same drawing twice would shift the median",
     R_("063", "064", "065", "066")),
    ("object or reference not in the list", "La Défense (Doc. 121): forecourt on a slab (not the ground) and platform not written; generic "
     "range « 20 à 25 m » without a station", R_("020", "021", "015")),
    ("object not in the list", "Étoile 1966: planned vehicle passage, project abandoned (fig. 7 a), envelope « 17 m environ » "
     "of lines 1, 6, 2, cover of the Marceau sewer main, shaft grounds without a rail on the figure (fig. 11, fig. 22)",
     L("026", "042", "053", "054", "096", "110")),
    ("survey replaced", "Documentalist's survey of the same documents: the Readers' reading prevails (disagreements "
     "noted in the candidates and the report)",
     [f"{DOC}:etoile_cotes_f{n:03d}" for n in (1, 2, 3, 4, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 24)]),
    ("not independent", "Mairie de Saint-Ouen L14 (Structurae, 21 m) and line 3 bis (range 19-25 m, without station or "
     "object): same figures as Wikipédia, already retained; probably a common origin, not a confirmation",
     [f"{NAV}:navp_049", f"{NAV}:navp_027"]),
    ("confirmation", "Hôpital Bicêtre L14: « quais [...] à 22 mètres en sous-sol » (project page of the Viguier practice on "
     "World-Architects). Same origin as the already retained support cp_m10m14_059 (Wikipédia EN, 22 m, which cites the project "
     "page of the same practice): confirmation of that support (it states its object, the platforms), not a third value. "
     "Removed from the batch after the verdict (former candidate et_011): the station median does not move",
     [f"{NAV}:navp_054"]),
    ("object not in the list", "height difference of an escalator (Austerlitz, M5), bottom and top not named: not a rail support",
     [f"{NAV}:navp_012"]),
]


# ----------------------------------------------------------------------------------------------- lecture
def read_facts() -> dict[str, dict]:
    out = {}
    for rel in FILES:
        f = ROOT / rel
        for line in f.read_text().splitlines():
            if line.strip():
                d = json.loads(line)
                d["_file"] = rel
                out[f"{f.stem}:{d['id']}"] = d
    return out


def _floating(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return float(x)
    return float(str(x).replace(",", ".").strip())


def read_value(f) -> tuple[float | None, float]:
    """(middle of the possible readings, half-spread); a clear elevation gives (value, 0). Nothing is decided."""
    vals = [_floating(v) for v in (f.get("possible_readings") or [])]
    if isinstance(f.get("value"), (int, float)) and not isinstance(f.get("value"), bool):
        vals.append(float(f["value"]))
    if not vals:
        return None, 0.0
    lo, hi = min(vals), max(vals)
    return round((lo + hi) / 2, 4), round((hi - lo) / 2, 4)


def _env(f):
    return "env" in f"{f.get('quote') or ''} {f.get('written_object') or ''} {f.get('written_value') or ''}".lower()


def _written_rail(f):
    return "rail" in str(f.get("written_object") or "").lower()


def build_candidate(c, facts):
    refs = [c["rail"]] if c["rule"] == "depth" else [c["rail"], c["ground"]]
    missing = [r for r in refs + c["confirmation"] + c["cross_check"] if r not in facts]
    if missing:
        raise KeyError(f"{c['id']} : faits introuvables {missing}")
    if any(r.startswith(DOC + ":") for r in refs + c["confirmation"]):
        raise ValueError(f"{c['id']}: Documentalist's survey used (the Reader's reading prevails)")
    fs = [facts[r] for r in refs]
    for r, f in zip(refs, fs):
        if f.get("correction") or f.get("evidence") in ("measured_image", "measured_on_plan"):
            raise ValueError(f"{c['id']}: fact {r} corrected or measured on a drawing")
    state_facts = {r: facts[r].get("state") for r in refs}
    projected = any(e == "projected" for e in state_facts.values())
    base = {"id": c["id"], "station_id": c["station_id"], "line": c["line"]}
    if c["rule"] == "difference":
        fr, fsol = facts[c["rail"]], facts[c["ground"]]
        if (fr["source_id"], str(fr["page"]), fr.get("figure")) != (fsol["source_id"], str(fsol["page"]), fsol.get("figure")):
            raise ValueError(f"{c['id']}: ground and rail not on the same figure")
        g = str(fr.get("quantity") or "").lower()
        if "station" not in g or "tunnel" in g:
            raise ValueError(f"{c['id']}: fact {c['rail']} does not describe a station (« {fr.get('quantity')} »): "
                             "a tunnel point does not anchor a station")
        r, dr = read_value(fr)
        s, ds = read_value(fsol)
        for k in c["confirmation"]:
            if abs(read_value(facts[k])[0] - r) > 0.005 or not k.startswith(LL + ":"):
                raise ValueError(f"{c['id']}: {k} does not confirm the same value in the 1966 article")
        rail_ok = _written_rail(fr)
        object = "rail" if rail_ok else "unknown"
        floor, rationales = FLOOR_NET, ["two elevations written on the same figure (0,5)"]
        if _env(fsol):
            floor, rationales = max(floor, FLOOR_ENV), rationales + ["ground followed by « env » (floor 1)"]
        if not rail_ok:
            floor, rationales = max(floor, FLOOR_OBJECT), rationales + ["object not written: not a rail (floor 2)"]
        if projected and not c["confirmation"]:
            floor, rationales = floor + PROJECTED_MAJ, rationales + ["planned state not confirmed (+0,5)"]
        elif projected:
            rationales.append("planned state in 1965, same value written by the 1966 article (structural work completed): no "
                          "majoration")
        half = round(dr + ds, 4)
        if half:
            rationales.append(f"blurred digit: half-spread of the readings {half:.3f} m covered")
        sigma = math.hypot(floor, half)
        val = round(s - r, 3)
        lect = (f"{r:.3f} (milieu de {', '.join(f'{_floating(v):.2f}' for v in fr['possible_readings'])})"
                if dr else f"{r:.2f}")
        computation = (f"ground − rail = {s:.2f} − {lect} = {val:.3f} m (facts {c['ground']} and {c['rail']}, same figure; "
                  f"datum not written, no conversion)")
        state = "projected" if projected and not c["confirmation"] else "existing"
        base.update(measured_object=object, depth_m=val)
        evidence, label, figure = "elevation_on_plan", LABEL_DIFF, fr.get("figure")
        extra = {"fact_rail": c["rail"], "fact_ground": c["ground"], "written_object_rail": fr.get("written_object"),
                 "readings_rail": fr.get("possible_readings"), "written_value_rail": fr.get("written_value"),
                 "written_value_ground": fsol.get("written_value")}
    else:
        f = fs[0]
        val = float(f["value"])
        sigma = max(float(c["sigma_min"]), float(f.get("sigma") or 0.0))
        rationales = [c["rationale"]]
        computation = f"published depth: {f.get('measured_object')} at {val:g} m below « {f.get('datum')} » (fact {c['fact']})"
        state = "projected" if projected else "existing"
        base.update(measured_object=c["object"], depth_m=val)
        evidence, label, figure = f.get("evidence") or "text", LABEL_DEPTH, "page text"
        extra = {"fact_rail": c["fact"], "fact_ground": None, "written_object_rail": f.get("measured_object"),
                 "readings_rail": None, "written_value_rail": f"{val:g} m", "written_value_ground": f.get("datum")}
    sources = sorted({str(f.get("source_id")) for f in fs})
    rationale_sigma = " ; ".join(rationales)
    note = (f"{c['note']} Computation: {computation}. Sigma {sigma:.2f} m: {rationale_sigma}. Original facts: {', '.join(refs)}"
            f"{' ; confirmation : ' + ', '.join(c['confirmation']) if c['confirmation'] else ''}"
            f"{' ; recoupement : ' + ', '.join(c['cross_check']) if c['cross_check'] else ''}.")
    base.update({"resolution": max([float(f.get("resolution") or 0.0) for f in fs] + [0.005]), "sigma": round(sigma, 3),
                 "evidence": evidence, "label_evidence": label,
                 "quote": " / ".join(str(f.get("quote") or "").strip() for f in fs)[:160],
                 "source_id": ";".join(sources), "source_url": next((f.get("source_url") for f in fs if f.get("source_url")), None),
                 "state": state, "state_facts": state_facts, "note": note,
                 "page": " ; ".join(sorted({str(f.get("page")) for f in fs if f.get("page") is not None})),
                 "figure": figure, "rule": c["rule"], "computation": computation, "rationale_sigma": rationale_sigma,
                 "facts_origin": refs, **extra, "confirmation": c["confirmation"], "cross_check": c["cross_check"],
                 "disagreements": c["disagreements"], "batch_origin": "etoile_1965_1966 (notices RER 1965-1967, Lupiac 1966, "
                                                              "pages lues au navigateur)"})
    return base


# ----------------------------------------------------------------------------------------------- model
def _model():
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    z = pd.read_parquet(ROOT / "data/interim/model/z_rail.parquet")
    zi = z.set_index("id")
    out = {}
    for r in stl.itertuples():
        ids = [i for i in r.nodes if i in zi.index]
        zz = zi.loc[ids]
        out[(r.station_id, r.line)] = {"ground": float(r.ground), "z": float(zz.z.mean()) if ids else np.nan,
                                        "sigma": float(zz.sigma.mean()) if ids else np.nan, "x": r.x, "y": r.y,
                                        "method": zz.method.mode().iat[0] if ids else None}
    return out, z


def _z_close(z, x, y, ln):
    s = z[z.line_dom == ln]
    d = np.hypot(s.x - x, s.y - y)
    i = d.idxmin()
    return float(s.z[i]), float(s.sigma[i]), float(d[i])


def _ground_ign(x, y):
    from pipeline.adapters.terrain import altitude
    return float(altitude(np.array([x]), np.array([y]))[0])


# ----------------------------------------------------------------------------------------------- programme
def build(write=True):
    facts = read_facts()
    model, anc, det, to_rail = ac._context()
    ids = [c["id"] for c in TABLE]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate identifiers")
    kept = []
    for c in TABLE:
        l = build_candidate(c, facts)
        if (c["station_id"], c["line"]) not in model:
            raise ValueError(f"{c['id']}: station x line absent from the model")
        kept.append((l, ac.compare(l, model, anc, det, to_rail)))
    used = {r for c in TABLE for r in [c["rail"], c["ground"]] + c["confirmation"] + c["cross_check"]}
    discarded = []
    for cat, rationale, refs in DISCARDED:
        for r in refs:
            if r not in facts:
                raise KeyError(f"discarded item not found: {r}")
            if r in used:
                raise ValueError(f"{r} both in the TABLE and in ECARTES")
        discarded.append({"categorie": cat, "rationale": rationale, "facts": refs})
    categories = used | {r for _, _, refs in DISCARDED for r in refs}
    non_classes = sorted(k for k, d in facts.items() if ac.examinable(d) and k not in categories)
    if write:
        OUTPUT.write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l, _ in kept))
        REPORT.write_text(report(kept, discarded, non_classes, facts))
    return kept, discarded, non_classes


def _f(x, n=2, sign=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    return f"{x:+.{n}f}" if sign else f"{x:.{n}f}"


def _etoile_geometry():
    """Crossings of the model M1 and M2 tracks with the footprint of the RER A platforms at Étoile (for the report)."""
    import geopandas as gpd
    from shapely.geometry import box
    from shapely.ops import unary_union
    f = gpd.read_parquet(ROOT / "data/canonical/features.parquet")
    s = f[f.intersects(box(647900, 6863700, 648800, 6864400))]
    t = s["type"]
    rer = unary_union(s[(t == "platform") & (s.line == "RER A")].geometry).convex_hull
    out = {"rer_x": (rer.bounds[0], rer.bounds[2])}
    for ln in ("M1", "M2"):
        q = s[(t == "platform") & (s.line == ln) & (s.station == ET)]
        out[f"{ln}_quai_x"] = (q.total_bounds[0], q.total_bounds[2])
        segs = []
        for g in s[(t == "track") & (s.line == ln)].geometry:
            i = g.intersection(rer.buffer(12))
            for p in getattr(i, "geoms", [i]):
                if not p.is_empty and p.length > 5:
                    segs.append(p)
        out[f"{ln}_crossings"] = segs
    return out


def report(kept, discarded, non_classes, facts):
    model, z = _model()
    t = ["# Batch of candidates `etoile_1965_1966` (Modeler, 2026-12-13)", "",
         "Produced by `uv run python -m pipeline.inference.etoile_anchors` (rerunnable). Preparation only: neither "
         "`pipeline.inference.anchors` nor `altitudes` was run; the batch "
         "`data/interim/chasseur-profondeurs/etoile_1965_1966.jsonl` awaits the blind verdicts of the Verifier "
         "(`reports/verification/ancrages_etoile_1965_1966.json`). Without a verdict, `pipeline.inference.anchors` reads it and "
         "retains nothing from it.", "",
         "Sources of the facts: RER notices of 1965 and 1967 (`etoile_rer_1965_1967`), article by Lupiac 1966 "
         "(`etoile_lupiac_1966`), Documentalist's survey (`etoile_cotes_faits`, read for the disagreements only), pages "
         "read in the browser (`navigateur_pages`, addition requested during the task).", "",
         "Rule for the 1965-1967 elevations: datum not written. No elevation is converted to NGF, none enters as an "
         "altitude; only the ground − rail difference of two elevations written on the same figure enters, as a depth. "
         "The « altitude this would give » below is the one `pipeline.inference.anchors` would compute: model IGN ground "
         "at the station point − depth (− platform height for a platform). No measurement on a drawing (D-015).", "",
         "## Rework after verdict (batch redone once, section 12)", "",
         "Blind verdict of the Verifier (`reports/verification/ancrages_etoile_1965_1966.md`): five agreements, one "
         "disagreement (et_011), 0 reading errors; batch rejected at 1 in 6 and redone. What changes, and nothing else (the "
         "values, sigmas and facts of the five candidates in agreement are unchanged):", "",
         "1. **et_011 (Hôpital Bicêtre, 22 m) removed from the batch; navp_054 classed as « confirmation » of cp_m10m14_059.** The "
         "two 22 m values have the same origin (project page of the Viguier practice). Option chosen: removal, rather than "
         "substituting et_011 for cp_m10m14_059. Reasons: no code in `pipeline/` to change for this station; "
         "cp_m10m14_059 is already verified and retained, whereas et_011 carries a « désaccord » verdict and would be retained only "
         "after a new pass (the station would lose its 22 m value in the meantime); the altitude does not change "
         "(`anchors` treats the « inconnu » object of cp_m10m14_059 as a platform, same conversion as « quais »); only "
         "the sigma of cp_m10m14_059 is wider (2 m floor for the unstated object), which is prudent. Median of the "
         "station: two values (26 m and 22 m), as before; no double counting.",
         "2. **et_003 replaces cn_003 (« 25 m », 1971 brochure), which becomes a confirmation.** Precedent of Porte "
         "Maillot (D-022, addendum). Implemented by `REPLACEMENTS` and `apply_replacements` in "
         "`pipeline/inference/anchors.py` (test written first: `tests/test_ancrages_remplacements.py`). Difference from "
         "`CONFIRMATIONS`: the replacement happens only if et_003 is itself retained (verdict « accord »); otherwise cn_003 "
         "remains the support, so that the station does not lose its support while awaiting the new verdict. The « Current "
         "support » column below still shows cn_003: `anchors` has not been rerun.",
         "3. **Minor remarks.** (a) The note of et_003 no longer calls the platforms « existants »: invert built at 31,39, "
         "platforms not said to be built, rail = elevation of the adopted project. (b) `test_expected_candidates` required et_011: "
         "the requirement is removed and replaced by `test_et_011_retire_apres_verdict` (test written for this batch, changed on "
         "verdict; no acceptance test and no test of another batch touched). (c) « Station, not tunnel » rule: a "
         "check is added in `build_candidate`: a difference is accepted only if the quantity of the rail "
         "fact, written by the Reader, contains « station » and not « tunnel » (`test_station_et_non_tunnel` checks "
         "that etrer_003, the line 2 tunnel, is refused). Limit: this check relies on the Reader's description; "
         "a geometric check (elevation placed within the footprint of the model platforms) is not possible, because no figure "
         "gives a position in plan that can be obtained without measuring the drawing (D-015).", "",
         "## Candidats", "",
         "| Id | Station | Line | Object | Depth (m) | Sigma (m) | State | Computation | IGN ground at the point | Rail altitude "
         "this would give | Current model (rail) | Deviation from the model | Current support | Deviation from the support |",
         "|" + "---|" * 14]
    for l, c in kept:
        m = model[(l["station_id"], l["line"])]
        t.append(f"| {l['id']} | {l['station_id']} | {l['line']} | {l['measured_object']} | {l['depth_m']:.3f} | "
                 f"{l['sigma']:.2f} | {l['state']} | {l['computation'].split(' (fait')[0]} | {m['ground']:.2f} | {c['z_candidat']:.2f} | "
                 f"{m['z']:.2f} ± {m['sigma']:.2f} ({m['method']}) | {_f(c['ecart_modele'], 2, True)} | "
                 f"{_f(c['z_ancrage'])} {('(' + c['anchor_id'] + ')') if c['anchor_id'] else ''} | "
                 f"{_f(c['ecart_ancrage'], 2, True)} |")
    t += ["", "Sigma written in the batch = uncertainty of the depth; `pipeline.inference.anchors` will add that of the reference "
          "ground (at least 1 m) and, for a platform, 0,1 m.", "",
          "### Details per candidate", ""]
    for l, _ in kept:
        t += [f"- **{l['id']}** ({l['station_id']}, {l['line']}) — figure: {l['figure']}. Computation: {l['computation']}. "
              f"Sigma {l['sigma']:.3f}: {l['rationale_sigma']}. Label: {l['label_evidence']}."
              + (f" Confirmation : {', '.join(l['confirmation'])}." if l['confirmation'] else "")
              + (f" Disagreements: {' ; '.join(l['disagreements'])}." if l['disagreements'] else "")]
    # -------------------------------------------- Étoile: line 2 and line 1 tunnels
    t += ["", "## Étoile: line 2 and line 1 in tunnel (not proposed)", ""]
    try:
        g = _etoile_geometry()
        geo = True
    except Exception as e:  # the report is still written without the canonical model
        geo, g = False, {}
        t.append(f"Model geometry not read ({e.__class__.__name__}).")
    x_cr, y_cr = 648294.0, 6864035.0      # middle of the M2 section within the footprint of the RER platforms (see geometry below)
    m2 = model[(ET, "M2")]
    s_cr = _ground_ign(x_cr, y_cr)
    z2, s2, _ = _z_close(z, x_cr, y_cr, "M2")
    t += [f"**Line 2.** Doc. 133 cuts through the line 2 tunnel resting on the RER vault (« ligne n°2 », without « station »). "
          f"Ground − rail = 57,42 − 41,78 = 15,64 m below the square, at the section. The point of the model M2 station has an IGN ground "
          f"of {m2['ground']:.2f}; at the crossing of the M2 tracks with the footprint of the RER platforms, the IGN ground is {s_cr:.2f} "
          f"({s_cr - m2['ground']:+.2f} m). Applied at the station point, the depth would give {m2['ground'] - 15.64:.2f}; "
          f"counted from the IGN ground of the crossing, {s_cr - 15.64:.2f} at the crossing. Model: {m2['z']:.2f} at the station, "
          f"{z2:.2f} ± {s2:.2f} at the M2 node nearest to the crossing; current support 41,79 ± 1,60 (two depths of "
          f"13 m at the platform). The crossing touches the south-west end of the model M2 platforms, but the batch format "
          f"applies the depth to the ground of the station point: a 2 m reference error. Not proposed; it is a "
          f"cross-check of the current support ({s_cr - 15.64 - 41.79:+.2f} m), not a new support.", ""]
    if geo:
        rx = g["rer_x"]
        q1 = g["M1_quai_x"]
        cr = sorted(g["M1_crossings"], key=lambda p: p.centroid.x)
        west = [p for p in cr if p.centroid.x < q1[0]]
        east = [p for p in cr if p.centroid.x > q1[0] + 0.5 * (q1[1] - q1[0])]
        t += [f"**Line 1 in tunnel (Lupiac, fig. 5).** Footprint of the model RER platforms: x from {rx[0]:.0f} to {rx[1]:.0f} "
              f"(Lambert-93, about {rx[1] - rx[0]:.0f} m). M1 platforms of the station: x from {q1[0]:.0f} to {q1[1]:.0f}, "
              "above the eastern half of the RER station, as on Lupiac's plan (fig. 3)."]
        zcr = {}
        for display_name, grp, elevation, ground_txt in (("west", west, 45.84, "no ground elevation directly above the section; (56,50) at the "
                                         "main shaft and (57,42) in the middle"),
                                        ("east", east, 48.17, "Sol (56,39) at the east shaft, adjacent")):
            if not grp:
                t.append(f"- {display_name} side: no crossing found in the model.")
                continue
            xs = [c[0] for p in grp for c in p.coords]
            ys = [c[1] for p in grp for c in p.coords]
            xm, ym = float(np.mean(xs)), float(np.mean(ys))
            zc, sc, _ = _z_close(z, xm, ym, "M1")
            zcr[display_name] = zc
            dq = (q1[0] - max(xs)) if display_name == "west" else (min(xs) - q1[1])
            t.append(f"- {display_name} side: ({elevation:.2f}), object not written; {ground_txt}. The model M1 tracks cross "
                     f"the RER footprint between x {min(xs):.0f} and {max(xs):.0f} (extent {max(xs) - min(xs):.0f} m lengthwise, "
                     f"oblique crossing), {dq:+.0f} m from the {display_name} end of the M1 platforms (negative: overlap). "
                     f"IGN ground {_ground_ign(xm, ym):.2f}; model at the nearest M1 node {zc:.2f} ± {sc:.2f}.")
        t += ["",
              "Placement: the lengthwise order in fig. 5 (west: in the western 50 m part, between main shaft and "
              "secondary shaft; east: just west of the east shaft) agrees with the model crossings, but not "
              "better than their extent: 60 m to the west, 77 m to the east, oblique crossings, profile without a graphic scale "
              "(no measurement on the drawing, D-015). To the east, the model crossing overlaps the end of the M1 platforms: "
              "the document does not say whether (48,17) is in the station or in the tunnel. Position uncertainty: ±30 to "
              "40 m along the track, i.e. 0,6 to 1,6 m of rail at 20-40 ‰. Not proposed: (1) placement not certain to "
              "this precision; (2) these are tunnel points (or, to the east, perhaps the end of the station), and the "
              "batch format anchors a station x line, applied to the ground and the nodes of the station: it would need a "
              "point anchor, which does not exist in `pipeline.inference.anchors`; (3) the object is not written (by "
              "analogy with the other sections of fig. 5, probably the rail: this is an inference); (4) (45,84) "
              "has no ground at its section. For information only: 48,17 is 0,1 m from the rail of the station on "
              "Doc. 133 (48,285), and 45,84 is 2,4 m lower: line 1 descends towards Argentine; the model has "
              f"{_f(zcr.get('east', np.nan) - zcr.get('west', np.nan))} m between its nodes at the two crossings, versus "
              "2,33 m written.", ""]
    # -------------------------------------------- discarded
    t += ["## Discarded pairs and facts", "", "| Reason | Explanation | Facts |", "|---|---|---|"]
    t += [f"| {e['categorie']} | {e['rationale']} | {', '.join(r.split(':')[1] for r in e['facts'])} |" for e in discarded]
    t += ["", "Ground / rail pairs of the notices, one by one:", "",
          "| Figure | Location | Ground − structure | Decision |", "|---|---|---|---|",
          "| Doc. 256 (1967) | avenue de Neuilly, M1 and RER | 34,23 − 22,62 = 11,61 ; 34,23 − 12,08 = 22,15 | discarded: "
          "position along the avenue not written, no station |",
          "| Doc. 135 (1965) | avenue de Friedland, RER | 48,92 − 25,53 = 23,39 | discarded: tunnel, no station |",
          "| Doc. 137 (1965) | Saint-Augustin, M9 and RER | 31,67 − 23,00 = 8,67 ; 31,67 − 6,40 = 25,27 | M9 proposed "
          "(et_004); RER discarded: tunnel, no RER station |",
          "| Doc. 260 (1967) / Doc. 138 (1965) | Auber, RER and M3 | 34,20 − 1,70 = 32,50 ; 34,20 − 28,18 = 6,02 | discarded: "
          "1,20 (1965) versus 1,70 (1967) for the RER rail, 22,18 versus 28,18 for line 3, not resolved; line 3 "
          "is in a tunnel there; ground − platform (31,40) already in support cn_001 |",
          "| Doc. 266 (1967) | Nation, RER and M2 | 49,38 env − 24,09 = 25,29 ; 49,38 env − 43,58 = 5,80 | discarded: same "
          "drawing as cn_083 and cn_084, already retained (no double counting) |",
          "| Doc. 268 (1967) | siding west of Nation | 44,93 − 23,66 = 21,27 | discarded: siding tunnel, location "
          "not written |",
          "| Doc. 269 (1967) | avenue Courteline | 50,92 − 34,20 = 16,72 | discarded: tunnel, no station |",
          "| Doc. 242 / 243 (1967) | Nanterre | 34,40 env − 27,10 = 7,30 ; 29,50 env − 20,08 = 9,42 | discarded: location "
          "not written |",
          "| Doc. 244 (1967) | station « M » | 51,50 env − 41,10 = 10,40 ; − 34,10 = 17,40 | discarded: unnamed station, "
          "objects not written |", ""]
    t += ["Pages read in the browser: Val de Fontenay (navp_001) is proposed (et_010); Hôpital Bicêtre (navp_054) is "
          "a confirmation of cp_m10m14_059 (same origin, see « Rework after verdict »); Mairie de Saint-Ouen (navp_049, 21 m) and the 19-25 m range of line 3 bis (navp_027) are "
          "not: same figures as Wikipédia, already retained, probably a common origin; this is not an independent "
          "confirmation. The escalator height difference at Austerlitz (navp_012) is not a rail support.", ""]
    t += ["## Unclassified examinable facts", "", "Aucun." if not non_classes else ", ".join(non_classes), ""]
    # -------------------------------------------- offsets between lines (information)
    def mz(sta, ln):
        return model[(sta, ln)]["z"]
    zr_sa, _, of_sa = _z_close(z, model[("saint_augustin", "M9")]["x"], model[("saint_augustin", "M9")]["y"], "RER A")
    zm3, _, of_m3 = _z_close(z, model[("auber", "RER A")]["x"], model[("auber", "RER A")]["y"], "M3")
    m1, m6, rer = 48.285, 48.27, 32.08
    rows = [("Étoile, Doc. 133", "M6 − M2", m6 - 41.78, mz(ET, "M6") - z2, "M2 at the crossing node"),
            ("Étoile, Doc. 133", "M1 − M2", m1 - 41.78, mz(ET, "M1") - z2, "M2 at the crossing node"),
            ("Étoile, Doc. 133", "M1 − M6", m1 - m6, mz(ET, "M1") - mz(ET, "M6"), "stations"),
            ("Étoile, Doc. 133", "M2 − RER", 41.78 - rer, z2 - mz(ET, "RER A"), "M2 at the crossing node"),
            ("Étoile, Doc. 133", "M6 − RER", m6 - rer, mz(ET, "M6") - mz(ET, "RER A"), "stations"),
            ("Étoile, Doc. 133", "M1 − RER", m1 - rer, mz(ET, "M1") - mz(ET, "RER A"), "stations"),
            ("Saint-Augustin, Doc. 137", "M9 − RER (tunnel)", 23.00 - 6.40, mz("saint_augustin", "M9") - zr_sa,
             f"RER at the nearest node ({of_sa:.0f} m)"),
            ("Nation, Doc. 266", "M2 − RER", 43.58 - 24.09, mz("nation", "M2") - mz("nation", "RER A"), "stations"),
            ("Auber, Doc. 260 (1967)", "M3 (tunnel) − RER", 28.18 - 1.70, zm3 - mz("auber", "RER A"),
             f"M3 at the nearest node ({of_m3:.0f} m)"),
            ("Auber, Doc. 138 (1965)", "M3 (tunnel) − RER", 22.18 - 1.20, zm3 - mz("auber", "RER A"),
             "contradicts 1967 by 5,5 m"),
            ("avenue de Neuilly, Doc. 256", "M1 − RER (tunnels)", 22.62 - 12.08, np.nan, "location not placed")]
    t += ["## Offsets between lines written on the same figure (information only, nothing enters)", "",
          "Differences of two elevations of the same figure: they do not depend on the datum. The model is read at the nodes of the "
          "stations (average) or at the nearest node for a tunnel.", "",
          "| Figure | Offset | Written (m) | Model (m) | Model − written | Model reading |", "|---|---|---|---|---|---|"]
    t += [f"| {a} | {b} | {w:.2f} | {_f(mm)} | {_f(mm - w, 2, True)} | {n} |" for a, b, w, mm, n in rows]
    # -------------------------------------------- doutes
    t += ["", "## What seems doubtful", "",
          "- **State « existant » written for et_003 (RER A, Étoile).** The rail is « projeté » in 1965 and still in 1966 "
          "(tracks not laid, elevation of the adopted project), but the 1966 article writes the same value six times with the structural work "
          "completed and the invert built 0,69 m below: following the "
          "instruction, no increase, and the candidate carries `etat: existant` so that `pipeline.inference.anchors` "
          "does not add its 10 % (2,5 m); `state_facts` keeps the state of each fact. Up to the Verifier to confirm.",
          "- **Line 1 and line 6 at Étoile.** The last digit of the rail is blurred (both), the ground is « env »: the "
          "depth relies on a rounded ground of the square, valid for both neighbouring stations; the IGN ground of the "
          "M1 and M6 station points differs by 0,2 to 0,6 m from that of the section, which is covered by the ground sigma of "
          "`pipeline.inference.anchors`. Line 1: the model is 1,4 m below the candidate; this is the main effect of the batch.",
          "- **Line 6 rail, fig. 5 of 1966.** (48,28) or (48,20) in the station, (48,16) at ring 198: line 6 "
          "would be flat to within 0,1 m over the length of the station; consistent with the candidate, nothing more.",
          "- **Line 9, Saint-Augustin.** Sol (31,67) written directly above the station on a section of the RER project; the "
          "neighbouring pavements carry 31,65 to 32,02 (Reader's note): the roadway varies by 0,4 m, below the sigma.",
          "- **Val de Fontenay.** « 6,25 m plus bas » measures a staircase from the street of entrance 6; if the top of "
          "the staircase is under a canopy or a raised pavement, the deviation stays at the decimetre level. The platform is the one "
          "towards Paris; both platforms are assumed to be at the same level. The model (typical value) is 1,8 m above.",
          "- **Line 9 versus RER tunnel at Saint-Augustin (information).** Doc. 137 writes 16,60 m between the M9 rail and "
          "the RER rail below; the model has only 8,2 m between the M9 station and the nearest RER A node. The model RER "
          "tunnel (or the M9 station) is misplaced by several metres at this location; et_004 corrects the M9 side "
          "(+1,0 m), not the RER. A tunnel support does not exist: to be reported, nothing enters.",
          "- **Model sigma.** « Current model » values = average of the station nodes in `z_rail.parquet` "
          "(line 1 at Étoile: 46,59 ± 2,22 here, 2,29 in the instruction: another way of aggregating, no effect).",
          "- **Auber.** Not resolved, as requested: 1,20 versus 1,70 (RER rail) and 22,18 versus 28,18 (line 3).",
          "- **Common datum of the 1965 and 1966 documents.** Both write 32,08 at the RER rail and 57,42 at the ground: probably the same "
          "datum. It is used only for cross-checks (48,17 versus 48,285); no computation of the batch mixes two "
          "figures."]
    return "\n".join(t) + "\n"


if __name__ == "__main__":
    r, e, n = build()
    print(f"{len(r)} candidates; {len(e)} groups of discarded items; {len(n)} unclassified facts")
    print(f"written: {OUTPUT.relative_to(ROOT)}, {REPORT.relative_to(ROOT)}")
