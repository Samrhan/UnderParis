"""PDF documents: Châtelet-Les Halles (public) and cartometro plan (private).

Usage: uv run python -m pipeline.adapters.documents
Output: data/raw/docs_clh/*.pdf, data/private/cartometro/*.pdf,
        data/interim/sources/documents.json (pages, extractable text).
"""
from __future__ import annotations

import json

import fitz  # PyMuPDF

from .download import INTERIM, ROOT, RobotsForbidden, meta, sha, download

CDN = "https://cdn.paris.fr/paris/2020/02/26/"
DOCS_CLH = [
    ("clh_8e95", CDN + "8e9522769196a2c12ef62cbaa29b7826.pdf", "Présentation des architectes, 18/01/2011"),
    ("clh_3e0e", CDN + "3e0e05fff58b2977137885f58dcc2f9d.pdf", ""),
    ("clh_276c", CDN + "276c81f06538fe44a6b4a3cb2e0dad75.pdf", ""),
    ("clh_38cb", CDN + "38cb9e38b3cd0e0f6e540b5a3b548474.pdf", "Rapport d'enquête publique 2010"),
    ("clh_b00e", CDN + "b00e6026168c414fa2d943f90143e906.pdf", "Conclusions de l'enquête publique"),
    ("clh_aut", "https://www.aut-idf.org/IMG/pdf/Les_Halles_Panneaux_concertation.pdf", "Panneaux de concertation 2007"),
]
CARTOMETRO = ("cartometro_paris", "https://cartometro.com/documents/CartoMetroParis.v4.15.pdf",
              "CartoMetroParis v4.15 (plan de voies détaillé)")


def analyze(path) -> dict:
    doc = fitz.open(path)
    n = doc.page_count
    car = [len(p.get_text("text").strip()) for p in doc]
    images = sum(len(p.get_images()) for p in doc)
    with_text = sum(1 for c in car if c > 50)
    md = doc.metadata or {}
    p0 = doc[0].rect
    return {
        "pages": n,
        "pages_with_text": with_text,
        "characters": sum(car),
        "text_extractable": "yes" if with_text >= 0.8 * n else ("partial" if with_text else "no"),
        "images": images,
        "format_page1_pt": [round(p0.width), round(p0.height)],
        "title_pdf": md.get("title"),
        "creator": md.get("creator"),
        "date_creation": md.get("creationDate"),
        "digit": bool(doc.is_encrypted),
    }


def main():
    res = []
    for sid, url, note in DOCS_CLH + [CARTOMETRO]:
        private = sid.startswith("cartometro")
        folder = "cartometro" if private else "docs_clh"
        display_name = url.rsplit("/", 1)[1]
        e = {"id": sid, "url": url, "note": note, "private": private}
        try:
            p = download(url, folder, display_name, private=private, delay=2)
            e.update(file=str(p.relative_to(ROOT)), sha256=sha(p), access="ok",
                     date=meta(p).get("date_download"), last_modified=meta(p).get("last_modified"),
                     size=p.stat().st_size, **analyze(p))
        except RobotsForbidden as ex:
            e.update(access="inaccessible", error=str(ex))
        except Exception as ex:  # noqa: BLE001
            e.update(access="blocked", error=str(ex))
        res.append(e)
        print(e)
    out = INTERIM / "sources" / "documents.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
