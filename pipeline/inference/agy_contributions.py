"""Reading of the documents contributed by the user, entrusted to Antigravity (D-031).

Usage:
  uv run python -m pipeline.inference.agy_contributions liste            # documents never read, with their nature
  uv run python -m pipeline.inference.agy_contributions lire [n] [--by 2] # reads the remaining documents (resumable)
  uv run python -m pipeline.inference.agy_contributions lot              # rewrites the batch of candidate facts

For each document: the text is extracted on the machine (PDF, web page, SVG), the useful pages are selected by
keywords, a few pages with drawings are rendered as images, then Antigravity (sandbox, no web, logged)
returns candidate facts. Each quote is searched for in the extracted text: if found, it is marked
« citation_verifiee »; otherwise the fact is « à relire ». Nothing enters the model without the Verifier (D-031.3).
"""
from __future__ import annotations

import html
import json
import re
import sys
import tempfile
import threading
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from pipeline.adapters import agy
from pipeline.inference.contributions import journal_entry

ROOT = Path(__file__).resolve().parents[2]
CONTRIBUTIONS = ROOT / "data/raw/apport_utilisateur"
OUTPUT = ROOT / "data/interim/document-reader/apports_agy"          # outside Git (texts, images, responses)
BATCH = ROOT / "data/interim/document-reader/apports_agy.jsonl"       # candidate facts
LIST = ROOT / "data/interim/document_campaign/a_telecharger.jsonl"
MODEL = "gemini-4-neon-medium"
MAX_CAR = 110_000
MAX_IMAGES = 4
_LOCK = threading.Lock()
OUTSIDE_READING = {"query.wikidata.org__sparql.html"}   # raw response from a query service, not a document

WORDS = re.compile(
    r"profondeur|NGF|cote|altitude|niveau|quai|sous le sol|sous la (?:rue|chaussée)|escalier|ascenseur|couloir|"
    r"mezzanine|salle|hauteur|dénivel|passe (?:sous|au-dessus)|au-dessus|en dessous|superpos|correspondance|"
    r"tunnel|radier|voûte|souterrain|\d+[,.]\d+\s?m\b|\d+\s?m(?:ètres)?\b", re.I)
DRAWING = re.compile(r"coupe|profil|plan (?:de|des|du)|niveau -?\d|schéma|axonom", re.I)

QUESTION = """You are reading a public document for a project building a 3D map of the Paris underground (metro, RER, corridors,
halls, entrances). Document: « {titre} ». {interet}
The folder contains texte.txt (text extracted from the document, split by « === page N === ») and possibly
page images (pN.jpg = page N). Record ALL the facts useful for the underground geometry of the stations of Paris and
the inner suburbs:
- depth of a platform, a rail, a hall, a corridor, a mezzanine below ground (in m);
- written altitude or NGF elevation (platform, rail, invert, ground, hall);
- height difference or height of a staircase, escalator or lift; number of steps;
- length, width, height of a corridor, a hall, a platform;
- level of a space (level -1, -2…) and what is found there; what connects what (staircase from hall X to platform Y);
- vertical order between two lines or structures (« line X passes under line Y »); stacked or side-by-side platforms.
Record nothing else (no timetables, costs, traffic, schedule). If the document has nothing, return [].
Answer with a JSON list of objects, one per fact, with the keys:
"station" (plain name), "ligne" (M1…M14, RER A…E, or null), "objet" (quai, rail, salle, couloir, escalier,
escalier_mecanique, ascenseur, acces, mezzanine, tunnel, gare…), "type" (profondeur, cote_ngf, denivelee, longueur,
largeur, hauteur, niveau, liaison, ordre_vertical, disposition), "grandeur" (short phrase: what is measured),
"valeur" (number or null), "unite" ("m", "marches", null), "page" (number N), "dans" ("texte" or "image"),
"citation" (the EXACT words of the document, copied without any change, 12 words at most, that carry the value or the
fact), "etat" ("existant", "projet" or "historique"), "confiance" (0 to 1), "note" (one sentence, or null)."""


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _cited_already() -> set[str]:
    cited = set()
    for f in (ROOT / "data/interim").rglob("*.jsonl"):
        if "apports_agy" in f.name:      # this batch's own files (data file names kept)
            continue
        for line in f.open(errors="ignore"):
            m = re.search(r'"file": "data/raw/apport_utilisateur/([^"]+)"', line)
            if m:
                cited.add(m.group(1))
    return cited


