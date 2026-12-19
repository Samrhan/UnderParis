"""Table of documented interchanges (data/interim/hubs/documented_connections.yaml): no value without a source
fact, consistent fields; and, if the hub outputs exist, the links drawn from the table remain
assumed and carry their attributes."""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data/interim/hubs/documented_connections.yaml"
HUBS = ROOT / "data/interim/hubs/hubs.json"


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
def table():
    if not TABLE.exists():
        pytest.skip("table of documented interchanges missing")
    return yaml.safe_load(TABLE.read_text())["connections"]


def test_each_entry_cites_existing_facts(table):
    facts = _facts()
    ids = [d["id"] for d in table]
    assert len(ids) == len(set(ids))
    for d in table:
        assert d["facts"], d["id"]
        missing = [f for f in d["facts"] if f not in facts]
        assert not missing, (d["id"], missing)
        assert d["source_ids"], d["id"]
        assert d["state"] in ("existing", "projected", "nonexistent"), d["id"]


def test_written_values_found_in_facts(table):
    """A single written length or width must be the value of one of the cited facts; a value resulting from a disagreement
    (median) must be explained in `disagreements`."""
    facts = _facts()
    for d in table:
        vals = {float(facts[f]["value"]) for f in d["facts"] if isinstance(facts[f].get("value"), (int, float))}
        for f in d["facts"]:      # numbers written as digits in the quote (« quatre mètres » spelled out: next line)
            vals |= {float(x.replace(",", ".")) for x in re.findall(r"\d+(?:,\d+)?", str(facts[f].get("quote") or ""))}
        vals |= {4.0} if any("quatre mètres" in str(facts[f].get("quote")) for f in d["facts"]) else set()
        for key in ("written_length_m", "written_width_m"):
            v = d.get(key)
            if v is None:
                continue
            assert float(v) in vals or d.get("disagreements"), (d["id"], key, v)
        eq = d.get("length_equipment_m")
        if eq:
            assert eq["min"] <= eq["value"] <= eq["max"], d["id"]
            assert float(eq["value"]) in vals or d.get("disagreements"), d["id"]


def test_documented_links_remain_assumed(table):
    if not HUBS.exists():
        pytest.skip("hub outputs missing")
    hubs = json.loads(HUBS.read_text())["hubs"]
    lz = [l for p in hubs for l in p.get("assumed_links", []) if l.get("doc_id")]
    if not lz:
        pytest.skip("outputs produced before the table")
    by_id = {d["id"]: d for d in table}
    for l in lz:
        assert l["existence"] == "assumed"
        assert l["evidence"].startswith("assumed path;")
        d = by_id[l["doc_id"]]
        assert l["written_length_m"] == d.get("written_length_m")
        assert l["written_width_m"] == d.get("written_width_m")
        assert "assumed:" in l["doc_part"]
        assert d["state"] != "nonexistent" and d.get("draw", True)
