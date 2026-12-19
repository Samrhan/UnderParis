"""Assembly of the canonical model: concatenates the parts of data/interim/parts/ into data/canonical/."""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import yaml

from pipeline import schema

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "data/interim/parts"
CANON = ROOT / "data/canonical"


def _concat(prefix, geo=False):
    fs = sorted(PARTS.glob(f"{prefix}_*.parquet"))
    dfs = [gpd.read_parquet(f) if geo else pd.read_parquet(f) for f in fs]
    dfs = [d for d in dfs if len(d)]
    if not dfs:
        return pd.DataFrame()
    return pd.concat(dfs, ignore_index=True)


def assemble():
    CANON.mkdir(parents=True, exist_ok=True)
    f = _concat("features", geo=True)
    f = gpd.GeoDataFrame(f, geometry="geometry", crs=schema.EPSG)
    assert f.id.is_unique, f.id[f.id.duplicated()].head().tolist()
    for c in schema.FEATURES_COLS:
        if c not in f:
            f[c] = None
    f["assumed"] = f.assumed.fillna(False).astype(bool)
    f["elevated"] = f.elevated.fillna(False).astype(bool)
    other = [c for c in f.columns if c not in schema.FEATURES_COLS]
    f[schema.FEATURES_COLS + other].to_parquet(CANON / "features.parquet")
    z = _concat("z")
    z[schema.Z_COLS].to_parquet(CANON / "z_values.parquet")
    n = _concat("nodes"); e = _concat("edges")
    for c in schema.NODE_COLS:
        if c not in n:
            n[c] = None
    for c in schema.EDGE_COLS:
        if c not in e:
            e[c] = None
    n[schema.NODE_COLS + [c for c in n.columns if c not in schema.NODE_COLS]].to_parquet(CANON / "topology_nodes.parquet")
    e[schema.EDGE_COLS + [c for c in e.columns if c not in schema.EDGE_COLS]].to_parquet(CANON / "topology_edges.parquet")
    # sources, facts, constraints
    src = yaml.safe_load((ROOT / "SOURCES.yaml").read_text()).get("sources") or []
    pd.DataFrame([{k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else (None if v is None else str(v)))
                   for k, v in s.items()} for s in src]).to_parquet(CANON / "sources.parquet")
    # Facts: document readers, Documentalist, Depth Hunters (side facts and anchors), catacombs.
    # The Verifier's verdict is carried by each fact; a fact in disagreement does not enter the model.
    verdicts = {}
    for fv in sorted((ROOT / "reports/verification").glob("*.json")):
        for r in json.loads(fv.read_text()):
            if isinstance(r, dict) and r.get("id"):        # a summary row (sample, rate) is not a verdict
                verdicts[r["id"]] = r.get("verdict")
    files = (sorted((ROOT / "data/interim/facts").glob("*.jsonl"))
                + sorted((ROOT / "data/interim/documentalist").glob("*_faits.jsonl"))
                + sorted((ROOT / "data/interim/depth-hunter").glob("*.jsonl"))
                + sorted((ROOT / "data/interim/catacombs").glob("facts.jsonl")))      # public route (Cartographer)
    facts, seen, rejected = [], set(), 0
    for fjson in files:
        for line in fjson.read_text().splitlines():
            if not line.strip():
                continue
            d = json.loads(line)
            if d.get("id") in seen:
                continue
            seen.add(d.get("id"))
            v = verdicts.get(d.get("id"), "non_check")
            if v == "disagreement":
                rejected += 1
                continue
            d["verification"] = v
            d["batch"] = fjson.stem
            facts.append({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in d.items()})
    print(f"facts: {len(facts)} kept, {rejected} discarded (Verifier's disagreement)")
    fa = pd.DataFrame(facts)
    for c in fa.columns:
        if fa[c].dtype == object:
            fa[c] = fa[c].map(lambda x: None if x is None or (isinstance(x, float) and x != x) else str(x)).astype("string")
    fa.to_parquet(CANON / "facts.parquet")
    fc = ROOT / "data/interim/constraints.parquet"
    (pd.read_parquet(fc) if fc.exists() else pd.DataFrame(
        columns=["id", "type", "entities", "value", "unit", "sigma", "method", "source_id", "fact_id", "note"])
     ).to_parquet(CANON / "constraints.parquet")
    print(f"canonical: {len(f)} objects, {len(z)} altitudes, {len(n)} nodes, {len(e)} edges, {len(src)} sources, {len(fa)} facts")
    print(f.groupby(["layer", "type"]).size().to_string())


if __name__ == "__main__":
    assemble()
