"""Wikidata: Paris metro stations and Île-de-France RER stations.

Access: the official SPARQL endpoint (query.wikidata.org/sparql) is forbidden to robots
by its robots.txt (« Disallow: /sparql »): it is NOT used. The queries
go through QLever (https://qlever.dev/api/wikidata, University of Freiburg), an independent
public SPARQL service loaded from the Wikidata dumps (CC0), without robots.txt.
Consequence: the data is as old as the last dump loaded by QLever (a few
days), recorded in the registry.

Usage: uv run python -m pipeline.adapters.wikidata
Outputs: data/raw/wikidata_qlever/*.json (raw SPARQL results)
         data/interim/wikidata/stations.parquet (GeoParquet EPSG:2154)
"""
from __future__ import annotations

import json
import re

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

from .download import INTERIM, download

QLEVER = "https://qlever.dev/api/wikidata"
SID = "wikidata_qlever"
PREFIXES = """
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
"""
# Q50716 = Paris metro; Q216125 = Île-de-France RER
SET = """
{ SELECT DISTINCT ?s WHERE {
    VALUES ?net { wd:Q50716 wd:Q216125 }
    { ?s wdt:P16 ?net } UNION { ?s wdt:P81 ?l . ?l wdt:P16 ?net } UNION { ?s wdt:P81 ?l . ?l wdt:P361 ?net }
    ?s wdt:P625 ?c .
} }
"""
QUERIES = {
    "base": "SELECT ?s ?c ?lfr ?len WHERE { %s ?s wdt:P625 ?c . OPTIONAL { ?s rdfs:label ?lfr FILTER(LANG(?lfr)='fr') } OPTIONAL { ?s rdfs:label ?len FILTER(LANG(?len)='en') } }",
    "nature": "SELECT ?s ?t ?tl WHERE { %s ?s wdt:P31 ?t . OPTIONAL { ?t rdfs:label ?tl FILTER(LANG(?tl)='fr') } }",
    "reseaux": "SELECT ?s ?net WHERE { %s ?s wdt:P16 ?net }",
    "lines": "SELECT ?s ?l ?ll ?lnet WHERE { %s ?s wdt:P81 ?l . OPTIONAL { ?l rdfs:label ?ll FILTER(LANG(?ll)='fr') } OPTIONAL { ?l wdt:P16 ?lnet } }",
    "depth": "SELECT ?s ?v ?u ?partl ?rang WHERE { %s ?s p:P4511 ?st . ?st psv:P4511 ?n . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit ?u . ?st wikibase:rank ?rang . OPTIONAL { ?st pq:P518 ?part . ?part rdfs:label ?partl FILTER(LANG(?partl)='fr') } }",
    "altitude": "SELECT ?s ?v ?u ?partl ?rang WHERE { %s ?s p:P2044 ?st . ?st psv:P2044 ?n . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit ?u . ?st wikibase:rank ?rang . OPTIONAL { ?st pq:P518 ?part . ?part rdfs:label ?partl FILTER(LANG(?partl)='fr') } }",
    "ouverture": "SELECT ?s ?d WHERE { %s ?s wdt:P1619 ?d }",
    "frwiki": "SELECT ?s ?titre WHERE { %s ?a schema:about ?s ; schema:isPartOf <https://fr.wikipedia.org/> ; schema:name ?titre }",
    "enwiki": "SELECT ?s ?titre WHERE { %s ?a schema:about ?s ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?titre }",
    # external identifiers: P296 (station code), P722 (UIC), P3104 (Gares & Connexions),
    # P402 (OSM relation), P11693 (OSM node), P954 (IBNR). There is no Wikidata
    # property for IDFM identifiers (P10424, suggested, is an unrelated identifier:
    # the query asks for it and gets nothing back).
    "identifiers": "SELECT ?s ?p ?v WHERE { %s VALUES ?p { wdt:P10424 wdt:P296 wdt:P722 wdt:P3104 wdt:P402 wdt:P11693 wdt:P10689 wdt:P954 wdt:P238 } ?s ?p ?v }",
    "proprietes_id": "SELECT ?p ?pl (COUNT(DISTINCT ?s) AS ?n) WHERE { %s ?s ?pd ?v . ?p wikibase:directClaim ?pd ; wikibase:propertyType wikibase:ExternalId . OPTIONAL { ?p rdfs:label ?pl FILTER(LANG(?pl)='fr') } } GROUP BY ?p ?pl ORDER BY DESC(?n)",
    "floor_levels": "SELECT ?s ?p ?pl ?v WHERE { %s VALUES ?p { wd:P1101 wd:P1103 wd:P5595 wd:P1301 wd:P2046 wd:P2043 wd:P2048 wd:P2049 wd:P5606 } ?p wikibase:directClaim ?pd . ?s ?pd ?v . OPTIONAL { ?p rdfs:label ?pl FILTER(LANG(?pl)='fr') } }",
}


def query(display_name: str) -> pd.DataFrame:
    q = PREFIXES + (QUERIES[display_name] % SET)
    p = download(QLEVER, SID, f"{display_name}.json", params={"query": q},
                    headers={"Accept": "application/sparql-results+json"}, delay=2)
    d = json.loads(p.read_text())
    cols = d["head"]["vars"]
    lines = [{c: b.get(c, {}).get("value") for c in cols} for b in d["results"]["bindings"]]
    return pd.DataFrame(lines, columns=cols)


