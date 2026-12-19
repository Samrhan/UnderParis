# Interior Modeler: Châtelet-Les Halles hub (batch clh)

Produced by `uv run python -m pipeline.export.pilot_interior` (replayable; no platform altitude value is frozen: they are re-read from `data/canonical/features.parquet`). In this run: RER platforms at 12.41 m (cited), i.e. 5.2 m below the floor of the interchange hall; the Ae opinion gives +12,50 NGF (5,1 m).

## 1. What is produced

| Type | Features | Real length (m) | of which assumed (features) | of which assumed (m) |
|---|---|---|---|---|
| corridor | 43 | 411 | 2 | 127 |
| stair | 112 | 1285 | 4 | 69 |
| escalator | 93 | 993 | 0 | 0 |
| elevator | 11 | 125 | 0 | 0 |
| all links | 259 | 2814 | 6 | 197 |

Share of assumed among drawn links: 2.3% by count, 7.0% by length. Spaces (`hall`, Polygon Z at floor level): 89, 41369 m², all from OSM polygons (no assumed space).

Interchange hall (`clh_salle_echanges`, OSM relation 13878511, level -4): 7307 m² with stairwells deducted, oriented bounding rectangle 162.5 × 69.6 m, floor at 17.6 m (cote_document), height 3.1 m.

Pedestrian graph: access 14, hall 1, junction 540, landing 92, platform_metro 12, platform_rer 4 (663 nodes); 858 edges.

| Edges | Origin | Count | Length (m) |
|---|---|---|---|
| corridor | assumed | 2 | 127 |
| corridor | attested by an OSM feature | 468 | 11451 |
| corridor | inferred from the contiguity of two OSM spaces | 162 | 3489 |
| elevator | attested by an OSM feature | 21 | 125 |
| escalator | attested by an OSM feature | 93 | 1194 |
| stair | assumed | 4 | 69 |
| stair | attested by an OSM feature | 108 | 1215 |

Share of assumed in the graph: 0.7% of edges, 1.1% of length; passages inferred from contiguity: 18.9% of edges. A « corridor » edge attested by OSM is, for the most part, a walkway between the centre of an OSM space and one of its thresholds (end of a staircase, lift): the space is attested, the straight-line path inside it is an abstraction (`feature_id` = the space).

What the interchange hall reaches, according to the edges admitted:

| Edges admitted | RER platforms | Surface entrances | Metro lines (platforms reached) |
|---|---|---|---|
| OSM features only | 4 | 0 | M1, M14, M4 |
| + OSM contiguities | 4 | 14 | M1, M14, M4 |
| + assumed routes | 4 | 14 | M1, M11, M14, M4, M7 |

The hall is connected to the 4 RER platforms by stairs, escalators and lifts, all present in OSM. The surface entrances additionally require crossing contiguous OSM spaces of the same level (hall, gallery, S3 landings): these passages are not OSM features; they are inferred and counted separately (`origine = osm_contiguite`).

Walking distances (shortest path in the graph):

- interchange hall (centre) → quai M1 (osm:way:394652572): 305 m
- interchange hall (centre) → quai M11 (osm:way:566440014): 589 m
- interchange hall (centre) → quai M14 (osm:way:567437776): 254 m
- interchange hall (centre) → quai M4 (osm:way:330978940): 195 m
- interchange hall (centre) → quai M7 (osm:way:330993920): 658 m
- platforms of Les Halles (line 4) → platforms of Châtelet (line 7): 786 m, to compare with « environ 800 m » (clh_concertation2007_p1_5) and « plus de 700 mètres » (web_archive_polerer_le_lieu_33_web_10). This is not a calibration: no length was fitted to these values.
- OSM moving walkways towards Châtelet (osm:way:567389721, osm:way:567389722): 167 m end to end, against « 153 m » and « plus de 150 mètres » (web_wikipedia_fr_gare_clh_web_9 and _8).

No `temps_parcours` constraint: the six documents publish no verified transfer time (the « 7 min » of clh_8e95 p. 15 come from signage in a computer-generated image).

## 2. Altitudes used

