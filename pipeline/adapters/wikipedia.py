"""French/English Wikipedia articles of the stations and lines (/wiki/ pages, CC BY-SA).

Wikipedia's robots.txt forbids /w/ and /api/ to robots: we read only the /wiki/ pages (DECISIONS D-005).
Cache: data/raw/wikipedia/<langue>/<titre>.html (+ .sha256), never modified.
Then detection of candidate sentences (depth, altitude, levels, dimensions)
in data/interim/wikipedia/candidates.parquet. The candidates are NOT facts:
they are reread by the Depth Hunters.
"""
from __future__ import annotations

import hashlib
import html
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/wikipedia"
UA = {"User-Agent": "underparis-v0 (local mapping project; read only)"}

LINES_FR = ([f"Ligne {n} du métro de Paris" for n in list(range(1, 15)) + ["3 bis", "7 bis"]]
             + [f"Ligne {c} du RER d'Île-de-France" for c in "ABCDE"])
LINES_IN = ([f"Paris Métro Line {n}" for n in list(range(1, 15)) + ["3bis", "7bis"]]
             + [f"RER {c}" for c in "ABCDE"])

RATIONALE = re.compile(
    r"(profond|sous le niveau|sous la (chauss|surface|voirie|rue|place|seine)|au-dessous|en dessous|"
    r"niveau du sol|niveau de la mer|\bNGF\b|altitude|m[èe]tres? sous|\bdeep|depth|below (ground|street|"
    r"the surface|sea)|above sea|underground level|metres? below|meters? below|"
    r"\d+[,.]?\d*\s?(m|mètres|metres|meters)\b[^.]{0,40}(sous|below|profond|de haut|de large|de long|high|wide|long))",
    re.I)



def _name(title: str) -> str:
    return re.sub(r"[/\\:]", "_", title)


def _text_html(h: str) -> str:
    """HTML of an article -> plain text (article body only, without footnote markers)."""
    k = h.find('id="mw-content-text"')
    h = h[k:] if k >= 0 else h
    k = h.find('<div class="printfooter"')
    h = h[:k] if k >= 0 else h
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r'<sup[^>]*class="[^"]*reference[^"]*".*?</sup>', "", h, flags=re.S)
    h = re.sub(r"</(p|li|h[1-6]|tr|div|table|dd|dt|caption)>|<br\s*/?>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h).replace(" ", " ").replace(" ", " ")
    return re.sub(r"[ \t]+", " ", h)


def load(language: str, titles: list[str], session: requests.Session) -> dict[str, str]:
    """Pages /wiki/<titre> (path allowed by robots.txt; /w/ and /api/ are not), 1 request / 2 s."""
    out = {}
    for k, t in enumerate(titles):
        f = RAW / language / f"{_name(t)}.html"
        if not f.exists():
            url = f"https://{language}.wikipedia.org/wiki/" + quote(t.replace(" ", "_"), safe="")
            r = None
            for trial in range(4):
                r = session.get(url, headers=UA, timeout=60)
                if r.status_code in (429, 503):
                    time.sleep(60 * (trial + 1))
                    continue
                break
            time.sleep(2)
            if r is None or r.status_code != 200:
                print("failure", language, t, None if r is None else r.status_code, file=sys.stderr, flush=True)
                continue
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(r.content)
            f.with_suffix(".html.sha256").write_text(hashlib.sha256(r.content).hexdigest())
            if k % 50 == 0:
                print(language, k, "/", len(titles), flush=True)
        out[t] = _text_html(f.read_text(errors="replace"))
    return out


def sentences(t: str):
    for para in t.split("\n"):
        for ph in re.split(r"(?<=[.;!?])\s+(?=[A-ZÉÀÈL0-9])", para):
            if RATIONALE.search(ph) and re.search(r"\d", ph):
                yield ph.strip()


def main():
    st = pd.read_parquet(ROOT / "data/interim/wikidata/stations.parquet")
    st = st[st.in_footprint & (st.metro | st.rer)]
    s = requests.Session()
    targets = ([("fr", t, None, None, "line") for t in LINES_FR]
              + [("en", t, None, None, "line") for t in LINES_IN])
    for r in st.itertuples():
        for lg, t in (("fr", r.frwiki), ("en", r.enwiki)):
            if isinstance(t, str) and t:
                targets.append((lg, t, r.qid, r.lines, "station"))
    texts = {lg: load(lg, sorted({c[1] for c in targets if c[0] == lg}), s) for lg in ("fr", "en")}
    lines, missing = [], 0
    for lg, title, qid, ln, nature in targets:
        w = texts[lg].get(title)
        if w is None:
            missing += 1
            continue
        for ph in sentences(w):
            lines.append({"language": lg, "title": title, "qid": qid, "lines": ln, "nature": nature,
                           "url": f"https://{lg}.wikipedia.org/wiki/{title.replace(' ', '_')}",
                           "sentence": ph[:700]})
    out = ROOT / "data/interim/wikipedia"
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(lines).to_parquet(out / "candidates.parquet")
    print("pages", len(targets), "manquantes", missing, "phrases candidates", len(lines))


if __name__ == "__main__":
    main()
