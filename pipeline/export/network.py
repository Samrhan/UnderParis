"""« Network » part of the canonical model: tracks, switches, platforms, entrances, rail graph.

Inputs: data/interim/model/ (graph + altitudes), data/interim/osm/ (platforms, entrances).
Outputs: data/interim/parts/{features,z,nodes,edges}_reseau.parquet

An OSM way is split into homogeneous sections (same altitude method, same station) and at topology
nodes (switches, buffer stops, stop positions, junctions): one section = one drawn feature = one graph edge.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

from pipeline.publication import files_topologist
from pipeline import schema
from pipeline.gauges import G, rule
from pipeline.inference.rail_graph import norm

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "data/interim/model"
OSM = ROOT / "data/interim/osm"
PARTS = ROOT / "data/interim/parts"
RANK = {m: k for k, m in enumerate(schema.METHODS)}
HUB_PILOT = {"chatelet", "les_halles", "chatelet_les_halles"}


def nest(i: int) -> str:
    return f"osm:node:{i}" if i > 0 else f"dens:{-i}"


def section(mode: str, category: str, two_tracks: bool, line: str):
    """(width, height) of the structure carrying a track, from the typical cross-sections."""
    if category in ("underground", "trench"):
        if mode == "metro":
            if line.startswith("M14"):
                d = G("metro_tunnel_tbm_l14_diametre_interieur")
                return (d if two_tracks else d / 2, d)
            w = G("metro_tunnel_cmp_2v_ouverture_naissances")
            return (w if two_tracks else w / 2, G("metro_tunnel_cmp_2v_hauteur_interieure_totale"))
        d = G("rer_a_tunnel_2v_diametre_interieur")
        return (d if two_tracks else d / 2, 6.5)
    if category == "elevated":
        w = G("metro_viaduc_largeur_tablier")
        return (w if two_tracks else w / 2, 1.0)
    return (3.0, 0.5)


def build():
    PARTS.mkdir(parents=True, exist_ok=True)
    tracks = gpd.read_parquet(MOD / "rail_tracks.parquet")
    seg = pd.read_parquet(MOD / "rail_segments.parquet")
    zr = pd.read_parquet(MOD / "z_rail.parquet").set_index("id")
    stl = pd.read_parquet(MOD / "rail_stations.parquet")
    nodes_osm = gpd.read_parquet(OSM / "network_nodes.parquet").drop_duplicates("osm_id").set_index("osm_id")

    # station (platform zone) of each node
    st_node = {}
    for r in stl.itertuples():
        sid = schema.PILOT if r.station_id in HUB_PILOT else r.station_id
        for i in r.nodes:
            st_node[int(i)] = sid
    # pilot hub: platform tracks named by the Topologist
    ref_node = {}
    fp = MOD / "rail_hubs.parquet"
    if fp.exists():
        for r in pd.read_parquet(fp).itertuples():
            ref_node[int(r.node)] = r.ref_track
            st_node[int(r.node)] = schema.PILOT if r.hub in HUB_PILOT else r.hub
    deg = pd.concat([seg.u, seg.v]).value_counts()
    shared = pd.concat([seg[["u", "fid"]].rename(columns={"u": "n"}), seg[["v", "fid"]].rename(columns={"v": "n"})])
    num_fid = shared.drop_duplicates().groupby("n").size()
    topo = set(deg.index[deg != 2]) | set(num_fid.index[num_fid > 1]) | (set(nodes_osm.index) & set(zr.index))

    feats, zrows, edges = [], [], []
    for r in tracks.itertuples():
        ids = [int(i) for i in r.nodes]
        xy = shapely.get_coordinates(r.geometry)
        zz = zr.z.reindex(ids).values
        meth = zr.method.reindex(ids).values
        cl = zr.category.reindex(ids).values
        two = '"passenger_lines": "2"' in (r.tags or "")
        mode = "metro" if r.railway == "subway" else "rer"
        # key of each segment: least reliable method of its two ends, common station
        keys = []
        for k in range(len(ids) - 1):
            m = meth[k] if RANK[meth[k]] >= RANK[meth[k + 1]] else meth[k + 1]
            sa, sb = st_node.get(ids[k]), st_node.get(ids[k + 1])
            ra, rb = ref_node.get(ids[k]), ref_node.get(ids[k + 1])
            keys.append((m, sa if sa == sb else None, ra if ra == rb else None))
        start, part = 0, 0
        for k in range(1, len(ids)):
            end = k == len(ids) - 1
            if end or keys[k] != keys[k - 1] or ids[k] in topo:
                sl = slice(start, k + 1)
                fid = f"{r.fid}:{part}"
                m, sta, refv = keys[k - 1]
                if refv is None and sta == schema.PILOT and mode == "rer":
                    sta = None            # within the hub, only the named tracks are « platform tracks »
                sig = zr.sigma.reindex(ids[sl]).values
                larg, top = section(mode, r.category, two, r.line)
                lvl = None
                if r.level is not None and r.level == r.level:
                    try:
                        lvl = float(np.mean([float(x) for x in str(r.level).replace(",", ";").split(";")]))
                    except ValueError:
                        lvl = None
                feats.append({
                    "id": fid, "layer": mode, "type": "track",
                    "geometry": shapely.LineString(np.column_stack([xy[sl], zz[sl]])),
                    "width": larg, "height": top, "floor_level": lvl, "station": sta, "line": r.line,
                    "ref_track": refv, "entity": f"clh_voie_{refv}" if refv else None, "source_id": "osm", "assumed": False,
                    "elevated": r.category == "elevated", "method": m, "sigma": float(np.median(sig)),
                    "category": r.category, "service": r.service, "display_name": r.name})
                for vi, i in enumerate(ids[sl]):
                    z = zr.loc[i]
                    zrows.append((fid, vi, float(z.z), z.method, float(z.sigma), z.anchor or None,
                                  z.source_id or "osm+ign_rge_alti", z.rule))
                L = float(np.hypot(*np.diff(xy[sl], axis=0).T).sum())
                edges.append({"id": fid, "graph": "rail", "u": nest(ids[start]), "v": nest(ids[k]), "type": "track",
                              "line": r.line, "station": sta, "ref_track": refv, "feature_id": fid,
                              "length": L, "assumed": False})
                start, part = k, part + 1

    # assumed crossovers (components of a line connected for lack of a link in OSM)
    src_comm = {f"suppose:communication:{c['id']}": c["source"] for fjs in files_topologist()
                for c in json.loads(fjs.read_text()).get("crossovers_metro", []) if c.get("source")}
    for r in seg[seg.assumed].itertuples():
        a, b = zr.loc[r.u], zr.loc[r.v]
        fid = r.fid
        feats.append({"id": fid, "layer": "metro" if r.railway == "subway" else "rer", "type": "track",
                      "geometry": shapely.LineString([(a.x, a.y, a.z), (b.x, b.y, b.z)]),
                      "width": 3.5, "height": 5.2, "floor_level": None, "station": None, "line": r.line,
                      "ref_track": None, "entity": None,
                      "source_id": src_comm.get(fid, "regle:communication_supposee"),
                      "assumed": True,
                      "elevated": False, "method": "heuristic", "sigma": float(max(a.sigma, b.sigma)),
                      "category": r.category, "service": "crossover", "display_name": "assumed crossover"})
        for vi, z in enumerate((a, b)):
            zrows.append((fid, vi, float(z.z), "heuristic", float(z.sigma), None, None,
                          f"assumed crossover (existence: {src_comm[fid]}; heuristic position)"
                          if fid in src_comm else
                          "assumed crossover: OSM maps no link between the two directions"))
        edges.append({"id": fid, "graph": "rail", "u": nest(r.u), "v": nest(r.v), "type": "crossover",
                      "line": r.line, "station": None, "ref_track": None, "feature_id": fid,
                      "length": r.length, "assumed": True})

    # topology nodes
    nodes = []
    used = set(e["u"] for e in edges) | set(e["v"] for e in edges)
    for i in zr.index:
        s = nest(int(i))
        if s not in used:
            continue
        z = zr.loc[i]
        t = nodes_osm["type"].get(int(i)) if int(i) in nodes_osm.index else None
        typ = {"switch": "switch", "buffer_stop": "buffer_stop", "stop_position": "point_stop",
               "crossing": "traverse"}.get(t, "junction")
        nodes.append({"id": s, "graph": "rail", "type": typ, "x": z.x, "y": z.y, "z": z.z, "line": z.line_dom,
                      "station": st_node.get(int(i)), "feature_id": None, "assumed": False})
        if typ == "switch":
            fid = f"osm:node:{i}"
            feats.append({"id": fid, "layer": z["mode"], "type": "switch", "geometry": shapely.Point(z.x, z.y, z.z),
                          "width": None, "height": None, "floor_level": None, "station": st_node.get(int(i)),
                          "line": z.line_dom, "ref_track": None, "entity": None, "source_id": "osm", "assumed": False,
                          "elevated": z.category == "elevated", "method": z.method, "sigma": float(z.sigma),
                          "category": z.category, "service": None, "display_name": nodes_osm["ref"].get(int(i))})
            nodes[-1]["feature_id"] = fid
            zrows.append((fid, -1, float(z.z), z.method, float(z.sigma), z.anchor or None,
                          z.source_id or "osm+ign_rge_alti", z.rule))

    # OSM platforms: horizontal, at platform height above the nearest rail of the same line
    platforms = gpd.read_parquet(OSM / "network_platforms.parquet")
    xyz = zr[["x", "y"]].values
    tree = cKDTree(xyz)
    lines_n = zr.line_dom.fillna("").values
    n_platforms = 0
    for q in platforms.itertuples():
        if q.geometry is None or q.geometry.is_empty:
            continue
        c = q.geometry.representative_point() if q.geometry.geom_type != "LineString" else q.geometry.interpolate(0.5, normalized=True)
        d, ks = tree.query([c.x, c.y], k=40, distance_upper_bound=40.0)
        ks = [k for k, dd in zip(ks, d) if np.isfinite(dd)]
        ql = set(str(q.lines).split(";")) if isinstance(q.lines, str) else set()
        # same line first; on a tie, the nearest OSM layer decides between stacked structures
        good = [k for k in ks if ql & set(lines_n[k].split(";"))] or ks
        if not good:
            continue
        k = good[0]
        z = zr.iloc[k]
        rer = z["mode"] == "rer"
        hq = (G("rer_quai_hauteur_a_b") if ("RER A" in lines_n[k] or "RER B" in lines_n[k]) else G("rer_quai_hauteur_sncf")) if rer else G("metro_quai_hauteur_au_dessus_rail")
        zq = float(z.z + hq)
        geom = shapely.force_3d(q.geometry, zq)
        fid = f"osm:{q.osm_type}:{q.osm_id}"
        sid = st_node.get(int(zr.index[k])) or (norm(q.station) if isinstance(q.station, str) else None)
        if sid in HUB_PILOT:
            sid = schema.PILOT
        lvl = None
        try:
            lvl = float(str(q.level).split(";")[0]) if q.level is not None and q.level == q.level else None
        except ValueError:
            pass
        ent_q = None
        if sid == schema.PILOT and rer and isinstance(q.name, str) and q.name.strip().lower().startswith("quai "):
            ent_q = f"clh_quai_{q.name.strip().split()[-1]}"
        feats.append({"id": fid, "layer": z["mode"], "type": "platform", "geometry": geom, "entity": ent_q,
                      "width": None, "height": 0.3, "floor_level": lvl, "station": sid, "line": q.lines if isinstance(q.lines, str) else lines_n[k],
                      "ref_track": None, "source_id": "osm", "assumed": False, "elevated": z.category == "elevated",
                      "method": z.method, "sigma": float(np.hypot(z.sigma, 0.15)), "category": z.category, "service": None,
                      "display_name": q.name if isinstance(q.name, str) else (f"Quai {q.ref}" if isinstance(q.ref, str) else None)})
        zrows.append((fid, -1, zq, z.method, float(np.hypot(z.sigma, 0.15)), z.anchor or None,
                      z.source_id or "osm+ign_rge_alti",
                      f"horizontal platform {hq:.2f} m above the rail ({rule('metro_quai_hauteur_au_dessus_rail')}); rail: {z.rule}"))
        n_platforms += 1

    # surface entrances: ground altitude (IGN DEM)
    from pipeline.adapters.terrain import altitude
    ent = gpd.read_parquet(OSM / "network_entrances.parquet")
    ground = altitude(ent.geometry.x.values, ent.geometry.y.values)
    for e, zs in zip(ent.itertuples(), ground):
        if not np.isfinite(zs):
            continue
        fid = f"osm:node:{e.osm_id}"
        sid = norm(e.stop_area_name) if isinstance(e.stop_area_name, str) else None
        if sid in HUB_PILOT:
            sid = schema.PILOT
        feats.append({"id": fid, "layer": "pedestrian", "type": "access", "geometry": shapely.Point(e.geometry.x, e.geometry.y, float(zs)),
                      "width": 3.25, "height": None, "floor_level": 0.0, "station": sid,
                      "line": e.lines_stop_area if isinstance(e.lines_stop_area, str) else None, "ref_track": None,
                      "entity": None, "source_id": "osm", "assumed": False, "elevated": False, "method": "cited", "sigma": 0.5,
                      "category": "surface", "service": None,
                      "display_name": " ".join(x for x in [e.ref if isinstance(e.ref, str) else None, e.name if isinstance(e.name, str) else None] if x) or None})
        zrows.append((fid, -1, float(zs), "cited", 0.5, None, "ign_rge_alti", "surface entrance: IGN DEM altitude"))

    f = gpd.GeoDataFrame(feats, geometry="geometry", crs=2154)
    f.to_parquet(PARTS / "features_network.parquet")
    pd.DataFrame(zrows, columns=schema.Z_COLS).to_parquet(PARTS / "z_network.parquet")
    pd.DataFrame(nodes).to_parquet(PARTS / "nodes_network.parquet")
    pd.DataFrame(edges).to_parquet(PARTS / "edges_network.parquet")
    print(f"features {len(f)} ({f["type"].value_counts().to_dict()}), altitudes {len(zrows)}, nodes {len(nodes)}, edges {len(edges)}")
    print("track methods (share of length):",
          (f[f["type"] == "track"].assign(L=lambda d: d.geometry.length).groupby("method").L.sum() / f[f["type"] == "track"].geometry.length.sum()).round(3).to_dict())
    return f


if __name__ == "__main__":
    build()
