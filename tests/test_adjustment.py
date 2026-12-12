import numpy as np
from pipeline.inference.adjustment import System, variances


def test_anchored_chain_with_max_slope():
    # 11 nodes 100 m apart; anchors at the ends (0 and -30): gradient 30 per thousand.
    n = 11
    s = System(n)
    i = np.arange(n - 1)
    s.value([0, n - 1], [0.0, -30.0], 0.5)
    s.difference(i, i + 1, 0.0, 0.015 * 100)
    z, info = s.solve()
    assert abs(z[5] + 15) < 0.5
    # ceiling: node 5 must pass below -25 (river)
    s.max_z([5], -25.0)
    s.slope_max(i, i + 1, 100.0, 0.040)
    z, info = s.solve()
    assert z[5] <= -25 + 0.01
    assert np.abs(np.diff(z)).max() <= 4.0 + 0.01
    assert info['status'].startswith('solved')
    var = variances(info["N_libre"])
    assert var[0] < var[3]  # the uncertainty grows with distance from the anchor
