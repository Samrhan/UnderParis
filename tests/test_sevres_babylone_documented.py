"""Sèvres - Babylone (lines 10 and 12). Written (Wikipedia fr and de, without reference): line 10 passes under line 12.
No written height; no OSM interior exported (D-019): nothing is invented, the order is only recorded."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUB = "sevres_babylone"


def test_written_order():
    from pipeline.export import hub_interiors as P
    assert any(o["hub"] == HUB and o["below"] == "M10" and o["above"] == "M12" for o in P.KNOWN_ORDERS)


def test_nothing_invented():
    from pipeline.export import hub_interiors as P
    assert not P.reconstitution_texts(HUB)
    assert not [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == HUB]
