"""Preparation and checking of the published version of the repository (D-018).

The published repository contains nothing derived from the private reading of the cartometro map (instruction, section 2) nor any
object whose route comes from a non-republishable source (D-016). Three commands:

  uv run python -m pipeline.publication clean          removes the private-reading blocks from the Topologist's files
                                                       (the complete original is kept in data/private/derive/, outside the repository)
  uv run python -m pipeline.publication verify         checks the files tracked by git; exit code 1 if a
                                                       non-publishable item is found
  uv run python -m pipeline.publication site [DIR]     checks a built map before it is put online (default viewer/dist)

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


LOCAL_TRACES = re.compile(r"/Users/[A-Za-z0-9_.-]+/|/home/[A-Za-z0-9_.-]+/|/private/tmp/|[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|yahoo|"
                          r"icloud|proton|live|orange|free|laposte|wanadoo|sfr)\.[a-z]+|data/private/|data/raw/apport_utilisateur")


def verify_site(site: Path) -> list[str]:
    """Publication problems in a built map (viewer/dist, or the branch to publish): what a web host would serve.

    The built site is not tracked on main, so `verify` does not see it. Checks: the export is the filtered one,
    the data folder holds only the files the manifest announces (no stale export left behind), every object of the
    layers is republishable by the rule of D-016/D-018, and no served file carries a private-reading mark, a wording
    of the private reading, a local path or a personal address.
    """
    from pipeline.export import tiles as T

    pb = []
    data = site / "data"
    man = data / "manifest.json"
    if not man.exists():
        return [f"{site}: no data/manifest.json (build the map after pipeline.export.tiles)"]
    m = json.loads(man.read_text())
    if not m.get("republishable_only", False):
        pb.append("data/manifest.json: unfiltered local export (rerun pipeline.export.tiles without --all)")
    announced = {"manifest.json", *m.get("files", {})}
    for p in sorted(data.rglob("*")):
        if p.is_file() and p.relative_to(data).as_posix() not in announced:
            pb.append(f"data/{p.relative_to(data).as_posix()}: file not announced by the manifest (stale export?)")
    for f in sorted(m.get("files", {})):
        if not (data / f).exists():
            pb.append(f"data/{f}: announced by the manifest but missing")
    # every object of every layer: republishable flag and the rule recomputed from its sources
    reg, cache = T._sources(), {}
    for name, meta in sorted(m.get("layers", {}).items()):
        p = data / meta.get("file", f"layers/{name}.json")
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        common = d.get("common", {})
        wrong = []
        for o in d.get("objects", []):
            b = {**common, **o}
            if not b.get("rep", 0) or not T.object_republishable(b.get("src"), bool(b.get("sup")), reg, cache):
                wrong.append(b.get("id"))
        if wrong:
            pb.append(f"data/{meta.get('file')}: {len(wrong)} non-republishable objects (e.g. {wrong[:3]})")
    # every served text file (data, page, scripts, styles, source maps)
    for p in sorted(site.rglob("*")):
        if not p.is_file() or p.suffix in (".bin", ".png", ".jpg", ".svg", ".ico", ".woff", ".woff2"):
            continue
        rel = p.relative_to(site).as_posix()
        if p.suffix == ".map":
            pb.append(f"{rel}: source map served (may carry local paths); build without source maps")
        t = p.read_text(errors="ignore")
        if rel == "data/manifest.json":
            # the source register may name the private reading (id, licence, rep false), as SOURCES.yaml does,
            # but must say nothing about its content; everything else in the manifest is checked as text
            mm = json.loads(t)
            reg_txt = json.dumps(mm.pop("sources", {}), ensure_ascii=False)
            if RATIONALES_CONTENT.search(reg_txt):
                pb.append(f"{rel}: the source register describes the content of the private reading")
            t = json.dumps(mm, ensure_ascii=False)
        if PRIVATE_MARK in t or any(k in t for k in PRIVATE_KEYS) or re.search(r"suppose:communication:M[14]-", t):
            pb.append(f"{rel}: item taken from the private reading")
        if RATIONALES_CONTENT.search(t):
            pb.append(f"{rel}: text describing the content of the private reading")
        hit = LOCAL_TRACES.search(t)
        if hit:
            pb.append(f"{rel}: local path, private folder or personal address ({hit.group(0)!r})")
    return pb


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "clean":
        clean()
    elif cmd == "site":
        site = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "viewer/dist"
        problems = verify_site(site.resolve())
        for x in problems:
            print("NOT PUBLISHABLE:", x)
        print(f"{len(problems)} publication problem(s) in the built site {site}")
        sys.exit(1 if problems else 0)
    else:
        problems = verify()
        for x in problems:
            print("NOT PUBLISHABLE:", x)
        print(f"{len(problems)} publication problem(s)")
        sys.exit(1 if problems else 0)
