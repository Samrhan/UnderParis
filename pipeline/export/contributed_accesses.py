"""Map entrances enriched by two open datasets supplied by the user (D-022) and measured by the Source Scouts.

    called by pipeline.export.hub_interiors (writing) and pipeline.export.tiles (reading the sidecar file)

Inputs (outside Git, optional): data/interim/apports/idfm/acces.parquet (entrances declared by Île-de-France
Mobilités, Licence Ouverte v2.0) and data/interim/apports/paris/acces_metro.parquet (footprints « Accès piétons métro et
parkings » of the Plan de voirie of the Ville de Paris, ODbL). If they are missing, nothing is written and the old outputs
are removed: the export runs as before (a line in the report says so).

Rules:
  1. Confirmation. An OSM entrance of the map is « confirmed by IDFM » if it is the OSM entrance closest to an IDFM
     entrance, at most SEUIL m away. It receives the declared name (several distinct names joined by « / ») and the direction
     (« sortie seule » if all the matched IDFM entrances are; « entrée seule » likewise).
  2. Shape. An OSM entrance receives the Plan de voirie footprint as its ground shape if its point falls in a single
     footprint, or, failing that, if a single footprint is within SEUIL m. A footprint claimed by several entrances goes
     to the only entrance it contains; otherwise to none. The altitude of the entrance does not change (horizontal polygon at
     the altitude of the point). An unmatched footprint is not added (metro and car parks are mixed).
  3. Entrances declared but absent (no OSM entrance within SEUIL m): checked for the underground stations of the model, in
     order: manual decision (MANUEL), duplicate of another IDFM entrance already matched, duplicate of a nearby free OSM
     entrance (one to one), OSM entrance with the same name within 150 m; the rest is a truly missing entrance, added as a
     point « declared by IDFM, not connected to the interior spaces », without stairs or corridor (no node, no edge).
  4. Nothing is taken from the GTFS pathways or transfer times (straight-line lengths x 1.2).
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
import yaml
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
CONTRIBUTIONS = ROOT / "data/interim/apports"
PARTS = ROOT / "data/interim/parts"
SIDECAR = ROOT / "data/interim/hubs/access_contributions.parquet"
CHECK = ROOT / "data/interim/interior-modeler/contributions_access_check.csv"
NEW_SOURCES = ROOT / "data/interim/new_sources/apports_acces.yaml"
JOURNAL = ROOT / "data/interim/new_sources/apport_utilisateur_journal.yaml"
PART_FEATURES = "features_access_idfm.parquet"
PART_Z = "z_access_idfm.parquet"

THRESHOLD = 15.0                 # m: matching OSM entrance <-> IDFM entrance, and OSM entrance <-> footprint
DUPLICATE_SAME_IDFM_NAME = 50.0  # m: another IDFM entrance already matched, with the same name
DUPLICATE_IDFM = 10.0          # m: another IDFM entrance already matched, whatever its name
DUPLICATE_OSM = 30.0           # m: free OSM entrance (without IDFM entrance): same opening, shifted point
DUPLICATE_OSM_NAME = 50.0       # m: same if same name or same Plan de voirie footprint
SAME_NAME_OSM = 150.0         # m: OSM entrance with the same name (position in disagreement)
RULE_IN = "entrance point inside the footprint"
RULE_ONLY = f"only footprint within {THRESHOLD:g} m"
SRC_IDFM = "apport_idfm_acces+apport_idfm_relations-acces"
SRC_PVP = "apport_paris_plan-de-voirie-acces-pietons-metro-et-parkings"
NOTE_ADDITION = "declared by IDFM, not connected to the interior spaces"
ATTRIBUTIONS = [
    "Entrances (names, direction of use, added entrances): Île-de-France Mobilités, stop reference, datasets « Accès » and "
    "« Relations accès », Licence Ouverte v2.0 (Etalab)",
    "Footprints of entrance stairs: Ville de Paris, Plan de voirie, « Accès piétons Métro et Parkings », ODbL",
]

# Decisions made by hand, station by station (see reports/interior-modeler/contributed_accesses.md). Key: IDFM accid.
# Values: (decision, reason). decision ∈ manquant, doublon_osm, gare_voisine, doublon_idfm.
MANUAL: dict[int, tuple[str, str]] = {
    50149179: ("doublon_osm", "Bagneux-Lucie Aubrac: OSM describes an entrance « 5 Rue Claude Debussy »; IDFM and OSM positions in "
                              "disagreement across the whole station (IDFM entrances modified on 2026-12-04)"),
    50148776: ("doublon_osm", "Esplanade de La Défense: OSM entrance with no name and no IDFM entrance within 31 m (osm:node:5579016482), "
                              "the closer of the two IDFM platform entrances"),
    50148524: ("doublon_osm", "Gabriel Péri: OSM entrance « Gabriel Péri » with no IDFM entrance within 35 m (osm:node:4389407214); OSM has "
                              "as many entrance nodes there as IDFM has entrances"),
    50148173: ("doublon_idfm", "Invalides: same opening as IDFM entrance 50170450 (SNCF, 17 m), both « Entrée / Sortie », "
                               "in or at the edge of the same Plan de voirie footprint (24 x 3 m)"),
    50171171: ("doublon_osm", "Magenta: six OSM entrance nodes « Gare du Nord » with no IDFM entrance, at 33-48 m "
                              "(osm:node:9547823883 and following): same door"),
    50170233: ("doublon_osm", "Nanterre-Université: OSM entrance « 2 Université Paris 10 » with no IDFM entrance within 49 m "
                              "(osm:node:3922313222)"),
    50170759: ("doublon_osm", "Saint-Michel Notre-Dame: two OSM entrances « 1 Pont Saint-Michel » with no IDFM entrance within 55-58 m "
                              "(osm:node:4215736528): same exit at the corner of the bridge and the quay"),
    50170312: ("doublon_osm", "Viroflay Rive Gauche: OSM entrance « Rue Rieussec » with no IDFM entrance within 35 m (osm:node:6046078240)"),
    50170299: ("gare_voisine", "Gare d'Austerlitz: entrance of the hall of the RER C station (station paris_austerlitz_rer of the model), "
                               "where OSM has an entrance with no IDFM entrance within 39 m (osm:node:9766452232)"),
}


# ------------------------------------------------------------------------------------------------ lecture
# The extracts are produced outside the repository with French column names: they are renamed on reading
# to the names used here.
EXTRACT_COLUMNS = {
    "entree": "entrance", "fournisseur": "provider", "largeur_m": "width_m", "longueur_m": "length_m",
    "nom": "display_name", "osm_id_apparie": "osm_matched_id", "osm_plus_proche": "nearest_osm", "preuve": "evidence",
    "rattachement": "attachment", "sortie": "exit",
}


def load(folder: Path = CONTRIBUTIONS) -> dict:
    """Extracts present or not. Nothing is read outside `folder`."""
    fi, fp = folder / "idfm/acces.parquet", folder / "paris/acces_metro.parquet"
    out = {"idfm": None, "pvp": None, "gap": []}
    if fi.exists():
        out["idfm"] = pd.read_parquet(fi).rename(columns=EXTRACT_COLUMNS)
    else:
        out["gap"].append(str(fi.relative_to(ROOT)) if fi.is_relative_to(ROOT) else fi.name)
    if fp.exists():
        out["pvp"] = gpd.read_parquet(fp).rename(columns=EXTRACT_COLUMNS)
    else:
        out["gap"].append(str(fp.relative_to(ROOT)) if fp.is_relative_to(ROOT) else fp.name)
    return out


def access_osm(canon: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """OSM entrances of the map (entrances added by this module, if already in the canonical model, are excluded)."""
    a = canon[(canon["type"] == "access") & canon.id.astype(str).str.startswith("osm:node:")]
    return a.reset_index(drop=True)


def underground_stations(canon: gpd.GeoDataFrame) -> set:
    v = canon[canon["type"].isin(["track", "platform"]) & canon.layer.isin(["metro", "rer"])
              & canon.category.isin(["underground", "covered", "trench"])]
    return set(v.station.dropna().astype(str))


# ------------------------------------------------------------------------------------------------ noms
# French street-name words: the entrance names of IDFM and OSM are French, so these lists stay French.
_ABBREV = {"r": "rue", "av": "avenue", "bd": "boulevard", "bld": "boulevard", "pl": "place", "sq": "square",
          "fbg": "faubourg", "gen": "general", "gal": "general", "pte": "porte", "cr": "cour", "pdt": "president",
          "prof": "professeur", "st": "saint", "ste": "sainte", "mal": "marechal", "esp": "esplanade"}
_EMPTY = {"de", "du", "des", "la", "le", "les", "d", "l", "et", "a", "au", "aux", "entree", "sortie", "acces", "cote",
          "n", "pairs", "impairs", "rue", "avenue", "boulevard", "place", "square", "quai", "cour", "allee"}


def tokens(display_name) -> frozenset:
    if not isinstance(display_name, str):
        return frozenset()
    s = unicodedata.normalize("NFKD", display_name).encode("ascii", "ignore").decode().lower()
    words = [_ABBREV.get(m, m) for m in re.findall(r"[a-z0-9]+", s)]
    return frozenset(m for m in words if m not in _EMPTY and not m.isdigit() and len(m) > 1)


def same_name(a, b) -> bool:
    ta, tb = tokens(a), tokens(b)
    return bool(ta) and bool(tb) and (ta <= tb or tb <= ta)


def _sens(entrances, exits) -> str | None:
    e = [str(v).lower() == "true" for v in entrances]
    s = [str(v).lower() == "true" for v in exits]
    if e and not any(e) and all(s):
        return "sortie seule"
    if s and not any(s) and all(e):
        return "entrée seule"
    return None


# ------------------------------------------------------------------------------------------------ rule 1
def confirm(access: gpd.GeoDataFrame, idfm: pd.DataFrame):
    """OSM entrance closest to each IDFM entrance; confirmation at most SEUIL m away.
    Returns (one row per confirmed OSM entrance, IDFM entrances with `osm` and `of_osm`)."""
    d = idfm.copy()
    xy = np.c_[access.geometry.x, access.geometry.y]
    dist, i = cKDTree(xy).query(np.c_[d.x.astype(float), d.y.astype(float)])
    d["osm"] = access.id.to_numpy()[i]
    d["of_osm"] = dist
    m = d[d.of_osm <= THRESHOLD]
    rows = []
    for oid, g in m.groupby("osm", sort=True):
        names = list(dict.fromkeys(str(n) for n in g.sort_values("of_osm").display_name if isinstance(n, str)))
        rows.append({"id": oid, "name_idfm": " / ".join(names) or None,
                     "idfm_accids": ";".join(str(a) for a in g.sort_values("of_osm").accid),
                     "sens": _sens(g.entrance, g.exit), "of_idfm_m": round(float(g.of_osm.min()), 1),
                     "source_id": SRC_IDFM})
    conf = pd.DataFrame(rows, columns=["id", "name_idfm", "idfm_accids", "sens", "of_idfm_m", "source_id"])
    return conf, d


# ------------------------------------------------------------------------------------------------ rule 2
def match_footprints(access: gpd.GeoDataFrame, emp: gpd.GeoDataFrame):
    """Plan de voirie footprint for each entrance, without ambiguity. Returns (matches, counters)."""
    n = {"inside_one": 0, "only_15m": 0, "ambiguous_several_footprints": 0, "ambiguous_point_in_several": 0,
         "footprint_already_taken": 0, "no_footprint_15m": 0}
    emp = emp.reset_index(drop=True)
    sidx = emp.sindex
    cand = []                      # (entrance id, footprint index, rule, distance)
    for r in access.itertuples(index=False):
        p = shapely.Point(r.geometry.x, r.geometry.y)
        idx = sidx.query(p.buffer(THRESHOLD))
        if not len(idx):
            n["no_footprint_15m"] += 1
            continue
        dd = np.array([emp.geometry.iloc[k].distance(p) for k in idx])
        inside = [k for k, dk in zip(idx, dd) if dk == 0.0]
        close = [k for k, dk in zip(idx, dd) if dk <= THRESHOLD]
        if len(inside) == 1:
            cand.append((r.id, int(inside[0]), RULE_IN, 0.0))
        elif len(inside) > 1:
            n["ambiguous_point_in_several"] += 1
        elif len(close) == 1:
            cand.append((r.id, int(close[0]), RULE_ONLY, float(dd[list(idx).index(close[0])])))
        elif len(close) > 1:
            n["ambiguous_several_footprints"] += 1
        else:
            n["no_footprint_15m"] += 1
    # a footprint claimed by several entrances: to the only entrance it contains, otherwise to none
    by_emp: dict[int, list] = {}
    for c in cand:
        by_emp.setdefault(c[1], []).append(c)
    guards = []
    for k, cs in by_emp.items():
        if len(cs) == 1:
            guards.append(cs[0])
            continue
        inside = [c for c in cs if c[2] == RULE_IN]
        if len(inside) == 1:
            guards.append(inside[0])
            n["footprint_already_taken"] += len(cs) - 1
        else:
            n["footprint_already_taken"] += len(cs)
    rows = []
    for oid, k, rule, dist in sorted(guards):
        e = emp.iloc[k]
        n["inside_one" if rule == RULE_IN else "only_15m"] += 1
        rows.append({"id": oid, "objectid": int(e.objectid), "rule": rule, "dist_m": round(dist, 2),
                     "source_id": str(e.get("source_id") or SRC_PVP), "geometry": e.geometry})
    m = gpd.GeoDataFrame(rows, columns=["id", "objectid", "rule", "dist_m", "source_id", "geometry"],
                         geometry="geometry", crs=emp.crs)
    return m, n


# ------------------------------------------------------------------------------------------------ rule 3
def _footprint_commune(emp, xy1, xy2) -> bool:
    if emp is None or not len(emp):
        return False
    p1, p2 = shapely.Point(*xy1), shapely.Point(*xy2)
    for k in emp.sindex.query(p1.buffer(THRESHOLD)):
        g = emp.geometry.iloc[k]
        if g.distance(p1) <= THRESHOLD and g.distance(p2) <= THRESHOLD:
            return True
    return False


def missing_check(access, d, underground: set, footprints=None, manual=None) -> pd.DataFrame:
    """One row per IDFM entrance without an OSM entrance within SEUIL m: decision and reason."""
    manual = MANUAL if manual is None else manual
    if "display_name" not in access:
        access = access.assign(display_name=None)
    ab = d[d.of_osm > THRESHOLD].copy()
    app = d[d.of_osm <= THRESHOLD]
    free = access[~access.id.isin(set(app.osm))].reset_index(drop=True)
    xy_l = np.c_[free.geometry.x, free.geometry.y] if len(free) else np.zeros((0, 2))
    xy_all = np.c_[access.geometry.x, access.geometry.y]
    ab["decision"], ab["rationale"], ab["osm_ref"], ab["of_ref_m"] = None, None, None, np.nan
    ab["underground"] = ab.station_id.astype(str).isin(underground)

    def set_(i, dec, rationale, ref=None, dref=np.nan):
        ab.loc[i, ["decision", "rationale", "osm_ref", "of_ref_m"]] = [dec, rationale, ref, round(float(dref), 1) if dref == dref else np.nan]

    # 0. outside the check, then manual decisions
    for i, r in ab.iterrows():
        if not r.underground:
            set_(i, "hors_controle", "surface station of the model: check not requested, nothing is added")
        elif int(r.accid) in manual:
            set_(i, *manual[int(r.accid)])
    # 1. duplicate of another IDFM entrance already matched
    for i, r in ab[ab.decision.isna()].iterrows():
        dd = np.hypot(app.x - r.x, app.y - r.y)
        same = app[(dd <= DUPLICATE_SAME_IDFM_NAME) & app.display_name.map(lambda n: same_name(n, r.display_name)).astype(bool)]
        very_near = app[dd <= DUPLICATE_IDFM]
        if len(same) or len(very_near):
            j = (same if len(same) else very_near).index[0]
            set_(i, "doublon_idfm", f"another IDFM entrance already matched at {dd[j]:.0f} m (« {app.display_name[j]} », {app.accid[j]})",
                  app.osm[j], dd[j])
    # 2. duplicate of a free OSM entrance (one to one, by increasing distance)
    pairs = []
    if len(free):
        t = cKDTree(xy_l)
        for i, r in ab[ab.decision.isna()].iterrows():
            for k in t.query_ball_point([r.x, r.y], DUPLICATE_OSM_NAME):
                dk = float(np.hypot(xy_l[k, 0] - r.x, xy_l[k, 1] - r.y))
                ok = dk <= DUPLICATE_OSM or same_name(free.display_name[k], r.display_name) or _footprint_commune(footprints, (r.x, r.y), xy_l[k])
                if ok:
                    pairs.append((dk, i, k))
    taken_i, taken_k = set(), set()
    for dk, i, k in sorted(pairs):
        if i in taken_i or k in taken_k:
            continue
        taken_i.add(i); taken_k.add(k)
        display_name = free.display_name[k] if isinstance(free.display_name[k], str) else "sans nom"
        set_(i, "doublon_osm", f"OSM entrance without IDFM entrance at {dk:.0f} m (« {display_name} »): same opening, shifted point", free.id[k], dk)
    # 3. OSM entrance with the same name, position in disagreement
    t_all = cKDTree(xy_all)
    for i, r in ab[ab.decision.isna()].iterrows():
        for k in sorted(t_all.query_ball_point([r.x, r.y], SAME_NAME_OSM), key=lambda k: np.hypot(xy_all[k, 0] - r.x, xy_all[k, 1] - r.y)):
            if same_name(access.display_name.iloc[k], r.display_name):
                dk = float(np.hypot(xy_all[k, 0] - r.x, xy_all[k, 1] - r.y))
                set_(i, "doublon_osm_meme_nom", f"OSM entrance with the same name at {dk:.0f} m (« {access.display_name.iloc[k]} »): position in disagreement",
                      access.id.iloc[k], dk)
                break
    # 4. the rest: truly missing entrance
    for i, r in ab[ab.decision.isna()].iterrows():
        dk = float(r.of_osm)
        set_(i, "manquant", f"no matching OSM entrance (the closest at {dk:.0f} m)", r.osm, dk)
    cols = ["accid", "display_name", "station_id", "provider", "entrance", "exit", "x", "y", "of_osm", "osm", "underground",
            "decision", "rationale", "osm_ref", "of_ref_m", "source_id"]
    return ab[[c for c in cols if c in ab]].sort_values(["station_id", "accid"]).reset_index(drop=True)


def build_additions(missing: pd.DataFrame, z_ground):
    """Added entrances: a point on the ground (IGN DEM), without a link. Returns (objects, altitude rows)."""
    if not len(missing):
        return [], []
    zs = np.asarray(z_ground(missing.x.to_numpy(float), missing.y.to_numpy(float)), float)
    feats, zrows = [], []
    for r, z in zip(missing.itertuples(index=False), zs):
        if not np.isfinite(z):
            continue
        fid = f"idfm:acces:{int(r.accid)}"
        sens = _sens([r.entrance], [r.exit])
        feats.append({"id": fid, "layer": "pedestrian", "type": "access",
                      "geometry": shapely.Point(float(r.x), float(r.y), float(z)),
                      "width": None, "height": None, "floor_level": 0.0, "station": str(r.station_id), "line": None,
                      "ref_track": None, "entity": None, "source_id": SRC_IDFM, "assumed": False, "elevated": False,
                      "method": "cited", "sigma": 0.5, "category": "surface", "service": None,
                      "display_name": r.display_name if isinstance(r.display_name, str) else None, "origin": "idfm",
                      "name_idfm": r.display_name if isinstance(r.display_name, str) else None, "sens_idfm": sens,
                      "note_access": NOTE_ADDITION})
        zrows.append((fid, -1, float(z), "cited", 0.5, None, "ign_rge_alti", "surface entrance: IGN DEM altitude"))
    return feats, zrows


# ------------------------------------------------------------------------------------------------ orchestration
def _remove_exits():
    for p in (PARTS / PART_FEATURES, PARTS / PART_Z, SIDECAR):
        if p.exists():
            p.unlink()


def _sources_journal() -> list[dict]:
    """Entries of the contributions log for the two datasets (licence reread, never modified)."""
    wanted = {"apport_idfm_acces", "apport_idfm_relations-acces", SRC_PVP}
    out = []
    if JOURNAL.exists():
        j = yaml.safe_load(JOURNAL.read_text()) or []
        for s in (j.get("sources") or [] if isinstance(j, dict) else j):
            if isinstance(s, dict) and s.get("id") in wanted:
                out.append({k: s.get(k) for k in ("id", "title", "url", "format", "license", "republishable", "date",
                                                  "sha256", "access_state", "file")})
    known = {s["id"] for s in out}
    for i in sorted(wanted - known):      # log missing: licence read from the Source Scouts' reports
        lic = "http://opendatacommons.org/licenses/odbl/" if i == SRC_PVP else "Licence Ouverte v2.0 (Etalab)"
        out.append({"id": i, "title": i, "license": lic, "republishable": "yes", "access_state": "ok",
                    "note": "licence reread in reports/eclaireur-sources/apports_*.md (contributions log missing)"})
    for s in out:
        s["note"] = ((s.get("note") or "") + " Supplied by the user (D-022). Used by pipeline.export.contributed_accesses "
                     "(confirmed entrances, footprints, added entrances).").strip()
    return out


def process(canon: gpd.GeoDataFrame, write: bool = True, folder: Path = CONTRIBUTIONS, z_ground=None) -> dict:
    ext = load(folder)
    if ext["idfm"] is None and ext["pvp"] is None:
        if write:
            _remove_exits()
        return {"present": False, "gap": ext["gap"]}
    access = access_osm(canon)
    info = {"present": True, "gap": ext["gap"], "n_acces_osm": len(access)}
    conf = pd.DataFrame(columns=["id", "name_idfm", "idfm_accids", "sens", "of_idfm_m", "source_id"])
    emp_m = gpd.GeoDataFrame(columns=["id", "objectid", "rule", "dist_m", "source_id", "geometry"], geometry="geometry", crs=2154)
    ctrl = pd.DataFrame(columns=["accid", "decision"])
    feats, zrows = [], []
    if ext["idfm"] is not None:
        conf, d = confirm(access, ext["idfm"])
        info["idfm_total"] = len(d)
        info["idfm_apparies"] = int((d.of_osm <= THRESHOLD).sum())
        info["osm_confirmes"] = len(conf)
        info["sortie_seule"] = int((conf.sens == "sortie seule").sum())
        info["entree_seule"] = int((conf.sens == "entrée seule").sum())
        info["noms_multiples"] = int(conf.name_idfm.fillna("").str.contains(" / ").sum())
        info["accord_eclaireur"] = (float((d.osm == d.nearest_osm).mean()) if "nearest_osm" in d else None)
        ctrl = missing_check(access, d, underground_stations(canon), footprints=ext["pvp"])
        if z_ground is None:
            from pipeline.adapters.terrain import altitude as z_ground
        feats, zrows = build_additions(ctrl[ctrl.decision == "manquant"], z_ground)
        info["missing"] = len(ctrl)
        info["decisions"] = ctrl.decision.value_counts().to_dict()
        info["check"] = ctrl
        info["added"] = len(feats)
    if ext["pvp"] is not None:
        emp_m, ne = match_footprints(access, ext["pvp"])
        info["footprints_total"] = len(ext["pvp"])
        info["footprints"] = ne
        info["footprints_matched"] = len(emp_m)
        info["eclaireur_osm_apparie"] = int(ext["pvp"].osm_matched_id.notna().sum()) if "osm_matched_id" in ext["pvp"] else None
    # sidecar file for the map: one row per enriched OSM entrance, then one per added entrance
    side = conf.merge(pd.DataFrame(emp_m.drop(columns="geometry")).assign(footprint_wkb=[shapely.to_wkb(g) for g in emp_m.geometry])
                      .rename(columns={"objectid": "footprint_objectid", "rule": "footprint_rule", "dist_m": "footprint_dist_m",
                                       "source_id": "footprint_source"}), on="id", how="outer")
    side = side.rename(columns={"source_id": "source_attributes"})
    side["addition"] = False
    if feats:
        aj = pd.DataFrame([{"id": f["id"], "name_idfm": f["name_idfm"], "sens": f["sens_idfm"], "source_attributes": SRC_IDFM,
                            "addition": True, "x": f["geometry"].x, "y": f["geometry"].y, "z": f["geometry"].z,
                            "station": f["station"], "note_access": NOTE_ADDITION,
                            "idfm_accids": f["id"].split(":")[-1]} for f in feats])
        side = pd.concat([side, aj], ignore_index=True)
    info["sidecar_lignes"] = len(side)
    if write:
        _remove_exits()
        SIDECAR.parent.mkdir(parents=True, exist_ok=True)
        side.to_parquet(SIDECAR)
        if feats:
            PARTS.mkdir(parents=True, exist_ok=True)
            from pipeline import schema
            gpd.GeoDataFrame(feats, geometry="geometry", crs=schema.EPSG).to_parquet(PARTS / PART_FEATURES)
            pd.DataFrame(zrows, columns=schema.Z_COLS).to_parquet(PARTS / PART_Z)
        if len(ctrl):
            CHECK.parent.mkdir(parents=True, exist_ok=True)
            ctrl.to_csv(CHECK, index=False)
        NEW_SOURCES.parent.mkdir(parents=True, exist_ok=True)
        NEW_SOURCES.write_text("# Sources of the apports_acces batch (open datasets supplied by the user). Does not modify SOURCES.yaml.\n"
                                + yaml.safe_dump(_sources_journal(), allow_unicode=True, sort_keys=False, width=120))
    return info


# ------------------------------------------------------------------------------------------------ carte
def enrich(f: gpd.GeoDataFrame, sidecar: Path = SIDECAR) -> gpd.GeoDataFrame:
    """Applies the sidecar file to the canonical objects before the map export. Without a file: `f` unchanged.
    Added columns: name_idfm, sens_idfm, src_attributes, shape_source, shape_rule, note_access."""
    if not Path(sidecar).exists():
        return f
    try:
        s = pd.read_parquet(sidecar)
    except Exception as ex:      # unreadable file: the map is made without enrichment
        print(f"  ! {Path(sidecar).name} unreadable ({type(ex).__name__}): entrances not enriched")
        return f
    f = f.copy()
    for c in ("name_idfm", "sens_idfm", "src_attributes", "shape_source", "shape_rule", "note_access"):
        if c not in f:
            f[c] = None
    pos = {i: k for k, i in enumerate(f.id.astype(str))}
    geoms = list(f.geometry)
    col = {c: f[c].tolist() for c in ("name_idfm", "sens_idfm", "src_attributes", "shape_source", "shape_rule", "note_access", "display_name")}
    additions = []
    for r in s.itertuples(index=False):
        k = pos.get(r.id)
        if bool(r.addition):
            if k is None:
                additions.append(r)
            else:                 # already in the canonical model (after pipeline.export.canonical): only the note
                col["note_access"][k] = r.note_access
            continue
        if k is None:
            continue
        if isinstance(r.name_idfm, str):
            col["name_idfm"][k] = r.name_idfm
            col["sens_idfm"][k] = r.sens if isinstance(r.sens, str) else None
            col["src_attributes"][k] = r.source_attributes
            if not isinstance(col["display_name"][k], str) and not tokens(r.name_idfm) == frozenset():
                col["display_name"][k] = r.name_idfm
        w = getattr(r, "footprint_wkb", None)
        if isinstance(w, (bytes, bytearray)) and len(w):
            g0 = geoms[k]
            z = float(shapely.get_coordinates(g0, include_z=True)[0, 2])
            poly = shapely.from_wkb(w)
            geoms[k] = shapely.force_3d(poly, z)       # ground shape, entrance altitude unchanged
            col["shape_source"][k] = r.footprint_source
            col["shape_rule"][k] = r.footprint_rule
    for c, v in col.items():
        f[c] = v
    f = f.set_geometry(gpd.GeoSeries(geoms, crs=f.crs, index=f.index))
    if additions:
        rows = [{"id": r.id, "layer": "pedestrian", "type": "access", "geometry": shapely.Point(r.x, r.y, r.z),
                 "floor_level": 0.0, "station": r.station, "source_id": SRC_IDFM, "assumed": False, "elevated": False,
                 "method": "cited", "sigma": 0.5, "category": "surface", "display_name": r.name_idfm, "name_idfm": r.name_idfm,
                 "sens_idfm": r.sens if isinstance(r.sens, str) else None, "src_attributes": SRC_IDFM,
                 "note_access": r.note_access} for r in additions]
        f = gpd.GeoDataFrame(pd.concat([f, gpd.GeoDataFrame(rows, geometry="geometry", crs=f.crs)], ignore_index=True),
                             geometry="geometry", crs=f.crs)
    return f


def sources_annexes() -> list[dict]:
    """Registry entries declared by this batch (for the map: title, licence, republishable)."""
    if not NEW_SOURCES.exists():
        return []
    return [s for s in (yaml.safe_load(NEW_SOURCES.read_text()) or []) if isinstance(s, dict) and s.get("id")]


# ------------------------------------------------------------------------------------------------ rapport
def lines_report(info: dict) -> list[str]:
    if not info.get("present"):
        return [f"- Contribution extracts missing ({', '.join(info.get('gap') or []) or 'data/interim/apports/'}): "
                "entrances taken from OpenStreetMap alone, as before; no confirmed entrance, no footprint, no added entrance."]
    w = []
    if "idfm_total" in info:
        dec = info["decisions"]
        w.append(f"- IDFM entrances (`{SRC_IDFM}`, Licence Ouverte v2.0): {info['idfm_total']} attached to the model stations, "
                 f"{info['idfm_apparies']} at most {THRESHOLD:g} m from an OSM entrance of the map; {info['osm_confirmes']} OSM entrances "
                 f"« confirmed by IDFM » (declared name; {info['noms_multiples']} carry several names) of which "
                 f"{info['sortie_seule']} exit only and {info['entree_seule']} entrance only.")
        w.append(f"- IDFM entrances without an OSM entrance within {THRESHOLD:g} m: {info['missing']}; decisions: "
                 + ", ".join(f"{k} {v}" for k, v in sorted(dec.items())) + f". Added as points « {NOTE_ADDITION} »: "
                 f"{info['added']} (no stairs, corridor or edge). Detail: `{CHECK.relative_to(ROOT)}`.")
    if "footprints_total" in info:
        ne = info["footprints"]
        w.append(f"- Plan de voirie footprints (`{SRC_PVP}`, ODbL): {info['footprints_total']}; given as ground shape to "
                 f"{info['footprints_matched']} entrances ({ne['inside_one']} point inside the footprint, {ne['only_15m']} only footprint "
                 f"within {THRESHOLD:g} m); not assigned: {ne['ambiguous_several_footprints']} entrances between several footprints, "
                 f"{ne['ambiguous_point_in_several']} entrances whose point falls in several footprints, {ne['footprint_already_taken']} entrances excluded from a "
                 "footprint claimed twice. Entrance altitudes unchanged; unmatched footprints not added.")
    if info.get("gap"):
        w.append(f"- Missing extract: {', '.join(info['gap'])} (the corresponding rule is not applied).")
    w.append("- GTFS pathways and transfer times not used (lengths computed as the crow flies).")
    return w


def resume_json(info: dict) -> str:
    return json.dumps({k: v for k, v in info.items() if k != "check"}, ensure_ascii=False, default=str)
