"""OSM Cartographer: catacombs of Paris, PUBLIC VISITOR ROUTE only.

Replayable:  uv run python -m pipeline.adapters.osm_catacombs   (data/raw/osm/ cache if present)

Scope (user request, 2026-12-14): the municipal ossuary open to the public
(entrance place Denfert-Rochereau, exit rue Rémy-Dumoncel). The network not open to the public
is not part of the project: the query removes in advance from the response the underground paths
with access no/private (they are only counted, without geometry or name, by `out count`), and the
classification below excludes from the useful extraction any underground path not connected to the
public route. Nothing is corrected; no writing to OpenStreetMap.

Outputs:
  data/raw/osm/catacombes_parcours.{json,json.sha256,overpassql,meta.json}  (raw, via overpass.py)
  data/interim/catacombs/osm_objects.jsonl   one line per useful object (Cartographer schema + class)
  data/interim/catacombs/osm_audit.json     counts, lengths, continuity
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict

from pyproj import Geod

from . import overpass

ROOT = overpass.ROOT
OUTPUT = ROOT / "data" / "interim" / "catacombs"
BATCH = "catacombs"
CENTER = (48.8338, 2.3324)
RADIUS_M = 800
A = f"around:{RADIUS_M},{CENTER[0]},{CENTER[1]}"
PATH = '["highway"~"^(footway|steps|corridor|path|elevator)$"]'
RESTRICTED = '["access"~"^(no|private)$"]'

QL = f"""[out:json][timeout:120][maxsize:268435456];
/* underground paths with restricted access: counted only, never returned */
(
  way{PATH}["tunnel"]{RESTRICTED}({A});
  way{PATH}["layer"~"^-"]{RESTRICTED}({A});
  way{PATH}["level"~"^-"]{RESTRICTED}({A});
  way{PATH}["indoor"]{RESTRICTED}({A});
)->.restreint;
.restreint out count;
/* objects named Catacombes / Ossuaire and attractions, museums, historic objects */
(
  nwr["name"~"catacomb|ossuaire",i]({A});
  nwr["tourism"~"^(attraction|museum)$"]({A});
  nwr["historic"]({A});
)->.poi;
/* underground or indoor footpaths, indoor objects, layer<0, level<0 */
(
  way{PATH}["tunnel"]({A});
  nwr["indoor"]({A});
  nwr["layer"~"^-"]({A});
  nwr["level"~"^-"]({A});
)->.sout;
(.sout; - .restreint;)->.sout;
/* entrances: only near the objects named Catacombes / Ossuaire (the ~1800 building
   doors within the radius are not useful) */
