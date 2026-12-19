"""Graphical measurement of the scaled long profiles (Hervieu 1903, folded sheets): rail altitude at the stations.

Input: data/interim/agy/profiles_location.json (location by Antigravity: station axes, strokes, datum
plane, in normalised coordinates). Here: snapping of each point to the actual stroke of the image, calibration of
the height scale, conversion to altitude.

Calibration of a row: altitude = v0 + s x (y_plan - y). The ground drawn at each station is compared with today's IGN
terrain at the same station (the roadways of these boulevards have not changed level to within half a
metre). If the value of the datum plane is written (10,00), s is the only parameter; otherwise v0 is fitted too,
or taken from the scale of another row of the same sheet. The residuals of this calibration give the uncertainty.
The rail is the thin (sometimes dashed) stroke drawn just above the thick stroke of the invert: it is the one measured.
(First version: underside of the invert + 1,0 m; the Verifier showed a 0,5 m bias, reports/verification/ancrages_d.md.)

`uv run python -m pipeline.inference.measured_profiles` -> data/interim/agy/measured_profiles.json,
   data/interim/depth-hunter/agy_profils.jsonl (candidate anchors, to be verified), reports/measured_profiles.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf

from pipeline.inference.agy_plates import STRUCTURES
from pipeline.inference.agy_profiles import DPI

ROOT = Path(__file__).resolve().parents[2]
DELTA_RAIL = 1.45          # fallback only: rail above the underside of the invert stroke (m), measured on these sheets
S_DELTA = 0.3
# name written on the sheet (start, lowercase) -> (station_id, line) of the model
STATIONS = {
    "archiveorg_lechemindefermt01biengoog:286": {
        "porte de vincen": ("porte_de_vincennes", "M1"), "[plac]e de la bastille": ("bastille", "M1"), "st paul": ("saint_paul", "M1"),
        "hotel de ville": ("hotel_de_ville", "M1"), "rue marbeuf": ("franklin_d_roosevelt", "M1"),
        "avenue de l'alma": ("george_v", "M1"), "place de l'étoi": ("charles_de_gaulle_etoile", "M6"),
        "[a]venue kléber": ("kleber", "M6"), "rue boissière": ("boissiere", "M6"), "place du trocadéro": ("trocadero", "M6")},
    "archiveorg_lechemindefermt01biengoog:306": {
        "place blanche": ("blanche", "M2"), "place pigalle": ("pigalle", "M2"), "pl. d'anvers": ("anvers", "M2"),
        "rue de belleville": ("belleville", "M2"), "rue des couronnes": ("couronnes", "M2"), "place de la nation": ("nation", "M2")},
}
# Fold of the sheet (normalised abscissa): stations left of the fold belong to another fragment, placed at a
# different height in the image; they are not measured. Stations used only for calibration (ground): structure without
# an invert directly at the station (Bastille: open-air station over the canal).
PLI = {"archiveorg_lechemindefermt01biengoog:286": 301, "archiveorg_lechemindefermt01biengoog:306": 285}
CALIBRATION_ONLY = {("bastille", "M1")}
# Stable identifiers of the measurements (the Verifier's verdicts refer to them): never reorder, append at the end.
IDS = [("saint_paul", "M1"), ("franklin_d_roosevelt", "M1"), ("george_v", "M1"), ("kleber", "M6"), ("boissiere", "M6"),
       ("trocadero", "M6"), ("blanche", "M2"), ("pigalle", "M2"), ("anvers", "M2"),
       ("porte_de_vincennes", "M1"), ("hotel_de_ville", "M1"), ("belleville", "M2"), ("couronnes", "M2"),
       ("charles_de_gaulle_etoile", "M6"), ("nation", "M2")]
# Drawing too cluttered or special structure: no measurement (Étoile: double station and loop; Nation: terminal loop).
NO_MEASURED = {("charles_de_gaulle_etoile", "M6"), ("nation", "M2")}
SCALE_H = {"archiveorg_lechemindefermt01biengoog:286": 600, "archiveorg_lechemindefermt01biengoog:306": 750}


def _image(sid, view):
    pix = pymupdf.open(ROOT / STRUCTURES[sid])[view - 1].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width) < 128      # True = encre


def _strokes(col):
    """Ink runs of a vertical profile (ink fraction per row): list of (y_top, y_bottom)."""
    black = col > 0.5
    d = np.diff(black.astype(int))
    deb, end = list(np.where(d == 1)[0] + 1), list(np.where(d == -1)[0] + 1)
    if black[0]:
        deb = [0] + deb
    if black[-1]:
        end = end + [len(black)]
    return list(zip(deb, end))


def _profile(img, x, elevation):
    """Ink fraction per row over a 14 px band taken 22 px from the axis (the axis itself is a stroke)."""
    a, b = (x + 22, x + 36) if elevation > 0 else (x - 36, x - 22)
    return img[:, max(a, 0):max(b, 1)].mean(axis=1)


def _realign(img, x, y, thick, window=60):
    """Ordinate of the stroke nearest to y near the x axis: middle of the thick stroke, or bottom edge of a thin stroke."""
    res = []
    for elevation in (-1, 1):
        runs = [(a, b) for a, b in _strokes(_profile(img, x, elevation)) if (b - a >= 9) == thick and (thick or b - a <= 8)]
        runs = [(a, b) for a, b in runs if abs((a + b) / 2 - y) <= window]
        if runs:
            a, b = min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - y))
            res.append(((a + b) / 2, b - a, b))
    return res


def _rail(img, x, y_bottom, window=60):
    """Ordinate of the thin rail stroke, just above the thick invert stroke; None if the thin stroke is not found.

    Returns (y_rail, y_top_of_invert, deviation between sides). The rail stroke is thin and sometimes dashed: low ink threshold.
    """
    rails, above = [], []
    for elevation in (-1, 1):
        col = _profile(img, x, elevation)
        thick = [(a, b) for a, b in _strokes(col) if b - a >= 9 and abs((a + b) / 2 - y_bottom) <= window]
        if not thick:
            continue
        a, b = min(thick, key=lambda r: abs((r[0] + r[1]) / 2 - y_bottom))
        above.append(a)
        ends = [(u, v) for u, v in _strokes(col + 0.2) if v - u <= 8 and a - 25 <= (u + v) / 2 <= a - 6]
        if ends:
            u, v = max(ends, key=lambda r: r[0])
            rails.append((u + v) / 2)
    if not above:
        return None, None, 0.0
    return (float(np.mean(rails)) if rails else None), float(np.mean(above)), float(np.ptp(rails)) if len(rails) > 1 else 0.0


def _horizontal_line(img, y, window=50):
    """Ordinate of the most inked horizontal line around y (datum plane)."""
    a, b = max(int(y) - window, 0), min(int(y) + window, img.shape[0])
    f = img[a:b].mean(axis=1)
    return a + int(np.argmax(f)), float(f.max())


def measure():
    rep = json.loads((ROOT / "data/interim/agy/profiles_location.json").read_text())
    stl = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    ground = {(r.station_id, r.line): float(r.ground) for r in stl.itertuples()}
    measures, txt = [], ["# Long profiles measured to scale", "",
                        "Produced by `uv run python -m pipeline.inference.measured_profiles`. Location of the stations and strokes:",
                        "Antigravity (data/interim/agy/profiles_location.json); pixel snapping, calibration and conversion: here.", ""]
    for key, table in STATIONS.items():
        sid, view = key.split(":")
        img = _image(sid, int(view))
        H, W = img.shape
        s_plate = []
        rows = []
        for r in rep[key]["rows"]:
            pts, left = [], []
            for st in r.get("stations") or []:
                display_name = str(st.get("display_name") or "").lower()
                target = next((v for k, v in table.items() if display_name.startswith(k)), None)
                if target is None or target not in ground or st.get("y_stroke_bottom") is None or st.get("y_ground") is None:
                    continue
                a_left = st["x_axis"] <= PLI[key] + 8          # other panel of the folded sheet: measurement relative to the ground only
                x = int(st["x_axis"] * W / 1000)
                bottom = _realign(img, x, st["y_stroke_bottom"] * H / 1000, thick=True)
                ysol = _realign(img, x, st["y_ground"] * H / 1000, thick=False, window=40)
                if not bottom or not ysol:
                    continue
                y_rail, y_above, deviation_rail = _rail(img, x, st["y_stroke_bottom"] * H / 1000)
                (left if a_left else pts).append({"station_id": target[0], "line": target[1], "read_name": st.get("display_name"), "x": x,
                            "y_radier": float(np.mean([b[2] for b in bottom])),          # bottom edge of the lower thick stroke
                            "y_rail": y_rail, "y_above": y_above,
                            "ecart_cotes_px": max(float(np.ptp([b[2] for b in bottom])) if len(bottom) > 1 else 0.0, deviation_rail),
                            "y_ground": float(np.mean([b[0] for b in ysol])), "ground_ign": ground[target],
                            "written_elevations": st.get("written_elevations")})
            yp = None
            if r.get("y_plan_comparison") is not None:
                yp, ink = _horizontal_line(img[:, int(PLI[key] * W / 1000) + 20:], r["y_plan_comparison"] * H / 1000)
                if ink < 0.3:
                    yp = None
            v0 = None
            if r.get("value_plan_comparison"):
                v0 = float(str(r["value_plan_comparison"]).replace("m", ".").replace(",", ".").rstrip("."))
            rows.append({"pts": pts, "y_plan": yp, "v0": v0, "pan": "right"})
            if left:
                rows.append({"pts": left, "y_plan": None, "v0": None, "pan": "left"})
        # scale: one value per row where the datum plane has an elevation; median over the sheet
        dd, aa = [], []
        for R in rows:
            if R["y_plan"] is not None and R["v0"] is not None and R["pts"]:
                dd += [R["y_plan"] - p["y_ground"] for p in R["pts"]]; aa += [p["ground_ign"] - R["v0"] for p in R["pts"]]
        if dd:
            dd, aa = np.array(dd), np.array(aa)
            s_common = float((dd @ aa) / (dd @ dd)); s_plate.append(s_common)
            for R in rows:
                if R["y_plan"] is not None and R["v0"] is not None and R["pts"]:
                    R["s"] = s_common
        if not s_plate:      # no datum plane with an elevation: scale and level fitted on the ground of a row of three stations
            for R in rows:
                if len(R["pts"]) >= 3 and R["y_plan"] is not None:
                    ys = np.array([p["y_ground"] for p in R["pts"]]); so = np.array([p["ground_ign"] for p in R["pts"]])
                    (v0f, sf), *_ = np.linalg.lstsq(np.stack([np.ones(len(ys)), R["y_plan"] - ys], 1), so, rcond=None)
                    R["s"], R["v0"], R["ajuste3"] = float(sf), float(v0f), True
                    s_plate.append(float(sf))
        # rail stroke not found at a station: median rail / top-of-invert offset of the other stations of the sheet
        deviations = [p["y_above"] - p["y_rail"] for R in rows for p in R["pts"] if p["y_rail"] is not None]
        for R in rows:
            for p in R["pts"]:
                p["rail_lu"] = p["y_rail"] is not None
                if not p["rail_lu"] and deviations and p["y_above"] is not None:
                    p["y_rail"] = p["y_above"] - float(np.median(deviations))
        txt += [f"## {sid.replace('archiveorg_', '')}, vue {view} (hauteurs au 1/{SCALE_H[key]})", ""]
        for k, R in enumerate(rows):
            if not R["pts"]:
                continue
            ys = np.array([p["y_ground"] for p in R["pts"]]); so = np.array([p["ground_ign"] for p in R["pts"]])
            if "s" in R:
                s, v0, yp = R["s"], R["v0"], R["y_plan"]
                mode = ("scale and level fitted on the ground of three stations" if R.get("ajuste3")
                        else "datum plane with an elevation, scale of the sheet fitted on the ground of the stations")
            elif s_plate:
                s = float(np.median(s_plate)); yp = R["y_plan"] if R["y_plan"] is not None else 0.0
                v0 = float(np.mean(so - s * (yp - ys))); mode = "scale of the other rows of the sheet, level fitted on the ground"
                if len(R["pts"]) == 1:
                    mode = "scale of the other rows of the sheet, depth measured below the ground of the station"
            else:
                continue
            res = so - (v0 + s * (yp - ys))
            rms = float(np.sqrt(np.mean(res**2))) if len(res) > 1 else 0.8      # a single station: local ground, 0,8 m
            if not np.isfinite(rms) or rms < 0.5:
                rms = max(0.5, rms if np.isfinite(rms) else 1.0)      # floor: old levelling, reworked roadways
            txt += [f"Row {k + 1} ({R['pan']}): {mode}; scale {s * 1000:.2f} mm per pixel (at {DPI} dpi), reference level {v0:.2f} m, "
                    f"RMS deviation drawn ground / IGN ground {rms:.2f} m.", "",
                    "| Station (read) | Model station | IGN ground | Drawn ground | Underside of invert | Estimated rail | Depth | Written elevation |", "|---|---|---|---|---|---|---|---|"]
            for p, e in zip(R["pts"], res):
                if (p["station_id"], p["line"]) in NO_MEASURED:
                    continue
                if (p["station_id"], p["line"]) in CALIBRATION_ONLY:
                    txt.append(f"| {p['read_name']} | {p['station_id']} {p['line']} | {p['ground_ign']:.1f} | {p['ground_ign'] - e:.1f} | | (calibration only) | | |")
                    continue
                invert = v0 + s * (yp - p["y_radier"])
                if p["y_rail"] is not None:          # thin rail stroke, read or placed by the median offset of the sheet
                    rail, s_rail = v0 + s * (yp - p["y_rail"]), (0.15 if p["rail_lu"] else S_DELTA)
                else:
                    rail, s_rail = invert + DELTA_RAIL, 0.5
                sig = float(np.sqrt((rms if np.isfinite(rms) else 1.0) ** 2 + s_rail**2 + (s * max(p["ecart_cotes_px"], 4)) ** 2 + 0.5**2))
                m = {**{k2: p[k2] for k2 in ("station_id", "line", "read_name", "ground_ign")}, "plate": key, "row": k + 1, "pan": R["pan"],
                     "drawn_ground": float(p["ground_ign"] - e), "invert": float(invert), "rail": float(rail), "sigma": max(sig, 1.0),
                     "depth": float(p["ground_ign"] - rail), "written_elevations": p["written_elevations"], "calibration": mode,
                     "scale_m_by_px": s, "floor_level_reference": v0, "rms_ground": rms,
                     "rail_stroke": "thin rail stroke read on the drawing" if p.get("rail_lu") else "rail placed by the typical offset from the invert"}
                measures.append(m)
                ce = "; ".join(f"{c.get('caption')} {c.get('value')}" for c in (p["written_elevations"] or []) if c.get("value") and c.get("caption") != "K")
                txt.append(f"| {p['read_name']} | {p['station_id']} {p['line']} | {p['ground_ign']:.1f} | {m['drawn_ground']:.1f} | {invert:.1f} | "
                           f"**{rail:.1f}** ± {m['sigma']:.1f} | {m['depth']:.1f} | {ce} |")
            txt.append("")
    out = ROOT / "data/interim/agy"
    (out / "measured_profiles.json").write_text(json.dumps(measures, ensure_ascii=False, indent=1))
    with (ROOT / "data/interim/depth-hunter/agy_profils.jsonl").open("w") as f:
        for m in measures:
            k = IDS.index((m["station_id"], m["line"]))
            sid, view = m["plate"].split(":")
            f.write(json.dumps({
                "id": f"agy_pr_{k + 1:03d}", "station_id": m["station_id"], "line": m["line"], "measured_object": "rail",
                "altitude_ngf_m": round(m["rail"], 2), "sigma": round(m["sigma"], 2), "evidence": "measured_on_plan", "state": "existing",
                "source_id": sid, "file": STRUCTURES[sid], "page": int(view), "republishable": "no",
                "quote": f"long profile, station « {m['read_name']} » (graphical measurement, no written elevation)",
                "reader": "antigravity:gemini-4-neon-medium (location) + pipeline.inference.measured_profiles (measurement)",
                "note": f"Measured on the drawing: {m['rail_stroke']} (underside of invert {m['invert']:.2f}); {m['calibration']}; "
                        f"drawn ground {m['drawn_ground']:.1f} for {m['ground_ign']:.1f} IGN."}, ensure_ascii=False) + "\n")
    (ROOT / "reports/measured_profiles.md").write_text("\n".join(txt) + "\n")
    print("\n".join(txt[5:]))


if __name__ == "__main__":
    measure()
