"""Wikidata, official channel allowed to robots: Special:EntityData/<QID>.json.

The robots.txt of www.wikidata.org forbids /w/ and /wiki/Special: but explicitly
allows « /wiki/Special:EntityData/*. ». The list of QIDs comes from
data/interim/wikidata/stations.parquet (discovered via QLever, see wikidata.py).
This module downloads the full entity of each station (statements, qualifiers,
references) and checks P4511 / P2044 against the table.

Usage: uv run python -m pipeline.adapters.wikidata_entities
Outputs: data/raw/wikidata_entites/<QID>.json; data/interim/wikidata/check_entities.csv
"""
from __future__ import annotations

import json

import geopandas as gpd
import pandas as pd

from .download import INTERIM, download

URL = "https://www.wikidata.org/wiki/Special:EntityData/{}.json"


def quantities(ent: dict, prop: str) -> list[float]:
    res = []
    for d in ent.get("claims", {}).get(prop, []):
        if d.get("rank") == "deprecated":
            continue
        v = d.get("mainsnak", {}).get("datavalue", {}).get("value", {})
        if "amount" in v:
            res.append(float(v["amount"]))
    return sorted(res)


def main():
    st = gpd.read_parquet(INTERIM / "wikidata" / "stations.parquet")
    lines = []
    for i, q in enumerate(st["qid"]):
        try:
            p = download(URL.format(q), "wikidata_entites", f"{q}.json", delay=1.0, timeout=60)
        except Exception as e:  # noqa: BLE001
            lines.append({"qid": q, "error": str(e)[:200]})
            continue
        ent = next(iter(json.loads(p.read_text())["entities"].values()))
        lines.append({
            "qid": q, "served_id": ent.get("id"), "modified": ent.get("modified"),
            "p4511": "|".join(f"{x:g}" for x in quantities(ent, "P4511")),
            "p2044": "|".join(f"{x:g}" for x in quantities(ent, "P2044")),
            "num_properties": len(ent.get("claims", {})),
        })
        if i % 100 == 0:
            print(i, q, flush=True)
    df = pd.DataFrame(lines)
    df.to_csv(INTERIM / "wikidata" / "check_entities.csv", index=False)
    print(len(df), "entities;", int(df.get("error", pd.Series(dtype=object)).notna().sum()), "errors")


if __name__ == "__main__":
    main()