def qid(uri):
    return uri.rsplit("/", 1)[1] if isinstance(uri, str) else None


def agg(df: pd.DataFrame, col: str, display_name: str) -> pd.Series:
    if df.empty:
        return pd.Series(dtype="object", name=display_name)
    return df.dropna(subset=[col]).groupby("qid")[col].agg(lambda s: "|".join(sorted(set(map(str, s))))).rename(display_name)


def main():
    t = {n: query(n) for n in QUERIES}
    for df in t.values():
        if "s" in df.columns:
            df["qid"] = df["s"].map(qid)
    base = t["base"]
    xy = base["c"].str.extract(r"(?i)point\(([-\d.eE]+) ([-\d.eE]+)\)").astype(float)
    base["lon"], base["lat"] = xy[0], xy[1]
    st = base.groupby("qid").agg(caption_fr=("lfr", "first"), caption_in=("len", "first"),
                                 lon=("lon", "first"), lat=("lat", "first"), num_coord=("c", "nunique"))
    nat = t["nature"]
    nat["tq"] = nat["t"].map(qid)
    st = st.join(agg(nat, "tl", "nature")).join(agg(nat, "tq", "nature_qid"))
    res = t["reseaux"]
    res["net"] = res["net"].map(qid)
    st = st.join(agg(res, "net", "networks_p16"))
    ln = t["lines"]
    ln["lq"] = ln["l"].map(qid)
    ln["lnet"] = ln["lnet"].map(qid)
    st = st.join(agg(ln, "ll", "lines")).join(agg(ln, "lq", "lines_qid")).join(agg(ln, "lnet", "networks_lines"))
    for display_name, prop in (("depth", "p4511"), ("altitude", "p2044")):
        df = t[display_name].copy()
        df["v"] = pd.to_numeric(df["v"], errors="coerce")
        df["unit"] = df["u"].map(qid)  # Q11573 = metre
        df = df[~df["rank"].fillna("").str.endswith("DeprecatedRank")]
        g = df.groupby("qid")
        st = st.join(g["v"].median().rename(f"{prop}_m"))
        st = st.join(g["v"].agg(lambda s: "|".join(f"{x:g}" for x in sorted(set(s)))).rename(f"{prop}_values"))
        st = st.join(g["unit"].agg(lambda s: "|".join(sorted(set(s)))).rename(f"{prop}_unit"))
        st = st.join(agg(df, "partl", f"{prop}_part"))
    ouv = t["ouverture"]
    ouv["d"] = ouv["d"].str.slice(0, 10)
    st = st.join(ouv.groupby("qid")["d"].min().rename("date_opening"))
    st = st.join(t["frwiki"].groupby("qid")["title"].first().rename("frwiki"))
    st = st.join(t["enwiki"].groupby("qid")["title"].first().rename("enwiki"))
    ids = t["identifiers"]
    ids["prop"] = ids["p"].map(qid).str.lower()
    for prop, df in ids.groupby("prop"):
        st = st.join(agg(df, "v", prop))
    lvl = t["floor_levels"]
    if not lvl.empty:
        lvl["prop"] = lvl["p"].map(qid).str.lower()
        for prop, df in lvl.groupby("prop"):
            st = st.join(agg(df, "v", prop))
    # inferred network: direct P16 or network of the lines served
    all = (st["networks_p16"].fillna("") + "|" + st["networks_lines"].fillna(""))
    st["metro"] = all.str.contains("Q50716")
    st["rer"] = all.str.contains("Q216125")
    # a station: nature containing « station » or « gare » (excludes lines, depots, abstract projects)
    st["is_station"] = st["nature"].fillna("").str.contains(r"station|gare|pôle|arrêt|halte", case=False, regex=True)
    st = st.reset_index()
    g = gpd.GeoDataFrame(st, geometry=[Point(x, y) for x, y in zip(st["lon"], st["lat"])], crs=4326).to_crs(2154)
    lonmin, latmin, lonmax, latmax = 2.17, 48.74, 2.57, 48.96
    g["in_footprint"] = st["lon"].between(lonmin, lonmax) & st["lat"].between(latmin, latmax)
    g["source_id"] = SID
    out = INTERIM / "wikidata" / "stations.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.to_parquet(out)
    t["proprietes_id"].to_csv(INTERIM / "wikidata" / "properties_identifiers.csv", index=False)
    print(f"{len(g)} items; stations: {int(g.is_station.sum())}; metro: {int((g.metro & g.is_station).sum())}; "
          f"RER: {int((g.rer & g.is_station).sum())}; in footprint: {int((g.in_footprint & g.is_station).sum())}")
    for c in ("p4511_m", "p2044_m", "date_opening", "frwiki", "enwiki", "lines"):
        print(f"  {c}: {int(g.loc[g.is_station, c].notna().sum())}")
    print(t["proprietes_id"].head(25).to_string())
    return g


if __name__ == "__main__":
    main()
