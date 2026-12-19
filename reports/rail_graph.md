# Rail graph

Produced by `uv run python -m pipeline.inference.rail_graph`.

Nodes: 60285 (of which 36496 vertices added by densification at 20 m). Segments: 60595. Ways: 2991.

## Choices

- Input OSM ways: 3106. Discarded: 60 (other network 19, without a line in the perimeter 41: Orlyval, lines 15 to 18, track bundles without neighbours).
- M2: component of 0.8 km linked by an ASSUMED crossover of 3.0 m (nodes 12802018096 – 3703619719); OSM maps no connection.
- M7: component of 0.7 km linked by an ASSUMED crossover of 4.8 m (nodes 5527702561 – 635039724); OSM maps no connection.
- M14: component of 27.4 km linked by an ASSUMED crossover of 2.0 m (nodes 11405147430 – 7309402516); OSM maps no connection.
- RER C: component of 5.2 km discarded from the line (558 m from the rest; isolated by the footprint clipping or a section without a connection).
- RER C: component of 5.2 km discarded from the line (573 m from the rest; isolated by the footprint clipping or a section without a connection).
- RER C: component of 3.8 km discarded from the line (5785 m from the rest; isolated by the footprint clipping or a section without a connection).
- RER C: component of 3.8 km discarded from the line (5784 m from the rest; isolated by the footprint clipping or a section without a connection).
- OSM nodes shared by two lines that pass through them (crossing or stacking drawn with shared nodes, not a junction): 34, split: 264475311 (M8 / M9 -> -36463), 1481147746 (M12 / M4 -> -36464), 6898067273 (M1 / M9 -> -36465), 6898067274 (M1 / M9 -> -36466), 8515111471 (M8 / M9 -> -36467), 8515111484 (M8 / M9 -> -36468), 8515111490 (M8 / M9 -> -36469), 10271553600 (M13 / M6 -> -36470), 10271553601 (M13 / M6 -> -36471), 11563663279 (M8 / M9 -> -36472), 11563663283 (M8 / M9 -> -36473), 11563663284 (M8 / M9 -> -36474), 11563663285 (M8 / M9 -> -36475), 11563663286 (M8 / M9 -> -36476), 11563663287 (M8 / M9 -> -36477), 11563663288 (M8 / M9 -> -36478), 11563663289 (M8 / M9 -> -36479), 11563663290 (M8 / M9 -> -36480), 11563663295 (M8 / M9 -> -36481), 11563663296 (M8 / M9 -> -36482), 11563663297 (M8 / M9 -> -36483), 11563663298 (M8 / M9 -> -36484), 11563663299 (M8 / M9 -> -36485), 11563663300 (M8 / M9 -> -36486), 11563663301 (M8 / M9 -> -36487), 11563663302 (M8 / M9 -> -36488), 11563663303 (M8 / M9 -> -36489), 11563663304 (M8 / M9 -> -36490), 11563663305 (M8 / M9 -> -36491), 11563663306 (M8 / M9 -> -36492), 11563663311 (M8 / M9 -> -36493), 11563663316 (M8 / M9 -> -36494), 11563663317 (M8 / M9 -> -36495), 11563663318 (M8 / M9 -> -36496).
- Hub chatelet_les_halles: 7 named platform tracks (1A, 1B, 2A, 2B, 3, 4, Z), 109 nodes, a single platform level.
- Stations x line: 522; without a linked track: 5 (Orly Ville RER C, Rungis - La Fraternelle RER C, Chemin d'Antony RER C, Pont de Rungis Aéroport d'Orly RER C, Pierrefitte - Stains RER D).
- Origin of the platform zone: {'points_of_stop+quais': 282, 'points_of_stop': 195, 'node_station': 36, 'track_a_minus_of_150_m': 5, 'node_station+quais': 4}.

## By line

| line | km of track | components | underground | elevated | assumed links | stations |
|---|---|---|---|---|---|---|
| M1 | 39.8 | 1 | 97 % | 1 % | 0 | 25 |
| M2 | 30.6 | 1 | 83 % | 13 % | 1 | 25 |
| M3 | 23.2 | 1 | 96 % | 0 % | 0 | 25 |
| M4 | 31.2 | 1 | 98 % | 0 % | 0 | 29 |
| M5 | 37.8 | 1 | 69 % | 4 % | 0 | 22 |
| M6 | 33.5 | 1 | 62 % | 28 % | 0 | 28 |
| M7 | 42.1 | 1 | 74 % | 0 % | 1 | 38 |
| M8 | 41.0 | 1 | 65 % | 2 % | 0 | 38 |
| M9 | 32.8 | 1 | 97 % | 0 % | 0 | 37 |
| M10 | 23.0 | 1 | 100 % | 0 % | 0 | 23 |
| M11 | 28.9 | 1 | 90 % | 4 % | 0 | 19 |
| M12 | 23.9 | 1 | 95 % | 0 % | 0 | 31 |
| M13 | 57.2 | 1 | 82 % | 3 % | 0 | 32 |
| M14 | 55.9 | 1 | 100 % | 0 % | 1 | 20 |
| M3bis | 6.2 | 1 | 100 % | 0 % | 0 | 4 |
| M7bis | 9.0 | 1 | 100 % | 0 % | 0 | 8 |
| RER A | 118.2 | 1 | 51 % | 9 % | 0 | 25 |
| RER B | 99.0 | 1 | 25 % | 3 % | 0 | 29 |
| RER C | 111.0 | 1 | 44 % | 6 % | 0 | 35 |
| RER D | 62.2 | 1 | 34 % | 2 % | 0 | 10 |
| RER E | 97.7 | 1 | 27 % | 3 % | 0 | 19 |
