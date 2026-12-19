"""Halls documented by texts (data/interim/hubs/documented_halls.yaml) and the Étoile interchanges attached
to them: written existence (name, source, date), no value without a source fact, position, footprint and level
assumed and labelled as such in the hub outputs."""
import json
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
HALLS = ROOT / "data/interim/hubs/documented_halls.yaml"
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
FEATS = ROOT / "data/interim/parts/features_hubs.parquet"
NODES = ROOT / "data/interim/parts/nodes_hubs.parquet"
HUBS = ROOT / "data/interim/hubs/hubs.json"
ETOILE = "charles_de_gaulle_etoile"


def _facts():
    out = {}
    for dos in ("data/interim/documentalist", "data/interim/document-reader"):
        for fp in sorted((ROOT / dos).glob("*.jsonl")):
            for line in fp.read_text(errors="ignore").splitlines():
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(d, dict) and d.get("id"):
                    out[d["id"]] = d
    return out


@pytest.fixture(scope="module")
def halls():
    assert HALLS.exists(), "table of documented halls missing"
    return yaml.safe_load(HALLS.read_text())["halls"]


@pytest.fixture(scope="module")
def corresp():
    return yaml.safe_load(CORRESP.read_text())["connections"]


def test_three_halls_of_etoile(halls):
    ids = {s["id"] for s in halls if s["hub"] == ETOILE}
    assert {"etoile_salle_carnot", "etoile_salle_wagram", "etoile_salle_friedland"} <= ids


def test_each_hall_cites_existing_facts(halls):
    facts = _facts()
    assert len({s["id"] for s in halls}) == len(halls)
    for s in halls:
        for key in ("facts",):
            assert s[key], s["id"]
            assert not [f for f in s[key] if f not in facts], s["id"]
        assert s["source_ids"] and s["display_name"] and s.get("dates"), s["id"]
        for block in ("position", "floor_level", "dimensions"):
            fs = (s.get(block) or {}).get("facts") or []
            assert not [f for f in fs if f not in facts], (s["id"], block)
        assert s["position"]["facts"], s["id"]          # the position comes from facts written or observed in words
        assert s["floor_level"].get("reason"), s["id"]        # assumed level: the reason is written


def test_dimensions_written_or_stated_as_assumed(halls):
    """A written dimension must be readable in the quote of a cited fact; otherwise it is stated as assumed, with its rule."""
    facts = _facts()
    for s in halls:
        d = s["dimensions"]
        if d["written"]:
            counts = set()
            for f in d["facts"]:
                counts |= {float(x.replace(",", ".")) for x in re.findall(r"\d+(?:,\d+)?", str(facts[f].get("quote")))}
            assert float(d["length_m"]) in counts and float(d["width_m"]) in counts, s["id"]
        else:
            assert d.get("rule") and "suppos" in d["rule"], s["id"]


def test_etoile_interchanges_completed(corresp, halls):
    by_id = {d["id"]: d for d in corresp}
    sid = {s["id"] for s in halls}
    for i in ("etoile_wagram_m2", "etoile_carnot_rer_proche", "etoile_carnot_rer_oppose", "etoile_friedland_rer_proche",
              "etoile_friedland_rer_oppose", "etoile_wagram_rer_oppose", "etoile_hoche_friedland", "etoile_friedland_sortie2"):
        assert i in by_id, i
        d = by_id[i]
        for tip in (d["from"], d["to"]):
            if tip.get("hall"):
                assert tip["hall"] in sid, (i, tip)
    # written height differences of the M2 -> M1/M6 escalators (RATP bulletins 1968)
    den = by_id["etoile_m2_m1_m6"].get("written_height_differences_m") or []
    assert sorted(x["value"] for x in den) == [3.2, 3.5]
    facts = _facts()
    for x in den:
        assert x["facts"] and all(f in facts and float(facts[f]["value"]) == x["value"] for f in x["facts"])


# ------------------------------------------------------------------------------------------------ hub outputs
@pytest.fixture(scope="module")
def exits():
    if not FEATS.exists():
        pytest.skip("hub outputs missing")
    f = gpd.read_parquet(FEATS)
    return f[f.id.str.startswith(f"poles:{ETOILE}:")]


def test_halls_exported_and_labelled(exits):
    s = exits[exits["type"] == "hall"]
    names = set(s.doc_id.dropna())
    assert {"etoile_salle_carnot", "etoile_salle_wagram", "etoile_salle_friedland"} <= names
    for r in s[s.doc_id.notna()].itertuples():
        assert r.assumed and r.method == "heuristic"
        assert "assumed" in r.doc_part and "position" in r.doc_part and "level" in r.doc_part
        assert "écrit" in r.doc_part and r.doc_text and r.source_id and r.fact_id
        assert r.geometry.geom_type == "Polygon" and shapely.has_z(r.geometry)


def test_written_dimensions_reused(exits):
    s = exits[exits.doc_id == "etoile_salle_carnot"].iloc[0]
    r = shapely.minimum_rotated_rectangle(s.geometry)
    c = shapely.get_coordinates(r)
    elevations = sorted({round(float(np.hypot(*(c[i + 1] - c[i]))), 0) for i in range(4)})
    assert elevations == [36.0, 68.0]


def test_hall_order_and_elevation(exits):
    """Written order along the RER platforms (Carnot, Wagram, Friedland, from west to east) and halls on the same side."""
    p = [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == ETOILE][0]
    sal = {d["id"]: d for d in p.get("documented_halls", [])}
    assert {"etoile_salle_carnot", "etoile_salle_wagram", "etoile_salle_friedland"} <= set(sal)
    a = [sal[k]["abscissa_m"] for k in ("etoile_salle_carnot", "etoile_salle_wagram", "etoile_salle_friedland")]
    assert a == sorted(a) or a == sorted(a, reverse=True)
    assert all(sal[k]["check_order"] == "respected" for k in sal)
    assert len({sal[k]["elevation_band"] for k in sal}) == 1


def test_halls_connected(exits):
    """Each placed hall is a node of the pedestrian graph, linked to at least one RER A platform or to an exit."""
    import networkx as nx
    import pandas as pd
    n = pd.read_parquet(NODES)
    e = pd.read_parquet(ROOT / "data/interim/parts/edges_hubs.parquet")
    g = nx.from_pandas_edgelist(e, "u", "v")
    sal = n[(n.type == "hall") & n.id.str.contains(":doc:salle:")]
    assert len(sal[sal.id.str.startswith(f"poles:{ETOILE}:")]) == 3
    for k in sal.id:
        assert k in g and g.degree(k) >= 1, k