| OSM level | Altitude (m) | Method | Sigma (m) | Evidence |
|---|---|---|---|---|
| 0 | IGN terrain at the point (35,1 to 36,1 at the entrances) | cite | 0,5 | DEM; the section gives R0 = 35,5 place Marguerite de Navarre |
| -1 (S1) | 31.1 | niveau_converti; cote_document for the interchange hall and the Marguerite de Navarre entrance | 0.8 (Forum), 1.5 (Châtelet); 0.5 as cote_document | clh_3e0e_p27_2 |
| -2 (S2) | 27 | niveau_converti; cote_document for the interchange hall and the Marguerite de Navarre entrance | 0.8 (Forum), 1.5 (Châtelet); 0.5 as cote_document | clh_3e0e_p27_3 |
| -3 (S3) | 21.5 | niveau_converti; cote_document for the interchange hall and the Marguerite de Navarre entrance | 0.8 (Forum), 1.5 (Châtelet); 0.5 as cote_document | clh_3e0e_p27_4 |
| -4 (S4) | 17.6 | niveau_converti; cote_document for the interchange hall and the Marguerite de Navarre entrance | 0.8 (Forum), 1.5 (Châtelet); 0.5 as cote_document | clh_3e0e_p27_5 |
| -5 | 12.41 (re-read from the model, each platform keeps its own) | cited | 0.6 | model platforms; +12,50 NGF according to igedd_ae_clh_2011_p4_2 |
| fractional (-0,5; -0,75; -2,5; -3,5…) | linear interpolation between the two integer levels | interpole | 1,0 to 1,5 | - |

`elevation_document` is carried only by what the section shows: the floor of the interchange hall (S4 = 17,6) and the landings of the Marguerite de Navarre entrance (radius of 30 m around its entrances). Elsewhere, the same elevation is extended by the OSM `level`: `floor_level_converted`, wider sigma. The NGF datum is not written on the section: sigma 0.5 m rather than 0.2 m.

Altitudes by method (rows of `z_pilot`): cited 146, elevation_document 102, floor_level_converted 316, heuristic 12, interpolated 52. Features by method: cited 22, elevation_document 69, floor_level_converted 215, heuristic 6, interpolated 36.

Floors level with a metro platform south of the Forum zone: they take the altitude of the model platform (instruction: the platforms give the altitude of the lower ends of the links), not that of the table.

| OSM level | Platforms | Platform altitude (m) | Table (m) | Deviation (m) |
|---|---|---|---|---|
| -5 | osm:way:567437776 | 13.54 | 12.41 | +1.13 |
| -5 | osm:way:567437777 | 13.54 | 12.41 | +1.13 |
| -3.5 | osm:way:330978940 | 22.05 | 19.55 | +2.50 |
| -3.5 | osm:way:330978941 | 22.06 | 19.55 | +2.51 |
| -2 | osm:way:394652572 | 29.43 | 27.00 | +2.43 |
| -2 | osm:way:591790618 | 29.43 | 27.00 | +2.43 |

Metro platforms in the Forum zone: the neighbouring floor keeps the documented table, the platform keeps its model altitude, and the deviation is written to `data/interim/constraints.parquet` (`same_floor_level`) for the fit:

- osm:way:331602720 (M4, level -2): platform at 24.48 m (sigma 2.3), floor of the same level at 27.0 m; deviation -2.5 m.
- osm:way:331602721 (M4, level -2): platform at 24.48 m (sigma 2.5), floor of the same level at 27.0 m; deviation -2.5 m.

Visible consequence: osm:way:508164293 passes 3.0 m below osm:way:331602721; osm:way:508164293 passes 3.0 m below osm:way:331602720; osm:way:508183386 passes 3.0 m below osm:way:331602720; osm:way:605684534 passes 3.0 m below osm:way:331602721; osm:way:605684534 passes 3.0 m below osm:way:331602720. The height of these spaces was not trimmed for all that (the platform does not belong to this part).

## 3. Flights and heights

