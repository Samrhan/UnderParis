"""Platform depth from chains of OSM fixed stairs with a known number of steps.

Rule: height difference of a pair of OSM levels (low, high) = median, over the fixed stairs that
cross it, of step_count x 0,16 m (gauge pieton_marche_hauteur, 0,14 to 0,18). Platform depth
= sum along a monotonic chain of pairs going from level 0 (assumed surface) to the platform
level. Landings not counted. Pair not measured -> incomplete chain, lower bound only.
Uncertainty: 12 % of the height difference + 0,5 m per pair, at least 1 m.

Inputs: data/interim/stairs/stairs.parquet (extraire.py), rail_stations, reseau_quais,
reseau_entrees. Outputs: data/interim/stairs/depths.jsonl, couverture.json, validation.csv.
"""
from __future__ import annotations

import glob
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data/interim/stairs"
H_TREAD, H_MIN, H_MAX = 0.16, 0.14, 0.18
R_STATION, R_PLATFORM = 150.0, 60.0
SURFACE = 0.0


def parse_levels(lv):
    if lv is None or (isinstance(lv, float) and np.isnan(lv)):
        return None
    try:
        v = [float(m) for m in str(lv).split(";") if m.strip()]
    except ValueError:
        return None
    return v or None


def parse_steps(sc):
    """'12' -> 12; '13+12+10' -> 35 (successive flights); otherwise None."""
    if sc is None or (isinstance(sc, float) and np.isnan(sc)):
        return None
    s = str(sc).strip()
    if re.fullmatch(r"\d+(\s*\+\s*\d+)*", s):
        return sum(int(x) for x in s.split("+"))
    return None


def lines_of(txt):
    return {t.strip() for t in re.split(r"[;,]", str(txt or "")) if t.strip()}


def best_chain(edges, bottom, top):
    """Monotonic chain from top (0) to bottom (platform) with measured pairs.

    aretes: {(lo, hi): height}. Returns the list of pairs, minimizing the number of pairs
    (less landing uncertainty), with ties broken by the most stairs. None if impossible.
    """
    floor_levels = sorted({x for k in edges for x in k} | {bottom, top})
    best = {top: (0, [])}
    for n in sorted(floor_levels, reverse=True):
        if n not in best or n < bottom:
            continue
        for (lo, hi), _ in edges.items():
            if hi == n and lo >= bottom:
                cand = (best[n][0] + 1, best[n][1] + [(lo, hi)])
                if lo not in best or cand[0] < best[lo][0]:
                    best[lo] = cand
    return best.get(bottom, (None, None))[1]


def bound_inf(edges, bottom, top):
    """Maximum sum of disjoint measured pairs in [bas, haut] (weighted scheduling)."""
    iv = sorted([(lo, hi, h) for (lo, hi), h in edges.items() if lo >= bottom and hi <= top],
                key=lambda t: t[1])
    dp = []  # (fin, valeur, couples)
    best_val, best_set = 0.0, []
    memo = []
    for lo, hi, h in iv:
        prev = max([m for m in memo if m[0] <= lo], key=lambda m: m[1], default=(None, 0.0, []))
        cand = (hi, prev[1] + h, prev[2] + [(lo, hi)])
        memo.append(cand)
        if cand[1] > best_val:
            best_val, best_set = cand[1], cand[2]
    return best_val, best_set


def references():
    """Published platform depths by (station_id, ligne). Also returns the reference type."""
    rows = []
    for f in glob.glob(str(ROOT / "data/interim/depth-hunter/*.jsonl")):
        if "_faits" in f:
            continue
        for l in open(f, encoding="utf-8"):
            d = json.loads(l)
            p = d.get("depth_m")
            if p is None or (isinstance(p, float) and np.isnan(p)):
                continue
            o = d.get("measured_object")
            if o == "platform":
                v, t = p, "platform"
            elif o == "rail":
                v, t = p - 1.0, "rail-1"
            elif o == "unknown":
                v, t = p, "unknown"
            else:
                continue
            rows.append({"station_id": d["station_id"], "line": d["line"], "ref_platform_m": v,
                         "type_ref": t, "source": d.get("id")})
    a = pd.read_parquet(ROOT / "data/interim/anchors.parquet")
    for r in a.itertuples():
        rows.append({"station_id": r.station_id, "line": r.line, "ref_platform_m": r.depth - 1.0,
                     "type_ref": "ancrage rail-1", "source": r.anchor_id})
    for lg in ("RER A", "RER B", "RER D"):
        rows.append({"station_id": "chatelet_les_halles", "line": lg, "ref_platform_m": 22.5,
                     "type_ref": "platform", "source": "consigne CLH quais RER 22,5 m"})
    df = pd.DataFrame(rows)
    rank = {"platform": 0, "rail-1": 1, "ancrage rail-1": 1, "unknown": 2}
    df["rank"] = df.type_ref.map(rank)
    best = df[df.rank == df.groupby(["station_id", "line"]).rank.transform("min")]
    return best.groupby(["station_id", "line"]).agg(
        ref_platform_m=("ref_platform_m", "median"), type_ref=("type_ref", "first"),
        n_ref=("ref_platform_m", "size"), ref_min=("ref_platform_m", "min"), ref_max=("ref_platform_m", "max"),
        sources=("source", lambda v: ",".join(sorted(set(map(str, v)))))).reset_index()


