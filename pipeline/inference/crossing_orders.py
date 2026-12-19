"""Vertical crossing orders taken from OpenStreetMap `layer`, lifted by a versioned table (D-023.5).

The `layer` tag says that one track passes above another; it does not prove it. When verified written elevations
contradict it on both sides of the crossing, the order can be LIFTED (never inverted) by an entry of
`LIFTED_ORDERS`: the crossing then no longer imposes any clearance, and the fit places the two lines from their
supports. Mechanism inactive by default: `pipeline.inference.altitudes --lift-orders`.

Rules:
- only orders with source `layer_osm` or `layer_osm_contradictory` are lifted; a written order (text, anchors)
  or one inferred from a class or a typical depth never is;
- an entry names the two lines, the pairs of OSM ways (identifiers `osm:way:…`), the facts that contradict
  the order, the support stations cited on each side, and the decision that authorises it;
- cross-validation: if the removed station was the only station cited on one side, the OSM order comes back for this
  computation (the lifting must not rely on the value being predicted);
- `orders_contradicted` lists, without changing anything, the `layer_osm` crossings contradicted by more than two sigmas by
  supports located on either side on each of the two lines.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

SOURCES_LIFTABLE = ("layer_osm", "layer_osm_contradictory")

# Versioned table. An entry applies only with the --lift-orders option; it takes effect in production only after
# a decision by the main agent (DECISIONS.md) on the cited dossier.
LIFTED_ORDERS: dict[str, dict] = {
    "rer_a_m14_saint_lazare": {
        "lines": ["M14", "RER A"],
        "tracks": [["osm:way:445446055", "osm:way:539777645"], ["osm:way:445446055", "osm:way:680119426"],
                  ["osm:way:1229873148", "osm:way:680119426"], ["osm:way:1229873148", "osm:way:539777645"]],
        "stations": {"M14": ["saint_lazare", "madeleine"], "RER A": ["auber", "saint_augustin"]},
        "facts": ["appui:ap_006", "apport_eole_eia_2018:apport_eole_eia_2018_097", "appui:cp_m10m14_055",
                  "appui:cn_001", "appui:v4_ra_001", "appui:et_004", "ecart:ec_004",
                  "etoile_rer_1965_1967:etrer_033", "etoile_rer_1965_1967:etrer_034"],
        "against": ["OSM: layer -6 (line 14, ways 445446055 and 1229873148) under layer -5 (RER A, ways 539777645 and "
                   "680119426)", "Wikipédia FR « Ligne 14 du métro de Paris »: after Saint-Lazare, the line passes "
                   "« sous les tunnels de la ligne A du RER et de la ligne 9 »"],
        "rationale": "line 14 given under RER A by `layer` (clearance 5,75 m); the written elevations place line 14 at about "
                 "12,4 ± 1,9 m and RER A at about 6,1 ± 1,5 m at the crossing (dossier)",
        "decision": "D-023.5 (open question); dossier reports/modelisateur/croisement_rer_a_m14.md; trial "
                    "only, no lifting in production without a decision",
    },
}


def _pair(a, b):
    return frozenset((str(a), str(b)))


def lift_orders(cross: pd.DataFrame, table: dict | None = None):
    """Lifts the `layer` orders of the crossings cited by the table. Returns (copy, list of liftings).

    Columns added on the lifted rows: `lifted_above` (OSM order kept), `lifted_order` (table key),
    `lifted_stations` (side -> cited stations, for cross-validation). Without lifting, the copy is identical."""
    table = LIFTED_ORDERS if table is None else table
    c = cross.copy()
    lifted = []
    if not table or not len(c) or "fid_p" not in c:
        return c, lifted
    for key, e in table.items():
        pairs = {_pair(*v) for v in e["tracks"]}
        lines = set(e["lines"])
        for k, r in c.iterrows():
            src = str(r.order_source)
            if src not in SOURCES_LIFTABLE or r.above not in ("p", "q"):
                continue
            if _pair(r.fid_p, r.fid_q) not in pairs:
                continue
            lp, lq = str(r.line_p).split(";"), str(r.line_q).split(";")
            if not ({lp[0], lq[0]} == lines):
                continue
            for col, v in (("lifted_above", None), ("lifted_order", ""), ("lifted_stations", "")):
                if col not in c:
                    c[col] = v
                    c[col] = c[col].astype(object)
            elevation = {lp[0]: "p", lq[0]: "q"}
            stations = ";".join(f"{elevation[l]}={','.join(e['stations'][l])}" for l in e["lines"])
            c.at[k, "lifted_above"] = r.above
            c.at[k, "lifted_order"] = key
            c.at[k, "lifted_stations"] = stations
            c.at[k, "above"] = None
            c.at[k, "order_source"] = "leve:" + src
            top = r.line_p if r.above == "p" else r.line_q
            lifted.append({"key": key, "crossing": int(k), "x": float(r.x), "y": float(r.y), "line_p": r.line_p,
                          "line_q": r.line_q, "fid_p": r.fid_p, "fid_q": r.fid_q, "above_osm": top,
                          "guard": float(r.guard) if r.guard == r.guard else None, "source": src})
    return c, lifted


def restore(cross: pd.DataFrame, no) -> pd.DataFrame:
    """Cross-validation: restores the OSM order of lifted crossings where one side no longer has a cited station."""
    if no is None or "lifted_above" not in cross:
        return cross
    m = cross.lifted_above.notna()
    if not m.any():
        return cross
    retab = []
    for k in cross.index[m]:
        elevations = dict(t.split("=", 1) for t in str(cross.at[k, "lifted_stations"]).split(";") if "=" in t)
        if any(not [s for s in v.split(",") if s and s != no] for v in elevations.values()):
            retab.append(k)
    if not retab:
        return cross
    c = cross.copy()
    c.loc[retab, "above"] = c.loc[retab, "lifted_above"]
    return c


def text_report(lifted) -> str:
    if not lifted:
        return ""
    by = {}
    for l in lifted:
        by.setdefault(l["key"], []).append(l)
    lines = [f"- Lifted crossing orders (`--lift-orders`, table `LIFTED_ORDERS`): {len(lifted)} crossings, "
              "no clearance imposed:"]
    for key, ls in by.items():
        l0 = ls[0]
        lines.append(f"  - {key} : {l0['line_p']} x {l0['line_q']}, {len(ls)} crossings near "
                      f"({l0['x']:.0f}, {l0['y']:.0f}); lifted order: {l0['above_osm']} above (source "
                      f"{l0['source']}, clearance {l0['guard']}).")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------------ recensement
S_BASE, SLOPE_DEVIATION, LIMIT = 0.5, 0.01, 3000.0


def _graph(seg, n, lines):
    m = seg.line.astype(str).apply(lambda s: bool(set(s.split(";")) & lines)).to_numpy()
    s = seg[m]
    return csr_matrix((s.length.to_numpy(float), (s.i.to_numpy(), s.j.to_numpy())), shape=(n, n))


def _interpolated(g, seg, kseg, t, supports):
    """Altitude of a line at the point (segment kseg, fraction t) interpolated between the nearest support on each
    side, along the line. Returns (z, sigma, stations) or None if one side is missing."""
    i, j, L = int(seg.i.iloc[kseg]), int(seg.j.iloc[kseg]), float(seg.length.iloc[kseg])
    d = dijkstra(g, directed=False, indices=[i, j], limit=LIMIT)
    elevations = {"i": [], "j": []}
    for r in supports.itertuples():
        # all the nodes of the station (a station is flat): each drawn track has its own
        nds = getattr(r, "nodes", None)
        ks = [int(r.k0)] + ([int(x) for x in nds] if isinstance(nds, (list, tuple, np.ndarray)) else [])
        di, dj = float(np.min(d[0, ks])) + t * L, float(np.min(d[1, ks])) + (1 - t) * L
        if not np.isfinite(min(di, dj)):
            continue
        elevations["i" if di <= dj else "j"].append((min(di, dj), r))
    if not elevations["i"] or not elevations["j"]:
        return None
    (d1, a1), (d2, a2) = min(elevations["i"], key=lambda u: u[0]), min(elevations["j"], key=lambda u: u[0])
    w = d1 / (d1 + d2) if d1 + d2 > 0 else 0.5
    z = (1 - w) * a1.z + w * a2.z
    s = float(np.sqrt(((1 - w) * a1.sigma) ** 2 + (w * a2.sigma) ** 2 + S_BASE ** 2 + (SLOPE_DEVIATION * min(d1, d2)) ** 2))
    return float(z), s, f"{a1.station_id} ({d1:.0f} m), {a2.station_id} ({d2:.0f} m)"


def orders_contradicted(cross, nd, seg, anc, n_sigma=2.0, sources=SOURCES_LIFTABLE):
    """Crossings whose `layer` order is contradicted by more than `n_sigma` by linear interpolation, along
    each line, between the nearest supports on either side (nothing is modified).

    Sigma of a line = sqrt(weight² x sigmas of the two supports + 0.5² + (1 % of the distance to the nearest)²): the
    last term covers a non-linear profile between two supports. Contradiction = (clearance − (z_above − z_below))
    / sqrt(s_above² + s_below²)."""
    n = len(nd)
    graphs, rows = {}, []
    for k, r in cross.iterrows():
        if str(r.order_source) not in sources or r.above not in ("p", "q"):
            continue
        res = {}
        for elevation in ("p", "q"):
            ln = frozenset(str(r["line_" + elevation]).split(";"))
            if ln not in graphs:
                graphs[ln] = _graph(seg, n, set(ln))
            ap = anc[anc.line.isin(ln)]
            res[elevation] = _interpolated(graphs[ln], seg, int(r[elevation]), float(r["t" + elevation]), ap) if len(ap) else None
        if res["p"] is None or res["q"] is None:
            continue
        h, b = (res["p"], res["q"]) if r.above == "p" else (res["q"], res["p"])
        guard = float(r.guard) if r.guard == r.guard else 0.0
        s = float(np.hypot(h[1], b[1]))
        ns = (guard - (h[0] - b[0])) / s
        if ns > n_sigma:
            rows.append({"crossing": int(k), "x": float(r.x), "y": float(r.y), "line_p": r.line_p,
                         "line_q": r.line_q, "fid_p": r.get("fid_p"), "fid_q": r.get("fid_q"),
                         "above_osm": r.line_p if r.above == "p" else r.line_q, "order_source": r.order_source,
                         "guard": guard, "z_dessus": h[0], "s_dessus": h[1], "appuis_dessus": h[2],
                         "z_dessous": b[0], "s_dessous": b[1], "appuis_dessous": b[2],
                         "difference": h[0] - b[0], "n_sigma": ns})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------- suspension of a written order
# Counterpart of lifting: a WRITTEN order (batch `written_orders`, verdict "accord", source "texte") contradicted by
# verified written elevations can be SUSPENDED by an entry of `SUSPENDED_ORDERS`. The order is then not imposed:
# the crossing keeps its previous source (often `layer_osm`, which `--lift-orders` can then lift). Mechanism
# inactive by default: `pipeline.inference.altitudes --suspend-orders`.
# Safeguard: an entry is accepted only if the computed contradiction (`contradiction_written_order`, with the verified
# supports and the pseudo-supports taken from verified offsets) exceeds 2 sigmas on every crossing of the order; otherwise
# the computation stops with a message. An entry names: `lines`, `stations` (line -> cited support stations, for
# cross-validation), `facts`, `supports`, `n_sigma` (dossier computation), `rationale`, `decision`.
# Versioned table: an entry is added only on a decision by the main agent (DECISIONS.md).
SUSPENDED_ORDERS: dict[str, dict] = {
    "or_055": {
        "lines": ["M14", "RER A"],
        "stations": {"M14": ["saint_lazare", "madeleine"], "RER A": ["auber", "saint_augustin"]},
        "facts": ["apport_eole_eia_2018:apport_eole_eia_2018_097", "etoile_rer_1965_1967:etrer_033",
                  "etoile_rer_1965_1967:etrer_034"],
        "supports": ["appui:ap_006", "appui:cp_m10m14_055", "appui:cn_001", "appui:v4_ra_001", "appui:et_004",
                   "ecart:ec_004"],
        "n_sigma": 4.15,
        "rationale": "Wikipédia sentence without a footnote (line 14 « sous les tunnels de la ligne A du RER ») "
                 "contradicted by the written elevations: line 14 at about 12,7 ± 2,4 m (Saint-Lazare, Madeleine), RER A at about "
                 "5,9 ± 1,8 m (Saint-Augustin via ec_004, Auber); 5,75 m of clearance under RER A would be needed; "
                 "4,15 sigmas by the safeguard (5,3 by the Verifier's check, physical clearance of 7,4 m)",
        "decision": "D-028.1; dossier reports/modelisateur/croisement_rer_a_m14.md; check "
                    "reports/verification/ancrages_ordres_ecrits_nuit.md",
    },
}
THRESHOLD_SUSPENSION = 2.0
RADIUS_TRACKS = 40.0


def pseudo_supports_deviations(deviations, eqs, anc, nd=None, seg=None, radius=RADIUS_TRACKS) -> pd.DataFrame:
    """Verified offsets -> pseudo-supports: one end carries a support of its line, the other end (without a support of its line)
    receives z = z_support − offset (or + offset), sigma = sqrt(sigma_support² + sigma_offset²). Only « stations » and
    « voisin » locations (a « croisement » end lies inside a segment: not taken). The pseudo-support carries the
    station of the original support: removing that station removes it too. With `nd` and `seg`, the pseudo-support also
    applies to the nodes of the other drawn tracks of the same line within `radius` m (a station is flat: each drawn
    track has its own)."""
    by_id = {e["id"]: e for e in deviations or []}
    rows = []

    def support(k, line):
        for r in anc.itertuples():
            nds = getattr(r, "nodes", None)
            ks = {int(r.k0)} | ({int(x) for x in nds} if isinstance(nds, (list, tuple, np.ndarray)) else set())
            if r.line == line and int(k) in ks and r.z == r.z:
                return r
        return None

    def neighbors(k, line):
        if nd is None or seg is None:
            return [k]
        m = seg.line.astype(str).apply(lambda t: line in t.split(";")).to_numpy()
        ks = np.unique(np.concatenate([seg.i.to_numpy()[m], seg.j.to_numpy()[m]]).astype(int))
        x, y = nd.x.to_numpy(float), nd.y.to_numpy(float)
        dist = np.hypot(x[ks] - x[k], y[ks] - y[k])
        other = []
        for kk in ks[np.argsort(dist)]:
            if kk == k or np.hypot(x[kk] - x[k], y[kk] - y[k]) >= radius:
                continue
            # one node per drawn track: not a neighbouring node on the same track (linked to k or to a node already taken)
            linked = set(seg.j.to_numpy()[m & (seg.i.to_numpy() == kk)]) | set(seg.i.to_numpy()[m & (seg.j.to_numpy() == kk)])
            if linked & ({k} | set(other)):
                continue
            other.append(int(kk))
        return [k] + other

    for q in eqs or []:
        e = by_id.get(q["id"])
        if e is None or q.get("place", e.get("place")) not in ("stations", "voisin"):
            continue
        ii, cf = np.asarray(q["idx"], dtype=int), np.asarray(q["coef"], dtype=float)
        ka = int(ii[0])
        kb = int(ii[1]) if len(ii) == 2 or abs(cf[1]) >= abs(cf[2]) else int(ii[2])
        la, lb = e["a"]["line"], e["b"]["line"]
        d, s = float(e["value_m"]), float(q["sigma"])
        ra, rb = support(ka, la), support(kb, lb)
        for src, k, ln, z in ((ra, kb, lb, None if ra is None else ra.z - d),
                               (rb, ka, la, None if rb is None else rb.z + d)):
            if src is None or support(k, ln) is not None:
                continue
            rows.append({"station_id": src.station_id, "line": ln, "z": float(z),
                         "sigma": float(np.hypot(src.sigma, s)), "k0": k, "nodes": neighbors(k, ln),
                         "anchor": f"{src.anchor}+{e['id']}", "via": e["id"]})
    return pd.DataFrame(rows, columns=["station_id", "line", "z", "sigma", "k0", "nodes", "anchor", "via"])


def contradiction_written_order(cross, order_id, nd, seg, anc) -> pd.DataFrame:
    """Contradiction of the written order `order_id` on each of its crossings (column `written_order`), same computation
    as `orders_contradicted`, without threshold."""
    if "written_order" not in cross:
        return pd.DataFrame()
    m = (cross.written_order == order_id) & (cross.order_source == "text")
    return orders_contradicted(cross[m], nd, seg, anc, n_sigma=-np.inf, sources=("text",))


def suspend_orders(cross_with, orders, nd, seg, anc, recomputation, deviations=(), eqs=(), table=None,
                     threshold=THRESHOLD_SUSPENSION):
    """Suspends the written orders of the table. `cross_with`: crossings with all the retained written orders;
    `recomputation(orders)`: crossings recomputed with a list of orders. Returns (crossings, remaining orders,
    suspensions). Raises ValueError if an entry is refused (order not retained, contradiction not computable or below
    the threshold)."""
    table = SUSPENDED_ORDERS if table is None else table
    orders = list(orders or [])
    if not table:
        return cross_with, orders, []
    p = pseudo_supports_deviations(deviations, eqs, anc, nd=nd, seg=seg)
    a2 = pd.concat([anc, p], ignore_index=True) if len(p) else anc
    ids = {o["id"] for o in orders}
    suspended = []
    for oid, e in table.items():
        if oid not in ids:
            raise ValueError(f"written order {oid}: suspension refused, the order is not retained (no verdict "
                             "« accord »); entry is moot in ORDRES_SUSPENDUS")
        r = contradiction_written_order(cross_with, oid, nd, seg, a2)
        if r.empty:
            raise ValueError(f"written order {oid}: suspension refused, contradiction not computable (no crossing "
                             "fixed by the order, or a line without a verified support on either side)")
        ns = float(r.n_sigma.min())
        if not ns > threshold:
            raise ValueError(f"written order {oid}: suspension refused, computed contradiction {ns:.2f} sigmas "
                             f"(threshold {threshold:g}) with the currently verified supports and offsets")
        suspended.append({"order": oid, "crossings": sorted(int(k) for k in r.crossing), "n_computed_sigma": ns,
                          "n_sigma_dossier": e.get("n_sigma"), "rationale": e.get("rationale", ""),
                          "decision": e.get("decision", ""), "facts": list(e.get("facts", [])),
                          "supports": list(e.get("supports", [])), "stations": e.get("stations", {}),
                          "detail": r.to_dict("records")})
    sus_ids = {s["order"] for s in suspended}
    remaining = [o for o in orders if o["id"] not in sus_ids]
    c = recomputation(remaining).copy()
    for col, v in (("suspended", ""), ("suspended_above", None), ("suspended_guard", np.nan),
                   ("suspended_stations", "")):
        c[col] = v
        c[col] = c[col].astype(object if col != "suspended_guard" else float)
    for s in suspended:
        for k in s["crossings"]:
            r = cross_with.loc[k]
            lp, lq = str(r.line_p).split(";")[0], str(r.line_q).split(";")[0]
            elevation = {lp: "p", lq: "q"}
            c.at[k, "suspended"] = s["order"]
            c.at[k, "suspended_above"] = r.above
            c.at[k, "suspended_guard"] = float(r.guard)
            c.at[k, "suspended_stations"] = ";".join(f"{elevation[l]}={','.join(v)}" for l, v in s["stations"].items()
                                                    if l in elevation)
            s.setdefault("source_rendue", []).append(str(c.at[k, "order_source"]))
    return c, remaining, suspended


def suspended_restore(cross: pd.DataFrame, no) -> pd.DataFrame:
    """Cross-validation: the suspended written order comes back if the removed station leaves one side without a cited station."""
    if no is None or "suspended" not in cross:
        return cross
    retab = []
    for k in cross.index[cross.suspended.fillna("") != ""]:
        elevations = dict(t.split("=", 1) for t in str(cross.at[k, "suspended_stations"]).split(";") if "=" in t)
        if any(not [s for s in v.split(",") if s and s != no] for v in elevations.values()):
            retab.append(k)
    if not retab:
        return cross
    c = cross.copy()
    c.loc[retab, "above"] = c.loc[retab, "suspended_above"]
    c.loc[retab, "guard"] = c.loc[retab, "suspended_guard"].astype(float)
    c.loc[retab, "order_source"] = "text"
    return c


def text_suspensions(suspended) -> str:
    if not suspended:
        return ""
    lines = [f"- Suspended written orders (`--suspend-orders`, table `SUSPENDED_ORDERS`): {len(suspended)}; "
              "the order is not imposed, the crossing keeps its previous source:"]
    for s in suspended:
        lines.append(f"  - {s['order']} : {len(s['crossings'])} croisements {s['crossings']} ; contradiction "
                      f"computed {s['n_computed_sigma']:.1f} sigmas (dossier: {s['n_sigma_dossier']}); source returned "
                      f"{sorted(set(s.get('source_rendue', [])))}; reason: {s['rationale']}; decision: {s['decision']}.")
    return "\n".join(lines) + "\n"