- Escalators: 93; OSM route kept as is 24, inclined part at 30° centred on a route that is too long 47, route extended around its middle to stay within 35° 22; final angle from 27.6° to 35.0°; height difference from 3.90 to 13.78 m.
- Fixed stairs: 112; OSM route kept as is 72, inclined part at 30° centred on a route that is too long 0, route extended around its middle to stay within 35° 40; final angle from 5.5° to 35.0°; height difference from 0.55 to 13.79 m.
- Steps: 3507 in total, height from 13.9 to 16.7 cm; OSM `step_count` used for 7 staircases, count computed for the others (height difference / 16 cm).
- The 62 extended routes come mostly from the hall-to-platform flights: with platforms re-read at 12.41 m the height difference is 5.2 m, too much for the length of the OSM ways; at +12,50 NGF (5,1 m) most fit without adjustment.
- 5 flights with less than 1.5 m of height difference (osm:way:1200675634, osm:way:562724406, osm:way:591562330, osm:way:591562335, osm:way:591569661): they connect a floor set on a metro platform and a floor from the table; their small height reveals the deviation between the two, not a real structure.
- Space heights: Forum S4 3,1 m (facts, see 4); S3 and deep levels of the Forum: gauge `pieton_grand_pole_hauteur_sous_plafond` bounded by the floor above minus a 0,4 m slab; elsewhere gauge `pieton_salle_billets_hauteur_sous_plafond`; always bounded by the terrain minus 1 m and by the floor of any space of this part located above.
- Spaces whose bound fell below 2,5 m (height brought back to 2,5 m, to be reviewed): osm:way:330978940 (1.8 m, gauge pieton_salle_billets_hauteur_sous_plafond, bounded by floor of osm:way:579232951); osm:way:330978941 (1.79 m, gauge pieton_salle_billets_hauteur_sous_plafond, bounded by floor of osm:way:579232951); osm:way:568968546 (2.24 m, gauge pieton_salle_billets_hauteur_sous_plafond, bounded by terrain minus 1 m of cover); osm:way:591790619 (2.37 m, gauge pieton_salle_billets_hauteur_sous_plafond, bounded by floor of osm:way:569330359); osm:way:593124394 (2.37 m, gauge pieton_salle_billets_hauteur_sous_plafond, bounded by floor of osm:way:569330359).
- Widths: OSM `width` if it is within the range for the type, otherwise gauge (corridor 3,0 m; staircase 2,75 m; escalator 1,0 m, customary value outside the table; lift: 2,0 m shaft). No width is measured.

## 4. Settled disagreements (section 5: keep both, median, sigma widened to the spread)

- Ceiling height of the interchange hall: 2,90 m (clh_patrimoine_2004_souterrain_p1_6, original average), 3,1 m under beams and 3,5 m under slab (clh_gtt_20090907_cr_p24_5 and _p24_4). Median 3,1 m, sigma 0,6 m; all three values are in the constraints. The 7 to 8 m of the double-height vestibule of the Marguerite de Navarre entrance (clh_8e95_p6_2, clh_gtt_20090907_cr_p18_7) are not modelled: OSM does not draw this volume.
- Dimensions of the hall: 160 m × 68 m projected and 55 m before works (clh_8e95_p5_1 to _p5_3), 250 m × 70 m for the whole level (clh_patrimoine_2004_souterrain_p1_4 and _p1_5), 185 m measured on an image (clh_concertation2007_p1_15, confidence 0,35). Geometry used: the OSM polygon (162.5 × 69.6 m), within the sigma of the 2011 values (16,5 and 7,3 m); the documented dimensions remain constraints, not the geometry.
- S3: 21,5 (section) and 21,40 NGF (clh_patrimoine_2004_souterrain_p13_14); S2: 27,0 and 27,20 NGF (p13_15). Deviations of 0,1 and 0,2 m, below the 0,5 m sigma: section values kept (pilot instruction), both as constraints.
- Surface: 35,5 (section), +35 NGF (igedd_ae_clh_2011_p4_1), IGN terrain 35,1 to 36,1 at the entrances. The upper ends of the links take the terrain at the point (like the entrances already in the model).
- Hall floor: 17,6 (section); « à 17,5 m de profondeur » (two sources) gives 17,5 to 18,0 depending on the zero: consistent, 17,6 kept.
- RER platforms: +12,50 NGF (Ae), 22,5 m below ground (two sources); the model gives 12.41 m in this run. This part follows the model; the constraint is written for the fit.
- Equipment of the Marguerite de Navarre entrance (disagreement V3: 4 escalators in total or 4 per flight): OSM draws 4 on the S4-S3 flight and 4 on the S3-surface flight, with 2 lifts, like the 2011 plan and the project website; this is what is modelled.
- Berger and Rambuteau S3-S4 extensions (disagreement V4): OSM gives 2 escalators and 1 fixed staircase at each entrance, like clh_3e0e et clh_276c.
- Number of the Porte Berger (5 according to the project signage, 2 in OSM): not settled; the entrances keep their OSM identifiers.
- Hub facts discarded: clh_276c_p1_13, clh_38cb_p23_5, clh_3e0e_p27_6, clh_3e0e_p27_7, clh_3e0e_p27_8, clh_8e95_p15_5, clh_8e95_p15_6, clh_8e95_p15_7, clh_8e95_p15_8, clh_concertation2007_p1_18, clh_concertation2007_p2_2 (Verifier disagreement or fictitious signage); 79 other facts in disagreement, outside the hub, are not used either.