nwr["name"~"catacomb|ossuaire",i]({A})->.cat;
node["entrance"](around.cat:200)->.ent;
(.poi; .sout; .ent;);
out body geom qt;
"""


def load() -> dict:
    return overpass.query("catacombes_parcours", QL)


_GEOD = Geod(ellps="WGS84")


def length_m(coords: list[tuple[float, float]]) -> float:
    if len(coords) < 2:
        return 0.0
    lons, lats = zip(*coords)
    return float(_GEOD.line_length(lons, lats))


def geometry(e: dict) -> dict | None:
    if e["type"] == "node":
        return {"type": "Point", "coordinates": [e["lon"], e["lat"]]}
    if e["type"] == "way" and e.get("geometry"):
        c = [[p["lon"], p["lat"]] for p in e["geometry"] if p]
        if len(c) >= 4 and e.get("nodes") and e["nodes"][0] == e["nodes"][-1] and (
                e.get("tags", {}).get("area") == "yes" or "building" in e.get("tags", {})
                or "tourism" in e.get("tags", {}) or "indoor" in e.get("tags", {})):
            return {"type": "Polygon", "coordinates": [c]}
        return {"type": "LineString", "coordinates": c}
    if e["type"] == "relation":
        lines = [[[p["lon"], p["lat"]] for p in m.get("geometry", []) if p]
                  for m in e.get("members", []) if m.get("type") == "way" and m.get("geometry")]
        return {"type": "MultiLineString", "coordinates": lines} if lines else None
    return None


def _point(e: dict) -> tuple[float, float]:
    if e["type"] == "node":
        return e["lon"], e["lat"]
    g = [p for p in e.get("geometry", []) if p] or [
        p for m in e.get("members", []) for p in m.get("geometry", []) if p]
    return (sum(p["lon"] for p in g) / len(g), sum(p["lat"] for p in g) / len(g)) if g else (0.0, 0.0)


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return float(_GEOD.inv(a[0], a[1], b[0], b[1])[2])


def _underground(t: dict) -> bool:
    return (t.get("tunnel") not in (None, "no", "building_passage") or "indoor" in t
            or str(t.get("layer", "")).startswith("-") or str(t.get("level", "")).startswith("-")
            or t.get("location") == "underground")


def classify(doc: dict) -> tuple[list[dict], dict]:
    """Returns (useful objects, audit). Classes:
      parcours_public  object named Catacombes/Ossuaire tagged tourism=museum|attraction, entrance
                       carrying the museum's address within 30 m of it, or underground path
                       connected to these objects (none in OSM as of 2026-12-14);
      indice_parcours  object whose text tag designates the entrance or the exit of the catacombs;
      contexte_denfert public underground pedestrian path/object within 150 m of the entrance or
                       the exit (corridors and entrances of the Denfert-Rochereau station);
    everything else is only counted (audit), without geometry in the useful output."""
    els = [e for e in doc["elements"] if e["type"] in ("node", "way", "relation")]
    tallies_restricted = next((e["tags"] for e in doc["elements"] if e["type"] == "count"), {})
    name_cat = lambda t: any(k in str(t.get(c, "")).lower() for c in ("name", "name:fr")
                            for k in ("catacomb", "ossuaire"))
    museums = [e for e in els if name_cat(e.get("tags", {}))
              and e.get("tags", {}).get("tourism") in ("museum", "attraction")]
    adr_museum = {(e["tags"].get("addr:housenumber"), e["tags"].get("addr:street")) for e in museums}
    anchors = [_point(e) for e in museums]
    useful, other = [], Counter()
    for e in els:
        t = e.get("tags", {})
        p = _point(e)
        d = min((_dist(p, a) for a in anchors), default=1e9)
        category = None
        if e in museums:
            category = "route_public"
        elif "entrance" in t and d < 30 and (t.get("addr:housenumber"), t.get("addr:street")) in adr_museum:
            category = "route_public"
        elif any("catacomb" in str(v).lower() for k, v in t.items()
                 if k.endswith(("location", "description", "note"))):
            category = "index_route"
        elif d < 150 and t.get("access") not in ("no", "private") and (
                (("highway" in t) and _underground(t)) or t.get("railway") == "subway_entrance"
                or t.get("highway") == "elevator"):
            category = "context_denfert"
        if category is None:
            key = ("underground_" if _underground(t) else "") + (
                "path" if "highway" in t else "entrance" if "entrance" in t else
                "voie_ferree" if t.get("railway") in ("subway", "rail") else
                "attraction_or_museum" if t.get("tourism") in ("attraction", "museum") else
                "historic" if "historic" in t else "other")
            if t.get("tourism") in ("attraction", "museum") and t.get("location") == "underground":
                key = "underground_site_distinct_outside_perimeter"
            other[key] += 1
            continue
        useful.append({"osm_type": e["type"], "osm_id": e["id"], "tags": t,
                       "geometry": geometry(e), "nodes": e.get("nodes", []), "batch": BATCH,
                       "category": category, "distance_anchor_m": round(d, 1)})
    # route: paths (highway) classified parcours_public
    paths = [u for u in useful if u["category"] == "route_public" and u["osm_type"] == "way"
               and "highway" in u["tags"]]
    long_m = sum(length_m([tuple(c) for c in u["geometry"]["coordinates"]]) for u in paths)
    museum = next((u for u in useful if u["tags"].get("tourism") == "museum"), None)
    exit = next((u for u in useful if u["tags"].get("tourism") == "attraction"), None)
    audit = {
        "query": "data/raw/osm/catacombes_parcours.overpassql",
        "osm_base": doc.get("osm3s", {}).get("timestamp_osm_base"),
        "elements_rendered": len(els),
        "underground_paths_access_restricted_non_rendered": tallies_restricted,
        "useful_by_class": dict(Counter(u["category"] for u in useful)),
        "kept_non_by_category": dict(other),
        "route": {
            "paths_traces": len(paths), "traced_length_m": round(long_m, 1),
            "stairs_traces": sum(u["tags"].get("highway") == "steps" for u in paths),
            "with_level": sum("level" in u["tags"] for u in paths),
            "with_layer": sum("layer" in u["tags"] for u in paths),
            "continuity_entrance_exit": False if not paths else None,
        },
        "distance_straight_museum_exit_m": round(_dist(
            tuple(museum["geometry"]["coordinates"]), tuple(exit["geometry"]["coordinates"])), 1)
        if museum and exit else None,
    }
    return useful, audit


def main() -> None:
    doc = load()
    useful, audit = classify(doc)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "osm_objects.jsonl").open("w", encoding="utf-8") as f:
        for u in sorted(useful, key=lambda u: (u["category"], u["osm_type"], u["osm_id"])):
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    (OUTPUT / "osm_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(audit, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
