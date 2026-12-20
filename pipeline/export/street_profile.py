"""Name of the public street above (or below) the railway tracks, for the long-profile tooltip.

    uv run python -m pipeline.export.street_profile          (after uv run python -m pipeline.export.tiles)

Inputs (outside Git, read only, SHA-256 fingerprint checked against the register; D-022):
  data/raw/apport_utilisateur/opendata.paris.fr__voie.geojson                   Street network (named centrelines)
  data/raw/apport_utilisateur/opendata.paris.fr__plan-de-voirie-chaussees.geojson  Street plan, carriageways
  viewer/public/data/layers/{metro,rer}.json   track vertices as the map has them (same indices)
Output: viewer/public/data/streets.json, and a `street_profile` entry in the manifest. Without the inputs: nothing is written,
the old file is removed and the manifest says `rues_profil: null`.

This is a geometric INFERENCE: the plan route of the railway tracks comes from OpenStreetMap (to within a few metres),
the centrelines and carriageways from the Ville de Paris. Nothing is measured or documented.

Rule, vertex by vertex, for underground, covered or elevated tracks in Paris (elsewhere: no mention):
  1. « under » (underground, covered) or « above » (elevated) street V if:
     a. the centreline of V passes at most AXIS_MAX m from the vertex;
     b. it is roughly parallel: angle difference of at most PARALLEL_ANGLE degrees (a square has no direction:
        no angle condition);
     c. the vertex is under the footprint of V, not under the buildings lining it: the whole segment from the vertex to
        the centreline of V stays at most MARGE m from a carriageway of the Plan de voirie (MARGE covers the pavement and the deviation of the
        route; for a viaduct, the central reservation between the two carriageways).
     If there are several streets, the nearest.
  2. « crosses » street W if the centreline of W cuts the vertex cell (from the middle of the previous segment to the middle of the
     next: a crossing is given at a single vertex) at an angle of at least ANGLE_CROSSING degrees; W is neither
     a square nor the street of rule 1. At most two names per vertex (the nearest).
  3. Otherwise, nothing: no mention rather than a forced name.
Streets discarded: unnamed (« Voie AB/12 »), road tunnels, bridges, footbridges, ports, motorways, interchanges,
galleries, peristyles, arcades, gardens, parks, basins, grilles (a railway track is not « under » these features in the sense
of the tooltip).

Thresholds measured (reports/map-developer/street_profile.md) on known cases: line 1 rails 0,6-2,4 m from the centreline
of the Champs-Élysées and 1-3,6 m from that of the rue de Rivoli, line 4 2-8,5 m from the centreline of the boulevard de Sébastopol,
line 6 viaduct 10-16 m from the two centrelines of the boulevard de Grenelle and 4-12 m from their carriageways; line 7 under the
Jussieu campus more than 50 m from any carriageway.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely
import yaml
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
DEPOSIT = ROOT / "data/raw/apport_utilisateur"
FILE_TRACKS = DEPOSIT / "opendata.paris.fr__voie.geojson"
FILE_ROADWAYS = DEPOSIT / "opendata.paris.fr__plan-de-voirie-chaussees.geojson"
SRC_TRACKS = "apport_paris_voie"
SRC_ROADWAYS = "apport_paris_plan-de-voirie-chaussees"
OUTPUT = ROOT / "viewer/public/data"
NAME_FILE = "streets.json"
EPSG = 2154

AXIS_MAX = 25.0            # m: half-width of the grands boulevards (40-50 m); Rivoli, Sébastopol, Champs-Élysées: < 9 m
PARALLEL_ANGLE = 25.0    # degrees: lets gentle curves through (tangent taken between neighbouring vertices)
ANGLE_CROSSING = 45.0   # degrees: below this, neither parallel nor a clear crossing: nothing
MARGIN = {"underground": 6.0, "covered": 6.0, "elevated": 12.0}   # m: pavement + route deviation; central reservation of a viaduct
STEP_CHECK = 1.0        # m: check points along the vertex -> centreline segment
HALF_TANGENT = 5.0       # m: local direction of a street axis
CROSSINGS_MAX = 2        # names of streets crossed at the same vertex (the nearest): the tooltip stays short
LAYERS = ("metro", "rer")

ATTRIBUTIONS = [
    "Street names (profile tooltip): Ville de Paris, « Filaire de voies » (street names), ODbL",
    "Carriageways (same tooltip): Ville de Paris, Plan de voirie, « Chaussées », ODbL",
]
METHOD = ("geometric inference: plan route of the railway tracks from OpenStreetMap (to within a few metres), centrelines and "
           "carriageways from the Ville de Paris; neither measured nor documented")

# street type (c_desi) -> (article, common noun in lower case)
TYPES = {
    "RUE": ("la", "rue"), "BD": ("le", "boulevard"), "AV": ("l'", "avenue"), "PL": ("la", "place"),
    "QU": ("le", "quai"), "ALL": ("l'", "allée"), "IMP": ("l'", "impasse"), "STEP": ("le", "passage"),
    "CITE": ("la", "cité"), "COUR": ("la", "cour"), "VLA": ("la", "villa"), "SQ": ("le", "square"),
    "RTE": ("la", "route"), "CRS": ("le", "cours"), "CHEM": ("le", "chemin"), "CAR": ("le", "carrefour"),
    "ESPL": ("l'", "esplanade"), "PROM": ("la", "promenade"), "PORT": ("la", "porte"), "PARV": ("le", "parvis"),
    "RPT": ("le", "rond-point"), "HAM": ("le", "hameau"), "RLE": ("la", "ruelle"), "SENT": ("le", "sentier"),
    "SEN": ("la", "sente"), "TERR": ("la", "terrasse"), "PTTE": ("la", "placette"), "CHAU": ("la", "chaussée"),
    "GAV": ("la", "grande avenue"), "RON": ("le", "rond"), "PAPL": ("le", "patio-place"),
    "BELV": ("le", "belvédère"), "VOIE": ("la", "voie"),
}
PLACES = {"PL", "CAR", "RPT", "PARV", "ESPL", "PTTE", "RON", "PAPL", "BELV"}
DISCARDED = {"SOUT", "PONT", "PASS", "PRT", "AUT", "ECH", "GAL", "PER", "ARC", "JAR", "PARC", "BASS", "GRIL"}
NO_NAME = re.compile(r"/")     # « Voie AB/12 »: unnamed street


# ------------------------------------------------------------------------------------------------ phrases
def _flat(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def _shape(desi: str, display_name: str) -> tuple[str | None, str]:
    """(article, name with the common noun in lower case); article None if the type is unknown or does not prefix the name."""
    t = TYPES.get((desi or "").upper())
    if t and _flat(display_name[:len(t[1])]) == _flat(t[1]):
        return t[0], t[1] + display_name[len(t[1]):]
    return None, display_name


def sentence(relation: str, desi: str, display_name: str) -> str:
    """« sous la rue de Rivoli », « au-dessus du boulevard de Grenelle », « croise l'avenue de l'Opéra ».
    Unknown type: name as is (« sous Arcades… », « au-dessus d'Arcades… »)."""
    art, n = _shape(desi, display_name)
    if relation == "au-dessus":
        if art is None:
            return f"au-dessus d'{n}" if _flat(n[:1]) in "aeiouy" else f"au-dessus de {n}"
        return "au-dessus " + {"le": f"du {n}", "la": f"de la {n}", "l'": f"de l'{n}"}[art]
    head = "sous" if relation == "sous" else "croise"
    if art is None:
        return f"{head} {n}"
    return f"{head} {art}{n}" if art == "l'" else f"{head} {art} {n}"


def assemble(parallel: tuple[str, str, str] | None, crossings: list[tuple[str, str]]) -> str | None:
    """parallel: (relation, desi, name); crossings: [(desi, name)] -> one mention or None."""
    pieces = [sentence(*parallel)] if parallel else []
    if crossings:
        names = [sentence("croise", d, n)[len("croise "):] for d, n in crossings[:CROSSINGS_MAX]]
        pieces.append("croise " + " et ".join(names))
    return ", ".join(pieces) or None


# ------------------------------------------------------------------------------------------------ rule
def _unitary(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.divide(v, n, out=np.zeros_like(v), where=n > 0)


def _angle(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Angle difference between unoriented directions, in degrees (0-90)."""
    c = np.abs(np.sum(_unitary(a) * _unitary(b), axis=-1))
    return np.degrees(np.arccos(np.clip(c, 0.0, 1.0)))


class Rule:
    """Single rule, in Lambert-93. `tracks`: l_longmin, c_desi, geometry (lines); `roadways`: polygons;
    `paris`: footprint of Paris (by default: concave hull of the Ville's centrelines)."""

    def __init__(self, tracks: gpd.GeoDataFrame, roadways: gpd.GeoDataFrame, paris=None):
        v = tracks[["l_longmin", "c_desi", "geometry"]].copy()
        v["c_desi"] = v["c_desi"].fillna("").astype(str).str.upper()
        v["l_longmin"] = v["l_longmin"].fillna("").astype(str)
        v = v[(v.l_longmin != "") & ~v.c_desi.isin(DISCARDED) & ~v.l_longmin.str.contains(NO_NAME)]
        v = v.explode(index_parts=False).reset_index(drop=True)
        v = v[v.geometry.notna() & ~v.geometry.is_empty & (v.geometry.length > 0)].reset_index(drop=True)
        self.geom = v.geometry.values
        self.display_name = v.l_longmin.to_numpy()
        self.desi = v.c_desi.to_numpy()
        self.place = np.isin(self.desi, list(PLACES))
        self.tree = shapely.STRtree(self.geom)
        ch = roadways.geometry.values
        self.roadways = shapely.STRtree(ch[~shapely.is_empty(ch)])
        if paris is None:
            paris = shapely.concave_hull(shapely.MultiPoint(shapely.get_coordinates(tracks.geometry.values)), ratio=0.02)
        self.paris = paris
        shapely.prepare(self.paris)

    @classmethod
    def from_files(cls, tracks: Path = FILE_TRACKS, roadways: Path = FILE_ROADWAYS) -> "Rule":
        return cls(gpd.read_file(tracks).to_crs(EPSG), gpd.read_file(roadways).to_crs(EPSG))

    def _direction_axis(self, i: np.ndarray, pts: np.ndarray) -> np.ndarray:
        g = self.geom[i]
        s = shapely.line_locate_point(g, shapely.points(pts))
        lg = shapely.length(g)
        a = shapely.get_coordinates(shapely.line_interpolate_point(g, np.maximum(s - HALF_TANGENT, 0)))
        b = shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(s + HALF_TANGENT, lg)))
        return b - a

    def _under_l_footprint(self, departure: np.ndarray, arrival: np.ndarray, margin: float) -> np.ndarray:
        """True if the whole start -> end segment stays at most `margin` m from a carriageway."""
        if not len(departure):
            return np.zeros(0, bool)
        lg = np.hypot(*(arrival - departure).T)
        n = np.maximum(2, np.ceil(lg / STEP_CHECK).astype(int) + 1)
        that = np.repeat(np.arange(len(departure)), n)
        t = np.concatenate([np.linspace(0, 1, k) for k in n])
        p = departure[that] + (arrival - departure)[that] * t[:, None]
        _, d = self.roadways.query_nearest(shapely.points(p), return_distance=True, all_matches=False)
        ok = d <= margin + 1e-9
        return np.bincount(that, weights=~ok, minlength=len(departure)) == 0

    def mentions(self, xy: np.ndarray, category: str) -> list[str | None]:
        """One mention (or None) per vertex of the xy polyline (n x 2, Lambert-93)."""
        xy = np.asarray(xy, float)[:, :2]
        n = len(xy)
        out: list[str | None] = [None] * n
        margin = MARGIN.get(category or "")
        if margin is None or n < 2:
            return out
        inside = shapely.contains_xy(self.paris, xy[:, 0], xy[:, 1])
        if not inside.any():
            return out
        tang = xy[np.minimum(np.arange(n) + 1, n - 1)] - xy[np.maximum(np.arange(n) - 1, 0)]
        pts = shapely.points(xy)
        relation = "au-dessus" if category == "elevated" else "sous"

        # 1. parallel
        by: dict[int, int] = {}
        k, i = self.tree.query(pts, predicate="dwithin", distance=AXIS_MAX)
        m = inside[k]
        k, i = k[m], i[m]
        if len(k):
            d = shapely.distance(pts[k], self.geom[i])
            ang = _angle(tang[k], self._direction_axis(i, xy[k]))
            m = self.place[i] | (ang <= PARALLEL_ANGLE)
            k, i, d = k[m], i[m], d[m]
            proj = shapely.get_coordinates(shapely.line_interpolate_point(self.geom[i], shapely.line_locate_point(self.geom[i], pts[k])))
            ok = self._under_l_footprint(xy[k], proj, margin)
            k, i, d = k[ok], i[ok], d[ok]
            for kk, ii, _ in sorted(zip(k, i, d), key=lambda r: r[2]):
                by.setdefault(int(kk), int(ii))

        # 2. crossings: vertex cell (previous middle -> vertex -> next middle)
        cross: dict[int, list[int]] = defaultdict(list)
        mil = (xy[:-1] + xy[1:]) / 2
        cell = [shapely.LineString(np.vstack([mil[j - 1] if j > 0 else xy[0], xy[j], mil[j] if j < n - 1 else xy[-1]]))
                for j in range(n)]
        cell = np.array(cell, dtype=object)
        k, i = self.tree.query(cell, predicate="intersects")
        m = inside[k] & ~self.place[i]
        k, i = k[m], i[m]
        if len(k):
            x = shapely.get_coordinates(shapely.point_on_surface(shapely.intersection(cell[k], self.geom[i])))
            ang = _angle(tang[k], self._direction_axis(i, x))
            dist = np.hypot(*(x - xy[k]).T)
            m = ang >= ANGLE_CROSSING
            for kk, ii, _ in sorted(zip(k[m], i[m], dist[m]), key=lambda r: r[2]):
                cross[int(kk)].append(int(ii))

        for j in range(n):
            if not inside[j]:
                continue
            p = by.get(j)
            parallel = (relation, self.desi[p], self.display_name[p]) if p is not None else None
            seen = {self.display_name[p]} if p is not None else set()
            cr = []
            for ii in cross.get(j, []):
                if self.display_name[ii] not in seen:
                    seen.add(self.display_name[ii])
                    cr.append((self.desi[ii], self.display_name[ii]))
            out[j] = assemble(parallel, cr)
        return out


# ------------------------------------------------------------------------------------------------ export
def _sha256(f: Path) -> str:
    h = hashlib.sha256()
    with f.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _registry() -> dict:
    lines = yaml.safe_load((ROOT / "SOURCES.yaml").read_text()).get("sources") or []
    return {r.get("id"): r for r in lines if isinstance(r, dict)}


def check_entrances() -> tuple[list[str], bool]:
    """(problems, republishable). File missing or fingerprint different from the register = problem."""
    reg = _registry()
    pb, rep = [], True
    for sid, f in ((SRC_TRACKS, FILE_TRACKS), (SRC_ROADWAYS, FILE_ROADWAYS)):
        r = reg.get(sid) or {}
        rep &= str(r.get("republishable", "")).lower() in ("yes", "oui", "true", "1")
        if not f.exists():
            pb.append(f"{f.relative_to(ROOT)} absent")
        elif r.get("sha256") and _sha256(f) != r["sha256"]:
            pb.append(f"{f.relative_to(ROOT)}: fingerprint different from the register ({sid})")
    return pb, rep


def _to_l93():
    return Transformer.from_crs(4326, EPSG, always_xy=True)


def compute(rule: Rule, objects: list[dict]) -> tuple[list[str], dict[str, list[int]], list[dict]]:
    """phrases, {id: [k0, k1, index, ...] (runs of vertices k0 <= k < k1)}, statistics rows per vertex."""
    T = _to_l93()
    sentences: dict[str, int] = {}
    exit: dict[str, list[int]] = {}
    stats = []
    for o in objects:
        if o.get("g") != "L":
            continue
        c = np.asarray(o["c"], float).reshape(-1, 3)
        x, y = T.transform(c[:, 0], c[:, 1])
        xy = np.c_[x, y]
        cl = o.get("cl") or ""
        ms = rule.mentions(xy, cl)
        if o.get("t") == "track" and cl in ("underground", "covered"):
            inside = shapely.contains_xy(rule.paris, x, y)
            for li in (o.get("li") or "").split(";"):
                if li.strip():
                    stats += [{"line": li.strip(), "paris": bool(inside[j]), "mention": ms[j] is not None,
                               "sous": bool(ms[j] and ms[j].startswith("sous"))} for j in range(len(ms))]
        if not any(ms):
            continue
        rle, j = [], 0
        while j < len(ms):
            j2 = j
            while j2 < len(ms) and ms[j2] == ms[j]:
                j2 += 1
            if ms[j] is not None:
                rle += [j, j2, sentences.setdefault(ms[j], len(sentences))]
            j = j2
        exit[o["id"]] = rle
    return list(sentences), exit, stats


def _write(display_name: str, obj) -> int:
    f = OUTPUT / display_name
    f.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    return f.stat().st_size


def resume_by_line(stats: list[dict]) -> list[tuple[str, int, int, int]]:
    """(line, underground or covered vertices in Paris, with a mention, of which « under »)."""
    agg: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for s in stats:
        if s["paris"]:
            a = agg[s["line"]]
            a[0] += 1
            a[1] += s["mention"]
            a[2] += s["sous"]
    from pipeline.export.tiles import _key_line
    return [(l, *agg[l]) for l in sorted(agg, key=_key_line)]


def export() -> dict | None:
    mf = OUTPUT / "manifest.json"
    if not mf.exists():
        raise SystemExit("manifeste.json missing: run « uv run python -m pipeline.export.tiles » first.")
    manifest = json.loads(mf.read_text())
    pb, rep = check_entrances()
    if not pb and manifest.get("republishable_only") and not rep:
        pb.append("non-republishable sources and « republishable only » export")
    info = None
    if pb:
        (OUTPUT / NAME_FILE).unlink(missing_ok=True)
        manifest.get("files", {}).pop(NAME_FILE, None)
        print("profile streets: nothing written (" + " ; ".join(pb) + ")")
    else:
        rule = Rule.from_files()
        objects = []
        for c in LAYERS:
            d = json.loads((OUTPUT / manifest["layers"][c]["file"]).read_text())
            objects += [{**d.get("common", {}), **o} for o in d["objects"]]
        sentences, by_object, stats = compute(rule, objects)
        size = _write(NAME_FILE, {
            "sources": [SRC_TRACKS, SRC_ROADWAYS], "rep": rep, "method": METHOD, "attributions": ATTRIBUTIONS,
            "thresholds": {"axe_max_m": AXIS_MAX, "angle_parallele_deg": PARALLEL_ANGLE,
                       "angle_croisement_deg": ANGLE_CROSSING, "marge_chaussee_m": MARGIN},
            "format": "objects: id -> [k0, k1, i, ...]: vertices k0 <= k < k1 of the object -> sentences[i]",
            "sentences": sentences, "objects": by_object})
        by_line = resume_by_line(stats)
        n_som = sum(r[1] for r in by_line)
        n_men = sum(r[2] for r in by_line)
        info = {"file": NAME_FILE, "objects": len(by_object), "sentences": len(sentences), "rep": rep,
                "method": METHOD, "attributions": ATTRIBUTIONS,
                "sommets_souterrains_paris": n_som, "avec_mention": n_men}
        manifest.setdefault("files", {})[NAME_FILE] = size
        for sid in (SRC_TRACKS, SRC_ROADWAYS):
            r = _registry().get(sid) or {}
            manifest.setdefault("sources", {}).setdefault(
                sid, {"title": r.get("title"), "license": r.get("license"), "rep": rep})
        print(f"profile streets -> {(OUTPUT / NAME_FILE).relative_to(ROOT)}: {size / 1e3:.0f} kB, "
              f"{len(by_object)} objects, {len(sentences)} sentences")
        print(f"  underground or covered vertices in Paris: {n_som}, with a mention: {n_men} "
              f"({100 * n_men / max(n_som, 1):.0f} %)")
        for l, a, b, s in by_line:
            print(f"  {l:6s} {a:6d} vertices  mention {100 * b / max(a, 1):3.0f} %  of which « sous » {100 * s / max(a, 1):3.0f} %")
    manifest["street_profile"] = info
    _write("manifest.json", manifest)
    return info


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    export()
