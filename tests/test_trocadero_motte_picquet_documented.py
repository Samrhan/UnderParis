"""Trocadéro (lines 6 and 9) and La Motte-Picquet - Grenelle (lines 6, 8, 10): no value to apply.
Trocadéro: M9 under M6 « au sud de la station » (dlc_eq_023: crossing, not the stations); 1975 escalators
without height difference: nothing added, the generic link remains. La Motte-Picquet: no OSM interior exported (D-019), stacked
platforms written without height: nothing is invented. Two hubs without a value in the same short file."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _hubs():
    return {x["id"]: x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"]}


def test_trocadero_unchanged():
    from pipeline.export import hub_interiors as P
    p = _hubs()["trocadero"]
    assert p["assumed_links"] and not p["documented_connections"] and not p["documented_halls"]
    assert not [o for o in P.KNOWN_ORDERS if o["hub"] == "trocadero"]


def test_motte_picquet_nothing_invented():
    from pipeline.export import hub_interiors as P
    assert not P.reconstitution_texts("la_motte_picquet_grenelle")
    assert "la_motte_picquet_grenelle" not in _hubs()
