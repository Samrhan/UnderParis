"""The hub report ranks each hub by quality: every quality the export can produce must have a rank there.

Defect seen on 2026-12-14: the « reconstitué d'après des textes » quality (Place d'Italie) made the writing of the
report fail (KeyError) after the hub export, so the command exited with an error.
"""
from pipeline.export import hub_interiors as pi


def test_each_quality_has_a_rank_in_the_report():
    for q in ("complete", "access_links_only", "fragments", pi.QUALITY_RECONSTRUCTED):
        assert q in pi.ORDER_QUALITIES, q


def test_distinct_ranks():
    assert len(set(pi.ORDER_QUALITIES.values())) == len(pi.ORDER_QUALITIES)
