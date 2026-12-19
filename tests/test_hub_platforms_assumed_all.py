"""A hub whose platforms are all assumed (D-029) remains exported, with the same level scale and the same quality
as if it had no platform; its assumed platforms are not fixed points. Finding of the coordinator (2026-12-14):
rambuteau, riquet and hopital_bicetre had disappeared from the export when their stations received assumed platforms.
The real data are used (skipped without them); the comparison is with the same hub built without its assumed platforms."""
from collections import defaultdict
from pathlib import Path

import pytest

from pipeline.export import hub_interiors as pi

ROOT = Path(__file__).resolve().parents[1]
HUBS = ("rambuteau", "riquet", "hopital_bicetre")


@pytest.fixture(scope="module")
def common():
    if not (pi.OSM / "hubs_objects.parquet").exists() or not (ROOT / "data/canonical/features.parquet").exists():
        pytest.skip("data missing")
    emp, o, canon, anc, st_all, _ = pi.common_load()
    sup = (canon["type"] == "platform") & canon.source_id.astype(str).eq("regle:quai_type_suppose")
    if not sup.any():
        pytest.skip("no assumed platform in the outputs (chain not rerun yet)")
    return emp, o, canon, canon[~sup], anc, st_all


def _scale(m):
    return {st: (round(e.ground, 2), sorted((L, round(p["z"], 2)) for L, p in e.all.items()))
            for st, e in sorted(m.scales.items())}


@pytest.mark.parametrize("hub", HUBS)
def test_all_assumed_platforms_treated_as_no_platform(common, hub):
    emp, o, canon, canon_without, anc, st_all = common
    r = next(x for x in emp.itertuples() if x.hub == hub)
    m, platforms, *_ , feats, zrows, nodes, edges, iv, notes = pi.build_hub(r, o, canon, anc, st_all, defaultdict(list))
    m0, quais0, *_ = pi.build_hub(r, o, canon_without, anc, st_all, defaultdict(list))
    sids = pi._list(r.station_ids)
    assert ((canon.station.isin(sids)) & (canon["type"] == "platform")
            & canon.source_id.astype(str).eq("regle:quai_type_suppose")).any(), "the hub must have assumed platforms"
    assert m.existence["exported"] and m.existence == m0.existence
    assert _scale(m) == _scale(m0)
    assert m.quality["quality"] == m0.quality["quality"]
    # the assumed platforms are not fixed points; the hub knows it has some (labels of the checks)
    assert all("suppose:quai" not in q for e in m.scales.values() for p in e.all.values() for q in p.get("platforms", []))
    assert m.assumed_platforms