## 5. What is assumed

- Platforms M11 (osm:way:566440014, osm:way:566440015): outside the fine OSM extraction of the hub. Link known from clh_3e0e_p9_5, clh_concertation2007_p1_20; route assumed from osm:way:558799202 (level -1), straight under public space (along street centrelines: 97 m for 46 m as the crow flies); 3 features, 66 m; `assumed` true, heuristic method, sigma at least 2 m. The route may pass under buildings: not checked.
- Platforms M7 (osm:way:330993920, osm:way:330993922): outside the fine OSM extraction of the hub. Link known from clh_3e0e_p9_5, clh_concertation2007_p1_20; route assumed from osm:way:558799202 (level -1), straight under public space (along street centrelines: 216 m for 106 m as the crow flies); 3 features, 131 m; `assumed` true, heuristic method, sigma at least 2 m. The route may pass under buildings: not checked.
- Upward direction of a few staircases without `inclined` and without a clear attachment: 3 cas (512295058, 630886110, 630886112) ; `inclined` contradicted by the attachments: 1.
- Levels inferred for 3 staircases without `level` (enclosing stairwell or spaces at both ends); 56 flights drawn along the major axis of an OSM staircase polygon without a `steps` way.

## 6. Internal checks for this part

- marche_hors_14_18_cm : 1 (('osm:way:591562330', 0.139))
- niveaux_qui_se_recouvrent : 1 ((-3.5, -3.0, 22.06, 21.5))
- The project checks are run next: `uv run python -m pipeline.export.canonical`, `uv run python -m pipeline.checks`, `uv run pytest tests/acceptance/test_v0.py -k "c1 or c2 or c6" -q`.

## 7. What is missing, doubts, ambiguity choices

- 17 ends of staircases or lifts come out at the surface without a numbered entrance in OSM (Forum doors, street openings); 6 links end in a dead end underground (arrival space missing from OSM): clh:centre:way:566438500, clh:centre:way:593124390, osm:node:5009327508, osm:node:8758692838@-2, osm:node:8758692838@-3, osm:node:8758692839.
- Outside the hall's component, hence not exported: 4 spaces and 26 OSM links (Étienne Marcel, Pont Neuf, isolated entrances); 54 OSM staircases without `level` and without an inferable level (mostly surface streets); lifts without usable levels: node/4426707044, node/8719349085, node/9383604200, node/11745043460, way/928025310, node/8758692838, node/8758692839, way/614840613.
- Platforms of lines 7 and 11: the fine OSM extraction stops south of the level -1 corridor; mezzanines, real staircases and levels of these two stations are missing. An Overpass extraction extended to the south (place du Châtelet, quai de Gesvres) would remove the assumption.
- Châtelet stations: their OSM `level` values are read in the Forum table, 150-400 m from the section (sigma 1.5 m); no documentary elevation exists for their mezzanines.
- Possible matches not recorded in `entity` (ENTITES.yaml does not give these OSM features, nothing is settled): way 558799202 (level -1, OSM description « Grand tapis roulant de la station Châtelet ») for `clh_couloir_tapis_m1_m7`; way 558799205 (level -4, « Lien entre métro et RER ») and moving walkways 567389721 and 567389722 for `clh_couloir_m4_m7`, `clh_couloir_ferronnerie` or `clh_tunnel_correspondance_m14`; way 508164294 (level -4, 3 277 m², contiguous with the hall to the west, 159 × 53 m): nature not established, too large to be the only `clh_galerie_laterale`.
- The rue de la Ferronnerie lift (existing before works, removed in the project), the safety towers and the firefighter stairs are not in OSM: not modelled. OSM way 1041199620 (`highway=elevator` with `inclined`, level -4;-3, 20 m from the hall) is modelled as a vertical S4-S3 lift; if it is an inclined lift, its travel is underestimated.
- Choices: a walkway through a space passes through its centre (lengths overstated in large spaces, up to twice the direct path); two OSM spaces of the same level that touch over at least 1.5 m are connected (`indoor=area` has no partition by definition; for `indoor=corridor` it is an assumption); a link end attaches to the space of the same level less than 0.75 m away (3 m for an isolated end and for lifts); a level-0 walkway longer than 30 m is treated as street.
- Inaccessible sources: none new; no new source declared. Nothing is taken from the axonometric drawings or from cartometro.
