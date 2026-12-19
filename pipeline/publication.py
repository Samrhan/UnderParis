"""Preparation and checking of the published version of the repository (D-018).

The published repository contains nothing derived from the private reading of the cartometro map (instruction, section 2) nor any
object whose route comes from a non-republishable source (D-016). Two commands:

  uv run python -m pipeline.publication nettoyer   removes the private-reading blocks from the Topologist's files
                                                   (the complete original is kept in data/private/derive/, outside the repository)
  uv run python -m pipeline.publication verifier   checks the files tracked by git; exit code 1 if a
                                                   non-publishable item is found

Local use with the private reading: environment variable SOUS_PARIS_LECTURE_PRIVEE=1 (the modules then reread
the complete version from data/private/derive/ if it exists). This mode must never be the one of a published export.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPOLOGIST = ROOT / "data/interim/topologist"
PRIVATE = ROOT / "data/private/derive/topologue"
PRIVATE_MARK = "cartometro_lecture_privee"
PRIVATE_KEYS = ("lecture_privee_cartometro", "manques_lecture_privee")
# wordings that would reproduce what the private map shows (findings of the publication audit of 2026-12-12)
RATIONALES_CONTENT = re.compile(
    r"M[14]-C1|communications M1 et M4|communication M1|deux communications de (métro|voies)|lues? en privé sur|"
    r"faisceaux du terminus M11|Le plan (cartometro )?ne détaille pas|tracé estompé|dont_non_republiable|of_which_non_republishable", re.I)


def private_reading_active() -> bool:
    return os.environ.get("SOUS_PARIS_LECTURE_PRIVEE") == "1"


def files_topologist() -> list[Path]:
    """Topologist's files to read: public version, or complete private version if local mode is requested."""
    out = []
    for f in sorted(TOPOLOGIST.glob("*.json")):
        complete = PRIVATE / f.name
        out.append(complete if private_reading_active() and complete.exists() else f)
    return out


def _private(o) -> bool:
    return isinstance(o, dict) and (o.get("republishable") is False or o.get("source") == PRIVATE_MARK)


def _clean(o):
    """Copy of `o` without the items marked non-republishable or the private-reading blocks."""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k in PRIVATE_KEYS or _private(v) or (k == "private" and v == PRIVATE_MARK):
                continue
            v = _clean(v)
            if isinstance(v, str) and ("lecture_privee" in v or "bloc privé" in v or "plan privé" in v):
                v = re.sub(r"\s*;?\s*[^.;]*(lecture_privee_cartometro|bloc privé|plan privé)[^.;]*[.;]?", "", v).strip()
            out[k] = v
        return out
    if isinstance(o, list):
        return [_clean(v) for v in o if not _private(v)]
    return o


def clean() -> int:
    n = 0
    for f in sorted(TOPOLOGIST.glob("*.json")):
        d = json.loads(f.read_text())
        txt = json.dumps(d, ensure_ascii=False)
        if PRIVATE_MARK not in txt and '"republishable": false' not in txt:
            continue
        PRIVATE.mkdir(parents=True, exist_ok=True)
        if not (PRIVATE / f.name).exists():      # the complete original is never overwritten
            (PRIVATE / f.name).write_text(f.read_text())
        pub = _clean(d)
        pub["rule_republication"] = ("published version: the items taken from the private reading of a track map have "
                                      "been removed (D-018); the complete version stays outside the repository")
        f.write_text(json.dumps(pub, ensure_ascii=False, indent=1) + "\n")
        n += 1
        print(f"{f.relative_to(ROOT)}: public version written, original in {(PRIVATE / f.name).relative_to(ROOT)}")
    return n


def _tracked() -> list[str]:
    r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [l for l in r.stdout.splitlines() if l]


