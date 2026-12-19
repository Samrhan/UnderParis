"""Scaled long profiles from the 1903-1908 works: located by Antigravity, measured to the pixel here.

The fold-out plates were digitised folded and in black and white: the figures in the gradient tables are
smudged, but the drawing (ground, structure, datum plane) is sharp and to scale. « reperage » step: the agent
designates, for each drawn station, the station axis and the lines it cuts (normalised coordinates
0-1000). The measurement step (pipeline/inference/measured_profiles.py) snaps these points to the strokes of the image.

`uv run python -m pipeline.inference.agy_profiles` -> data/interim/agy/profiles_location.json
"""
from __future__ import annotations

import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pipeline.adapters import agy
from pipeline.inference.agy_plates import STRUCTURES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/interim/agy/profiles_location.json"
T1, T2 = "archiveorg_lechemindefermt01biengoog", "archiveorg_lechemindefermt00biengoog"
PLATES = [(T1, 286), (T1, 306), (T1, 316), (T1, 108), (T1, 111), (T2, 396), (T2, 410)]
DPI = 400
Q = ("This is a long-profile plate of the Paris metro (1903-1908), digitised folded: it may contain "
     "several rows (horizontal bands) and juxtaposed fragments. In each row one generally sees: "
     "a thin line at the top (the ground), one or two thick lines (the structure: top of the vault and bottom of the invert, "
     "or the rail), stations marked by a half-black circle and a vertical axis, and at the bottom a table in which "
     "one row is the « plan de comparaison ». All coordinates are normalised from 0 to 1000 relative to "
     "the whole image: y from top to bottom, x from left to right. For each row, from top to bottom, give: the y of the "
     "horizontal line of the plan de comparaison (the lowest line of the table) and its written value if it is "
     "legible; the written scales; then for each station: its name as written, the x of its vertical axis, the "
     "y where this axis cuts the thin ground line, the y where it cuts the upper thick line, the y where it cuts the "
     "lower thick line (null if a line is missing), any elevation written near the station with its label (for example "
     "« Rail (42.60) »), and the distances written between neighbouring stations if they are legible. Format: "
     "{\"title\": ..., \"line\": ..., \"echelles\": ..., \"legende_des_traits\": ..., \"rows\": [{\"y_plan_comparison\": ..., "
     "\"value_plan_comparison\": ..., \"stations\": [{\"display_name\": ..., \"x_axis\": ..., \"y_ground\": ..., \"y_trait_haut\": ..., "
     "\"y_stroke_bottom\": ..., \"written_elevations\": [{\"caption\": ..., \"value\": ...}], \"distance_suivante\": ...}], "
     "\"autres_reperes\": [{\"display_name\": ..., \"x\": ..., \"y\": ...}]}], \"remarques\": ...}.")


def locate(n_by=3):
    fact = json.loads(OUT.read_text()) if OUT.exists() else {}

    def un(t):
        sid, view = t
        with tempfile.TemporaryDirectory(prefix="profil_") as tmp:
            img = agy.render(STRUCTURES[sid], view, Path(tmp) / "planche.jpg", DPI)
            e = agy.read_folder(sid, {"planche.jpg": img}, Q, delay_s=780,
                                 meta={"stage": "profile_locating", "page": view, "dpi": DPI})
        return f"{sid}:{view}", agy.json_of(e["response"]), e["error"]

    tasks = [t for t in PLATES if f"{t[0]}:{t[1]}" not in fact]
    with ThreadPoolExecutor(n_by) as ex:
        for key, rep, err in ex.map(un, tasks):
            n = sum(len(r.get("stations") or []) for r in (rep or {}).get("rows") or []) if isinstance(rep, dict) else 0
            print(key, "->", f"{n} stations" if isinstance(rep, dict) else "failed " + err[:80], flush=True)
            if isinstance(rep, dict):
                fact[key] = rep
                OUT.write_text(json.dumps(fact, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    locate()
