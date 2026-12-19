"""Depth anchors: from published values to a rail altitude per station x line.

Inputs:
  data/interim/depth-hunter/<lot>.jsonl   anchors found by the Depth Hunters
  data/interim/documentalist/poles_faits.jsonl   Documentalist facts (attachment table below)
  reports/verification/ancrages_<lot>.json        Verifier verdicts (100 % of the anchors)
Outputs:
  data/interim/anchors_detail.parquet   one row per published value (kept or not, with the reason)
  data/interim/anchors.parquet          one row per station x line (median, sigma widened in case of disagreement)
  reports/anchors.md

Conversion (rules displayed in the report):
  depth below ground -> altitude = IGN ground at the station - depth (ground sigma: at least 1 m, or the
  half-range of the terrain within 40 m around the station: the source rarely says where the depth is counted from)
  object « rail »: as is; « quai »: - platform height; « voute »: - rail-to-vault height; « radier »: + 0.7 m;
  « inconnu »: treated as a platform, sigma of at least 2 m; « salle »: not a rail anchor.
An anchor that is not verified, or judged in disagreement, is not used.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.gauges import G

ROOT = Path(__file__).resolve().parents[2]
SIGMA_GROUND = 1.0

# Documentalist facts that are station anchors (attachment made here, by hand, from their note)
FACTS_DOCUMENTALIST = {
    "igedd_ae_clh_2011_p4_2": [("chatelet_les_halles", "RER A"), ("chatelet_les_halles", "RER B"), ("chatelet_les_halles", "RER D")],
    "jonroma_rgcf_1935_m11_p5_1": [("pyrenees", "M11")],
    "web_structurae_magenta_web_1": [("magenta", "RER E")],
    "pref_idf_eole_dp_tunnelier_p10_1": [("porte_maillot", "RER E")],
}
# Values verified as exact but that do not give the rail (Verifier's opinion, reports/verification/ancrages_a.md)
STEP_RAIL = {"m05_m09_a009": "underside of the girders of a viaduct: the rail is above, at an unpublished height"}
# Published depths whose reference is not the terrain ground: discarded when a written and verified NGF elevation
# contradicts them (night campaign, reports/verification/ancrages_campagne_nuit_b.md).
# Night-campaign candidates whose rail elevation is the same as that of an anchor already kept in altitude
# (same document or same family of plates): the depth « written ground − written rail » carried over to the terrain ground
# adds only the error of the reference ground (trench, canal quay, sloping street). Verified, kept as a cross-check.
CONFIRMATIONS = {k: "same rail elevation as an anchor already kept in altitude; kept as a cross-check"
                 for k in ("cn_062", "cn_085", "cn_086", "cn_089")}
FALSE_REFERENCE = {k: "depth counted from the La Défense forecourt on a slab, not from the terrain ground; "
                       "contradicted by 8.7 m by the written NGF elevation of the platform (cn_031)"
                    for k in ("chasseur_rer_a05", "chasseur_rer_a06", "chasseur_rer_a07", "chasseur_rer_a08")}
# User contributions (D-022, reports/verification/ancrages_campagne_apports.md).
# Porte Maillot, RER E: the written NGF elevation of the rail (ap_001, verified) takes precedence over the round published depths; the
# section writes « Quais à -29.23 environ du TN < 30m »: the « 30 m » is its rounding. Kept as a cross-check.
CONFIRMATIONS.update({k: "round depth of the same station; the written NGF elevation of the rail (ap_001) takes precedence; kept "
                         "as a cross-check"
                      for k in ("chasseur_rer_a09", "chasseur_rer_a10", "pref_idf_eole_dp_tunnelier_p10_1")})
# Published values that a verification contradicts without giving the right value: removed, the station is interpolated again.
CONTRADICTED = {"chasseur_rer_a22": "infobox altitude (« Banlieue : 28 m ») contradicted by 6 to 8 m by the gradients "
                                  "published by SNCF Réseau and by the 1898 Génie civil profile: the track rises "
                                  "by about 5 m from Saint-Michel to Austerlitz; platform altitude not established"}
# Conditional replacements (same precedent as Porte Maillot, D-022 addendum « written elevation before round depth »):
# the left support becomes a confirmation ONLY if the right one is kept (verified « accord »), so that a
# station does not lose its support while waiting for a verdict. reports/verification/ancrages_etoile_1965_1966.md.
REPLACEMENTS = {"cn_003": ("et_003", "round depth from 1971 (« 25 m » below ground), probable rounding of the "
                                      "design elevation 32,08; the ground − rail difference written on Doc. 133 of 1965 (et_003, "
                                      "25,34 m) takes precedence; kept as a cross-check"),
                # Saint-Michel - Notre-Dame, RER C: 1934 depth (5,68 m, sigma 4,7); the elevation « Rail (27.85) »
                # of fig. 42 of Études-Projets 1987 (sm_001, datum taken as NGF) takes precedence if it is kept.
                "cn_081": ("sm_001", "1934 Génie civil depth (sigma 4,7 m); the rail elevation written in 1987 "
                                     "(sm_001, 27,85) takes precedence; kept as a cross-check")}


def apply_replacements(det: pd.DataFrame) -> pd.DataFrame:
    """Turns into a confirmation each support in REMPLACEMENTS whose replacement is kept, at the same station and on the
    same line; nothing otherwise."""
    det = det.copy()
    place = {str(r.id): (r.station_id, r.line) for r in det.loc[det.kept.astype(bool)].itertuples()}
    for old, (new, rationale) in REPLACEMENTS.items():
        m = (det.id.astype(str) == old) & det.kept.astype(bool)
        if new in place and m.any() and place.get(old) == place[new]:
            det.loc[m, "kept"] = False
            det.loc[m, "rationale"] = "confirmation : " + rationale
    return det


OBJECT_DOC = {"igedd_ae_clh_2011_p4_2": "platform", "jonroma_rgcf_1935_m11_p5_1": "rail", "web_structurae_magenta_web_1": "unknown",
             "pref_idf_eole_dp_tunnelier_p10_1": "unknown"}


def _hq(line):
    if line in ("RER A", "RER B"):
        return G("rer_quai_hauteur_a_b")
    if line.startswith("RER"):
        return G("rer_quai_hauteur_sncf")
    return G("metro_quai_hauteur_au_dessus_rail")


def _to_rail(object, line):
    """(offset to add to the object's altitude to obtain the rail, added sigma, chosen object)."""
    rer = line.startswith("RER")
    if object == "rail":
        return 0.0, 0.0
    if object == "platform":
        return -_hq(line), 0.1
    if object == "vault":
        return -(6.0 if rer else 4.5), 1.0
    if object == "invert":
        return 0.7, 0.5
    if object == "unknown":
        return -_hq(line), 0.0
    return None, None


# Batches rejected by the Verifier (more than 10 % reading errors, section 12) and redone under another name.
REJECTED_BATCHES = {"agy_planches": "62 % disagreement (reports/verification/ancrages_d.md), redone: relecture_hervieu"}


def _verdicts():
    v = {}
    for f in sorted((ROOT / "reports/verification").glob("ancrages_*.json")):
        for r in json.loads(f.read_text()):
            v[r["id"]] = r
    return v


def _read():
    rows = []
    for f in sorted((ROOT / "data/interim/depth-hunter").glob("*.jsonl")):
        if f.stem.endswith("_faits") or f.stem in REJECTED_BATCHES:
            continue
        for k, line in enumerate(f.read_text().splitlines()):
            if not line.strip():
                continue
            d = json.loads(line)
            if d.get("type") in ("deviation", "order"):   # offset or written order between two lines: read by altitudes
                continue
            d.setdefault("id", f"{f.stem}_{k + 1}")
            d["batch"] = f.stem
            rows.append(d)
    fd = ROOT / "data/interim/documentalist/poles_faits.jsonl"
    if fd.exists():
        for line in fd.read_text().splitlines():
            d = json.loads(line)
            if d["id"] not in FACTS_DOCUMENTALIST:
                continue
            for sta, ln in FACTS_DOCUMENTALIST[d["id"]]:
                alt = "altitude" in str(d.get("quantity", ""))
                rows.append({"id": d["id"], "batch": "documentaliste_poles", "station_id": sta, "line": ln,
                             "measured_object": OBJECT_DOC[d["id"]], "altitude_ngf_m" if alt else "depth_m": d["value"],
                             "resolution": d.get("resolution"), "sigma": d.get("sigma"), "evidence": d.get("evidence"),
                             "quote": d.get("quote"), "source_id": d.get("source_id"), "state": d.get("state"),
                             "verifie_doc": True, "note": d.get("note")})
    return rows


def _sigma_ground(stl, radius=40.0):
    """Uncertainty of the reference ground of a depth: a published depth does not say where it is counted from
    (entrance, forecourt, slab, sloping street). Sigma = max(1 m, half-range of the terrain within `radius` around the station)."""
    from pipeline.adapters.terrain import altitude
    out = {}
    for r in stl.itertuples():
        v = [r.ground]
        for dx in (-radius, 0.0, radius):
            for dy in (-radius, 0.0, radius):
                a = altitude(np.array([r.x + dx]), np.array([r.y + dy]))[0]
                if np.isfinite(a):
                    v.append(float(a))
        out[(r.station_id, r.line)] = max(SIGMA_GROUND, 0.5 * (max(v) - min(v)))
    return out


def build():
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground = {(r.station_id, r.line): r.ground for r in stl.itertuples()}
    s_ground = _sigma_ground(stl)
    verdicts = _verdicts()
    detail = []
    for d in _read():
        sta, ln = d.get("station_id"), d.get("line")
        depth, alt = d.get("depth_m"), d.get("altitude_ngf_m")
        object = d.get("measured_object") or "unknown"
        base = {"id": d["id"], "batch": d["batch"], "station_id": sta, "line": ln, "object": object, "depth_m": depth,
                "altitude_ngf_m": alt, "sigma_source": d.get("sigma"), "evidence": d.get("evidence"), "quote": d.get("quote"),
                "source_id": d.get("source_id") or d.get("source_url"), "state": d.get("state") or "existing"}
        v = verdicts.get(d["id"])
        if d["batch"] != "documentaliste_poles":
            if v is None:
                detail.append({**base, "kept": False, "rationale": "not verified"}); continue
            if v.get("verdict") != "agreement":
                detail.append({**base, "kept": False, "rationale": f"verifier: {v.get('verdict')} ({v.get('rationale', '')[:80]})"}); continue
            c = v.get("correction") or {}
            depth, alt, object = c.get("depth_m", depth), c.get("altitude_ngf_m", alt), c.get("measured_object", object)
            if c.get("sigma"):
                d["sigma"] = max(float(c["sigma"]), float(d.get("sigma") or 0.0))
            if c.get("station_id"):
                sta = c["station_id"]
            if c.get("line"):
                ln = c["line"]
            base.update(station_id=sta, line=ln, object=object, depth_m=depth, altitude_ngf_m=alt)
        if d["id"] in STEP_RAIL:
            detail.append({**base, "kept": False, "rationale": "not the rail: " + STEP_RAIL[d["id"]]}); continue
        if d["id"] in FALSE_REFERENCE:
            detail.append({**base, "kept": False, "rationale": "wrong reference: " + FALSE_REFERENCE[d["id"]]}); continue
        if d["id"] in CONFIRMATIONS:
            detail.append({**base, "kept": False, "rationale": "confirmation : " + CONFIRMATIONS[d["id"]]}); continue
        if d["id"] in CONTRADICTED:
            detail.append({**base, "kept": False, "rationale": "contredit : " + CONTRADICTED[d["id"]]}); continue
        if (sta, ln) not in ground:
            detail.append({**base, "kept": False, "rationale": "station x line missing from the graph"}); continue
        if depth is None and alt is None:
            detail.append({**base, "kept": False, "rationale": "ni profondeur ni altitude"}); continue
        dz, ds = _to_rail(object, ln)
        if dz is None:
            detail.append({**base, "kept": False, "rationale": f"object « {object} »: not a rail anchor"}); continue
        s0 = float(d.get("sigma") or 1.0)
        if object == "unknown":
            s0 = max(s0, 2.0)
        if base["state"] != "existing":
            s0 = max(s0, 0.1 * abs(float(depth if depth is not None else 10.0)))
        if alt is not None:
            z = float(alt) + dz
            sig = float(np.hypot(s0, ds))
            p = ground[(sta, ln)] - z
        else:
            z = ground[(sta, ln)] - float(depth) + dz
            sig = float(np.sqrt(s0**2 + ds**2 + s_ground[(sta, ln)]**2))
            p = float(depth) - dz
        # A graphical measurement on a scaled drawing is not a written elevation: ranked one notch lower (D-015).
        method = ("floor_level_converted" if d.get("evidence") == "measured_on_plan"
                   else "elevation_document" if d.get("evidence") in ("elevation_on_plan", "legend") else "cited")
        detail.append({**base, "kept": True, "rationale": "", "z_rail": z, "sigma": sig, "depth_rail": p, "method": method})
    # D-032: supports taken from the documents submitted by the user (kept and verified facts, apports_* batches);
    # the open-line points of the same batch go into their own file, read by altitudes.ancrages_rail.
    from pipeline.inference import document_supports as AD
    doc = AD.anchors_station(stl, s_ground, root=ROOT)
    detail += doc.to_dict("records")
    pts_doc = AD.points_documents(root=ROOT)
    if len(pts_doc):
        pts_doc.to_parquet(ROOT / AD.FILE_POINTS)
    det = pd.DataFrame(detail)
    if det.empty:
        print("no anchor"); return det
    det = apply_replacements(det)
    for c in ("z_rail", "sigma", "depth_rail", "method"):
        if c not in det:
            det[c] = np.nan
    det.to_parquet(ROOT / "data/interim/anchors_detail.parquet")
    rows = []
    for (sta, ln), g in det[det.kept].groupby(["station_id", "line"]):
        z = float(np.median(g.z_rail))
        sig = float(g.sigma.min())
        if len(g) > 1:      # section 5.2: two sources in disagreement -> median and sigma widened to the spread
            sig = float(max(sig, 0.5 * (g.z_rail.max() - g.z_rail.min())))
        best = g.loc[(g.z_rail - z).abs().idxmin()]
        rows.append({"station_id": sta, "line": ln, "z_rail": z, "sigma": sig, "method": best.method,
                     "source_id": ";".join(sorted({str(x) for x in g.source_id})), "anchor_id": "+".join(g.id.astype(str)),
                     "depth": float(ground[(sta, ln)] - z), "n_values": len(g),
                     "dispersion_m": float(g.z_rail.max() - g.z_rail.min())})
    anc = pd.DataFrame(rows)
    anc.to_parquet(ROOT / "data/interim/anchors.parquet")
    txt = ["# Depth anchors", "", "Produced by `uv run python -m pipeline.inference.anchors`.", "",
           f"- Published values recorded: {len(det)}; kept: {int(det.kept.sum())}; discarded: {int((~det.kept).sum())} "
           f"({det[~det.kept].rationale.str.split(' :').str[0].value_counts().to_dict()}).",
           f"- Anchors per station x line: {len(anc)} (distinct stations: {anc.station_id.nunique()}); "
           f"with several values: {int((anc.n_values > 1).sum())}; maximum dispersion {anc.dispersion_m.max():.1f} m.",
           f"- By line: {anc.groupby('line').size().to_dict()}.",
           f"- Of which documents submitted by the user (D-032, `pipeline/inference/document_supports.py`): {len(doc)} station "
           f"values; {len(pts_doc)} open-line anchors in `{AD.FILE_POINTS}`.", "",
           "| Station | Line | Rail (m NGF) | Sigma (m) | Rail depth (m) | Values | Source |", "|---|---|---|---|---|---|---|"]
    txt += [f"| {r.station_id} | {r.line} | {r.z_rail:.1f} | {r.sigma:.1f} | {r.depth:.1f} | {r.n_values} | {r.source_id[:60]} |"
            for r in anc.sort_values(["line", "station_id"]).itertuples()]
    (ROOT / "reports/anchors.md").write_text("\n".join(txt) + "\n")
    print("\n".join(txt[4:7]))
    return anc


if __name__ == "__main__":
    build()
