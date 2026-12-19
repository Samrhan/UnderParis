"""Porte de Clichy: hub described by OSM (complete), with an isolated « Tribunal de Paris » component (levels -1 and -4).
Written (Travaux review 2015): the access corridor to the TGI shaft passes under the line 13 loop; a 19 m branch was
treated by ground freezing. The documented link connects the bottom of the Tribunal component (level -4) to level -4 of the line 14
station; path and level assumed; it must pass UNDER the M13 tracks with the guard, otherwise it is refused.
7,78 m escalator (1976) of line 13: annotated in the table, not redrawn."""
import json
from pathlib import Path

import geopandas as gpd
import networkx as nx
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CORRESP = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"
NODES = ROOT / "data/interim/parts/nodes_hubs.parquet"
EDGES = ROOT / "data/interim/parts/edges_hubs.parquet"
HUB = "porte_de_clichy"
TGI = "pcy_couloir_tgi"


def test_table():
    d = {x["id"]: x for x in yaml.safe_load(CORRESP.read_text())["connections"]}
    e = d[TGI]
    assert e["hub"] == HUB and e["passage"] == {"at_below_of": "M13"}
    # relaxed after the first trial (stated in the report): OSM already draws the corridor under the loop; only a 6,4 m
    # connection is missing; the 19 m branch (section at an unwritten place) remains cited, not imposed as a length bound
    assert "19 m" in e["note"] and "mcl_eq_082" in e["facts"] and not e.get("length_equipment_m")
    assert e["from"]["osm"].startswith("osm:node:") and e["to"]["osm"].startswith("osm:node:")
    b = d["pcy_escalier_balzac"]
    assert b["draw"] is False and b["written_height_differences_m"][0]["value"] == pytest.approx(7.78)


def test_passage_underneath():
    from pipeline.export import hub_interiors as P
    assert P.passage_admitted([("v", "M13", -4.4)], {"at_below_of": "M13"})
    assert not P.passage_admitted([("v", "M13", -2.0)], {"at_below_of": "M13"})
    assert not P.passage_admitted([("v", "M13", 5.0)], {"at_below_of": "M13"})
    assert P.passage_admitted([("v", "M14", 5.0)], {"at_below_of": "M13"})


@pytest.fixture(scope="module")
def hub():
    return [x for x in json.loads(HUBS.read_text())["hubs"] if x["id"] == HUB][0]


def test_tribunal_connected(hub):
    cd = {x["id"]: x for x in hub["documented_connections"]}
    e = cd[TGI]
    if not e["trace"]:      # refused by the guards: never forced, reason stated
        assert any("couperait" in n or "passerait" in n for n in e["notes"]), e["notes"]
        return
    assert e["trace"]["length_corridor_m"] > 0
    n = pd.read_parquet(NODES)
    ed = pd.read_parquet(EDGES)
    n = n[n.id.str.startswith(f"poles:{HUB}:")]
    ed = ed[ed.u.isin(n.id)]
    g = nx.Graph()
    g.add_edges_from(zip(ed.u, ed.v))
    assert nx.has_path(g, f"poles:{HUB}:osm:node:8330829304", f"poles:{HUB}:centre:way:411300323"), "Tribunal linked to the RER C"
    # `isolated_components` describes OSM before repair: the component remains listed there; the exported graph links it
    assert hub["quality_detail"]["components"] <= 2
