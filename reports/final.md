# Paris underground in 3D, V0: final report

## Honest summary

This map is a **realistic estimate**, not a survey. The plan routes come from OpenStreetMap; underground altitudes are almost all computed. Reading the three words:

- **sourced**: the altitude comes from a source (IGN terrain for what is at ground level, published depth or elevation);
- **inferred**: it is computed from sourced information (converted OSM level, interpolation between two published depths under slope and crossing constraints);
- **assumed**: it comes from a typical value (usual depth for a family of structures) or the feature itself is assumed (unattested route).

| Scope | Sourced | Inferred | Assumed |
|---|---|---|---|
| Metro + RER tracks, all (by length, 971 km) | 33 % | 47 % | 19 % |
| **Underground tracks only** (594 km) | 5 % | 73 % | 22 % |
| Metro (4741 objects, by count) | 25 % | 52 % | 23 % |
| RER (3935 objects, by count) | 49 % | 25 % | 25 % |
| Passenger spaces (8454 objects, by count) | 22 % | 59 % | 19 % |
| Quarries (3915 objects, by count) | 0 % | 0 % | 100 % |
| Sewers (23565 objects, by count) | 0 % | 0 % | 100 % |

- The « sourced » share of tracks is almost entirely made up of **open-air** sections, whose altitude is that of the IGN terrain. Underground, the sourced share is 5 %.
- Features whose route itself is assumed: 28489 out of 44615 (64 %); excluding quarries and sewers: 1009 out of 17135.
- Stated uncertainty (one standard deviation) on the rail altitude underground: median 2.7 m, 9th decile 5.3 m.
- Cross-validation on 184 published depths (one station removed at a time): median error **1.9 m** after the fit versus 2.9 m for the naive estimate (means 2.7 m and 4.1 m). Widening factor applied to the uncertainties: 1.42.
- The **sewers** are entirely assumed (a typical sewer under the centreline of every street in Paris, no public route). The **quarries** are regulatory perimeters from the PLU extruded to a typical depth: they say where voids may exist, not where they are.

## Running the map

```bash
cd viewer && npm install && npm run dev
```

