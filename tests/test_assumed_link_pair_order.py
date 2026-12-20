"""Assumed links between two components of a hub (repair_connections): choice of the node pair.

An OSM node split into several levels gives several nodes at the same plan position. At equal plan distance the pair
with the smallest height difference is tried first (least invented stair), and the choice no longer depends on the
order of a Python set (hash seed). Case met at Porte de Clichy, M13 - M14: the same node at 7 m and at 32 m, both
7,23 m in plan from the M13 support at 24 m."""
import json
from pathlib import Path

import numpy as np

from pipeline.export import hub_interiors as pi

HUBS = Path(__file__).resolve().parents[1] / "data/interim/hubs/hubs.json"


def _first(d2, za, zb):
    ia, ib = np.unravel_index(int(pi.pair_order(d2, za, zb)[0]), d2.shape)
    return ia, ib


def test_closest_pair_first():
    d2 = np.array([[25.0, 4.0], [9.0, 16.0]])
    assert _first(d2, [0.0, 0.0], [0.0, 0.0]) == (0, 1)


def test_tie_broken_by_height_difference_whatever_the_order():
    # rows: the same plan position at 7 m and at 32 m; column: support at 24 m
    d2 = np.array([[52.27], [52.27], [232.0]])
    za, zb = [7.0, 32.0, 31.7], [24.0]
    assert _first(d2, za, zb) == (1, 0)
    # same nodes listed the other way round: the same node is chosen
    assert _first(d2[[1, 0, 2]], [za[1], za[0], za[2]], zb) == (0, 0)


def test_distance_still_comes_before_height_difference():
    d2 = np.array([[100.0], [100.01]])
    assert _first(d2, [50.0, 24.0], [24.0]) == (0, 0)


def test_full_tie_in_index_order():
    d2 = np.array([[4.0, 4.0]])
    assert list(pi.pair_order(d2, [0.0], [1.0, -1.0])) == [0, 1]


def test_porte_de_clichy_m13_m14_takes_the_smallest_height_difference():
    hub = next(h for h in json.loads(HUBS.read_text())["hubs"] if h["id"] == "porte_de_clichy")
    links = [x for x in hub["assumed_links"] if {*x["lines_a"], *x["lines_b"]} == {"M13", "M14"}]
    assert len(links) == 1
    assert links[0]["height_difference_m"] < 10.0, links[0]
