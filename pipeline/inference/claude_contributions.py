"""Second reading, by the Claude API, of contributed documents already read by Antigravity (D-031, second reader).

Usage:
  uv run python -m pipeline.inference.claude_contributions estimer          # estimated cost, document by document (no paid call)
  uv run python -m pipeline.inference.claude_contributions essai <id>       # a single document, live (paid, a few cents)
  uv run python -m pipeline.inference.claude_contributions soumettre [--ceiling 40]   # sends the batch (Message Batches, -50 %)
  uv run python -m pipeline.inference.claude_contributions etat             # progress of the submitted batch
  uv run python -m pipeline.inference.claude_contributions recuperer        # fetches the responses and rewrites the batch of facts

The document is sent to the API as it is (native PDF: text and image of each page), reduced to the useful pages
when it is long: all pages if it has 60 at most, otherwise the pages selected by keywords and the pages with
drawings (60 at most). A web page is sent as text. Only documents registered with a public source address
are sent (D-031.1); nothing from data/private/. The response is constrained by a JSON schema. Each quote
is searched for in the text of the page; nothing enters the model without the Verifier (D-031.3).

Credentials: the user's (`ant auth login` or ANTHROPIC_API_KEY); the ANTHROPIC_AUTH_TOKEN variable
is ignored for these calls (on this machine, it holds a token for another service).
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import time
from pathlib import Path

import fitz  # pymupdf

from pipeline.inference import agy_contributions as agy_

ROOT = agy_.ROOT
OUTPUT = ROOT / "data/interim/document-reader/apports_claude"          # hors Git
BATCH = ROOT / "data/interim/document-reader/apports_claude.jsonl"
STATE = OUTPUT / "batch.json"
MODEL = "claude-opus-5-5"
EFFORT = "high"          # exhaustive extraction: reading depth matters more than cost
MAX_TOKENS = 32_000
MAX_PAGES = 60
MAX_CAR_HTML = 150_000
# "Batch" price (Message Batches, half the rate) of Opus 5.5, in dollars per million tokens.
PRICE_ENTRANCE, PRICE_EXIT = 2.0, 10.0
TOKENS_PAGE_PDF = 2_300        # page image + text, order of magnitude for the offline estimate
ESTIMATED_OUTPUT = 9_000         # reasoning + facts, per document

CONSIGNE = agy_.QUESTION.replace(
    "The folder contains texte.txt (text extracted from the document, split by « === page N === ») and possibly\n"
    "page images (pN.jpg = page N). ", "") + """

Rules:
- "more than X" is a bound: put the value X and "borne": "minimum"; "less than X": "maximum"; otherwise null.
- A numbered lift "floor" is not an absolute level. A question or opinion from a participant in a public
  consultation is not a fact. A structure described as a project but opened since is "existant" (say so in the note).
- A measurement scaled off a drawing is not an elevation: do not record it as a value.
- Elevation in an old datum (RATP elevation, "cote du métro", Bourdaloue…): never converted to NGF; name the datum in
  the note. An altitude is NGF only if the document writes it.
- "page" is the page number given at the start of each page in the list provided (not the order in the extract).
- "citation": the exact words of the document, 12 words at most; for a value read on a figure, "dans": "image" and
  the quote is the label or elevation as written on the figure.