def documents() -> list[dict]:
    """Submitted files never cited by a fact, with title, address, identifier and stated interest."""
    journal = {}
    for line in (CONTRIBUTIONS / "telechargements.jsonl").open():
        e = journal_entry(line)
        if e.get("file") and e.get("status", "ok") == "ok":
            journal[e["file"]] = e
    ids = {}
    for display_name in ("apport_utilisateur.yaml", "apport_utilisateur_journal.yaml"):
        p = ROOT / "data/interim/new_sources" / display_name
        if p.exists():
            for s in (yaml.safe_load(p.open()) or {}).get("sources", []):
                if s.get("file"):
                    ids[Path(s["file"]).name] = s["id"]
    interest = {}
    if LIST.exists():
        for line in LIST.open():
            e = json.loads(line)
            interest[e.get("url")] = e
    cited = _cited_already()
    docs = []
    for display_name, e in journal.items():
        p = CONTRIBUTIONS / display_name
        if not p.exists() or display_name in cited or display_name in OUTSIDE_READING:
            continue
        i = interest.get(e.get("address")) or interest.get(e.get("url")) or {}
        docs.append({"file": display_name, "id": ids.get(display_name) or "apport_" + _norm(Path(display_name).stem).replace(" ", "_")[:60],
                     "title": e.get("title") or i.get("title") or display_name, "url": e.get("url") or e.get("address"),
                     "interest": i.get("interest"), "stations": i.get("stations") or [],
                     "size": p.stat().st_size})
    return sorted(docs, key=lambda d: d["size"])


def _is_pdf(p: Path) -> bool:
    return p.suffix.lower() == ".pdf" or p.open("rb").read(5) == b"%PDF-"