def verify() -> list[str]:
    """List of publication problems found in the files tracked by git (empty = publishable)."""
    import geopandas as gpd
    import pandas as pd
    import pyarrow.parquet as pq

    from pipeline.export import tiles as T

    pb = []
    tracked = _tracked()
    for f in tracked:
        if f.startswith(("data/raw/", "data/private/")):
            pb.append(f"tracked file in a forbidden folder: {f}")
    # 1. no tabular data carries the mark of the private reading
    for f in tracked:
        p = ROOT / f
        if not p.exists():
            continue
        if f.endswith(".parquet"):
            sch = pq.read_schema(p)    # geometries (geometry, or WKB under another name): no text to check
            binary = [c for c in sch.names if c == "geometry" or str(sch.field(c).type) in ("binary", "large_binary")]
            d = pq.read_table(p).drop_columns(binary).to_pandas()
            for c in d.columns:
                if c == "geometry" or pd.api.types.is_numeric_dtype(d[c]) or pd.api.types.is_bool_dtype(d[c]):
                    continue
                s = d[c].astype(str)
                if f.endswith("sources.parquet"):      # the register cites the source; it must say nothing about its content
                    if "id" in d.columns and c in ("usage", "note"):
                        t = " ".join(str(x) for x in s[d["id"].astype(str).str.contains("cartometro")])
                        if RATIONALES_CONTENT.search(t):
                            pb.append(f"{f}: column {c} describes the content of the private reading")
                    continue
                if s.str.contains(PRIVATE_MARK, regex=False).any() or s.str.contains(r"suppose:communication:M[14]-", regex=True).any():
                    pb.append(f"{f}: column {c} carries an item taken from the private reading")
                    break
        elif f.endswith((".json", ".jsonl", ".geojson")) and f.startswith("data/"):
            t = p.read_text(errors="ignore")
            if '"republishable": false' in t and f.startswith("data/interim/topologist/"):
                pb.append(f"{f}: non-republishable item")
            if any(k in t for k in PRIVATE_KEYS):
                pb.append(f"{f}: private-reading block")
    # 1 bis. no text reproduces what the private reading showed (the rules and the citation of the source remain allowed)
    for f in tracked:
        if not f.endswith((".md", ".yaml", ".yml", ".json", ".jsonl", ".py", ".ts", ".csv", ".txt")) or f == "pipeline/publication.py":
            continue
        p = ROOT / f
        if p.exists() and RATIONALES_CONTENT.search(p.read_text(errors="ignore")):
            pb.append(f"{f}: text describing the content of the private reading")
    # 1 ter. the screenshots must be later than the last publishable export of the map
    man = ROOT / "viewer/public/data/manifest.json"
    if man.exists():
        m = json.loads(man.read_text())
        if not m.get("republishable_only", False):
            pb.append("viewer/public/data: unfiltered local export (rerun pipeline.export.tiles without --all)")
        for f in tracked:
            if f.startswith("reports/captures/") and (ROOT / f).exists() and (ROOT / f).stat().st_mtime < man.stat().st_mtime:
                pb.append(f"{f}: screenshot older than the last export of the map (rerun npm run captures)")
    # 2. no object of the canonical model is non-republishable
    fc = ROOT / "data/canonical/features.parquet"
    if fc.exists():
        feats = gpd.read_parquet(fc)
        reg, cache = T._sources(), {}
        wrong = [i for i, s, sup in zip(feats.id, feats.source_id, feats.assumed) if not T.object_republishable(s, bool(sup), reg, cache)]
        if wrong:
            pb.append(f"data/canonical/features.parquet : {len(wrong)} non-republishable objects (e.g. {wrong[:3]})")
    # 3. no path of the local machine and no personal address in the text files
    rationale = re.compile(r"/Users/[A-Za-z0-9_.-]+/|/private/tmp/claude|[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|yahoo|icloud|proton|live|orange|free|laposte|wanadoo|sfr)\.[a-z]+|"
                       r"[A-Za-z0-9._-]+@[A-Za-z0-9-]+\.(home|local|lan)\b")
    for f in tracked:
        if f.endswith((".parquet", ".png", ".tif", ".lock")) or f == "pipeline/publication.py":
            continue
        p = ROOT / f
        if p.exists() and rationale.search(p.read_text(errors="ignore")):
            pb.append(f"{f}: local path or personal address")
    return pb


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "clean":
        clean()
    else:
        problems = verify()
        for x in problems:
            print("NOT PUBLISHABLE:", x)
        print(f"{len(problems)} publication problem(s)")
        sys.exit(1 if problems else 0)
