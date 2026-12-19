"""Pigalle (lines 2 and 12). Written: line 12 passes under line 2, almost at a right angle (dla_eq_005, dla_eq_006,
m2_057; designs of 1905-1906: dla_eq_002, dla_eq_004). No written height; escalator of the M12 platforms
only announced in 1911 (design): not drawn. Order added to the known orders, checked against the fixed points."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUB = "pigalle"


def test_written_order():
    from pipeline.export import hub_interiors as P
    assert any(o["hub"] == HUB and o["below"] == "M12" and o["above"] == "M2" and "dla_eq_005" in o["source"]
               for o in P.KNOWN_ORDERS)


def test_order_check_in_the_record():
    """The check of the order against the fixed points is exported (respected or contradicted: never imposed)."""
    p = [x for x in json.loads((ROOT / "data/interim/hubs/hubs.json").read_text())["hubs"] if x["id"] == HUB][0]
    o = [x for x in p["known_orders"] if "M12 below M2" in x["detail"]]
    assert len(o) == 1 and o[0]["decision"] in ("order_ok", "order_inverse")