def pages_text(p: Path) -> list[str]:
    suf = ".pdf" if _is_pdf(p) else p.suffix.lower()
    if suf == ".pdf":
        import pymupdf
        return [pg.get_text() for pg in pymupdf.open(p)]
    if suf in (".html", ".htm", ""):
        t = p.read_text(errors="ignore")
        t = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r"(?s)<[^>]+>", " ", t)
        return [re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n", html.unescape(t))).strip()]
    if suf == ".svg":
        t = p.read_text(errors="ignore")
        return [" ".join(html.unescape(x) for x in re.findall(r">([^<>]+)<", t) if x.strip())]
    return []


def prepare(doc: dict, folder: Path) -> dict:
    """Writes texte.txt and the selected images in `folder`; returns what was selected."""
    p = CONTRIBUTIONS / doc["file"]
    pages = pages_text(p)
    total = sum(len(t) for t in pages)
    pdf = _is_pdf(p)
    info = {"pages": len(pages), "car": total, "scan": pdf and total < 200 * max(1, len(pages)) * 0.2}
    notes = sorted(((len(WORDS.findall(t)), i) for i, t in enumerate(pages)), reverse=True)
    guard, n = [], 0
    for s, i in notes:
        if s == 0 and guard:
            break
        if n + len(pages[i]) > MAX_CAR:
            continue
        guard.append(i)
        n += len(pages[i])
    guard.sort()
    (folder / "texte.txt").write_text("".join(f"=== page {i + 1} ===\n{pages[i]}\n" for i in guard))
    images = []
    if pdf:
        cand = [i for s, i in notes if s and DRAWING.search(pages[i])][:MAX_IMAGES]
        if info["scan"]:
            cand = list(range(min(len(pages), MAX_IMAGES)))
        for i in cand:
            agy.render(p, i + 1, folder / f"p{i + 1}.jpg", dpi=110)
            images.append(i + 1)
    elif p.suffix.lower() in (".jpg", ".jpeg", ".png"):
        import shutil
        shutil.copy(p, folder / f"p1{p.suffix.lower()}")
        images.append(1)
    info.update(pages_text=[i + 1 for i in guard], images=images)
    return info


def read(doc: dict) -> dict:
    out = OUTPUT / doc["id"]
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="agy_apport_") as tmp:
        info = prepare(doc, Path(tmp))
        (out / "texte.txt").write_text((Path(tmp) / "texte.txt").read_text())
        files = {f.name: f for f in Path(tmp).iterdir()}
        q = QUESTION.format(title=doc["title"], interest=("Expected interest: " + doc["interest"]) if doc.get("interest") else "")
        intro = (f"This folder contains {len(files)} file(s) ({', '.join(sorted(files))}) taken from a public "
                 "document. Read texte.txt in full and open each image. ")
        e = agy.read_folder(doc["id"], files, q, MODEL, 900,
                             {"file": f"data/raw/apport_utilisateur/{doc['file']}", "reading": "agy_contributions"}, intro)
    facts = agy.json_of(e["response"])
    r = {**doc, **info, "error": e["error"], "duration_s": e["duration_s"],
         "facts": facts if isinstance(facts, list) else None, "raw_response": None if isinstance(facts, list) else e["response"][:4000]}
    (out / "lecture.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    return r


def _stations():
    import pandas as pd
    s = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    return {_norm(n): sid for n, sid in zip(s.display_name, s.station_id)}


def batch() -> int:
    """Rewrites the batch of candidate facts from the readings made; checks the quotes against the text."""
    names = _stations()
    lines, k = [], 0
    for f in sorted(OUTPUT.glob("*/lecture.json")):
        r = json.loads(f.read_text())
        text = (f.parent / "texte.txt").read_text() if (f.parent / "texte.txt").exists() else ""
        pages = {int(m.group(1)): m.group(2) for m in re.finditer(r"=== page (\d+) ===\n(.*?)(?=\n=== page |\Z)", text, re.S)}
        for fa in r.get("facts") or []:
            if not isinstance(fa, dict):
                continue
            k += 1
            cit = str(fa.get("quote") or "")
            try:
                pg = int(fa.get("page")) if fa.get("page") is not None else None
            except (TypeError, ValueError):
                pg = None
            in_page = bool(cit) and pg in pages and _norm(cit) in _norm(pages[pg])
            in_doc = bool(cit) and _norm(cit) in _norm(text)
            nst = _norm(fa.get("station") or "")
            lines.append({
                "id": f"agy_ap_{k:04d}", "source_id": r["id"], "source_url": r.get("url"),
                "file": f"data/raw/apport_utilisateur/{r['file']}", "page": pg,
                "station": fa.get("station"), "station_id": names.get(nst), "line": fa.get("line"),
                "measured_object": fa.get("object"), "type": fa.get("type"), "quantity": fa.get("quantity"),
                "value": fa.get("value"), "unit": fa.get("unit"), "state": fa.get("state"),
                "quote": cit, "inside": fa.get("inside"),
                "verified_quote": in_page, "quote_in_document": in_doc,
                "quote_check": "text_extract_pymupdf" if r["file"].lower().endswith(".pdf") else "text_extract_html",
                "confidence_reader": fa.get("confidence"), "note": fa.get("note"),
                "reader": f"Antigravity ({MODEL}), D-031", "status": "to_verify" if in_doc else "to_reread"})
    BATCH.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines))
    return len(lines)


KEPT = ROOT / "data/interim/document-reader/apports_agy_retenus.jsonl"
VERDICTS = ROOT / "reports/verification/apports_agy.json"


