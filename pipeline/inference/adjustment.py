"""Weighted least-squares fit with inequalities (phase 4).

Unknowns: NGF altitude of each node. Each equation `a·z = b` carries a sigma
(weight 1/sigma²). The inequalities `a·z <= b` are handled by an active set:
solve, add the violated ones as strong equations, start again.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


class System:
    def __init__(self, n: int):
        self.n = n
        self._r, self._c, self._v, self._b, self._s, self._tag = [], [], [], [], [], []
        self._m = 0
        self._ir, self._ic, self._iv, self._ib, self._itag = [], [], [], [], []
        self._mi = 0

    def _add(self, idx, coef, b, sigma, tag):
        idx = np.atleast_2d(np.asarray(idx, dtype=np.int64))
        coef = np.broadcast_to(np.asarray(coef, dtype=float), idx.shape)
        k = idx.shape[0]
        rows = np.repeat(np.arange(self._m, self._m + k), idx.shape[1])
        self._r.append(rows); self._c.append(idx.ravel()); self._v.append(coef.ravel())
        self._b.append(np.broadcast_to(np.asarray(b, dtype=float), (k,)).copy())
        self._s.append(np.broadcast_to(np.asarray(sigma, dtype=float), (k,)).copy())
        self._tag += [tag] * k
        self._m += k

    def value(self, i, z, sigma, tag="anchor"):
        """z[i] = z ± sigma (vectorised)."""
        i = np.atleast_1d(i)
        self._add(i[:, None], [1.0], z, sigma, tag)

    def difference(self, i, j, d, sigma, tag="diff"):
        """z[j] - z[i] = d ± sigma (vectorised)."""
        i, j = np.atleast_1d(i), np.atleast_1d(j)
        self._add(np.stack([i, j], 1), [-1.0, 1.0], d, sigma, tag)

    def curvature(self, i, j, k, lij, ljk, sigma, tag="curvature"):
        """Slope (i,j) = slope (j,k) ± sigma (dimensionless)."""
        i, j, k = map(np.atleast_1d, (i, j, k))
        lij, ljk = np.asarray(lij, float), np.asarray(ljk, float)
        coef = np.stack([1 / lij, -1 / lij - 1 / ljk, 1 / ljk], 1)
        idx = np.stack([i, j, k], 1)
        m = idx.shape[0]
        rows = np.repeat(np.arange(self._m, self._m + m), 3)
        self._r.append(rows); self._c.append(idx.ravel()); self._v.append(coef.ravel())
        self._b.append(np.zeros(m)); self._s.append(np.broadcast_to(np.asarray(sigma, float), (m,)).copy())
        self._tag += [tag] * m
        self._m += m

    def inequality(self, idx, coef, b, tag="ineg"):
        """sum(coef*z[idx]) <= b; idx of shape (k, p)."""
        idx = np.atleast_2d(np.asarray(idx, dtype=np.int64))
        coef = np.broadcast_to(np.asarray(coef, dtype=float), idx.shape)
        k = idx.shape[0]
        self._ir.append(np.repeat(np.arange(self._mi, self._mi + k), idx.shape[1]))
        self._ic.append(idx.ravel()); self._iv.append(coef.ravel())
        self._ib.append(np.broadcast_to(np.asarray(b, dtype=float), (k,)).copy())
        self._itag += [tag] * k
        self._mi += k

    def max_z(self, i, zmax, tag="ceiling"):
        i = np.atleast_1d(i)
        self.inequality(i[:, None], [1.0], zmax, tag)

    def min_z(self, i, zmin, tag="floor"):
        i = np.atleast_1d(i)
        self.inequality(i[:, None], [-1.0], -np.asarray(zmin, float), tag)

    def slope_max(self, i, j, length, pmax, tag="slope"):
        i, j = np.atleast_1d(i), np.atleast_1d(j)
        lim = np.asarray(length, float) * pmax
        self.inequality(np.stack([i, j], 1), [-1.0, 1.0], lim, tag)
        self.inequality(np.stack([i, j], 1), [1.0, -1.0], lim, tag)

    # ------------------------------------------------------------------
    def _mat(self):
        A = sp.csr_matrix((np.concatenate(self._v), (np.concatenate(self._r), np.concatenate(self._c))),
                          shape=(self._m, self.n))
        return A, np.concatenate(self._b), np.concatenate(self._s)

    def _imat(self):
        if not self._mi:
            return sp.csr_matrix((0, self.n)), np.zeros(0)
        G = sp.csr_matrix((np.concatenate(self._iv), (np.concatenate(self._ir), np.concatenate(self._ic))),
                          shape=(self._mi, self.n))
        return G, np.concatenate(self._ib)

    def solve(self, elastic=("crossing",), penalty=50.0, tol=1e-3, departure=None, eps=1e-5, **_):
        """Quadratic program: weighted least squares under inequalities (OSQP solver).

        The inequalities whose label is in `elastic` get a slack variable s >= 0 penalised
        linearly (exact penalty: the slack stays zero as long as the constraint can be met). The others
        are hard. Returns (z, info); info['ecarts'] gives the slack of each elastic inequality.
        """
        import osqp

        A, b, s = self._mat()
        G, h = self._imat()
        w = 1.0 / s**2
        N0 = ((A.T.multiply(w)) @ A).tocsc()
        r0 = A.T @ (w * b)
        n = self.n
        if not self._mi:
            z = spla.spsolve(N0, r0)
            return z, {"N": N0, "N_libre": N0, "status": "no inequality", "violation_max": 0.0,
                       "deviations": np.zeros(0), "elastique": np.zeros(0, bool), "tags_ineg": []}
        tags = np.array(self._itag, dtype=object)
        el = np.isin(tags, list(elastic))
        me = int(el.sum())
        # variables: [z, e]; G z - E e <= h; e >= 0
        E = sp.csr_matrix((np.ones(me), (np.where(el)[0], np.arange(me))), shape=(self._mi, me))
        Ac = sp.vstack([sp.hstack([G, -E]), sp.hstack([sp.csr_matrix((me, n)), sp.identity(me)])]).tocsc()
        lo = np.concatenate([np.full(self._mi, -np.inf), np.zeros(me)])
        up = np.concatenate([h, np.full(me, np.inf)])
        P = sp.block_diag([N0, sp.csr_matrix((me, me))]).tocsc()
        q = np.concatenate([-r0, np.full(me, penalty)])
        z0 = spla.spsolve(N0, r0)
        pb = osqp.OSQP()
        pb.setup(P=sp.triu(P).tocsc(), q=q, A=Ac, l=lo, u=up, verbose=False, eps_abs=eps, eps_rel=eps,
                 max_iter=150000, polish=True, adaptive_rho=True)
        if departure is not None and len(departure[0]) == n + me and len(departure[1]) == Ac.shape[0]:
            pb.warm_start(x=departure[0], y=departure[1])      # start from a neighbouring solution (cross-validation)
        else:
            pb.warm_start(x=np.concatenate([z0, np.zeros(me)]))
        res = pb.solve()
        status = res.info.status
        z = res.x[:n]
        viol = G @ z - h
        deviations = np.maximum(viol[el], 0.0)
        hard = viol[~el].max() if (~el).any() else 0.0
        info = {"N": N0, "N_libre": N0, "status": status, "iterations": int(res.info.iter),
                "violation_max": float(max(hard, 0.0)), "deviations": deviations, "elastique": el,
                "tags_ineg": self._itag, "violations": viol, "departure": (res.x, res.y)}
        return z, info


def variances(N, indices=None, n_probes=0, seed=0):
    """A posteriori variance diag(N^-1).

    Exact (column-by-column solves) for `indices`; if n_sondes > 0,
    stochastic estimate (Hutchinson/Bekas) for all nodes.
    """
    lu = spla.splu(N.tocsc())
    n = N.shape[0]
    if n_probes:
        rng = np.random.default_rng(seed)
        num = np.zeros(n); den = np.zeros(n)
        for _ in range(n_probes):
            v = rng.choice([-1.0, 1.0], size=n)
            num += v * lu.solve(v); den += v * v
        return np.maximum(num / den, 0)
    indices = np.arange(n) if indices is None else np.asarray(indices)
    out = np.empty(len(indices))
    e = np.zeros(n)
    for k, i in enumerate(indices):
        e[i] = 1.0
        out[k] = lu.solve(e)[i]
        e[i] = 0.0
    return out