def depth_model():
    s = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    z = pd.read_parquet(ROOT / "data/interim/model/z_rail.parquet").set_index("id")
    out = []
    for r in s.itertuples():
        ids = [i for i in r.nodes if i in z.index]
        zz = z.loc[ids]
        out.append({"station_id": r.station_id, "line": r.line,
                    "depth_rail_model_m": r.ground - zz.z.mean() if len(zz) else np.nan,
                    "method_model": zz.method.mode().iat[0] if len(zz) else None})
    return pd.DataFrame(out)


def main():
    esc = gpd.read_parquet(OUT / "stairs.parquet")
    esc = esc[esc.in_radius].copy()
    esc["lv"] = esc.level.map(parse_levels)
    esc["n_treads"] = esc.step_raw_count.map(parse_steps)
    esc["mechanical"] = esc.conveying.notna() & (esc.conveying != "no")
    st = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    platforms = gpd.read_parquet(ROOT / "data/interim/osm/network_platforms.parquet").to_crs(2154)
    platforms["lv"] = platforms.level.map(parse_levels)
    platforms["lines_set"] = platforms.lines.map(lines_of)
    ent = gpd.read_parquet(ROOT / "data/interim/osm/network_entrances.parquet").to_crs(2154)

    res, diag = [], []
    for r in st.itertuples():
        p = Point(r.x, r.y)
        qs = platforms[(platforms.distance(p) <= 250) & platforms.lines_set.map(lambda s: r.line in s)]
        zone = p.buffer(R_STATION)
        if len(qs):
            zone = zone.union(qs.buffer(R_PLATFORM).union_all())
        e = esc[esc.intersects(zone)]
        steps = e[e.highway == "steps"]
        q_lv = sorted({v for l in qs.lv.dropna() for v in l})
        en = ent[ent.distance(p) <= R_STATION]
        in_lv = sorted({v for l in en.level.map(parse_levels).dropna() for v in l})
        d = {"station_id": r.station_id, "line": r.line, "display_name": r.display_name,
             "n_steps": len(steps), "n_steps_sc": int(steps.n_treads.notna().sum()),
             "n_steps_level": int(steps.lv.notna().sum()),
             "n_fixed_sc_2niv": int(((~steps.mechanical) & steps.n_treads.notna()
                                     & steps.lv.map(lambda l: l is not None and max(l) > min(l))).sum()),
             "n_mech": int(steps.mechanical.sum()), "n_elevators": int((e.highway == "elevator").sum()),
             "n_platforms": len(qs), "platform_levels": q_lv, "entrance_levels": in_lv}
        diag.append(d)
        if not q_lv:
            d["status"] = "quai sans level"
            continue
        if len(set(q_lv)) > 1:
            # several platform levels for the same line: the lowest is taken, flagged
            d["platform_multiple_levels"] = True
        bottom = min(q_lv)
        if bottom >= SURFACE:
            d["status"] = "quai au niveau 0 ou au-dessus (aérien, surface ou level relatif)"
            continue
        # measured pairs
        by = defaultdict(list)
        for s in steps[(~steps.mechanical) & steps.n_treads.notna()].itertuples():
            if s.lv is None or max(s.lv) <= min(s.lv):
                continue
            by[(min(s.lv), max(s.lv))].append((s.n_treads, s.osm_id))
        edges = {k: float(np.median([n for n, _ in v])) * H_TREAD for k, v in by.items()}
        # links found without measurement (mechanical, without step_count, lifts)
        finding = defaultdict(set)
        for s in e.itertuples():
            if s.lv is None or max(s.lv) <= min(s.lv):
                continue
            if s.highway == "elevator":
                m = "elevator"
            elif s.mechanical:
                m = "escalier mécanique"
            elif s.n_treads is None:
                m = "escalier sans step_count"
            else:
                continue
            finding[(min(s.lv), max(s.lv))].add(m)
        chain = best_chain(edges, bottom, SURFACE)
        lb, lb_set = bound_inf(edges, bottom, SURFACE)
        complete = bool(chain)
        pairs = chain if complete else lb_set
        depth = sum(edges[c] for c in pairs)
        ids = [i for c in pairs for _, i in by[c]]
        n_esc = len(ids)
        sigma = max(1.0, 0.12 * depth + 0.5 * len(pairs)) if pairs else None
        # levels not covered in [bas, 0]
        covered = [(lo, hi) for lo, hi in pairs]
        holes = []
        lvl = sorted({bottom, SURFACE} | {x for c in covered for x in c}
                     | {x for k in finding for x in k if bottom <= x <= SURFACE})
        for a, b in zip(lvl[:-1], lvl[1:]):
            if not any(lo <= a and b <= hi for lo, hi in covered):
                via = sorted({m for (lo, hi), ms in finding.items() if lo <= a and b <= hi for m in ms})
                holes.append({"from": b, "to": a, "observed_links": via})
        d["status"] = "complete" if complete else ("incomplete" if pairs else "aucun couple mesure")
        if not pairs:
            d["holes"] = holes
            continue
        res.append({
            "id": f"escaliers_osm_{r.station_id}_{r.line.replace(' ', '')}",
            "station_id": r.station_id, "line": r.line, "measured_object": "platform",
            "depth_m": round(depth, 2) if complete else None,
            "sigma": round(sigma, 2) if complete else None,
            "complete": complete,
            "lower_bound_m": round(depth, 2),
            "range_tread_m": [round(depth / H_TREAD * H_MIN, 2), round(depth / H_TREAD * H_MAX, 2)],
            "n_stairs": n_esc,
            "floor_levels": [[lo, hi] for lo, hi in pairs],
            "height_difference_by_pair_m": {f"{lo};{hi}": round(edges[(lo, hi)], 2) for lo, hi in pairs},
            "floor_level_platform": bottom, "floor_level_surface": SURFACE,
            "floor_levels_multiple_platform": len(set(q_lv)) > 1,
            "floor_levels_entrances_osm": in_lv,
            "holes": holes,
            "osm_ids": ids,
            "method": "floor_level_converted",
            "rule": "nombre de marches OSM x hauteur de marche type",
            "gauge": "pieton_marche_hauteur (0,16 m ; 0,14 à 0,18)",
            "source_id": "osm_reseau_escaliers_ascenseurs",
            "republishable": "yes",
        })

    with open(OUT / "depths.jsonl", "w", encoding="utf-8") as f:
        for x in res:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    dg = pd.DataFrame(diag)
    dg.to_json(OUT / "diagnostic_stations.jsonl", orient="records", lines=True, force_ascii=False)

    # coverage by station_id (all lines)
    esc_ok = esc[esc.highway == "steps"]
    pr = pd.DataFrame(res)
    cov = {
        "n_station_line": len(st), "n_stations": int(st.station_id.nunique()),
        "kept_stairs": int((esc.highway == "steps").sum()),
        "kept_elevators": int((esc.highway == "elevator").sum()),
        "escalators": int(esc_ok.mechanical.sum()),
        "stairs_with_step_count": int(esc_ok.n_treads.notna().sum()),
        "stairs_with_level": int(esc_ok.lv.notna().sum()),
        "stairs_level_non_numeric": int((esc_ok.level.notna() & esc_ok.lv.isna()).sum()),
        "stations_with_stairs": int(dg[dg.n_steps > 0].station_id.nunique()),
        "stations_with_step_count": int(dg[dg.n_steps_sc > 0].station_id.nunique()),
        "stations_with_level": int(dg[dg.n_steps_level > 0].station_id.nunique()),
        "stations_with_fixed_sc_and_2_floor_levels": int(dg[dg.n_fixed_sc_2niv > 0].station_id.nunique()),
        "station_line_platform_with_level": int((dg.status != "quai sans level").sum()),
        "station_line_underground_platform_level": int(dg.status.isin(["complete", "incomplete", "aucun couple mesure"]).sum()),
        "station_line_complete": int((dg.status == "complete").sum()),
        "stations_complete": int(dg[dg.status == "complete"].station_id.nunique()),
        "station_line_incomplete": int((dg.status == "incomplete").sum()),
        "station_line_none_pair": int((dg.status == "aucun couple mesure").sum()),
        "statuses": dg.status.value_counts(dropna=False).to_dict(),
    }
    json.dump(cov, open(OUT / "cover.json", "w"), ensure_ascii=False, indent=1)

    # validation
    ref = references()
    mod = depth_model()
    v = pr.merge(mod, on=["station_id", "line"], how="left").merge(ref, on=["station_id", "line"], how="left")
    v["depth_platform_model_m"] = v.depth_rail_model_m - 1.0
    v["err_stairs"] = v.depth_m - v.ref_platform_m
    v["err_model"] = v.depth_platform_model_m - v.ref_platform_m
    v["err_bound"] = v.lower_bound_m - v.ref_platform_m
    v.drop(columns=["osm_ids", "holes", "height_difference_by_pair_m"]).to_csv(OUT / "validation.csv", index=False)
    print(json.dumps(cov, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
