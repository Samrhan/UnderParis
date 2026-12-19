"""Registration of documents submitted by the user in the register (D-020, D-022).

Reads the log `data/raw/apport_utilisateur/downloads.jsonl` (written by `tools/telecharger_apports.py`, never
modified here) and writes `data/interim/new_sources/apport_utilisateur_journal.yaml`: one entry per file
obtained, with the source address, the hash and the mention "provided by the user". When the register
already knew the source as inaccessible, the entry takes over its licence and is named `apport_<known identifier>`.

    uv run python -m pipeline.inference.contributions registre
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEPOSIT = ROOT / "data/raw/apport_utilisateur"
JOURNAL = DEPOSIT / "telechargements.jsonl"
# The journal is written by the user's own download tool (outils/telecharger_apports.py, outside the repository),
# in French: its keys and its « via » values are mapped to the names used by the pipeline.
JOURNAL_KEYS = {"adresse": "address", "titre": "title", "statut": "status", "fichier": "file", "taille": "size",
                "adresse_finale": "final_address", "adresses_du_lot": "batch_addresses"}
JOURNAL_VIA = {"navigateur": "browser"}


def journal_entry(line: str) -> dict:
    """One line of the user's download journal, keys in English (unknown keys kept as they are)."""
    d = {JOURNAL_KEYS.get(k, k): v for k, v in json.loads(line).items()}
    if d.get("via") in JOURNAL_VIA:
        d["via"] = JOURNAL_VIA[d["via"]]
    return d
OUTPUT = ROOT / "data/interim/new_sources/apport_utilisateur_journal.yaml"
HEADER = (
    "# Files placed in data/raw/apport_utilisateur/ (outside the repository) by the user, according to the log\n"
    "# telechargements.jsonl of their tool outils/telecharger_apports.py (D-020, D-022). Produced by\n"
    "# pipeline.inference.contributions; do not edit by hand.\n"
)


def _key(url: str | None) -> str:
    """Address reduced to what identifies the document (without protocol, « www. », export variant or final « / »)."""
    u = re.sub(r"^https?://(www\.)?", "", (url or "").strip().lower())
    u = re.sub(r"/api/explore/v2\.1/catalog/datasets/([^/]+)/exports?/.*$", r"/dataset/\1", u)
    u = re.sub(r"/explore/dataset/([^/]+)/.*$", r"/dataset/\1", u)
    return u.rstrip("/")


def _known_registry() -> dict[str, dict]:
    known: dict[str, dict] = {}
    files = [ROOT / "data/interim/sources/registre.yaml"] + sorted((ROOT / "data/interim/new_sources").glob("*.yaml"))
    for f in files:
        if not f.exists() or f.name.startswith("apport_utilisateur"):
            continue
        d = yaml.safe_load(f.read_text()) or {}
        for s in d.get("sources", d) if isinstance(d, dict) else d:
            if isinstance(s, dict) and s.get("url"):
                known.setdefault(_key(s["url"]), s)
    return known


def obtained() -> list[dict]:
    """Last log line for each file present in the repository (obtained, or submitted and still to be linked)."""
    seen: dict[str, dict] = {}
    for line in JOURNAL.read_text().splitlines():
        if not line.strip():
            continue
        d = journal_entry(line)
        # "a_rattacher": file submitted through the browser, whose source address is not yet linked
        if d.get("status") in ("ok", "a_rattacher") and d.get("file") and (DEPOSIT / d["file"]).exists():
            seen[d["file"]] = d
    return list(seen.values())


def registry() -> list[dict]:
    known = _known_registry()
    sources, taken = [], set()
    for d in obtained():
        old = known.get(_key(d.get("url"))) or known.get(_key(d.get("address")))
        if old:
            ident = "apport_" + old["id"]
        else:
            display_name = re.sub(r"[^a-z0-9]+", "_", Path(d["file"]).stem.lower()).strip("_")
            # a long name keeps its start and end: two booklets from the same folder differ only at the end
            ident = "apport_" + (display_name if len(display_name) <= 60 else display_name[:40].rstrip("_") + "_" + display_name[-19:].lstrip("_"))
        if ident in taken:
            continue
        taken.add(ident)
        means = "in their browser" if d.get("via") == "browser" else "with their download tool"
        note = f"Supplied by the user ({means}, {str(d.get('date'))[:10]})."
        if old:
            note += f" Replaces, for this file, the entry {old['id']} marked as inaccessible to robots."
        if d.get("status") == "a_rattacher":
            note += " Source address not yet linked in the user's log."
        sources.append({
            "id": ident,
            "title": (old or {}).get("title") or d.get("title"),
            "url": d.get("url") or d.get("address") or None,
            "format": d.get("type") or (old or {}).get("format"),
            "license": (old or {}).get("license") or "Non lue",
            "republishable": (old or {}).get("republishable") or "no",
            "date": str(d.get("date"))[:10],
            "sha256": d.get("sha256"),
            "access": "ok",
            "access_state": "ok",
            "file": f"data/raw/apport_utilisateur/{d['file']}",
            "layer": (old or {}).get("layer"),
            "note": note,
        })
    OUTPUT.write_text(HEADER + yaml.safe_dump({"sources": sources}, allow_unicode=True, sort_keys=False, width=200))
    return sources


if __name__ == "__main__":
    if sys.argv[1:] != ["registry"]:
        sys.exit(__doc__)
    s = registry()
    print(f"{len(s)} contribution(s) registered in {OUTPUT.relative_to(ROOT)}")
    for x in s:
        print(f"  {x['id']:70s} {x['file'].split('/')[-1]}")
