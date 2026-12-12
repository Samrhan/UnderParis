"""Overpass queries of the OSM Cartographer (metro/RER network and Châtelet-Les Halles pilot).

The queries are static, except those that depend on the identifiers of the line
relations (they are then built from the raw file `reseau_relations`, itself
cached: the replay gives back exactly the same query).
"""
from __future__ import annotations

# (south, west, north, east)
FOOTPRINT_NETWORK = (48.74, 2.17, 48.96, 2.57)
FOOTPRINT_PILOT = (48.858, 2.340, 48.866, 2.352)
# Bounding rectangle of inner Paris (woods included): "Paris footprint"
# for the RER service tracks.
FOOTPRINT_PARIS = (48.8156, 2.2241, 48.9022, 2.4699)

# Modest announced resources: a loaded server refuses (504) greedy queries.
HEADER = "[out:json][timeout:120][maxsize:536870912];"
HEADER_LIGHT = "[out:json][timeout:60][maxsize:134217728];"


def _bb(e) -> str:
    return ",".join(f"{v:g}" for v in e)


R = _bb(FOOTPRINT_NETWORK)
P = _bb(FOOTPRINT_PILOT)
PARIS = _bb(FOOTPRINT_PARIS)

NETWORK_METRO_TRACKS = f"""{HEADER}
way["railway"="subway"]({R})->.v;
.v out body geom qt;
node(w.v)(if:count_tags()>0);
out body qt;
"""

NETWORK_RELATIONS = f"""{HEADER_LIGHT}
(
  relation["type"="route"]["route"="subway"]({R});
  relation["type"="route"]["route"="train"]["network"~"RER"]({R});
  relation["type"="route"]["route"="train"]["ref"~"^[A-E]$"]({R});
)->.r;
.r out body qt;
relation(br.r)["type"="route_master"];
out body qt;
"""


def network_rer_tracks(ids_relations: list[int]) -> str:
    ids = ",".join(str(i) for i in sorted(ids_relations))
    return f"""{HEADER}
relation(id:{ids})->.r;
way(r.r)["railway"~"^(rail|light_rail)$"]({R})->.v;
.v out body geom qt;
node(w.v)(if:count_tags()>0);
out body qt;
"""


# RER "connected tracks" candidates: service tracks within Paris, and any railway
# track in a tunnel or covered within the network footprint. The sorting (connectivity to
# the RER relation tracks) is done locally.
NETWORK_RAIL_CONNECTED = f"""{HEADER}
(
  way["railway"~"^(rail|light_rail)$"]["service"]({PARIS});
  way["railway"~"^(rail|light_rail)$"]["tunnel"]["tunnel"!="no"]({R});
  way["railway"~"^(rail|light_rail)$"]["covered"]["covered"!="no"]({R});
)->.v;
.v out body geom qt;
node(w.v)(if:count_tags()>0);
out body qt;
"""

NETWORK_STATIONS = f"""{HEADER}
(
  nwr["railway"~"^(station|halt)$"]({R});
  nwr["public_transport"="station"]({R});
  node["station"="subway"]({R});
)->.st;
(
  node["public_transport"="stop_position"]["subway"="yes"]({R});
  node["public_transport"="stop_position"]["train"="yes"]({R});
  node["railway"="stop"]({R});
)->.sp;
node["railway"~"^(subway_entrance|train_station_entrance)$"]({R})->.en;
(
  relation["public_transport"="stop_area"](bn.st);
  relation["public_transport"="stop_area"](bw.st);
  relation["public_transport"="stop_area"](br.st);
  relation["public_transport"="stop_area"](bn.sp);
  relation["public_transport"="stop_area"](bn.en);
)->.sa;
relation["public_transport"="stop_area_group"](br.sa)->.sag;
.st out body center qt;
.sp out body qt;
.en out body qt;
.sa out body qt;
.sag out body qt;
"""

# Area footprints of the stations (the NETWORK_STATIONS query returns only the centres).
NETWORK_STATIONS_FOOTPRINTS = f"""{HEADER_LIGHT}
(
  way["public_transport"="station"]({R});
  way["railway"~"^(station|halt)$"]({R});
  relation["public_transport"="station"]({R});
  relation["railway"~"^(station|halt)$"]({R});
)->.s;
.s out body geom qt;
"""


def network_platforms(ids_relations: list[int]) -> str:
    ids = ",".join(str(i) for i in sorted(ids_relations))
    return f"""{HEADER}
relation(id:{ids})->.r;
(
  nwr["railway"="platform"]({R});
  nwr["public_transport"="platform"]["subway"="yes"]({R});
  nwr["public_transport"="platform"]["train"="yes"]({R});
  node(r.r)["public_transport"="platform"]({R});
  way(r.r)["public_transport"="platform"]({R});
  relation(r.r)["public_transport"="platform"];
)->.q;
.q out body geom qt;
"""


NETWORK_WATER = f"""{HEADER}
(
  way["natural"="water"]["water"~"^(river|canal|basin|lock|harbour|reservoir)$"]({R});
  relation["natural"="water"]["water"~"^(river|canal|basin|lock|harbour|reservoir)$"]({R});
  way["waterway"~"^(riverbank|dock)$"]({R});
  relation["waterway"~"^(riverbank|dock)$"]({R});
  way["waterway"~"^(river|canal)$"]({R});
  way["natural"="water"]["name"~"Seine|Marne|[Cc]anal|Villette|Arsenal|Ourcq"]({R});
  relation["natural"="water"]["name"~"Seine|Marne|[Cc]anal|Villette|Arsenal|Ourcq"]({R});
)->.e;
.e out body geom qt;
"""

PILOT_OBJECTS = f"""{HEADER}
(
  nwr["railway"]({P});
  nwr["public_transport"]({P});
  nwr["indoor"]({P});
  nwr["level"]({P});
  nwr["highway"~"^(footway|steps|corridor|elevator|pedestrian)$"]({P});
  nwr["conveying"]({P});
  nwr["entrance"]({P});
  nwr["tunnel"]({P});
)->.o;
.o out body geom qt;
(
  relation(bn.o);
  relation(bw.o);
  relation(br.o);
)->.rel;
(.rel; - .o;);
out body qt;
"""