Return {"faits": [...]}; an empty list if the document has nothing useful."""

_NUM = {"anyOf": [{"type": "number"}, {"type": "null"}]}
_STR = {"anyOf": [{"type": "string"}, {"type": "null"}]}
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["facts"],
    "properties": {"facts": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["station", "line", "object", "type", "quantity", "value", "unit", "bound", "page", "inside",
                     "quote", "state", "confidence", "note"],
        "properties": {
            "station": _STR, "line": _STR, "object": {"type": "string"},
            "type": {"type": "string", "enum": ["depth", "cote_ngf", "elevation", "height_difference", "length", "width",
                                                "height", "floor_level", "link", "order_vertical", "layout"]},
            "quantity": {"type": "string"}, "value": _NUM, "unit": _STR,
            "bound": {"anyOf": [{"type": "string", "enum": ["minimum", "maximum"]}, {"type": "null"}]},
            "page": {"type": "integer"}, "inside": {"type": "string", "enum": ["text", "image"]},
            "quote": {"type": "string"}, "state": {"type": "string", "enum": ["existing", "project", "history"]},
            "confidence": {"type": "number"}, "note": _STR}}}}}


def _client():
    import anthropic
    for v in ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL"):
        os.environ.pop(v, None)    # variables of this shell meant for another service; the `ant` login is used
    return anthropic.Anthropic()


def documents() -> list[dict]:
    """Documents already read by Antigravity (reading returned, even empty), excluding image-only ones."""
    out = []
    for f in sorted(agy_.OUTPUT.glob("*/reading.json")):
        r = json.loads(f.read_text())
        if r.get("facts") is None:
            continue
        p = agy_.CONTRIBUTIONS / r["file"]
        if not p.exists() or p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            continue
        out.append({**{k: r.get(k) for k in ("id", "file", "title", "url", "interest", "size")},
                    "pages_agy": r.get("pages_text") or [], "n_faits_agy": len(r["facts"]), "path": p})
    return out


def _pages_pdf(doc: dict, pdf) -> list[int]:
    n = pdf.page_count
    if n <= MAX_PAGES:
        return list(range(1, n + 1))
    texts = [pdf[i].get_text() for i in range(n)]
    drawing = [i + 1 for i, t in enumerate(texts) if agy_.DRAWING.search(t)]
    words = sorted(range(1, n + 1), key=lambda i: -len(agy_.WORDS.findall(texts[i - 1])))
    choice = list(dict.fromkeys([p for p in doc["pages_agy"] if 1 <= p <= n] + drawing[:20] + words))
    return sorted(choice[:MAX_PAGES])


def content(doc: dict) -> tuple[list[dict], dict]:
    """Content blocks of the message and information (pages sent, estimated tokens)."""
    p = doc["path"]
    head = f"Document: « {doc['title']} ». {doc.get('interest') or ''}\nOriginal public address: {doc.get('url')}\n"
    if agy_._is_pdf(p):
        src = fitz.open(p)
        pages = _pages_pdf(doc, src)
        if len(pages) == src.page_count:
            data = p.read_bytes()
        else:
            ext = fitz.open()
            for q in pages:
                ext.insert_pdf(src, from_page=q - 1, to_page=q - 1)
            data = ext.tobytes(garbage=3, deflate=True)
        note = ("This PDF is an extract: its pages, in order, are pages " + ", ".join(map(str, pages)) +
                " of the document; always give the page number of the document.") if len(pages) < src.page_count else \
            "The PDF is complete; the pages are numbered from 1."
        blocks = [{"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                                  "data": base64.standard_b64encode(data).decode()}},
                 {"type": "text", "text": head + note + "\n\n" + CONSIGNE}]
        return blocks, {"nature": "pdf", "pages": pages, "pages_total": src.page_count, "octets": len(data),
                       "tokens": len(pages) * TOKENS_PAGE_PDF}
    pages = agy_.pages_text(p)
    text = "".join(f"=== page {i} ===\n{t}\n" for i, t in enumerate(pages, 1))[:MAX_CAR_HTML]
    blocks = [{"type": "text", "text": head + "Text extracted from the web page, split by « === page N === »:\n\n" +
              text + "\n\n" + CONSIGNE}]
    return blocks, {"nature": "text", "pages": list(range(1, len(pages) + 1)), "pages_total": len(pages),
                   "octets": len(text), "tokens": len(text) // 3 + 2_000}


def query(doc: dict) -> tuple[dict, dict]:
    blocks, info = content(doc)
    return {"model": MODEL, "max_tokens": MAX_TOKENS, "output_config": {"effort": EFFORT, "format": {
        "type": "json_schema", "schema": SCHEMA}}, "messages": [{"role": "user", "content": blocks}]}, info


def estimate(count: bool = False) -> list[dict]:
    lines, client = [], (_client() if count else None)
    for d in documents():
        params, info = query(d)
        jet = info["tokens"]
        if client is not None:
            jet = client.messages.count_tokens(model=MODEL, messages=params["messages"],
                                               output_config=params["output_config"]).input_tokens
        cost = jet / 1e6 * PRICE_ENTRANCE + ESTIMATED_OUTPUT / 1e6 * PRICE_EXIT
        lines.append({"id": d["id"], "nature": info["nature"], "pages": len(info["pages"]),
                       "pages_total": info["pages_total"], "mo": round(info["octets"] / 1e6, 1),
                       "tokens": jet, "cost": round(cost, 3), "n_faits_agy": d["n_faits_agy"]})
    return lines


def _write_response(doc_id: str, info: dict, message) -> dict:
    d = OUTPUT / doc_id
    d.mkdir(parents=True, exist_ok=True)
    text = next((b.text for b in message.content if b.type == "text"), "")
    try:
        facts = json.loads(text)["facts"]
    except (json.JSONDecodeError, KeyError, TypeError):
        facts = None
    u = message.usage
    r = {"id": doc_id, "model": MODEL, "stop_reason": message.stop_reason, "pages_envoyees": info.get("pages"),
         "jetons_entree": u.input_tokens, "jetons_sortie": u.output_tokens, "facts": facts,
         "raw_response": text if facts is None else None}
    (d / "reading.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    return r


def trial(doc_id: str) -> dict:
    doc = next(d for d in documents() if d["id"] == doc_id)
    params, info = query(doc)
    client = _client()
    with client.messages.stream(**params) as s:
        m = s.get_final_message()
    r = _write_response(doc_id, info, m)
    r["cout_tarif_direct"] = round(m.usage.input_tokens / 1e6 * 2 * PRICE_ENTRANCE + m.usage.output_tokens / 1e6 * 2 * PRICE_EXIT, 3)
    return r


def submit(ceiling: float) -> dict:
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request
    already = {p.parent.name for p in OUTPUT.glob("*/reading.json")}
    docs = [d for d in documents() if d["id"] not in already]
    east = {e["id"]: e for e in estimate()}
    total, reqs, infos = 0.0, [], {}
    for d in sorted(docs, key=lambda d: east[d["id"]]["cost"]):
        if total + east[d["id"]]["cost"] > ceiling:
            continue
        params, info = query(d)
        total += east[d["id"]]["cost"]
        cid = re.sub(r"[^A-Za-z0-9_-]", "_", d["id"])[:64]
        reqs.append(Request(custom_id=cid, params=MessageCreateParamsNonStreaming(**params)))
        infos[cid] = {"id": d["id"], "pages": info["pages"]}
    batch = _client().messages.batches.create(requests=reqs)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"batch": batch.id, "cree": time.strftime("%Y-%m-%d %H:%M"), "estime": round(total, 2),
                                "documents": infos}, ensure_ascii=False, indent=1))
    return {"batch": batch.id, "requetes": len(reqs), "estime_dollars": round(total, 2),
            "laisses": len(docs) - len(reqs)}


def state() -> dict:
    e = json.loads(STATE.read_text())
    b = _client().messages.batches.retrieve(e["batch"])
    return {"batch": b.id, "status": b.processing_status, **b.request_counts.to_dict()}


def retrieve() -> dict:
    e = json.loads(STATE.read_text())
    client = _client()
    n, ent, sor, errors = 0, 0, 0, []
    for res in client.messages.batches.results(e["batch"]):
        info = e["documents"].get(res.custom_id, {"id": res.custom_id, "pages": None})
        if res.result.type != "succeeded":
            errors.append((info["id"], res.result.type))
            continue
        r = _write_response(info["id"], info, res.result.message)
        n, ent, sor = n + 1, ent + r["jetons_entree"], sor + r["jetons_sortie"]
    cost = ent / 1e6 * PRICE_ENTRANCE + sor / 1e6 * PRICE_EXIT
    return {"read": n, "errors": errors, "jetons_entree": ent, "jetons_sortie": sor,
            "cout_dollars": round(cost, 2), "facts": batch()}


def batch() -> int:
    """Batch of candidate facts; quote searched for in the text of the stated page, then in the whole document."""
    names = agy_._stations()
    by_id = {d["id"]: d for d in documents()}
    lines, k = [], 0
    for f in sorted(OUTPUT.glob("*/reading.json")):
        r = json.loads(f.read_text())
        doc = by_id.get(r["id"])
        if doc is None or not r.get("facts"):
            continue
        pages = agy_.pages_text(doc["path"])
        all = agy_._norm(" ".join(pages))
        for fa in r["facts"]:
            k += 1
            cit, pg = str(fa.get("quote") or ""), fa.get("page")
            in_page = bool(cit) and isinstance(pg, int) and 1 <= pg <= len(pages) and agy_._norm(cit) in agy_._norm(pages[pg - 1])
            in_doc = bool(cit) and agy_._norm(cit) in all
            lines.append({
                "id": f"cl_ap_{k:04d}", "source_id": r["id"], "source_url": doc.get("url"),
                "file": f"data/raw/apport_utilisateur/{doc['file']}", "page": pg,
                "station": fa.get("station"), "station_id": names.get(agy_._norm(fa.get("station") or "")),
                "line": fa.get("line"), "measured_object": fa.get("object"), "type": fa.get("type"),
                "quantity": fa.get("quantity"), "value": fa.get("value"), "unit": fa.get("unit"),
                "bound": fa.get("bound"), "state": fa.get("state"), "quote": cit, "inside": fa.get("inside"),
                "verified_quote": in_page, "quote_in_document": in_doc,
                "quote_check": "text_extract_pymupdf" if agy_._is_pdf(doc["path"]) else "text_extract_html",
                "confidence_reader": fa.get("confidence"), "note": fa.get("note"),
                "reader": f"Claude API ({MODEL}, lot), D-031, second lecteur",
                "status": "to_verify" if (in_doc or fa.get("inside") == "image") else "to_reread"})
    BATCH.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines))
    return len(lines)


def main(a: list[str]) -> None:
    if not a or a[0] == "estimate":
        e = estimate(count="--count" in a)
        for x in sorted(e, key=lambda x: -x["cost"]):
            print(f"{x['cost']:6.2f} $  {x['nature']:5} {x['pages']:3}/{x['pages_total']:<4} p.  {x['mo']:5} Mo  "
                  f"agy {x['n_faits_agy']:3} faits  {x['id'][:60]}")
        print(f"{len(e)} documents, {sum(x['tokens'] for x in e):,} estimated input tokens, "
              f"{sum(x['cost'] for x in e):.2f} $ estimated (batch rate)")
    elif a[0] == "trial":
        r = trial(a[1])
        print(json.dumps({k: v for k, v in r.items() if k != "facts"}, ensure_ascii=False), "faits :",
              None if r["facts"] is None else len(r["facts"]))
    elif a[0] == "submit":
        pl = float(a[a.index("--ceiling") + 1]) if "--ceiling" in a else 40.0
        print(submit(pl))
    elif a[0] == "state":
        print(state())
    elif a[0] == "retrieve":
        print(retrieve())
    elif a[0] == "batch":
        print(batch(), "faits ->", BATCH.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])


KEPT = ROOT / "data/interim/document-reader/apports_claude_retenus.jsonl"
VERDICTS = ROOT / "reports/verification/apports_claude.json"


def kept() -> dict:
    """Facts of the second reader that are kept: only the new ones (not duplicates of an Antigravity fact), with the
    Verifier's corrections applied and disagreements removed. All the new ones were checked one by one."""
    all = json.load(VERDICTS.open())
    ver = {v["id"]: v for v in all if isinstance(v, dict) and "verdict" in v}
    syn = next(v["synthese"] for v in all if isinstance(v, dict) and "synthese" in v)
    duplicate = {c["id"]: c.get("duplicate_of") for c in syn["ranking"]}
    out, tally = [], {"duplicate": 0, "disagreement": 0, "non_check": 0}
    for f in (json.loads(x) for x in BATCH.open()):
        if duplicate.get(f["id"]):
            tally["duplicate"] += 1
            continue
        v = ver.get(f["id"])
        if v is None:
            tally["non_check"] += 1
            continue
        if v["verdict"] == "disagreement":
            tally["disagreement"] += 1
            continue
        g = {**f, **(v.get("correction") or {})}
        g["verification"] = f"Verifier: {v['verdict']} ({v['rationale'][:200]})"
        g["status"] = "verified"
        out.append(g)
    KEPT.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
    return {"kept": len(out), **tally}


if __name__ == "__main__" and sys.argv[1:2] == ["kept"]:
    print(kept(), "->", KEPT.relative_to(ROOT))
