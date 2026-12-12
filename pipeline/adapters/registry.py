"""Builds data/interim/sources/registre.yaml from what is actually on disk.

Usage: uv run python -m pipeline.adapters.registry
Downloads nothing: reads data/raw, data/private, data/interim/sources/*.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

from .download import INTERIM, PRIVATE, ROOT, RAW, meta, sha

ROBOTS_ODS = ("Portal robots.txt: « User-agent: * / Disallow: /api/ » and "
              "« Disallow: /explore/dataset/*/download »; export not downloaded. "
              "Metadata read from the allowed HTML page; sha256 and file refer to this page, not to the data.")
LAYER_ODS = {
    "idfm": "reference", "sncf": "rer",
    "plub_carriere": "quarries", "plub_gypse": "quarries", "troncon_voie": "roads", "track": "roads",
    "zonage-pluvial": "sewers", "zones-de-caves-inondees-1910": "sewers", "plub_pprizone": "risks",
    "plan-de-voirie-acces-pietons-metro-et-parkings": "pedestrian",
    "plan-de-voirie-points-de-nivellement-reperes": "terrain", "plan-de-voirie-points-de-nivellement-etiquettes": "terrain",
    "plan-de-voirie-repere-de-nivellement": "terrain",
}


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def manifest(folder: Path, rationale: str) -> tuple[str | None, int, str | None]:
    """Hash of a batch of pages: SHA-256 of the sorted list « empreinte  nom »."""
    files = sorted(f for f in folder.glob(rationale) if not f.name.endswith((".sha256", ".meta.json")))
    if not files:
        return None, 0, None
    lines = "".join(f"{sha(f)}  {f.name}\n" for f in files)
    date = max((meta(f).get("date_download") or "") for f in files)[:10]
    return hashlib.sha256(lines.encode()).hexdigest(), len(files), date


def entrance(**k) -> dict:
    order = ["id", "title", "url", "format", "license", "republishable", "date", "sha256", "access", "file", "layer", "note"]
    return {c: k.get(c) for c in order}


def ods() -> list[dict]:
    res = []
    for f in sorted((INTERIM / "sources" / "ods_meta").glob("*/*.json")):
        m = json.loads(f.read_text())
        portal, dataset = m["portal"], m["dataset"]
        page = RAW / f"{portal}_ods" / f"{dataset}.information.html"
        nb = m.get("num_records")
        fields = ", ".join(c["display_name"] for c in m.get("fields", []))
        note = ROBOTS_ODS + (f" {nb} records announced." if nb else "") + (f" Champs : {fields}." if fields else "")
        res.append(entrance(
            id=f"{portal}_{dataset}", title=m.get("title"), url=m["url_export_forbidden_by_robots"],
            format="GeoJSON/CSV/Parquet (export Opendatasoft)", license=m.get("license"), republishable="yes",
            date=(m.get("modified") or "")[:10], sha256=sha(page) if page.exists() else None, access="inaccessible",
            file=rel(page) if page.exists() else None,
            layer=LAYER_ODS.get(dataset, LAYER_ODS.get(portal, "roads")), note=note))
    return res


def batch(sid: str, display_name: str, title: str, url: str, license: str, republishable: str, layer: str, note: str,
        interim: str, fmt: str = "paginated GeoJSON", private: bool = False) -> dict:
    folder = (PRIVATE if private else RAW) / sid
    h, n, date = manifest(folder, f"{display_name}.*.geojson")
    return entrance(id=f"{sid}_{display_name}".lower(), title=title, url=url, format=fmt, license=license, republishable=republishable,
                  date=date, sha256=h, access="ok" if n else "blocked", file=rel(folder) + f"/{display_name}.*.geojson",
                  layer=layer, note=f"{note} {n} raw page(s); sha256 = hash of the page manifest "
                                      f"(each page has its .sha256). Table: {interim}.")


def misc() -> list[dict]:
    res = []
    apur = "https://carto2.apur.org/apur/rest/services/OPENDATA/"
    od = "ODbL 1.0 (Apur)"
    res += [
        batch("apur", "STATION_TRANSPORT", "Apur: public transport stations (schematic)", apur + "STATION_TRANSPORT/MapServer/0", od, "yes", "metro",
            "1131 station×mode points (MET 319, RER 238, TRA 201, TRM 253…). No altitude.", "data/interim/apur/stations.parquet"),
        batch("apur", "LIGNE_TRANSPORT", "Apur: public transport lines (schematic)", apur + "LIGNE_TRANSPORT/MapServer/0", od, "yes", "metro",
            "606 sections, year of opening (n_annee). No altitude.", "data/interim/apur/lines.parquet"),
        batch("apur", "VOIE_FERREE", "Apur: railway track axes (surface, 2013)", apur + "VOIE_FERREE/MapServer/0", od, "yes", "rer",
            "34 934 track axes in the open air or covered (b_visi), SNCF/RATP domain; nothing in deep tunnel. Filtered on the footprint.", "data/interim/apur/railway_tracks.parquet"),
        batch("apur", "TRONCON_VOIE_PARIS", "Apur: street sections of Paris (street centreline network)", apur + "TRONCON_VOIE_PARIS/MapServer/0", od, "yes", "roads",
            "25 013 sections, inner Paris; c_niveau (0, -1, 1), pavement widths.", "data/interim/roads/spans.parquet"),
        batch("apur", "TYPE_RESEAU_EAU", "Apur: dominant sewerage network type by commune", apur + "TYPE_RESEAU_EAU/MapServer/0", od, "yes", "sewers",
            "145 commune polygons (combined / separate). No sewer layout.", "data/interim/apur/type_network_water.parquet"),
        batch("apur", "PONCTUEL_INFRA_TRANSPORTS", "Apur: point features of transport infrastructure", apur + "EQUIPEMENT_PONCTUEL/MapServer/11", od, "yes", "reference",
            "321 points (stations, depots, park-and-ride…). Filtered on the footprint.", "data/interim/apur/infra_transports.parquet"),
        batch("gpu_plu_paris", "prescription_surf_carri", "GPU, PLU of Paris: zones of former underground quarries",
            "https://data.geopf.fr/wfs/ows?TYPENAMES=wfs_du:prescription_surf&CQL_FILTER=partition='DU_75056' AND libelle ILIKE '%carri%'",
            "Licence Ouverte (IGN, record of the API Carto GPU service on data.gouv.fr, read on 2026-12-12: « Les données servies par l'API urbanisme sont en licence ouverte »); source attribution required; the same dataset is under ODbL on opendata.paris.fr (plub_carriere)",
            "yes", "quarries", "23 multipolygons, 30.2 km² (28.7 % of Paris). PLU 75056_PLU_20260616. 2D footprints, no elevation.", "data/interim/quarries/zones.parquet"),
        batch("gpu_plu_paris", "prescription_surf_gypse", "GPU, PLU of Paris: zones of antéludien gypsum pockets",
            "https://data.geopf.fr/wfs/ows?TYPENAMES=wfs_du:prescription_surf&CQL_FILTER=partition='DU_75056' AND libelle ILIKE '%gypse%'",
            "Licence Ouverte (IGN, record of the API Carto GPU service on data.gouv.fr, read on 2026-12-12: « Les données servies par l'API urbanisme sont en licence ouverte »); source attribution required; the same dataset is under ODbL on opendata.paris.fr (plub_gypse)",
            "yes", "quarries", "11 multipolygons, 21.0 km² (19.9 % of Paris). 2D footprints, no elevation.", "data/interim/quarries/zones.parquet"),
        batch("ign_bdtopo", "troncon_de_voie_ferree", "IGN BD TOPO v3 (2026-09-15): railway track sections within the footprint",
            "https://data.geopf.fr/wfs/ows?TYPENAMES=BDTOPO_V3:troncon_de_voie_ferree&BBOX=48.74,2.17,48.96,2.57",
            "Licence Ouverte Etalab 2.0 (IGN)", "yes", "rer",
            "New source (not on the list). 6076 sections; field position_par_rapport_au_sol (-4 to 2); Z present but = -1000 "
            "(unknown) on 2075 underground vertices. No underground metro.", "data/interim/ign/railway_tracks.parquet"),
    ]
    # Wikidata
    dq = RAW / "wikidata_qlever"
    h, n, date = manifest(dq, "*.json")
    res.append(entrance(id="wikidata_qlever", title="Wikidata via QLever: Paris metro stations and RER stations (12 SPARQL queries)",
                      url="https://qlever.dev/api/wikidata", format="SPARQL results JSON", license="CC0 1.0 (Wikidata)", republishable="yes",
                      date=date, sha256=h, access="ok" if n else "blocked", file=rel(dq) + "/*.json", layer="metro",
                      note="Independent public mirror (Wikidata dumps of 2026-11-23, continuously updated) used because "
                           "query.wikidata.org/sparql is forbidden to robots. sha256 = hash of the manifest. "
                           "Table: data/interim/wikidata/stations.parquet (636 rows, 631 stations)."))
    de = RAW / "wikidata_entites"
    h, n, date = manifest(de, "Q*.json")
    res.append(entrance(id="wikidata_entites", title="Official Wikidata: full entity of each station (Special:EntityData)",
                      url="https://www.wikidata.org/wiki/Special:EntityData/<QID>.json", format="JSON (one entity per file)",
                      license="CC0 1.0 (Wikidata)", republishable="yes", date=date, sha256=h, access="ok" if n else "blocked",
                      file=rel(de) + "/Q*.json", layer="metro",
                      note=f"{n} entities; path explicitly allowed by robots.txt (« Allow: /wiki/Special:EntityData/*. »). "
                           "Complete statements, qualifiers and references. sha256 = hash of the manifest. "
                           "Check: data/interim/wikidata/controle_entites.csv."))
    res.append(entrance(id="wikidata_sparql_officiel", title="Wikidata Query Service (point SPARQL officiel)",
                      url="https://query.wikidata.org/sparql", format="SPARQL", license="CC0 1.0", republishable="yes", date="2026-12-12",
                      access="inaccessible", layer="metro", note="robots.txt: « User-agent: * / Disallow: /sparql ». Not queried."))
    # GTFS IDFM
    res.append(entrance(id="idfm_gtfs", title="IDFM: GTFS scheduled service (stops, pathways, shapes, StopPlaceEntrance entrances)",
                      url="https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip", format="GTFS zip (171 Mo)", license="Licence Mobilité",
                      republishable="yes", date="2026-12-11", access="inaccessible", layer="reference",
                      note="Host eu.ftp.opendatasoft.com: robots.txt « Disallow: / ». An archived copy exists on the access point "
                           "national (transport.data.gouv.fr, resource 80921, files pathways.txt, shapes.txt, stops.txt, "
                           "object_codes_extension.txt); its download was refused by the session's permission system "
                           "(considered a workaround). For the user to decide."))
    # data.gouv
    dg = RAW / "datagouv_assainissement"
    h, n, date = manifest(dg, "*.json")
    res.append(entrance(id="datagouv_cheminement_assainissement", title="Cheminement d'assainissement (Ville de Paris, 2013-2014)",
                      url="https://www.data.gouv.fr/fr/datasets/cheminement-d-assainissement-prs/", format="CSV/JSON/XLS/SHP (announced)",
                      license="ODbL (prs record); not specified (ods record)", republishable="yes", date="2014-07-11", sha256=h,
                      access="inaccessible", file=rel(dg) + "/*.json", layer="sewers",
                      note="Three orphan records on data.gouv.fr (metadata only, kept). The resources point to "
                           "opendata.paris.fr/explore/dataset/cheminement_d_assainissement/download (forbidden by robots.txt) and the dataset "
                           "no longer exists at the source: HTML page 404, absent from the sitemap, links marked unavailable (404) by data.gouv.fr. "
                           "Unusable. sha256 = hash of the manifest of the 3 JSON records."))
    # documents
    for d in json.loads((INTERIM / "sources" / "documents.json").read_text()):
        private = d["private"]
        txt = f"{d.get('pages')} page(s), extractable text: {d.get('text_extractable')} ({d.get('characters')} characters, " \
              f"{d.get('pages_with_text')} pages with text, {d.get('images')} images)."
        if private:
            res.append(entrance(id=d["id"], title=d["note"], url=d["url"], format="PDF vectoriel (1 page, 4238×3328 pt)",
                              license="All rights reserved (F. Jarrier); free personal viewing, distribution forbidden without permission",
                              republishable="no", date=(d.get("date") or "")[:10], sha256=d.get("sha256"), access=d["access"],
                              file=d.get("file"), layer="metro",
                              note="robots.txt: « Allow: / ». Current version v4.15 (PDF dated 2026-12-03), v4.14 is no longer online. "
                                   "Use: private reading of topology only; do not copy any layout; any derivative is not republishable. " + txt))
        else:
            res.append(entrance(id=d["id"], title=d["note"] or d.get("title_pdf") or "Document Châtelet-Les Halles", url=d["url"], format="PDF",
                              license="Not specified (public document of Ville de Paris / STIF)", republishable="no",
                              date=(d.get("date") or "")[:10], sha256=d.get("sha256"), access=d["access"], file=d.get("file"),
                              layer="documents", note=txt + f" PDF title: {d.get('title_pdf') or '—'}; created {str(d.get('date_creation'))[2:10]}."))
    # atlas IGC, albertguillaumes, BRGM
    idx = PRIVATE / "atlas_igc_index" / "data.js"
    res.append(entrance(id="atlas_igc_index", title="Index des 458 planches de l'Atlas IGC (catacombes-carte.vercel.app)",
                      url="https://catacombes-carte.vercel.app/data.js", format="JavaScript (JSON array: n, year, footprint, URL)",
                      license="Unknown (GitHub repository Rayandri/catacombes-atlas, licence not verified)", republishable="no",
                      date=(meta(idx).get("date_download") or "")[:10], sha256=sha(idx), access="ok", file=rel(idx), layer="quarries",
                      note="robots.txt: « Allow: / ». 458 sheets at 1/1000 (years 1955-2023), WGS84 footprint of each sheet, "
                           "58 « Grand Réseau Sud » sheets. Index only: the PDFs remain on capgeo.sig.paris.fr."))
    res.append(entrance(id="atlas_igc_planches", title="Atlas des anciennes carrières (IGC), 458 PDF sheets at 1/1000",
                      url="https://capgeo.sig.paris.fr/PdfEtImages/AtlasAnciennesCarrieres/<n>/<n>_<année>.pdf", format="PDF raster/vector per sheet",
                      license="Ville de Paris / IGC; « Reproduction interdite » notice on the sheets", republishable="no", date="2026-12-12",
                      access="blocked", layer="quarries",
                      note="No download. robots.txt of capgeo.sig.paris.fr answers HTTP 500 (3 attempts on 2026-12-12): host considered "
                           "closed to robots (RFC 9309). Diagnosis: server error on /robots.txt, not an explicit ban; to be retried. "
                           "The sheets carry elevations (ceiling height, levels below the ground)."))
    res.append(entrance(id="albertguillaumes_stations", title="Stations and transfers (station axonometric views, A. Guillaumes)",
                      url="http://stations.albertguillaumes.cat/", format="PNG (axonometric views, not to scale), a few glTF, index js/dades.js",
                      license="No licence displayed (© Albert Guillaumes Marcer, 2022)", republishable="no", date="2026-12-12", access="partial",
                      layer="pedestrian",
                      note="Read only, nothing is kept. 336 Paris stations indexed, including « Châtelet / Châtelet - Les Halles / "
                           "Les Halles » (paris/chatelet_les_halles.png). Invalid HTTPS on the subdomain (certificate for www only); "
                           "accessible over HTTP or via https://www.albertguillaumes.cat/estacions. No robots.txt (404)."))
    res.append(entrance(id="brgm_siges_tertiaire", title="BRGM: 3D geological model of the Tertiary of the Paris Basin (SIGES Seine-Normandie)",
                      url="https://www.siges.fr/fr/mon-territoire/seine-normandie/modele-tridimensionnel-du-tertiaire-du-bassin-parisien-log-geo",
                      format="250 m grid, 16 units; map viewer (mapid=287) and « log géo-hydrogéologique » tool",
                      license="Not specified on the page (BRGM legal notice)", republishable="no", date="2018", access="partial", layer="geology",
                      note="sigessn.brgm.fr redirects to www.siges.fr (robots.txt only forbids /node/add/ and /search/). Page read; model "
                           "version 2010, page updated 2018. No direct download link for the grid: online viewing "
                           "only, grid cell by grid cell. Optional in V0."))
    return res


def main():
    registry = ods() + misc()
    out = INTERIM / "sources" / "registre.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    header = ("# Source registry (Source Scout). Generated by pipeline/adapters/registre.py: do not edit by hand.\n"
              "# access: ok | partial | inaccessible | blocked. Unknown or unverified licence => republishable: no.\n")
    out.write_text(header + yaml.safe_dump(registry, allow_unicode=True, sort_keys=False, width=140))
    from collections import Counter
    print(len(registry), "sources ;", dict(Counter(e["access"] for e in registry)))


if __name__ == "__main__":
    main()
