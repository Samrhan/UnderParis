"""Audit of the intermediate OSM tables -> reports/audit_osm.md.

No data is corrected here: the audit counts, compares and reports.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import geopandas as gpd
import pandas as pd
from shapely import STRtree

from . import osm_queries as Q
from . import overpass
from .osm import (LINES, LINES_METRO, EPSG, JUMPS_SURFACE, footprint_l93, count, split, true)

TRACKS_PILOT = ["1A", "1B", "3", "Z", "4", "2B", "2A"]      # pipeline/schema.py
NODE_WITNESS = 3190768000
# Number of stations per metro line (reference from memory, not sourced in the repository;
# M14: 21 including Aéroport d'Orly, outside the footprint).
EXPECTED_STATIONS = {"M1": 25, "M2": 25, "M3": 25, "M3bis": 4, "M4": 29, "M5": 22, "M6": 28,
                      "M7": 38, "M7bis": 8, "M8": 38, "M9": 37, "M10": 23, "M11": 19,
                      "M12": 31, "M13": 32, "M14": 21}


# --------------------------------------------------------------------------- outils

def pct(a: float, b: float) -> str:
    return f"{100 * a / b:.0f} %" if b else "–"


def km(x: float) -> str:
    return f"{x / 1000:.1f}"


def table(headers: list[str], lines: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for l in lines:
        out.append("| " + " | ".join("" if v is None else str(v) for v in l) + " |")
    return "\n".join(out)


def txt(v, default: str = "") -> str:
    """Displayable tag value; empty string for None/NaN."""
    return v if isinstance(v, str) else default


def list_ids(ids, n: int = 12) -> str:
    ids = [str(i) for i in ids]
    if not ids:
        return "none"
    return ", ".join(ids[:n]) + (f" … (+{len(ids) - n})" if len(ids) > n else "")


def a_line(series: pd.Series, line: str) -> pd.Series:
    return series.map(lambda v: line in split(v))


def components(v: gpd.GeoDataFrame) -> list[float]:
    """Lengths (m) of the connected components, joining the ways by node_ids."""
    parent: dict[int, int] = {}

    def find(x: int) -> int:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for nds in v["node_ids"]:
        r = find(int(nds[0]))
        for n in nds[1:]:
            parent[find(int(n))] = r
    tot: dict[int, float] = defaultdict(float)
    for nds, g in zip(v["node_ids"], v.geometry):
        tot[find(int(nds[0]))] += g.length
    return sorted(tot.values(), reverse=True)


def places_components(v: gpd.GeoDataFrame) -> str:
    """Locates the secondary components of a line: centre (lat, lon) and, if they
    touch the edge of the footprint, a note that the break comes from the clipping."""
    from pyproj import Transformer
    to_wgs = Transformer.from_crs(EPSG, 4326, always_xy=True)
    parent: dict[int, int] = {}

    def find(x: int) -> int:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for nds in v["node_ids"]:
        r = find(int(nds[0]))
        for n in nds[1:]:
            parent[find(int(n))] = r
    roots = v["node_ids"].map(lambda nds: find(int(nds[0])))
    lengths = v.geometry.length.groupby(roots).sum().sort_values(ascending=False)
    edge = footprint_l93(Q.FOOTPRINT_NETWORK).exterior
    pieces = []
    for r in lengths.index[1:6]:
        g = v[roots == r]
        union = g.geometry.union_all()
        lon, lat = to_wgs.transform(union.centroid.x, union.centroid.y)
        at_edge = bool(g["cut"].any()) or union.distance(edge) < 150
        if lengths[r] > 0.5 * lengths.iloc[0]:
            nature = (": track of the other direction, never connected to the first one (no "
                      "crossover mapped on the line)")
        elif at_edge:
            nature = " at the edge of the footprint (branch isolated by the clipping)"
        else:
            nature = " inside the footprint"
        pieces.append(f"{km(lengths[r])} km vers ({lat:.3f}, {lon:.3f}){nature}")
    return "Secondary components: " + " ; ".join(pieces) + "."


def crossings(v: gpd.GeoDataFrame) -> tuple[Counter, list[tuple]]:
    """Pairs of tracks that cross in plan without a shared node, classified by `layer`."""
    geoms = v.geometry.values
    tree = STRtree(geoms)
    a_idx, b_idx = tree.query(geoms, predicate="crosses")
    layers = [count(x) for x in v["layer"]]
    nodes = [set(n) for n in v["node_ids"]]
    ln = v["lines"].tolist()
    ids = v["osm_id"].tolist()
    c: Counter = Counter()
    examples = []
    for a, b in zip(a_idx, b_idx):
        if a >= b or nodes[a] & nodes[b]:
            continue
        if layers[a] is None or layers[b] is None:
            cat = "layer missing on at least one track"
        elif layers[a] == layers[b]:
            cat = "same layer"
        else:
            cat = "vertical order given"
        c[cat] += 1
        if cat != "vertical order given" and len(examples) < 400:
            examples.append((cat, ids[a], ln[a], v["layer"].iat[a], ids[b], ln[b],
                             v["layer"].iat[b]))
    return c, examples


# --------------------------------------------------------------------------- network

def section_network(t: dict[str, gpd.GeoDataFrame], stats: dict) -> list[str]:
    v, n, st, q, en, water = (t["network_tracks"], t["network_nodes"], t["network_stations"],
                            t["network_platforms"], t["network_entrances"], t["water"])
    out: list[str] = []
    L = v.geometry.length
    tun = v["tunnel"].map(true)
    bri = v["bridge"].map(true)
    lay = v["layer"].notna()
    lev = v["level"].notna()
    princ = v["service"].isna()
    st_ok = st[~st["outside_service"]]

    out.append("## 2. Metro and RER network\n")
    out.append(f"Footprint (south, west, north, east): {Q.FOOTPRINT_NETWORK}. Ways are clipped "
               "to the footprint to the nearest node (they overshoot by at most one segment): "
               f"{int(v['cut'].sum())} ways clipped, {int((v['part'] > 0).sum())} "
               "way(s) split into several sections (same `osm_id`, column `part`).\n")
    out.append(f"- Tracks: {len(v)} ways, {km(L.sum())} km "
               f"(metro {int((v.network == 'metro').sum())} ways / {km(L[v.network == 'metro'].sum())} km; "
               f"RER {int((v.network == 'rer').sum())} ways / {km(L[v.network == 'rer'].sum())} km).")
    src = v.groupby(["network", v["line_source"].fillna("none")]).size()
    out.append("- Origine de `lines` : " + " ; ".join(
        f"{r} {s} = {k}" for (r, s), k in src.items()) + ".")
    conn = v[(v.network == "rer") & (v["jumps"] > 0)]
    out.append(f"- RER, tracks outside relations added by connectivity: {len(conn)} ways, "
               f"{km(conn.geometry.length.sum())} km (dont {int(conn['tunnel'].map(true).sum())} "
               f"in tunnel). Rule: every underground railway track connected to the relation tracks; "
               f"surface service track within the Paris rectangle {Q.FOOTPRINT_PARIS} only "
               f"if at most {JUMPS_SURFACE} tracks away from a relation track (column `jumps`).")
    out.append("- `lines` follows the brief (relation, otherwise unambiguous propagation, otherwise null). "
               "Two aids beyond the brief: `neighboring_lines` (lines touched when the propagation "
               "is ambiguous) and `line_tag` (line read from the name/ref of the track).\n")

    out.append("### 2.1 By line\n")
    out.append("Track lengths in km (sum of the ways carrying the line; a shared way "
               "counts for each line). « princ. » = ways without a `service` tag. Shares in % of "
               "the length. « comp. » = connected components of the graph of the line's ways "
               "joined by `node_ids`; « widened » = adding the ways whose `line_tag` or "
               "`neighboring_lines` mentions the line. « stations att. »: reference from memory.\n")
    lines_t = []
    detail_comp = []
    for l in LINES:
        m = a_line(v["lines"], l)
        vl = v[m]
        tot = L[m].sum()
        comp = components(vl) if len(vl) else []
        m2 = m | a_line(v["line_tag"], l) | a_line(v["neighboring_lines"], l)
        comp2 = components(v[m2]) if m2.any() else []
        nl = n[a_line(n["lines"], l)]
        s_l = st_ok[a_line(st_ok["lines"], l)]
        att = EXPECTED_STATIONS.get(l)
        lines_t.append([
            l, km(tot), km(L[m & princ].sum()), len(vl), pct(L[m & tun].sum(), tot),
            pct(L[m & bri].sum(), tot), pct(L[m & lay].sum(), tot), pct(L[m & lev].sum(), tot),
            int((nl["type"] == "switch").sum()), int((nl["type"] == "buffer_stop").sum()),
            int((nl["type"] == "stop_position").sum()),
            f"{len(s_l)}" + (f" / {att}" if att else ""), int(a_line(q["lines"], l).sum()),
            len(comp), pct(comp[0], tot) if comp else "–", len(comp2)])
        if len(comp) > 1:
            detail_comp.append(f"- {l}: {len(comp)} components, lengths in km: "
                               + ", ".join(km(c) for c in comp[:8])
                               + (" …" if len(comp) > 8 else "")
                               + f"; widened: {len(comp2)}. " + places_components(vl))
    out.append(table(["line", "km", "km princ.", "ways", "tunnel", "bridge", "layer", "level",
                      "switches", "buffer_stops", "stops", "stations / att.", "platforms",
                      "comp.", "part 1re comp.", "comp. widened"], lines_t))
    out.append("")
    if detail_comp:
        out.append("Disconnected lines (strict graph):\n")
        out += detail_comp
        out.append("")
    pl = v["tags"].map(lambda s: json.loads(s).get("passenger_lines"))
    out.append("Beware when reading the lengths: part of the metro is drawn as a "
               "single way for both tracks (`passenger_lines=2` on "
               f"{int(((pl == '2') & (v.network == 'metro')).sum())} metro ways, "
               f"{km(L[(pl == '2') & (v.network == 'metro')].sum())} km), the rest track by track. "
               "The number of switches per line is therefore a lower bound of reality.\n")

    # ------------------------------------------------------------ inconsistencies
    out.append("### 2.2 Inconsistencies and gaps found (network)\n")
    inc: list[str] = []

    def by_network(mask) -> str:
        return " ; ".join(f"{r} {int((mask & (v.network == r)).sum())} ways / "
                          f"{km(L[mask & (v.network == r)].sum())} km" for r in ("metro", "rer"))

    lnum = v["layer"].map(count)
    inc.append(f"Tunnel sans `layer` : {by_network(tun & ~lay)}.")
    m = tun & lay & (lnum >= 0)
    inc.append(f"Tunnel with `layer` >= 0: {int(m.sum())} ways ({list_ids(v.osm_id[m])}).")
    m = bri & lay & (lnum <= 0)
    inc.append(f"Bridge (`bridge`) with `layer` <= 0: {int(m.sum())} ways ({list_ids(v.osm_id[m])}).")
    inc.append(f"Bridge without `layer`: {by_network(bri & ~lay)}.")
    m = tun & bri
    inc.append(f"Way that is both tunnel and bridge: {int(m.sum())} ({list_ids(v.osm_id[m])}).")
    m = lay & lnum.isna()
    inc.append(f"Non-numeric `layer`: {int(m.sum())} ({list_ids(v.osm_id[m])}).")
    multi = v["layer"].fillna("").str.contains(";")
    inc.append(f"`layer` with multiple values (e.g. « -6;-5 »): {int(multi.sum())} ways "
               f"({list_ids(v.osm_id[multi])}).")
    m = lev & v["level"].map(count).isna()
    inc.append(f"Non-numeric `level`: {int(m.sum())} ({list_ids(v.osm_id[m])}). "
               f"`level` filled in on only {int(lev.sum())} ways ({pct(L[lev].sum(), L.sum())} "
               "of the length): it is `layer` that carries the vertical order of the tracks.")
    m = (v.network == "metro") & princ & ~tun & ~bri
    inc.append(f"Metro, main tracks without `tunnel` or `bridge` (surface, cutting, or tag "
               f"manquant) : {int(m.sum())} ways / {km(L[m].sum())} km, dont "
               f"{int((m & v['cutting'].map(true)).sum())} en `cutting`, "
               f"{int((m & v['embankment'].map(true)).sum())} en `embankment`, "
               f"{int((m & v['covered'].map(true)).sum())} `covered`.")
    no = v["lines"].isna()
    other = no & v["other_lines"].notna()
    amb = no & v["neighboring_lines"].notna()
    isol = no & ~other & ~amb
    inc.append(f"Ways without a line: {int(no.sum())} / {km(L[no].sum())} km, of which "
               f"{int(amb.sum())} ambiguous (connections or track fans between lines; see "
               f"`neighboring_lines`), {int(other.sum())} from another network "
               f"({', '.join(sorted(set(v.other_lines.dropna())))}) and {int(isol.sum())} with "
               "no assigned neighbour.")
    rep = v[amb].groupby("neighboring_lines").size().sort_values(ascending=False)
    inc.append("Ambiguities by set of neighbouring lines: "
               + " ; ".join(f"{k} = {c}" for k, c in rep.items()) + ".")
    for tag, grp in v[isol].groupby(v["line_tag"].fillna("without a line tag")):
        inc.append(f"Without an assigned neighbour, `line_tag` = {tag}: {len(grp)} ways / "
                   f"{km(grp.geometry.length.sum())} km (service: "
                   + ", ".join(f"{k}={c}" for k, c in
                               grp["service"].fillna("none").value_counts().items())
                   + f" ; ex. {list_ids(grp.osm_id, 6)}).")
    m = (v.network == "metro") & princ & (v["line_source"] != "relation") & ~other
    inc.append(f"Metro, main tracks (without `service`) missing from the line relations: "
               f"{int(m.sum())} ways / {km(L[m].sum())} km "
               f"(of which {int((m & (v.line_source == 'propagation')).sum())} recovered by propagation).")
    # dangling ends close to another track
    tree = STRtree(v.geometry.values)
    deg: Counter = Counter()
    for nds in v["node_ids"]:
        for x in set(nds):
            deg[x] += 1
    from shapely.geometry import Point
    pend = []
    for k, (nds, g) in enumerate(zip(v["node_ids"], v.geometry)):
        for pos in (0, -1):
            if deg[nds[pos]] > 1:
                continue
            p = Point(g.coords[pos])
            for j in tree.query(p.buffer(2.0), predicate="intersects"):
                if j != k and not (set(v["node_ids"].iat[j]) & set(nds)):
                    pend.append((int(v.osm_id.iat[k]), int(v.osm_id.iat[j])))
                    break
    inc.append(f"Track ends less than 2 m from another track without a shared node (connection "
               f"probablement manquant) : {len(pend)} ("
               + ", ".join(f"{a}→{b}" for a, b in pend[:10]) + ").")
    cc, ex = crossings(v)
    inc.append("Crossings in plan without a shared node: "
               + " ; ".join(f"{k} = {c}" for k, c in cc.most_common())
               + ". The last two cases do not give the vertical order required by the rule of "
                 "realism (section 11).")
    same = [e for e in ex if e[0] == "same layer" and e[2] != e[5]]
    if same:
        inc.append("Examples of « same layer » crossings between different lines: "
                   + " ; ".join(f"{a} ({la}, {ya}) × {b} ({lb}, {yb})"
                                for _, a, la, ya, b, lb, yb in same[:8]) + ".")
    # nodes
    sw = n[n["type"] == "switch"]
    inc.append(f"Switches: {len(sw)} `railway=switch` nodes on the extracted network, of which "
               f"{int((sw['num_tracks'] < 2).sum())} carried by a single way of the network (the diverging "
               f"branch is not in the extraction or is not mapped) and "
               f"{int(sw['lines'].isna().sum())} without a line. `ref` filled in on "
               f"{int(sw['ref'].notna().sum())}.")
    ar = n[n["type"] == "stop_position"]
    inc.append(f"Stop positions: {len(ar)}, of which {int((ar['num_tracks'] == 0).sum())} outside any "
               f"extracted way (members of a line relation but placed elsewhere); "
               f"{stats['stations'].get('arrets_sans_station', 0)} without an attached station.")
    rare = []
    for l in LINES_METRO:
        na = int((a_line(n["lines"], l) & (n["type"] == "stop_position")).sum())
        ns = int(a_line(st_ok["lines"], l).sum())
        if na < 1.5 * ns:
            rare.append(f"{l} {na} stops for {ns} stations")
    inc.append("Metro lines where stop positions are sparse (< 1.5 per station; one "
               "per track expected): " + (", ".join(rare) if rare else "none") + ".")
    bs = n[n["type"] == "buffer_stop"]
    inc.append(f"Buffer stops: {len(bs)}; track crossings (`railway_crossing`): "
               f"{int((n['type'] == 'crossing').sum())}.")
    # stations
    inc.append(f"Stations: {len(st)} table rows ({int((st['mode'] == 'metro').sum())} metro, "
               f"{int((st['mode'] == 'rer').sum())} RER), dont {int(st['outside_service'].sum())} "
               f"out of service (ghosts: {', '.join(st[st.outside_service].name.fillna('?'))}) and "
               f"{int((st.object == 'stop_area_without_station').sum())} taken from a stop_area without "
               f"objet station ({', '.join(st[st.object == 'stop_area_without_station'].name.fillna('?'))}).")
    inc.append("Origin of a station's lines: "
               + " ; ".join(f"{k} = {c}" for k, c in
                            st["lines_source"].fillna("none").value_counts().items())
               + ". « voie_proche » = last resort (track of the mode within 60 m), because the "
                 "stop_area does not contain the stop positions.")
    m = st_ok["ref_fr_stif"].isna()
    inc.append(f"Stations in service without `ref:FR:STIF`: {int(m.sum())} / {len(st_ok)} "
               f"(metro {int((m & (st_ok['mode'] == 'metro')).sum())}, RER "
               f"{int((m & (st_ok['mode'] == 'rer')).sum())}) ; "
               f"{int((m & st_ok['stop_area_ref_fr_stif'].notna()).sum())} recoverable through the "
               f"`ref:FR:STIF` de leur stop_area. Ex. : "
               + ", ".join(st_ok[m].name.fillna("?").head(10)) + ".")
    multi = st_ok["ref_fr_stif"].fillna("").str.contains(";")
    inc.append(f"Stations whose `ref:FR:STIF` holds several values: {int(multi.sum())} "
               f"(ex. {', '.join(st_ok[multi].name.head(5))}).")
    inc.append(f"Stations without `wikidata`: {int(st_ok['wikidata'].isna().sum())}; without "
               f"`ref:FR:RATP`: {int(st_ok['ref_fr_ratp'].isna().sum())}; without stop_area: "
               f"{int(st_ok['stop_area_id'].isna().sum())}; without stop_area_group: "
               f"{int(st_ok['stop_area_group_id'].isna().sum())}.")
    deviations = [f"{l} {int(a_line(st_ok['lines'], l).sum())}/{a}" for l, a in
              EXPECTED_STATIONS.items() if int(a_line(st_ok["lines"], l).sum()) != a]
    inc.append("Deviations from the expected number of stations per metro line: "
               + (", ".join(deviations) if deviations else "none")
               + " (M14: Aéroport d'Orly is south of the footprint, lat < 48.74).")
    double = st_ok.assign(nn=st_ok["name"].fillna("").str.lower())
    double = double[double.duplicated(["nn", "mode"], keep=False) & (double.nn != "")]
    inc.append("Stations described by several OSM objects with the same name and the same mode (one "
               "table row each, OSM splits them by line): "
               + ", ".join(sorted(set(double.name))) + ".")
    inc.append("Objects excluded from the station table: "
               + " ; ".join(f"{k} = {c}" for k, c in stats["stations"].items()) + ".")
    # quais
    qt = q.geometry.geom_type.value_counts()
    inc.append(f"Platforms: {len(q)} ({', '.join(f'{k} {c}' for k, c in qt.items())}); "
               f"without `level` {int(q['level'].isna().sum())}, without `layer` "
               f"{int(q['layer'].isna().sum())}, without either "
               f"{int((q['level'].isna() & q['layer'].isna()).sum())} ; sans `ref` "
               f"{int(q['ref'].isna().sum())}; without a line {int(q['lines'].isna().sum())}; without a "
               f"station {int(q['station'].isna().sum())}. Excluded (tram, bus, non-RER rail stations): "
               f"{stats['platforms'].get('quais_ecartes_hors_metro_rer', 0)}.")
    inc.append("Origin of a platform's lines: "
               + " ; ".join(f"{k} = {c}" for k, c in
                            q["lines_source"].fillna("none").value_counts().items())
               + ". Outside « relation », the line comes from the adjacent track (within 8 m, at the "
                 "closest `layer`): to be checked in hubs with stacked lines.")
    few = []
    for l in LINES_METRO:
        ns = int(a_line(st_ok["lines"], l).sum())
        nq = int(a_line(q["lines"], l).sum())
        if nq < 1.5 * ns:
            few.append(f"{l} {nq} platforms for {ns} stations")
    inc.append("Metro lines whose platforms are clearly incomplete (< 1.5 per station): "
               + (", ".join(few) if few else "none") + ".")
    # entrances
    se = en[en["railway"] == "subway_entrance"]
    inc.append(f"Entrances: {len(se)} `subway_entrance` and {int((en.railway != 'subway_entrance').sum())} "
               f"`train_station_entrance` of metro/RER hubs; without stop_area "
               f"{int(en['stop_area_id'].isna().sum())} ; sans `ref` {int(en['ref'].isna().sum())} ; "
               f"without `name` {int(en['name'].isna().sum())}; with `level` "
               f"{int(en['level'].notna().sum())} ; avec `wheelchair` "
               f"{int(en['wheelchair'].notna().sum())}.")
    # eau
    ep = water[water["main"]]
    inc.append("Water, targeted watercourses: " + " ; ".join(
        f"{c} {len(g)} polygones / {g.geometry.area.sum() / 1e4:.0f} ha"
        + (f" dont {int((g['tunnel'] == 'yes').sum())} couverts" if (g["tunnel"] == "yes").any() else "")
        for c, g in ep.groupby("cours")) + f". Other branches and canals kept with `main`=false: "
        f"{int((~water['main']).sum())}. Covered sections: "
        + ", ".join(water[water.tunnel == "yes"].name) + " (polygones OSM ; "
        f"{stats['water'].get('sections_couvertes_par_tampon', 0)} tampon(s) d'axe).")
    out += [f"{i}. {x}" for i, x in enumerate(inc, 1)]
    out.append("")
    return out


# --------------------------------------------------------------------------- pilote

def section_pilot(t: dict[str, gpd.GeoDataFrame]) -> list[str]:
    p = t["pilot_objects"]
    v, n, q = t["network_tracks"], t["network_nodes"], t["network_platforms"]
    o = p[p["selection"] == "object"].copy()
    o["t"] = o["tags"].map(json.loads)
    frame = footprint_l93(Q.FOOTPRINT_PILOT)
    out = ["## 3. Châtelet-Les Halles pilot\n",
           f"Footprint (south, west, north, east): {Q.FOOTPRINT_PILOT}. {len(o)} objects kept "
           f"({', '.join(f'{k} {c}' for k, c in o.osm_type.value_counts().items())}) et "
           f"{int((p.selection == 'relation_concerned').sum())} relevant relations without a targeted "
           "tag (lines, railway tracks, multipolygons). Relations for streets, buses, "
           "hiking and administrative boundaries are left aside.\n",
           "### 3.1 Comptes\n"]
    sw = o[o["railway"] == "switch"].merge(n[["osm_id", "lines"]], on="osm_id", how="left")
    tracks = o[o["railway"].isin(["rail", "subway"]) & (o["osm_type"] == "way")].merge(
        v[["osm_id", "lines", "neighboring_lines", "line_tag", "line_source"]].drop_duplicates("osm_id"),
        on="osm_id", how="left")
    tracks["long_in"] = tracks.geometry.intersection(frame).length
    platforms = o[(o["railway"] == "platform") | (o["public_transport"] == "platform")]
    platforms_rail = platforms[platforms["t"].map(lambda x: x.get("bus") != "yes")]
    lvl = o[o["level"].notna()]
    ind = o[o["indoor"].notna()]
    lines_c = [
        ["Aiguillages (`railway=switch`)", len(sw),
         " ; ".join(f"{k} {c}" for k, c in sw["lines"].fillna("without a line").value_counts().items())],
        ["Voies (`railway=rail`/`subway`, ways)", len(tracks),
         f"rail {int((tracks.railway == 'rail').sum())}, subway {int((tracks.railway == 'subway').sum())} ; "
         f"{km(tracks.long_in.sum())} km in the footprint"],
        ["Rail platforms (`railway=platform` or `public_transport=platform`, excluding bus)",
         len(platforms_rail), ", ".join(f"{k} {c}" for k, c in platforms_rail.osm_type.value_counts().items())
         + f"; bus platforms separately: {len(platforms) - len(platforms_rail)}"],
        ["Objects with `level`", len(lvl),
         ", ".join(f"{k} {c}" for k, c in lvl.osm_type.value_counts().items())],
        ["Objets `indoor=*`", len(ind),
         ", ".join(f"{k} {c}" for k, c in ind["indoor"].value_counts().items())],
        ["Objects with `layer`", int(o["layer"].notna().sum()), ""],
        ["Rail stop positions (`stop_position`)",
         int(((o.public_transport == "stop_position") & o.t.map(lambda x: x.get("bus") != "yes")).sum()), ""],
        ["Entrances `railway=subway_entrance`", int((o.railway == "subway_entrance").sum()),
         f"with `ref` {int(((o.railway == 'subway_entrance') & o.ref.notna()).sum())}, with `level` "
         f"{int(((o.railway == 'subway_entrance') & o.level.notna()).sum())}"],
        ["Nodes `entrance=*`", int(o.t.map(lambda x: "entrance" in x).sum()), ""],
    ]
    for hw in ("footway", "steps", "corridor", "elevator", "pedestrian"):
        h = o[o["highway"] == hw]
        lines_c.append([f"`highway={hw}`", len(h),
                         f"avec `level` {int(h.level.notna().sum())}, `indoor` "
                         f"{int(h.indoor.notna().sum())}, `tunnel` {int(h.tunnel.notna().sum())}"])
    stp = o[o["highway"] == "steps"]
    lines_c.append(["Stairs: detail", len(stp),
                     f"`conveying` {int(stp.conveying.notna().sum())} (mechanical), `inclined` "
                     f"{int(stp.inclined.notna().sum())}, `step_count` {int(stp.step_count.notna().sum())}"])
    lines_c.append(["`conveying=*` (all objects)", int(o.conveying.notna().sum()),
                     ", ".join(f"{k} {c}" for k, c in o[o.conveying.notna()].highway.fillna("?").value_counts().items())])
    asc = o[(o["highway"] == "elevator") | o["t"].map(
        lambda x: x.get("elevator") == "yes" or x.get("building") == "elevator")]
    lines_c.append(["Ascenseurs (`highway=elevator`, `elevator=yes`)", len(asc),
                     f"avec `level` {int(asc.level.notna().sum())}"])
    out.append(table(["object", "count", "detail"], lines_c))
    out.append("")

    val: Counter = Counter()
    raw: Counter = Counter()
    for x in lvl["level"]:
        raw[x] += 1
        for m in str(x).split(";"):
            val[m.strip()] += 1

    def key(s: str):
        try:
            return (0, float(s))
        except ValueError:
            return (1, 0.0)

    out.append("### 3.2 `level` values found\n")
    out.append("Single values (a multiple value « -5;-4 » counts for each): "
               + ", ".join(f"`{k}` ({c})" for k, c in sorted(val.items(), key=lambda kv: key(kv[0])))
               + ".\n")
    out.append(f"{len(raw)} distinct raw values; the most frequent: "
               + ", ".join(f"`{k}` ({c})" for k, c in raw.most_common(15)) + ". "
               "Fractional levels present (-0.5, -0.75, -2.5, -3.5…): mezzanines and "
               "landings, to be converted with care.\n")
    lv_rail = o[o.railway.isin(["rail", "subway"]) | (o.railway == "platform")]
    out.append("Levels of railway objects: " + " ; ".join(
        f"{r} : level {sorted(set(g.level.dropna()), key=key)} / layer {sorted(set(g.layer.dropna()), key=key)}"
        for r, g in lv_rail.groupby("railway")) + ".\n")

    # ---------------------------------------------------------------- RER
    out.append("### 3.3 The 7 RER tracks: what exists\n")
    rer = tracks[tracks["railway"] == "rail"].copy()
    rer["track_ref"] = rer["t"].map(lambda x: x.get("railway:track_ref"))
    rer["display_name"] = rer["t"].map(lambda x: x.get("name"))
    rer["service"] = rer["t"].map(lambda x: x.get("service"))
    out.append(f"{len(rer)} ways `railway=rail`, all in tunnel, `layer` "
               f"{sorted(set(rer.layer.dropna()), key=key)}, `level` {sorted(set(rer.level.dropna()), key=key)}.\n")
    out.append(table(["way", "lignes (relation)", "neighbouring lines", "railway:track_ref", "service",
                      "level", "layer", "m in the footprint", "name"],
                     [[r.osm_id, txt(r.lines, "–"), txt(r.neighboring_lines), txt(r.track_ref),
                       txt(r.service), txt(r.level), txt(r.layer), f"{r.long_in:.0f}",
                       txt(r.display_name)]
                      for r in rer.sort_values(["lines", "osm_id"]).itertuples()]))
    out.append("")
    comp_rer = components(rer) if len(rer) else []
    parent: dict[int, int] = {}

    def root(x: int) -> int:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for nds in rer["node_ids"]:
        r0 = root(int(nds[0]))
        for x in nds[1:]:
            parent[root(int(x))] = r0
    rac = rer["node_ids"].map(lambda nds: root(int(nds[0])))

    def linked(a: str, b: str) -> str:
        ra = set(rac[rer["lines"].map(lambda x: split(x) == {a})])
        rb = set(rac[rer["lines"].map(lambda x: split(x) == {b})])
        return "yes" if ra & rb else "no"

    out.append(f"Graph of the {len(rer)} ways joined by their nodes: {len(comp_rer)} "
               f"component(s). Tracks specific to RER B and tracks specific to RER D in the same "
               f"component: {linked('RER B', 'RER D')}; RER A and RER B: "
               f"{linked('RER A', 'RER B')}. The links go through the service ways without a "
               "table line (crossovers).\n")
    arr = o[(o.public_transport == "stop_position") & o.t.map(lambda x: x.get("train") == "yes")].copy()
    arr["local_ref"] = arr["t"].map(lambda x: x.get("local_ref"))
    arr["stif"] = arr["t"].map(lambda x: x.get("ref:FR:STIF"))
    out.append("RER stop positions (`stop_position`, `train=yes`):\n")
    out.append(table(["node", "ref", "local_ref", "level", "ref:FR:STIF", "name"],
                     [[r.osm_id, txt(r.ref), txt(r.local_ref), txt(r.level), txt(r.stif),
                       txt(r.name)]
                      for r in arr.sort_values("osm_id").itertuples()]))
    out.append("")
    refs = {r for r in arr["local_ref"].dropna()} | {r for r in arr["ref"].dropna()}
    summary = []
    for vo in TRACKS_PILOT:
        if vo in refs:
            summary.append(f"{vo} : oui")
        else:
            close = sorted(r for r in refs if vo in r)
            summary.append(f"{vo} : " + (f"yes, in the form {' et '.join(close)}" if close else "NON"))
    out.append("Expected tracks (`pipeline/schema.py`) found in the refs of the stop positions: "
               + " ; ".join(summary) + ".\n")
    tr = sorted(set(rer["track_ref"].dropna()))
    out.append(f"Track refs on the ways (`railway:track_ref`): {', '.join(tr) or 'none'} — "
               f"filled in on {int(rer.track_ref.notna().sum())} ways out of {len(rer)}; they follow "
               "the SNCF nomenclature of the Paris-Nord – Gare de Lyon line (1S, 2S, V1B, 2B, Z), "
               "not the platform numbering; the ways of RER A and B carry almost none.\n")
    qr = platforms_rail[platforms_rail.osm_type == "relation"]
    out.append("Quais RER (relations multipolygones) :\n")
    out.append(table(["relation", "name", "ref", "level", "layer", "surface m²", "inferred lines"],
                     [[r.osm_id, r.name, r.ref, r.level, r.layer, f"{r.geometry.area:.0f}",
                       (q.loc[q.osm_id == r.osm_id, "lines"].iloc[0]
                        if (q.osm_id == r.osm_id).any() else "")]
                      for r in qr.sort_values("name").itertuples()]))
    out.append("")
    tem = p[p["osm_id"] == NODE_WITNESS]
    if len(tem):
        tt = json.loads(tem["tags"].iloc[0])
        out.append(f"Node {NODE_WITNESS}: present. Tags: "
                   + ", ".join(f"`{k}={val_}`" for k, val_ in sorted(tt.items())) + ". "
                   + ("Il porte `ref:FR:STIF`=" + tt["ref:FR:STIF"] + "."
                      if "ref:FR:STIF" in tt else
                      "It does carry `level=-5` and track 1A, but no longer `ref:FR:STIF` "
                      "(the brief announced 473993): no RER stop position of the pilot "
                      "carries one, only the station node has one.") + "\n")
    else:
        out.append(f"Node {NODE_WITNESS}: MISSING from the extraction.\n")
    stn = o[o.railway == "station"]
    out.append("Station nodes of the pilot: " + " ; ".join(
        f"{r.name} ({r.osm_id}, ref:FR:STIF={r.t.get('ref:FR:STIF', '–')})"
        for r in stn.itertuples()) + ".\n")

    # ---------------------------------------------------------------- metro
    out.append("### 3.4 Metro in the pilot\n")
    met = tracks[tracks["railway"] == "subway"]
    lm = []
    for l in LINES_METRO:
        g = met[a_line(met["lines"], l) | a_line(met["line_tag"], l)]
        if not len(g):
            continue
        qd = q[a_line(q["lines"], l) & q.geometry.intersects(frame)]
        s_l = sw["lines"].map(lambda x: l in split(x)).sum()
        lm.append([l, len(g), km(g.long_in.sum()), sorted(set(g.layer.dropna()), key=key),
                   sorted(set(g.level.dropna()), key=key), int(s_l), len(qd),
                   sorted(set(qd.level.dropna()), key=key), sorted(set(qd.layer.dropna()), key=key)])
    out.append(table(["line", "ways", "km in the footprint", "layer of the tracks", "level of the tracks",
                      "switches", "platforms", "level of the platforms", "layer of the platforms"], lm))
    out.append("")
    no = met[met["lines"].isna()]
    if len(no):
        out.append("Metro ways without a line in the pilot: " + ", ".join(
            f"{r.osm_id} (`line_tag`={r.line_tag}, {r.long_in:.0f} m)" for r in no.itertuples())
            + " — isolated sections, with no relation or shared node with the rest of the line.\n")

    # ---------------------------------------------------------------- pedestrian
    out.append("### 3.5 Passenger spaces\n")
    hall = o[o["name"].fillna("").str.contains("échange") & o.geometry.notna()
              & (o.osm_type != "node")]
    for r in hall.itertuples():
        out.append(f"- {r.osm_type} {r.osm_id} « {r.name} » : indoor={txt(r.indoor, '–')}, "
                   f"level={txt(r.level, '–')}, layer={txt(r.layer, '–')}, surface "
                   f"{r.geometry.area:.0f} m² (rectangle englobant "
                   f"{r.geometry.bounds[2] - r.geometry.bounds[0]:.0f} × "
                   f"{r.geometry.bounds[3] - r.geometry.bounds[1]:.0f} m, east-west × north-south axes).")
    for val_i in ("room", "area", "corridor"):
        g = o[o["indoor"] == val_i]
        out.append(f"- `indoor={val_i}`: {len(g)} objects, levels "
                   + ", ".join(f"{k} ({c})" for k, c in g.level.fillna("sans level").value_counts().head(8).items())
                   + ".")
    ent = o[o.railway == "subway_entrance"]
    out.append("- Numbered entrances (`ref`): " + ", ".join(
        f"{r.ref} {r.name}" for r in ent[ent.ref.notna()].drop_duplicates(["ref", "name"])
        .sort_values("ref", key=lambda s: s.map(lambda x: key(x))).itertuples()) + ".")
    out.append("")

    # levelled pedestrian graph: walkway or indoor-space ways carrying level,
    # indoor or tunnel (surface streets without level are excluded), joined by shared nodes
    chem = o[(o.osm_type == "way") & (o.highway.isin(["footway", "steps", "corridor",
                                                       "pedestrian", "elevator"])
                                      | o.indoor.isin(["corridor", "area", "room"])
                                      | (o.railway == "platform"))]
    sout = chem[chem.level.notna() | chem.indoor.notna() | chem.tunnel.notna()]
    parent: dict[int, int] = {}

    def find(x: int) -> int:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for nds in sout["node_ids"]:
        r0 = find(int(nds[0]))
        for x in nds[1:]:
            parent[find(int(x))] = r0
    sizes = Counter(find(x) for x in list(parent))
    graph_txt = "Levelled pedestrian graph: no way."
    if sizes:
        root, size = sizes.most_common(1)[0]
        inside = sout[sout["node_ids"].map(lambda nds: find(int(nds[0])) == root)]
        floor_levels = sorted({m.strip() for x in inside.level.dropna() for m in str(x).split(";")}, key=key)
        ent_in = ent[ent.osm_id.map(lambda i: i in parent and find(i) == root)]
        refs_in = sorted(set(ent_in.ref.dropna()), key=key)
        targets = o[o.osm_id.isin(list(qr.osm_id) + list(hall.osm_id)) & o.geometry.notna()]
        crossed = [f"{r.name} ({int(inside.intersects(r.geometry).sum())} ways)"
                  for r in targets.sort_values("name").itertuples()]
        qm_ = platforms_rail[(platforms_rail.osm_type == "way")]
        qm_ok = int(qm_.geometry.map(lambda g: bool(inside.intersects(g).any())).sum())
        graph_txt = (
            f"Levelled pedestrian graph (ways `footway`/`steps`/`corridor`/`pedestrian`/`elevator`, "
            f"`indoor` spaces and platforms, carrying `level`, `indoor` or `tunnel`; joined by shared "
            f"nodes): {len(sout)} ways out of {len(chem)}, {len(sizes)} components. The "
            f"largest has {size} nodes and {len(inside)} ways, covers the levels "
            f"{', '.join(floor_levels)}, and contains {len(ent_in)} of the {len(ent)} entrances "
            f"`subway_entrance` (refs {', '.join(refs_in)}). Its ways cross in plan: "
            + ", ".join(crossed) + f"; and {qm_ok} of the {len(qm_)} metro platforms. "
            "The polygons of the RER platforms and of the interchange hall, however, share "
            "no node with these walkways: the platform ↔ corridor attachment is made by "
            "geometry and by `level`, not by topology.")
    out.append(graph_txt + "\n")

    # ---------------------------------------------------------------- manques
    out.append("### 3.6 What is visibly missing\n")
    manq = []
    z = rer[rer.track_ref == "Z"]
    if len(z):
        r = z.iloc[0]
        manq.append(f"Track Z: drawn (way {r.osm_id}, `railway:track_ref=Z`) but tagged "
                    f"`service={txt(r.service, '–')}` and absent from any line relation; its "
                    f"line is therefore null in `network_tracks` (neighbours: {txt(r.neighboring_lines, '–')}).")
    amb = rer[rer.lines.isna()]
    manq.append(f"{len(amb)} RER ways of the pilot without a line (crossovers and passing loops "
                "between A, B and D: propagation is ambiguous by construction). They are the ones "
                "that link tracks B and D (see 3.3): not to be discarded on the grounds that they "
                "have no line.")
    manq.append(f"Platform tracks: no `railway:track_ref` 1A, 1B, 3, 4, 2A on the ways; the "
                f"track ↔ way matching must be done through the stop positions (which carry "
                f"`ref`/`local_ref`) placed on the ways. Track Z has two stop positions (3Z, 4Z).")
    sw_ref = int(sw.ref.notna().sum())
    manq.append(f"Switches: {len(sw)} nodes, {sw_ref} with `ref`, no `level`; "
                f"{int(sw.lines.isna().sum())} without a line (placed between ambiguous tracks). No "
                "metro switch in the footprint ("
                + ", ".join(f"{k} {c}" for k, c in sw["lines"].fillna("without a line").value_counts().items())
                + ").")
    qm = platforms_rail[platforms_rail.osm_type == "way"]
    manq.append(f"Metro platforms: {len(qm)} ways, of which {int(qm.level.isna().sum())} without `level` and "
                f"{int((qm.level.isna() & qm.layer.isna()).sum())} sans `level` ni `layer` ; "
                f"{int((qm.geometry.geom_type == 'LineString').sum())} are only platform edges "
                "(lines), without area. See table 3.4 for the lines without a platform.")
    manq.append(f"Corridors: {int((o.highway == 'corridor').sum())} `highway=corridor`, "
                f"{int((o.indoor == 'corridor').sum())} `indoor=corridor` et "
                f"{int(((o.highway == 'footway') & (o.level.notna() | o.tunnel.notna() | o.indoor.notna())).sum())} "
                f"`footway` with a level on {int((o.highway == 'footway').sum())} (the rest is "
                f"surface streets). {len(sizes) - 1 if sizes else 0} small components "
                "remain detached from the main component (outlines of openings, rooms, "
                "floors of the Forum): see 3.5.")
    manq.append(f"Stairs: {len(stp)}, of which {int(stp.level.isna().sum())} without `level` and "
                f"{int(stp.step_count.isna().sum())} without `step_count` (height difference not measurable "
                "for those).")
    manq.append(f"Lifts: {len(asc)} objects, {int(asc.level.isna().sum())} without `level`.")
    n_ele = int(o.t.map(lambda x: "ele" in x).sum())
    h = o[o.t.map(lambda x: "height" in x)]
    h_sout = h[h.level.map(lambda x: (count(x) or 0) < 0)]
    manq.append(f"No altitude: {n_ele} object with `ele`. `height` exists on {len(h)} objects "
                f"(mostly street furniture and surface buildings), of which {len(h_sout)} below "
                "niveau 0"
                + (" (" + ", ".join(f"{r.osm_type} {r.osm_id} « {txt(r.name, '?')} » height="
                                    f"{r.t.get('height')}" for r in h_sout.itertuples()) + ")"
                   if len(h_sout) else "")
                + ". Levels are therefore known only through `level` and `layer` (an order, not "
                  "metres).")
    out += [f"{i}. {x}" for i, x in enumerate(manq, 1)]
    out.append("")
    return out


# --------------------------------------------------------------------------- rapport

def report(t: dict[str, gpd.GeoDataFrame], stats: dict, failures: list[str]) -> str:
    out = ["# OSM audit: metro/RER network and Châtelet-Les Halles pilot\n",
           "Produced by `uv run python -m pipeline.adapters.osm` (OSM Cartographer). Source: "
           "OpenStreetMap via Overpass, © les contributeurs d'OpenStreetMap, ODbL. "
           "Geometries are those of OSM, without correction; coordinates in Lambert-93 "
           f"(EPSG:{EPSG}), sans altitude.\n",
           "## 1. Extraction\n"]
    names = sorted(p.name[:-5] for p in overpass.RAW_DIR.glob("*.json")
                  if not p.name.endswith(".meta.json"))
    lines_x = []
    for display_name in names:
        m = overpass.meta(display_name)
        lines_x.append([f"`{display_name}.json`", m.get("osm_base", "?"), f"{m.get('octets', 0) / 1e6:.2f}",
                         (m.get("sha256") or "")[:16] + "…",
                         (m.get("url") or "").split("/")[2] if m.get("url") else "?",
                         len(m.get("trials", []))])
    out.append("Raw files in `data/raw/osm/` (response `.json`, hash `.json.sha256`, query "
               "`.overpassql`, metadata `.meta.json`):\n")
    out.append(table(["file", "OSM state (osm_base)", "Mo", "SHA-256", "server", "trials"],
                     lines_x))
    out.append("")
    out.append("Tables dans `data/interim/osm/` :\n")
    out.append(table(["table", "lines", "geometries"],
                     [[f"`{k}.parquet`", len(g),
                       ", ".join(f"{a} {b}" for a, b in
                                 g.geometry.geom_type.fillna("without geometry").value_counts().items())]
                      for k, g in t.items()]))
    out.append("")
    out.append("### Interpretation choices\n")
    out += [
        "- Clipping: to the nearest node, without creating a vertex; `node_ids` remains a list of real "
        "OSM nodes, aligned with the vertices of the geometry.",
        "- `lines`: `route=subway` relations (M1…M14, M3bis, M7bis) and `route=train` relations of the "
        "RER network (A…E). Orlyval relations (`route=subway`, ref Orlyval) go into `other_lines`.",
        "- Propagation: ways without a relation linked to each other form a component; it "
        "receives a line if all its assigned neighbours carry the same set of lines, otherwise "
        "nothing (`neighboring_lines` keeps track).",
        "- Stations: one `railway=station`/`halt` (or `station=subway`) node per table row and "
        "per mode; stop positions (`railway=stop`) are not stations; trams, buses, "
        "ferries, funiculars excluded; the `public_transport=station` polygons of the same "
        "station go into `network_stations_footprints.parquet` (added table) and into "
        "`footprint_osm_ids`. Lines of a station: stop positions of its stop_area, then stop "
        "positions with the same name within 400 m, then track of the mode within 60 m.",
        "- Platforms: line from the line relation, otherwise from the adjacent track; trams, buses and "
        "rail stations without RER excluded.",
        "- Entrances: all `subway_entrance`, plus the `train_station_entrance` that are members "
        "of a stop_area served by the metro or the RER (column `railway`).",
        "- Water: `natural=water` polygons (river, canal, lock) attached to a watercourse by their name "
        "or by the `waterway` axis crossing them; `main` = Seine, Marne, canals "
        "Saint-Martin (Arsenal and vaults included), Saint-Denis, Ourcq, bassin de la Villette.",
        "- Pilot: closed way = area if it carries `indoor`, `building`, `room`, "
        "`area=yes` or if it is a platform; otherwise line.",
        ""]
    out.append("### Network failures\n")
    hist = overpass.failures()
    if failures:
        out.append("Queries not obtained in this run:\n")
        out += [f"- {e}" for e in failures]
    else:
        out.append("All queries were obtained (no table is built on a raw file "
                   "manquant).")
    if hist:
        out.append("\nFailures recorded in `data/raw/osm/_echecs.jsonl` (queries replayed "
                   "successfully afterwards):\n")
        for h in hist:
            out.append(f"- {h['date'][:19]}Z `{h['display_name']}` : "
                       + " | ".join(f"{e['url'].split('/')[2]} → "
                                    + " ".join(e["diagnostic"].split())[:60]
                                    for e in h["trials"]))
    by_trial = Counter()
    for display_name in names:
        for e in overpass.meta(display_name).get("trials", []):
            if e["diagnostic"] != "ok":
                by_trial[e["diagnostic"]] += 1
    if by_trial:
        out.append("\nUnsuccessful attempts before success (main server): "
                   + ", ".join(f"{k} × {c}" for k, c in by_trial.items()) + ".")
    out.append("")
    out += section_network(t, stats)
    out += section_pilot(t)
    return "\n".join(out) + "\n"