KEPT_OPUS = ROOT / "data/interim/document-reader/apports_opus_retenus.jsonl"
VERDICTS_OPUS = ROOT / "reports/verification/apports_opus.json"


def _batch_opus() -> list[dict]:
    return [json.loads(x) for f in sorted((ROOT / "data/interim/document-reader/apports_opus").glob("*.jsonl"))
            for x in f.open() if x.strip()]


def kept(batch_: list[dict] | None = None, verdicts: Path = VERDICTS, exit: Path = KEPT) -> dict:
    """Applies the Verifier's verdicts to the batch (D-031.3): disagreements removed, corrections applied; the
    unchecked links and layouts are kept on the strength of the sample (stated in `verification`);
    duplicates (same station, same type, same quote) are kept only once."""
    batch_ = batch_ if batch_ is not None else [json.loads(x) for x in BATCH.open()]
    all = json.load(verdicts.open())
    all = all if isinstance(all, list) else all.get("verdicts", [])
    ver = {v["id"]: v for v in all if isinstance(v, dict) and "verdict" in v}
    ech = next((v["sample"] for v in all if isinstance(v, dict) and "sample" in v), {})
    seen, out, tally = set(), [], {"disagreement": 0, "duplicate": 0, "hors_perimetre": 0}
    for f in batch_:
        v = ver.get(f["id"])
        if v is None and f["type"] not in ("link", "layout"):
            tally["hors_perimetre"] += 1
            continue
        if v is not None and v["verdict"] == "disagreement":
            tally["disagreement"] += 1
            continue
        key = (f.get("station_id") or _norm(f.get("station") or ""), f["type"], _norm(f["quote"]))
        if key in seen:
            tally["duplicate"] += 1
            continue
        seen.add(key)
        g = {**f, **((v or {}).get("correction") or {})}
        g["verification"] = (f"Verifier: {v['verdict']} ({v['rationale'][:200]})" if v else
                             f"not checked one by one; sample of {ech.get('n')} facts, {ech.get('errors')} error(s) "
                             f"(graine {ech.get('seed')})")
        g["status"] = "verified" if v else "accepted_by_sample"
        out.append(g)
    exit.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
    return {"kept": len(out), **tally}


def main(a: list[str]) -> None:
    docs = documents()
    if not a or a[0] == "list":
        for d in docs:
            print(f"{d['size'] / 1e6:7.1f} Mo  {d['id'][:48]:48}  {d['title'][:80]}")
        print(len(docs), "documents jamais lus")
        return
    if a[0] == "kept":
        print(kept(), "->", KEPT.relative_to(ROOT))
        print(kept(_batch_opus(), VERDICTS_OPUS, KEPT_OPUS), "->", KEPT_OPUS.relative_to(ROOT))
        return
    if a[0] == "batch":
        print(batch(), "candidate facts ->", BATCH.relative_to(ROOT))
        return
    if a[0] == "read":
        by = int(a[a.index("--by") + 1]) if "--by" in a else 2
        nb = int(a[1]) if len(a) > 1 and a[1].isdigit() else None
        facts = {p.parent.name for p in OUTPUT.glob("*/lecture.json")
                 if json.loads(p.read_text()).get("facts") is not None}
        rest = [d for d in docs if d["id"] not in facts][:nb]
        print(len(rest), "documents to read,", by, "at a time", flush=True)

        def un(d):
            try:
                r = read(d)
                n = len(r["facts"]) if r["facts"] is not None else "illegible"
                msg = f"{d['id'][:50]:50} pages {r['pages']} images {len(r['images'])} -> {n} faits ({r['duration_s']} s) {r['error'][:80]}"
            except Exception as ex:  # a failed document does not stop the others
                msg = f"{d['id'][:50]:50} FAILED {type(ex).__name__}: {str(ex)[:120]}"
            with _LOCK:
                print(msg, flush=True)

        with ThreadPoolExecutor(by) as ex:
            list(ex.map(un, rest))
        print(batch(), "candidate facts ->", BATCH.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
