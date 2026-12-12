"""Opendatasoft portals (IDFM, SNCF, Ville de Paris).

Finding of 2026-12-12: the robots.txt of these three portals contains, for all
robots, « Disallow: /api/ » and « Disallow: /explore/dataset/*/download ». Data
exports are therefore forbidden to automated downloads. Still
allowed: sitemap.xml and the HTML pages /explore/dataset/<id>/information/, which
embed the dataset metadata (licence, fields, number of records, date).

This module:
- `export()` attempts the API export; it raises RobotsInterdit as long as robots.txt
  forbids it (no override in the code);
- `qualifier()` reads the allowed HTML page and extracts the metadata from it.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from .download import INTERIM, robots, download

PORTALS = {
    "idfm": "https://data.iledefrance-mobilites.fr",
    "sncf": "https://ressources.data.sncf.com",
    "paris": "https://opendata.paris.fr",
}


def export(portal: str, dataset: str, fmt: str = "geojson") -> Path:
    """Full export through the Explore v2.1 API (no key). Subject to robots.txt."""
    url = f"{PORTALS[portal]}/api/explore/v2.1/catalog/datasets/{dataset}/exports/{fmt}"
    return download(url, f"{portal}_ods", f"{dataset}.{fmt}")


def plan_of_site(portal: str) -> list[str]:
    """Identifiers of all datasets of the portal, from sitemap.xml."""
    p = download(PORTALS[portal] + "/sitemap.xml", f"{portal}_ods", "_sitemap.xml")
    return sorted(set(re.findall(r"/explore/(?:dataset|assets)/([^/<]+)/", p.read_text(errors="replace"))))


def qualifier(portal: str, dataset: str) -> dict:
    """Metadata of a dataset, read from the « information » HTML page (allowed)."""
    url = f"{PORTALS[portal]}/explore/dataset/{dataset}/information/"
    p = download(url, f"{portal}_ods", f"{dataset}.information.html", delay=1.5)
    text = p.read_text(errors="replace")
    m = re.search(r'ctx-dataset-schema="([^"]*)"', text)
    if not m:
        return _qualifier_jsonld(portal, dataset, url, text)
    raw = html.unescape(m.group(1)).replace("\\{", "{").replace("\\}", "}")
    d = json.loads(raw)
    metas = d.get("metas", {})
    desc = re.sub(r"<[^>]+>", " ", metas.get("description") or "")
    res = {
        "portal": portal,
        "dataset": d.get("datasetid", dataset),
        "title": metas.get("title"),
        "license": metas.get("license"),
        "modified": metas.get("modified"),
        "data_processed": metas.get("data_processed"),
        "num_records": metas.get("records_count"),
        "publisher": metas.get("publisher"),
        "themes": metas.get("theme"),
        "keywords": metas.get("keyword"),
        "territory": metas.get("territory"),
        "geometries": metas.get("geographic_reference") or d.get("features"),
        "fields": [
            {"display_name": f.get("name"), "caption": f.get("label"), "type": f.get("type"),
             "description": f.get("description")}
            for f in d.get("fields", [])
        ],
        "attached_parts": [a.get("title") or a.get("id") for a in d.get("attachments", [])],
        "description": re.sub(r"\s+", " ", html.unescape(desc)).strip()[:1500],
        "url_page": url,
        "url_export_forbidden_by_robots": f"{PORTALS[portal]}/api/explore/v2.1/catalog/datasets/{dataset}/exports/geojson",
    }
    return _write(portal, dataset, res)


def _write(portal: str, dataset: str, res: dict) -> dict:
    ok, diag = robots(res["url_export_forbidden_by_robots"])
    res["export_api_robots"] = diag
    exit = INTERIM / "sources" / "ods_meta" / portal
    exit.mkdir(parents=True, exist_ok=True)
    (exit / f"{dataset}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def _qualifier_jsonld(portal: str, dataset: str, url: str, text: str) -> dict:
    """Portals without an embedded schema (opendata.paris.fr): schema.org metadata."""
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', text, flags=re.S)
    if not m:
        return {"portal": portal, "dataset": dataset, "error": "metadata missing from the page", "url_page": url}
    d = json.loads(m.group(1))
    desc = re.sub(r"<[^>]+>", " ", html.unescape(d.get("description") or ""))
    creator = d.get("creator")
    res = {
        "portal": portal, "dataset": dataset, "title": d.get("name"), "license": d.get("license"),
        "modified": d.get("dateModified"), "data_processed": None, "num_records": None,
        "publisher": creator.get("name") if isinstance(creator, dict) else creator,
        "themes": None, "keywords": d.get("keywords"), "territory": d.get("spatialCoverage"),
        "geometries": None, "fields": [], "attached_parts": [],
        "description": re.sub(r"\s+", " ", desc).strip()[:1500], "url_page": url,
        "url_export_forbidden_by_robots": f"{PORTALS[portal]}/api/explore/v2.1/catalog/datasets/{dataset}/exports/geojson",
    }
    return _write(portal, dataset, res)


# Datasets useful to the project, identified through sitemap.xml (2026-12-12)
DATASETS = {
    "idfm": ["stops", "zones-d-arrets", "zones-de-correspondance", "arrets-lignes", "referentiel-arret-tc-idf",
             "relations", "access", "relations-acces", "accessibilite-en-gare", "etat-des-ascenseurs",
             "emplacement-des-gares-idf", "emplacement-des-gares-idf-data-generalisee", "traces-du-reseau-ferre-idf",
             "traces-des-lignes-de-transport-en-commun-idfm", "referentiel-des-lignes",
             "ecarts-arrets-referentiel-et-openstreetmap", "arrets-transporteur", "schema_gares-gf"],
    "sncf": ["fichier-de-formes-des-voies-du-reseau-ferre-national", "caracteristique-des-voies-et-declivite",
             "formes-des-lignes-du-rfn", "gares-de-voyageurs", "liste-des-gares", "equipements-accessibilite-en-gare",
             "accessibilite_gares", "etat-fonctionnement-elevatique-gare", "vitesse-maximale-nominale-sur-ligne",
             "lignes-par-type", "particularite-dexploitation-des-voies"],
    "paris": ["plub_carriere", "plub_gypse", "troncon_voie", "track", "plan-de-voirie-acces-pietons-metro-et-parkings",
              "plan-de-voirie-points-de-nivellement-reperes", "plan-de-voirie-points-de-nivellement-etiquettes",
              "plan-de-voirie-repere-de-nivellement", "plan-de-voirie-rampes-de-souterrains",
              "plan-de-voirie-emprises-ferroviaires", "plan-de-voirie-voies-deau", "plan-de-voirie-chaussees",
              "zones-de-caves-inondees-1910", "zonage-pluvial", "plub_pprizone"],
}

if __name__ == "__main__":
    import sys

    portal, *datasets = sys.argv[1:]
    if datasets == ["sitemap"]:
        print("\n".join(plan_of_site(portal)))
        datasets = []
    elif not datasets:
        datasets = DATASETS[portal]
    for j in datasets:
        r = qualifier(portal, j)
        print(j, "|", r.get("title"), "|", r.get("license"), "|", r.get("num_records"), "|", r.get("modified"))
        print("   champs:", ", ".join(f"{c['display_name']}:{c['type']}" for c in r.get("fields", [])))
