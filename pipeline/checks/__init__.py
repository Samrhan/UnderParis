"""Realism checks (CONSIGNE section 11). `run_all()` returns the list of violations (empty = compliant).

Each check rereads the canonical model (data/canonical/) and, for crossings and water, the tables of the
railway graph (data/interim/model/). Numerical tolerance: 5 cm in altitude, 0.5 per mille in slope.
OSM vertical orders that cannot be held are listed exceptions (reports/crossings_removed.csv);
beyond 1 % of the crossings, they count as a violation.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

from pipeline import schema
from pipeline.gauges import slope_max, table

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data/canonical"
MOD = ROOT / "data/interim/model"
TOL_Z = 0.05
TOL_SLOPE = 0.0005


def _features():
    return gpd.read_parquet(CANON / "features.parquet")


def _v(rule, object_, value, limit, detail=""):
    return {"rule": rule, "object": str(object_), "value": float(value), "limit": float(limit), "detail": detail}


def _pmax(line):
    return max(slope_max(l) for l in str(line).split(";")) if isinstance(line, str) and line else 0.040


def slopes(f=None):
    """Slope of each track segment <= maximum slope of the line."""
    f = _features() if f is None else f
    out = []
    for r in f[(f["type"] == "track")].itertuples():
        c = shapely.get_coordinates(r.geometry, include_z=True)
        L = np.hypot(np.diff(c[:, 0]), np.diff(c[:, 1]))
        dz = np.abs(np.diff(c[:, 2]))
        lim = (_pmax(r.line) + TOL_SLOPE) * L + 0.02
        if (dz > lim).any():
            k = int(np.argmax(dz - lim))
            out.append(_v("slope_max", r.id, dz[k] / max(L[k], 0.01), _pmax(r.line), f"segment {k}, longueur {L[k]:.1f} m"))
    return out


def horizontal_platforms(f=None):
    """Horizontal platforms; tracks along a platform horizontal (10 cm tolerance per section)."""
    f = _features() if f is None else f
    out = []
    for r in f[f["type"] == "platform"].itertuples():
        z = shapely.get_coordinates(r.geometry, include_z=True)[:, 2]
        if np.ptp(z) > 0.01:
            out.append(_v("quai_horizontal", r.id, np.ptp(z), 0.01))
    for r in f[(f["type"] == "track") & f.station.notna()].itertuples():
        z = shapely.get_coordinates(r.geometry, include_z=True)[:, 2]
        if np.ptp(z) > 0.10:
            out.append(_v("voie_a_quai_horizontale", r.id, np.ptp(z), 0.10))
    return out


def crossings():
    """Vertical order at crossings consistent with the retained source, with the required clearance."""
    c = pd.read_parquet(MOD / "crossings.parquet")
    z = pd.read_parquet(MOD / "z_rail.parquet")
    seg = pd.read_parquet(MOD / "rail_segments.parquet")
    zi = dict(zip(z.id, z.z))
    zu, zv = seg.u.map(zi).values, seg.v.map(zi).values
    zp = zu[c.p.values] * (1 - c.tp.values) + zv[c.p.values] * c.tp.values
    zq = zu[c.q.values] * (1 - c.tq.values) + zv[c.q.values] * c.tq.values
    out = []
    active = c.above.notna() & (c.guard > 0)
    deviation = np.where(c.above == "p", zp - zq, zq - zp)
    for k in np.where(active & (deviation < c.guard - TOL_Z))[0]:
        r = c.iloc[k]
        out.append(_v("croisement_garde", f"{r.fid_p} x {r.fid_q}", deviation[k], r.guard, f"ordre selon {r.order_source}"))
    removed = int(c.order_source.astype(str).str.startswith("removed").sum())
    if removed > 0.01 * len(c):
        out.append(_v("crossings_removed", "reports/crossings_removed.csv", removed, 0.01 * len(c),
                      "too many vertical orders abandoned"))
    return out


def ground_and_water():
    """Elevated above the ground, underground below the ground, tunnels below the water bed."""
    from pipeline.inference import altitudes as A
    nd, seg, tracks, stl, idx = A.load()
    z = pd.read_parquet(MOD / "z_rail.parquet").set_index("id").z.reindex(nd.id.values).values
    zn, seg = A.naive(nd, seg)
    cl = zn.category.values
    top, bottom = A.neighborhood_ground(nd, seg, cl)
    out = []
    for k in np.where((cl == "underground") & (z > top + TOL_Z))[0]:
        out.append(_v("souterrain_sous_le_relief", f"noeud {nd.id.values[k]}", z[k], top[k]))
    for k in np.where((cl == "elevated") & (z < bottom - TOL_Z))[0]:
        out.append(_v("aerien_au_dessus_du_sol", f"noeud {nd.id.values[k]}", z[k], bottom[k]))
    water = A.nodes_under_water(nd, seg)
    if len(water):
        zz = z[water.k.values]
        for r, zk in zip(water.itertuples(), zz):
            if zk > r.ceiling + TOL_Z:
                out.append(_v("tunnel_sous_l_eau", f"noeud {nd.id.values[r.k]} ({r.cours})", zk, r.ceiling))
    return out


def nothing_above_terrain(f=None):
    """No underground object (all layers) above the terrain."""
    from pipeline.adapters.terrain import altitude
    f = _features() if f is None else f
    g = f[~f.elevated.astype(bool) & ~f["type"].isin(["access"])]
    g = g[~g.get("category", pd.Series(index=g.index, dtype=object)).isin(["surface", "covered", "transition", "elevated", "trench"])]
    if not len(g):
        return []
    c, idx = shapely.get_coordinates(g.geometry.values, include_z=True, return_index=True)
    ground = altitude(c[:, 0], c[:, 1])
    # the 10 m DEM smooths slope breaks: high point of the terrain over a +/- 12 m block
    for dx in (-12.0, 12.0):
        for dy in (-12.0, 12.0):
            a = altitude(c[:, 0] + dx, c[:, 1] + dy)
            ground = np.where(np.isfinite(a) & ~(ground >= a), a, ground)
    d = pd.DataFrame({"k": idx, "excess": c[:, 2] - ground}).dropna()
    med = d.groupby("k").excess.median()
    # tracks are checked node by node in sol_et_eau (window widened near tunnel portals)
    threshold = np.where(g["type"].values[med.index.values] == "track", 3.0, 0.5)
    out = []
    for k, e, s_ in zip(med.index.values, med.values, threshold):
        if e > s_:
            out.append(_v("objet_souterrain_au_dessus_du_relief", g.id.values[k], float(e), float(s_)))
    return out


def depths(f=None):
    """Rail depth within the sourced range of the structure family, widened by 20 %."""
    from pipeline.adapters.terrain import altitude
    f = _features() if f is None else f
    t = table()
    anc = MOD.parent / "anchors.parquet"
    pmax_anc = {}
    if anc.exists():
        a = pd.read_parquet(anc)
        if "depth" in a:
            pmax_anc = a.groupby("line").depth.max().to_dict()

    def bound(line):
        b = 0.0
        for l in str(line).split(";"):
            if l == "M14":
                v = t["metro_profondeur_tunnel_l14"]["max"]
            elif l.startswith("M"):
                v = t["metro_profondeur_type_lignes_profondes"]["max"]
            else:
                v = t["rer_profondeur_gares_centrales_type"]["max"]
            b = max(b, float(v), float(pmax_anc.get(l, 0.0)))
        return 1.2 * b

    out = []
    g = f[(f["type"] == "track") & (f.get("category") == "underground") & f.station.notna()]     # platform zones (D-011)
    if not len(g):
        return out
    c, idx = shapely.get_coordinates(g.geometry.values, include_z=True, return_index=True)
    p = pd.Series(altitude(c[:, 0], c[:, 1]) - c[:, 2]).groupby(idx).max()
    for k, pk in zip(p.index.values, p.values):
        lim = bound(g.line.values[k])
        if pk > lim:
            out.append(_v("profondeur_hors_fourchette", g.id.values[k], pk, lim, f"ligne {g.line.values[k]}"))
    return out


def floor_levels_ordered(f=None):
    """Within a hub, levels are stacked in order: a lower level has a lower altitude."""
    f = _features() if f is None else f
    out = []
    g = f[(f.layer == "pedestrian") & f["type"].isin(["hall", "corridor"]) & f.floor_level.notna() & f.station.notna()]
    for sta, d in g.groupby("station"):
        zmoy = d.assign(z=[shapely.get_coordinates(x, include_z=True)[:, 2].mean() for x in d.geometry]).groupby("floor_level").z
        lo, hi = zmoy.min().sort_index(), zmoy.max().sort_index()
        lvl = lo.index.tolist()
        for a, b in zip(lvl[:-1], lvl[1:]):     # a lower than b
            if hi[a] > lo[b] + TOL_Z and zmoy.mean()[a] >= zmoy.mean()[b]:
                out.append(_v("floor_levels_ordered", f"{sta} levels {a} and {b}", zmoy.mean()[a], zmoy.mean()[b]))
    return out


def corridors_and_time():
    """Walking lengths compatible with the published transfer times (0.4 to 1.8 m/s)."""
    fc = CANON / "constraints.parquet"
    if not fc.exists():
        return []
    c = pd.read_parquet(fc)
    if not len(c) or "type" not in c:
        return []
    c = c[c["type"] == "temps_parcours"]
    if not len(c):
        return []
    import networkx as nx
    e = pd.read_parquet(CANON / "topology_edges.parquet")
    e = e[e.graph == "pedestrian"]
    gph = nx.Graph()
    for r in e.itertuples():
        gph.add_edge(r.u, r.v, w=r.length)
    out = []
    for r in c.itertuples():
        try:
            de, to = json.loads(r.entities)[:2]
            L = nx.shortest_path_length(gph, de, to, weight="w")
        except Exception:
            continue
        v = L / float(r.value)
        if not (0.4 <= v <= 1.8):
            out.append(_v("couloir_vs_temps", f"{de} -> {to}", v, 1.8, f"{L:.0f} m en {r.value} s ({r.fact_id})"))
    return out


def dimensions(f=None):
    """Object dimensions within the gauge ranges."""
    f = _features() if f is None else f
    t = table()
    out = []
    bounds = {
        ("track", "width"): (1.4, 1.25 * float(t["rer_a_tunnel_2v_diametre_interieur"]["max"]) if "rer_a_tunnel_2v_diametre_interieur" in t else 12.0),
        ("track", "height"): (0.3, 12.0),
        ("corridor", "width"): (0.8 * t["pieton_couloir_largeur"]["min"], 4.0 * t["pieton_couloir_largeur"]["max"]),
        ("corridor", "height"): (t["pieton_couloir_hauteur_sous_plafond"]["min"], t["pieton_grand_pole_hauteur_sous_plafond"]["max"]),
        ("hall", "height"): (t["pieton_salle_billets_hauteur_sous_plafond"]["min"], 1.2 * t["metro_station_l14_hauteur_sous_plafond"]["max"]),
        ("stair", "width"): (1.0, 12.0), ("escalator", "width"): (0.8, 12.0),
        ("tunnel", "width"): (0.6, 8.0), ("tunnel", "height"): (0.9, 6.5),
        ("zone", "height"): (1.0, 20.0),
    }
    for (typ, col), (lo, hi) in bounds.items():
        d = f[(f["type"] == typ) & f[col].notna()]
        for r in d[(d[col] < float(lo) - 1e-6) | (d[col] > float(hi) + 1e-6)].itertuples():
            out.append(_v(f"dimension_{typ}_{col}", r.id, getattr(r, col), hi if getattr(r, col) > hi else lo))
    return out


def labels(f=None):
    """No inferred value passes for a measurement: every altitude has a method, a sigma, a source or rule."""
    f = _features() if f is None else f
    z = pd.read_parquet(CANON / "z_values.parquet")
    out = []
    if (~z.method.isin(schema.METHODS)).any() or (z.sigma <= 0).any():
        out.append(_v("etiquette_altitude", "z_values", int((~z.method.isin(schema.METHODS)).sum() + (z.sigma <= 0).sum()), 0))
    no = z[(z.source_id.fillna("") == "") & (z.rule.fillna("") == "")]
    if len(no):
        out.append(_v("altitude_sans_source_ni_regle", "z_values", len(no), 0))
    # a « cote_document » altitude must cite an anchor
    false = z[(z.method == "elevation_document") & (z.anchor.fillna("") == "")]
    if len(false):
        out.append(_v("cote_document_sans_ancrage", "z_values", len(false), 0))
    return out


def catacombs_outside_structures(f=None):
    """The catacombs route does not intersect in volume any track, platform, corridor or hall of the network."""
    f = _features() if f is None else f
    if "layer" not in f or not (f.layer == "catacombs").any():
        return []
    from pipeline.export.catacombs import conflicts
    cat = f[f.layer == "catacombs"]
    other = f[f.layer.isin(["metro", "rer", "pedestrian"])]
    return [_v("catacombs_outside_structures", f"{c['object']} x {c['other']}", c["deviation"], 0.0,
               f"{c['layer']} {c['type']} at {c['distance_plan']} m in plan") for c in conflicts(cat, other)]


CHECKS = [slopes, horizontal_platforms, crossings, ground_and_water, nothing_above_terrain, depths,
             floor_levels_ordered, corridors_and_time, dimensions, labels, catacombs_outside_structures]


def run_all(report=True):
    f = _features()
    violations, summary = [], []
    for ctl in CHECKS:
        try:
            v = ctl(f) if ctl.__code__.co_argcount else ctl()
        except FileNotFoundError as e:
            v = [_v("controle_impossible", ctl.__name__, 1, 0, str(e))]
        summary.append((ctl.__name__, (ctl.__doc__ or "").strip().splitlines()[0], len(v)))
        violations += v
    if report:
        fr = ROOT / "reports/crossings_removed.csv"
        nret = max(0, len(fr.read_text().splitlines()) - 1) if fr.exists() else 0
        lines = ["# Realism checks", "", "Produced by `uv run python -m pipeline.checks`.", "",
                  "| Check | Rule | Violations |", "|---|---|---|"]
        lines += [f"| {n} | {d} | {k} |" for n, d, k in summary]
        lines += ["", f"OSM vertical orders abandoned as untenable (listed exceptions): {nret}.", ""]
        if violations:
            lines += ["## Violations", ""] + [f"- {v['rule']} : {v['object']} = {v['value']:.3f} (limite {v['limit']:.3f}) {v['detail']}"
                                                for v in violations[:200]]
        (ROOT / "reports/realism.md").write_text("\n".join(lines) + "\n")
    return violations


def main(run=run_all) -> int:
    """Runs the checks, prints the summary; exit code 1 as soon as a violation exists (a violation blocks)."""
    v = run()
    print(len(v), "violations")
    if v:
        d = pd.DataFrame(v)
        print(d.groupby("rule").size().to_string())
        print(d.groupby("rule").head(4).to_string())
    return 1 if v else 0


if __name__ == "__main__":
    raise SystemExit(main())
