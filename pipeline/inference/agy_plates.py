"""Scan of the digitised works without a text layer by the Antigravity agent (D-014).

Step 1, sorting: contact sheets of 12 views; the agent designates the views that carry a dimensioned technical drawing.
Step 2, reading: each selected view is rendered at 150 dpi and read (elevations, what they measure, where).
Outputs: data/interim/agy/plates_sorting.json, data/interim/agy/plates_readings.jsonl (raw readings, not verified).

`uv run python -m pipeline.inference.agy_plates tri|lecture [n_paralleles]`
"""
from __future__ import annotations

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pymupdf

from pipeline.adapters import agy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/interim/agy"
STRUCTURES = {
    "archiveorg_lechemindefermt01biengoog": "data/raw/archiveorg_lechemindefermt01biengoog/lechemindefermt01biengoog.pdf",
    "archiveorg_lechemindefermt00biengoog": "data/raw/archiveorg_lechemindefermt00biengoog/lechemindefermt00biengoog.pdf",
    "archiveorg_lemtropolitaind00bietgoog": "data/raw/archiveorg_lemtropolitaind00bietgoog/lemtropolitaind00bietgoog.pdf",
}
Q_SORTING = ("Each image is a contact sheet of 12 views from an early twentieth-century book on the construction of the "
         "Paris metro; the view number is written in red above each thumbnail. List only the views "
         "that contain a technical drawing: long profile, longitudinal or cross section, dimensioned plan or "
         "diagram (not photographs, not pages of text only, not tables). Format: "
         "[{\"view\": <number>, \"type\": \"profil_en_long|coupe|plan|autre_dessin\", \"visible_digits\": true|false}]. "
         "If no view fits, answer [].")
Q_READING = ("This is a page from a 1903-1908 book on the construction of the Paris metro (lines 1 to 8). It contains a "
             "technical drawing. Describe it in one sentence (exact title or caption if legible, metro line, "
             "place), then transcribe all the legible altitude or level elevations and vertical dimensions "
             "(elevation of the rail, the invert, the vault, the roadway, the water level, depth, height). For each one: "
             "the value as written, the unit, what it measures according to the drawing or its caption, and the "
             "place (station, street, kilometre point) if the drawing says so. Format: {\"title\": ..., \"line\": ..., "
             "\"place\": ..., \"type\": \"profil_en_long|coupe_transversale|coupe_longitudinale|plan|autre\", "
             "\"elevations\": [{\"value\": ..., \"unit\": \"m\", \"object\": \"rail|radier|voute|chaussee|plan_d_eau|quai|"
             "terrain|autre\", \"libelle_lu\": ..., \"place\": ..., \"lisibilite\": \"nette|douteuse\"}], \"remarques\": ...}.")


def _plate(doc, views, dest, width=440):
    """3 x 4 contact sheet of the given views (numbered from 1)."""
    margin, header = 12, 46
    thumbnails = []
    for v in views:
        p = doc[v - 1]
        pix = p.get_pixmap(matrix=pymupdf.Matrix(width / p.rect.width, width / p.rect.width))
        thumbnails.append((v, pix))
    h = max(pix.height for _, pix in thumbnails)
    W, H = 3 * (width + margin) + margin, 4 * (h + header + margin) + margin
    out = pymupdf.open()
    page = out.new_page(width=W, height=H)
    for k, (v, pix) in enumerate(thumbnails):
        x = margin + (k % 3) * (width + margin)
        y = margin + (k // 3) * (h + header + margin)
        page.insert_text((x + 4, y + 34), f"vue {v}", fontsize=32, color=(0.85, 0, 0))
        page.insert_image(pymupdf.Rect(x, y + header, x + pix.width, y + header + pix.height), pixmap=pix)
    page.get_pixmap().save(dest, jpg_quality=75)


def sorting(n_by=3, by_call=4):
    OUT.mkdir(parents=True, exist_ok=True)
    f_out = OUT / "plates_sorting.json"
    fact = json.loads(f_out.read_text()) if f_out.exists() else {}
    with tempfile.TemporaryDirectory(prefix="planches_") as tmp:
        tasks = []
        for sid, path in STRUCTURES.items():
            doc = pymupdf.open(ROOT / path)
            batches = [list(range(a, min(a + 12, len(doc) + 1))) for a in range(1, len(doc) + 1, 12)]
            for g in range(0, len(batches), by_call):
                key = f"{sid}:{batches[g][0]}"
                if key in fact:
                    continue
                images = {}
                for batch in batches[g:g + by_call]:
                    dest = Path(tmp) / f"{sid[-12:]}_{batch[0]:03d}.jpg"
                    _plate(doc, batch, dest)
                    images[f"planche_{batch[0]:03d}_{batch[-1]:03d}.jpg"] = dest
                tasks.append((key, sid, images))
        print(f"sorting: {len(tasks)} calls to make", flush=True)

        def un(t):
            key, sid, images = t
            e = agy.read_folder(sid, images, Q_SORTING, delay_s=600, meta={"stage": "sorting", "key": key})
            return key, agy.json_of(e["response"]), e["error"]

        with ThreadPoolExecutor(n_by) as ex:
            for key, rep, err in ex.map(un, tasks):
                print(key, "->", "erreur " + err[:80] if rep is None else f"{len(rep)} vues", flush=True)
                if rep is not None:
                    fact[key] = rep
                    f_out.write_text(json.dumps(fact, ensure_ascii=False, indent=1))


def reading(n_by=3):
    sorting_ = json.loads((OUT / "plates_sorting.json").read_text())
    f_out = OUT / "plates_readings.jsonl"
    already = {(d["source_id"], d["view"]) for d in map(json.loads, f_out.read_text().splitlines())} if f_out.exists() else set()
    tasks = []
    for key, views in sorting_.items():
        sid = key.split(":")[0]
        for v in views:
            # profiles and sections: always read (the figures cannot be seen on a thumbnail); plans: if figures were seen
            if isinstance(v, dict) and (sid, v.get("view")) not in already and (
                    v.get("type") in ("long_profile", "section") or (v.get("type") == "plan" and v.get("visible_digits"))):
                tasks.append((sid, int(v["view"]), v.get("type")))
    print(f"reading: {len(tasks)} views to read", flush=True)

    def un(t):
        sid, view, typ = t
        e = agy.read_page(sid, STRUCTURES[sid], view, Q_READING, dpi=150, delay_s=600)
        return {"source_id": sid, "view": view, "type_sorting": typ, "reading": agy.json_of(e["response"]),
                "raw": None if agy.json_of(e["response"]) is not None else e["response"][:2000], "error": e["error"],
                "model": e["model"], "date": e["date"]}

    with ThreadPoolExecutor(n_by) as ex:
        for d in ex.map(un, tasks):
            with f_out.open("a") as f:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
            n = len((d["reading"] or {}).get("elevations") or []) if isinstance(d["reading"], dict) else 0
            print(d["source_id"][-12:], d["view"], "->", f"{n} cotes" if d["reading"] else "illisible " + d["error"][:60], flush=True)


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    {"sorting": sorting, "reading": reading}[sys.argv[1]](n)
