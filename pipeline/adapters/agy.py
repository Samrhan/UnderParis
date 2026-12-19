"""Antigravity agent (`agy` command, Gemini models) in non-interactive mode: first-hand image reader.

Usage: `uv run python -m pipeline.adapters.agy <source_id> <fichier.pdf> <page> "<question>" [dpi]`
     or `read_page(...)` / `read_folder(...)` from a script.

Rules (D-014):
- only page images of public documents already cached in data/raw/ (or map screenshots) are
  sent; nothing from data/private/ (cartometro plan) leaves the machine: the path is refused;
- the agent works in a temporary folder that contains only the images, sandboxed, without automatic
  tool approval; it does not see the repository and downloads nothing for the project;
- every call is logged (data/interim/agy/journal.jsonl: source, pages, SHA-256 of the images, model, question,
  raw answer); a value read this way is a third-party machine reading: it enters the model only after
  the Verifier has checked it against the page, like any elevation read on a plan.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JOURNAL = ROOT / "data/interim/agy/journal.jsonl"
MODEL = "gemini-4-neon-medium"
CONSIGNE = (" Do not guess anything: if a value is illegible, write null. Answer only with JSON."
            " Do not modify any file, do not write any script, do not consult the web.")
_LOCK = threading.Lock()


def _public(p: Path) -> Path:
    p = (ROOT / p).resolve() if not Path(p).is_absolute() else Path(p).resolve()
    allowed = [(ROOT / "data/raw").resolve(), (ROOT / "reports/captures").resolve()]
    if "data/private" in p.as_posix() or not any(d in p.parents for d in allowed):
        raise ValueError(f"{p}: only public documents from data/raw/ and screenshots may be sent")
    return p


def render(pdf: str | Path, page: int, dest: Path, dpi: int = 110) -> Path:
    """Renders a page (numbered from 1) as a colour JPEG."""
    import pymupdf

    pix = pymupdf.open(_public(pdf))[page - 1].get_pixmap(dpi=dpi)
    pix.save(dest, jpg_quality=80)
    return dest


def read_folder(source_id: str, images: dict[str, Path], question: str, model: str = MODEL, delay_s: int = 540,
                 meta: dict | None = None, intro: str | None = None) -> dict:
    """Copies the images (name -> file) into a temporary folder and has the agent answer. Logs the call."""
    with tempfile.TemporaryDirectory(prefix="agy_") as tmp:
        sha = {}
        for display_name, src in images.items():
            shutil.copy(src, Path(tmp) / display_name)
            sha[display_name] = hashlib.sha256(Path(src).read_bytes()).hexdigest()
        if intro is None:
            intro = (f"This folder contains {len(images)} image(s) ({', '.join(sorted(images))}) taken from a document "
                     "public. Ouvre chaque image. ")
        prompt = intro + question + CONSIGNE
        t0 = time.time()
        try:
            r = subprocess.run(["agy", "-p", prompt, "--model", model, "--sandbox", "--print-timeout", f"{delay_s}s",
                                "--output-format", "text"], cwd=tmp, capture_output=True, text=True, timeout=delay_s + 90)
            exit, err = r.stdout.strip(), (r.stderr.strip()[-400:] if r.returncode or "AGY_ERROR" in r.stderr + r.stdout else "")
        except subprocess.TimeoutExpired:
            exit, err = "", "timeout exceeded"
    e = {"date": time.strftime("%Y-%m-%dT%H:%M:%S"), "source_id": source_id, "images_sha256": sha, "model": model,
         "question": question, "response": exit, "error": err, "duration_s": round(time.time() - t0), **(meta or {})}
    with _LOCK:
        JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        with JOURNAL.open("a") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e


def read_page(source_id: str, pdf: str | Path, page: int, question: str, dpi: int = 110, model: str = MODEL,
              delay_s: int = 540) -> dict:
    with tempfile.TemporaryDirectory(prefix="agy_img_") as tmp:
        img = render(pdf, page, Path(tmp) / "page.jpg", dpi)
        return read_folder(source_id, {"page.jpg": img}, question, model, delay_s,
                            {"file": str(_public(pdf).relative_to(ROOT)), "page": page, "dpi": dpi})


def json_of(text: str):
    """Extracts the JSON from an answer (```json block or raw text); None if unreadable."""
    t = text.strip()
    if "```" in t:
        t = t.split("```")[1]
        t = t[4:] if t.startswith("json") else t
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        pass
    # the first delimiter found decides (object or array), so that an inner array is not extracted
    order = sorted((("{", "}"), ("[", "]")), key=lambda ab: t.find(ab[0]) if ab[0] in t else 10**9)
    for a, b in order:
        i, j = t.find(a), t.rfind(b)
        if i >= 0 and j > i:
            try:
                return json.loads(t[i:j + 1])
            except json.JSONDecodeError:
                continue
    return None


# ------------------------------------------------------------------------------------------------ recherche (D-021)
SEARCHES = ROOT / "data/interim/agy/recherches"
INSTRUCTIONS_SEARCH = (
    " You may and must search the web. Search only for PUBLIC documents, freely viewable without an account."
    " Do not write any file, do not download anything into this folder, do not write any script, do not contact anyone and do not fill in"
    " any form. Do not invent any address: list only documents that you actually opened or saw in"
    " search results, and say which of the two (field `seen`). Answer only with JSON: a list of objects"
    " {\"url\", \"titre\", \"editeur\", \"annee\", \"type\" (plan, coupe, profil, texte, photo, donnees), \"stations\" (list),"
    " \"contenu\" (what useful content the document holds, one or two sentences), \"valeurs\" (depths, altitudes or lengths"
    " read, with the measured object; empty list otherwise), \"acces\" (libre, compte requis, inconnu), \"licence\" (if stated),"
    " \"vu\" (ouvert or resultat)}.")


def search(batch: str, question: str, model: str = "gemini-4-neon-high", delay_s: int = 1500) -> dict:
    """Web document search delegated to Antigravity (D-021). Nothing from the repository or the user is
    sent: only the question, which concerns public structures only. The result is a list of LEADS:
    each document is then downloaded by the project's tools (robots.txt respected, data/raw/, SHA-256) or, if
    the host refuses robots, added to the list for the user to download (D-020). No value reported here
    enters the model without reading the document itself."""
    SEARCHES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="agy_rech_") as tmp:
        t0 = time.time()
        try:
            r = subprocess.run(["agy", "-p", question + INSTRUCTIONS_SEARCH, "--model", model, "--sandbox",
                                "--print-timeout", f"{delay_s}s", "--output-format", "text"],
                               cwd=tmp, capture_output=True, text=True, timeout=delay_s + 120)
            exit = r.stdout.strip()
            err = r.stderr.strip()[-400:] if r.returncode or "AGY_ERROR" in r.stderr + r.stdout else ""
        except subprocess.TimeoutExpired:
            exit, err = "", "timeout exceeded"
    docs = json_of(exit) if exit else None
    e = {"date": time.strftime("%Y-%m-%dT%H:%M:%S"), "batch": batch, "model": model, "question": question,
         "documents": docs if isinstance(docs, list) else None, "raw_response": None if isinstance(docs, list) else exit,
         "error": err, "duration_s": round(time.time() - t0)}
    (SEARCHES / f"{batch}.json").write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n")
    return e


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "search":
        out = search(a[1], a[2])
        print(f"{a[1]}: {len(out['documents'] or [])} document(s), {out['duration_s']} s, error: {out['error'] or 'none'}")
        sys.exit(0)
    out = read_page(a[0], a[1], int(a[2]), a[3], int(a[4]) if len(a) > 4 else 110)
    print(out["response"] or out["error"])