Then open the address shown (http://localhost:5173 by default). Modes: `?mode=overview`, `?mode=station`, `?mode=tracks`. To regenerate everything from the caches: see « Replay » at the end of the report.

## What the model contains

| Layer | Type | Features | of which assumed |
|---|---|---|---|
| catacombs | access | 2 | 0 |
| catacombs | stair | 2 | 2 |
| catacombs | tunnel | 1 | 1 |
| Metro | platform | 804 | 405 |
| Metro | switch | 305 | 0 |
| Metro | track | 3632 | 3 |
| Passenger spaces | access | 1780 | 0 |
| Passenger spaces | corridor | 3467 | 181 |
| Passenger spaces | elevator | 259 | 3 |
| Passenger spaces | escalator | 778 | 67 |
| Passenger spaces | hall | 655 | 24 |
| Passenger spaces | stair | 1515 | 321 |
| Quarries | zone | 3915 | 3915 |
| RER | platform | 263 | 2 |
| RER | switch | 588 | 0 |
| RER | track | 3084 | 0 |
| Sewers | tunnel | 23565 | 23565 |

- Altitudes recorded: 116021; by method: {'heuristic': 44408, 'interpolated': 29283, 'cited': 25972, 'floor_level_converted': 14519, 'elevation_document': 1839}.
- Rail graph: 6406 nodes, 6716 edges; pedestrian graph: 10208 nodes, 14887 edges.
- Reference stations matched to OSM: 413 out of 414 (100 %). The reference list is the Apur one completed with Wikidata, since the Île-de-France Mobilités one is closed to robots.

## Published depths (anchors)

- 173 station x line anchors (139 stations), taken from 315 recorded values of which 215 were kept after 100 % verification against the source.
- By line: {'M1': 10, 'M10': 4, 'M11': 17, 'M12': 6, 'M13': 5, 'M14': 12, 'M2': 8, 'M3': 15, 'M3bis': 4, 'M4': 21, 'M5': 10, 'M6': 20, 'M7': 3, 'M7bis': 1, 'M8': 4, 'M9': 4, 'RER A': 8, 'RER B': 3, 'RER C': 12, 'RER D': 2, 'RER E': 4}.
- Details: `reports/anchors.md`. A published depth rarely says what it measures (platform, rail, vault) or from which point on the ground: the uncertainty of an anchor is rarely below 1 m.
- 8 point anchors on open line (rail elevation given by a text at a street, a canal or the Seine), placed at the intersection of the route with that axis.
- 3 point anchors taken from the submitted documents (D-032: depths of the rail under boulevard Haussmann, difference of two elevations from the same 1921 figure), at the crossing of the two lines.
- Of which 13 altitudes **measured on a scaled long profile** (1903 work, figures illegible but drawing usable): these are not written elevations, their uncertainty is at least 1 m (`reports/measured_profiles.md`).
- Stairs: the count of steps between the street and the platform (OpenStreetMap, 78 stations) gives only a **bound** (the platform is at least at this depth), because the surveys are incomplete. It is imposed as an inequality, never as a measurement (`reports/stairs.md`).
- When two crossing lines each have a published depth nearby, these depths take precedence over the vertical order taken from OpenStreetMap `layer` values.

## Readings made by a third-party agent (Antigravity)

- 248 calls to the Antigravity agent (Gemini model), all logged in `data/interim/agy/journal.jsonl` with the fingerprint of the images sent. It received only pages of public documents already in cache and screenshots of the map; nothing from `data/private/` (D-014).
- Its role: sort the plates of three digitised works (950 views), read the elevations written on the figures, locate stations and lines on the long profiles, review the screenshots of the map.
- None of its readings enters the model unchecked: each value is reviewed against the image by the Verifier, and only the rows in agreement are used.

## Châtelet-Les Halles pilot

- 422 features; assumed: 6 (1 %). By type: {'stair': 112, 'escalator': 93, 'hall': 89, 'corridor': 43, 'track': 36, 'access': 19, 'platform': 18, 'elevator': 11, 'switch': 1}.
- Altitude methods: {'floor_level_converted': 221, 'elevation_document': 88, 'cited': 63, 'interpolated': 40, 'heuristic': 10}.
- RER platform tracks: 1A, 1B, 3, Z, 4, 2B, 2A and four platforms, taken from OpenStreetMap; crossovers between tracks B and D attested by OSM to the north and south. Levels: elevations from a 2011 section (35,5 / 31,1 / 27,0 / 21,5 / 17,6 m, NGF datum probable but not written) and platforms at +12,50 NGF (opinion of the Autorité environnementale, 2012).
- Details of the passenger spaces, of what is attested and what is assumed: `reports/interior-modeler/clh.md`.

## Station interiors (outside the pilot)

196 hubs have their passenger spaces in 3D (6326 features): 12 large hubs and 184 stations or small groups of stations, by a generic modeler (`pipeline/export/hub_interiors.py`). These are NOT measured elevations: the geometry comes from OpenStreetMap interiors, and the altitude of each floor is interpolated between the IGN ground and the model platforms (`floor_level_converted` or `heuristic`, uncertainty of several metres).

| Hub | Lines | Features | Assumed links | Quality |
|---|---|---|---|---|
| Gare de Lyon | M1, M14, RER A, RER D | 232 | 3 | complete |
| Gare du Nord - Magenta - La Chapelle | M2, M4, M5, RER B, RER D, RER E | 601 | 1 | complete |
| Saint-Lazare - Haussmann - Auber - Opéra | M3, M7, M8, M9, M12, M13, M14, RER A, RER E | 782 | 14 | complete |
| Montparnasse-Bienvenüe | M4, M6, M12, M13 | 193 | 1 | complete |
| Gare de l'Est | M4, M5, M7 | 189 | 1 | complete |
| La Défense | M1, RER A, RER E | 575 | 0 | complete |
| Nation | M1, M2, M6, M9, RER A | 32 | 7 | fragments |
| République | M3, M5, M8, M9, M11 | 112 | 4 | access_links_only |
| Charles de Gaulle - Étoile | M1, M2, M6, RER A | 38 | 13 | fragments |
| Saint-Michel - Notre-Dame | M4, M10, RER B, RER C | 181 | 2 | complete |
| Bibliothèque François-Mitterrand | M14, RER C | 370 | 0 | complete |
| Invalides | M8, M13, RER C | 106 | 0 | complete |

The 184 other stations (2915 objects): 22 « complete », 113 « accès et liaisons seulement », 46 « fragments ». A station has an interior only if OpenStreetMap describes at least three underground passenger spaces there; elsewhere nothing is invented (D-019). Full table: `reports/hub_interiors.md`.

- When two stacked lines share the same floor in OpenStreetMap, the floor is split according to the model platforms (Gare de Lyon: RER A below RER D, order confirmed by the user; elsewhere, not confirmed).
- Interchanges missing from OpenStreetMap but attested (same station, Apur reference list, Wikipédia) are restored with ASSUMED corridors and stairs: their existence is established, their route is not.
- Spaces unrelated to transport (car parks, street passages) are discarded. Details by hub: `reports/hub_interiors.md`.

## Realism

Checks from section 11 (`uv run python -m pipeline.checks`, details in `reports/realism.md`):

| Check | Rule | Violations |
|---|---|---|
| slopes | Slope of each track segment <= maximum slope of the line. | 0 |
| horizontal_platforms | Horizontal platforms; tracks along a platform horizontal (10 cm tolerance per section). | 0 |
| crossings | Vertical order at crossings consistent with the retained source, with the required clearance. | 0 |
| ground_and_water | Elevated above the ground, underground below the ground, tunnels below the water bed. | 0 |
| nothing_above_terrain | No underground object (all layers) above the terrain. | 0 |
| depths | Rail depth within the sourced range of the structure family, widened by 20 %. | 0 |
| floor_levels_ordered | Within a hub, levels are stacked in order: a lower level has a lower altitude. | 0 |
| corridors_and_time | Walking lengths compatible with the published transfer times (0.4 to 1.8 m/s). | 0 |
| dimensions | Object dimensions within the gauge ranges. | 0 |
| labels | No inferred value passes for a measurement: every altitude has a method, a sigma, a source or rule. | 0 |
| catacombs_outside_structures | The catacombs route does not intersect in volume any track, platform, corridor or hall of the network. | 0 |

- Declared exceptions: 2 vertical orders given by OSM could not be kept with the maximum slopes and horizontal platforms (lines ['M13']); they are listed in `reports/crossings_removed.csv` and are no longer imposed.
- The rule « depth within the sourced range + 20 % » is checked in platform zones only (D-011): on open line, a tunnel under a hill is deeper without being unrealistic.

## Sources

- 1484 sources in the register (`SOURCES.yaml`); access status: {'ok': 1173, 'inaccessible': 229, 'not_found': 62, 'blocked': 9, 'partial': 2, 'a-verifier': 2, 'non-telecharge': 1, 'ok (fiches) ; données inaccessibles': 1, 'non-en-ligne': 1, 'ok (métadonnées lues, images non téléchargées)': 1, 'ok (robots.txt sans interdiction ; lu par résumé, non téléchargé)': 1, 'ok (lu, non téléchargé)': 1, 'ok (lecture privée)': 1}.
- **Inaccessible without a workaround** (closed robots.txt, account or key required): open data portal and reference list of Île-de-France Mobilités, SNCF open data, opendata.paris.fr, Gallica, several project owners' websites. Nothing was circumvented; equivalent content was taken from other public publishers when it existed.

## Choices made without consulting you, worth knowing

- **D-005**: literal reading of robots.txt files, except the Overpass API (a service made for queries, one at a time, with a cache). Consequence: no IDFM reference list and no GTFS.
- **D-009**: in the acceptance test, `features.type` (which returns the geometry type) was replaced by `features["type"]` (the column); no requirement changed.
- **D-010**: a defunct project website was read through web.archive.org; these documents remain non-republishable as such.
- **D-011**: scope of the depth rule (see Realism).
- **D-012**: the subagents run on Opus 5.5, at your request.
- **D-013**: the 10 % disagreement threshold of a batch counts reading errors, not the duplicates, bounds and ranges discarded by rule; only values in agreement with their source serve as anchors.
- **D-016**: a feature is « non-republishable » only if its route comes from a source with a restrictive or unknown licence, or from a private reading; an elevation taken as a mere value from a cited document is not enough.
- **D-014**: use of Antigravity as a first-hand reader, under the safeguards described above.
- **D-018**: the published version of the repository contains no non-publishable feature. A copyrighted track plan had only been used for a private reading of the topology; what was derived from it has been removed, no route had been copied. Downloaded documents are not redistributed. Check: `uv run python -m pipeline.publication verify`.

## Main limits

- Underground, an altitude without a nearby anchor is a typical value corrected by constraints: it can be wrong by several metres, and the displayed uncertainty says so.
- OpenStreetMap `layer` and `level` values are not altitudes; they contradict each other in places.
- The volumes (tunnels, platforms, halls) are typical cross-sections per family of structures, not surveys.
- About half of the stations have no interior: OpenStreetMap describes only their entrances and platforms, and the project does not invent a typical interior. Where an interior exists, the floors are inferred, not measured; many are partial or fragmentary, and Nation and Étoile are almost empty.
- No data was requested from anyone: that will be the subject of a V1.

## Replay

```bash
uv run python -m pipeline.inference.rail_graph     # rail graph from the OSM cache
uv run python -m pipeline.inference.anchors        # published depths -> rail altitude
uv run python -m pipeline.inference.altitudes       # naive estimate, fit, cross-validation
uv run python -m pipeline.export.network && uv run python -m pipeline.export.secondary
uv run python -m pipeline.export.pilot_interior && uv run python -m pipeline.export.hub_interiors && uv run python -m pipeline.export.canonical
uv run python -m pipeline.checks && uv run python -m pipeline.export.tiles && uv run python -m pipeline.export.french_texts
uv run pytest tests -q
cd viewer && npm run build && npm run captures
```
