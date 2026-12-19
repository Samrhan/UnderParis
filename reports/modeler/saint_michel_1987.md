# Direct supports for Saint-Michel - Notre-Dame and Cluny - La Sorbonne (batch `saint_michel_1987`)

Produced by `uv run python -m pipeline.inference.saint_michel_anchors` (rerunnable). The batch awaits the Verifier's verdicts; without a verdict, `pipeline.inference.anchors` retains nothing.

## Candidats

| Id | Station | Line | Object | Written elevation (m) | Rail (m) | Sigma (m) | Current model (m) | Current supports | Fact |
|---|---|---|---|---|---|---|---|---|---|
| sm_001 | saint_michel_notre_dame | RER C | rail | 27.85 | 27.85 | 0.71 | 27.80 | sm_001 27.85 ± 0.7 | smn_eq_053 |
| sm_002 | saint_michel_notre_dame | RER B | platform (inferred) | 8.90 | 7.80 | 1.16 | 7.82 | sm_002 7.80 ± 1.2 | smn_eq_047 |
| sm_003 | cluny_la_sorbonne | M10 | rail (inferred) | 25.15 | 25.15 | 1.12 | 24.92 | sm_003 25.15 ± 1.5 | smn_eq_043 |

Rail = written elevation for a rail; elevation − typical platform height for a platform (RER B: 1,10 m, + 0,1 of sigma added by the pipeline).

### Details

- **sm_001** — Études-Projets no. 1 of 1987 (RATP journal), PDF p. 38, fig. 42 « Accès est "Petit Pont" : coupe longitudinale »: « Rail (27.85) » and « Quai (28.25) » under the line C train. Line C station in service since 1979: existing state. Cross-checks: uncaptioned « (28.00) » in station C (fig. 12); interchange hall (21.50) + mechanised shaft to platform C of 6,70 m (1988 article) = 28,20, versus platform 28.25. Sigma 0.71 : clear elevation, « Rail » written next to it (0,5) ; datum taken as NGF by cross-check (0.5). Replaces support cn_081 (table `REPLACEMENTS` in `pipeline/inference/anchors.py`, effective only if this candidate is retained).
- **sm_002** — Études-Projets no. 1 of 1987 (RATP journal), PDF p. 22-24, fig. 11 and 12: « (8.90) » at the foot of the two shafts, in the horizontal corridor that runs along station B; the text (p. 22) says that the shafts open « dans un couloir horizontal relié au niveau des quais par des pénétrations de 3,50 m »: the corridor is at platform level. Station opened in 1988: the 1988 article confirms the shaft « de 12,50 m d'élévation » (21.50 − 12,50 = 9,00) and the depth « de 26 m » (35.15 − 26 = 9,15, reference not written). The bottom of the shaft in the Seine « jusqu'à la cote 9,00 environ » (p. 28) is another object. Sigma 1.16 : object inferred from the text: the elevation is in the lower horizontal corridor into which the shafts open, « relié au niveau des quais par des pénétrations » (1) ; datum taken as NGF by cross-check (0.5) ; from platform to rail: platform height not written (0,3).
- **sm_003** — Études-Projets no. 1 of 1987 (RATP journal), PDF p. 40, fig. 46 « Salle des billets "Cluny" - Schéma de principe : plan et coupe »: « (25.15) » on the dash-dot line captioned « Voie 2 » and « Voie 1 » in the line 10 tunnel, under the ticket hall (31.70) and boulevard Saint-Germain (35.75). Line 10 tunnel existing (station reopened in 1988): existing state. The text places the hall and the section at the end of the station, in the three-track station throat (Cluny station-throat structure), not between the platforms: the centred elevation may refer to the connecting track (verdict: sigma raised to 1,5). Rail 10,6 m below the written ground, 6,5 m below the hall elevation: consistent with a hall resting on the tunnel vault (text p. 38). Sigma 1.12 : object inferred from a named drawing convention: the elevation is on the dash-dot line that carries the captions « Voie 1 » and « Voie 2 » (running surface), « Rail » not written (1) ; datum taken as NGF by cross-check (0.5).

## Datum

Taken as NGF by cross-check: written chain: low-water level « 26,50 NGF » (text, p. 22) and « (26.50) » on the Seine (fig. 11 and 12); elevations shared between figures (ground 35.15, interchange hall 21.50, station B 8.90 on fig. 11 and 12); hall 21.50 + 6,70 m of shaft to platform C (1988 article) = 28,20 versus « Quai (28.25) » (fig. 42). Datum uncertainty added to the sigma (0,5).

## Verdicts (2026-12-14)

sm_001 accord; sm_002 accord; sm_003 accord with sigma raised to 1,5 (elevation in the three-track station throat). The sigma correction of a verdict is applied by `pipeline.inference.anchors` (field `correction.sigma`, never downwards; tested). After the verdicts: labels without mention of the IGN terrain; sm_002 carries « object inferred from the text » and its own 0,3 m term for the unwritten platform height (sigma 1,12 → 1,16, upwards only).

## Discarded or not retained

| Object | Reason |
|---|---|
| saint_michel M4 | platforms « à près de 15 m sous le niveau du sol » (1976, smn_eq_084) and 15,50 m below the roadway (1905, smn_eq_105): round depths already taken by supports m01_m04_a008 to a010 (same 1905 value); kept as a cross-check, not a new support |
| interchange hall (21.50), landing (20.50), north corridor (13.40), corridors and halls (28.00, 29.70, 31.70, 32.70) | objects absent from the track model (passenger spaces); for the Interior Modeler |
| (28.00) of station C (fig. 12) | uncaptioned, between the rail (27.85) and the platform (28.25) of fig. 42: cross-check of sm_001 only |
| offsets between lines | RER C − RER B and M10 − RER B: the elevations are already direct altitudes from the same document; an offset would count them twice. No written offset |
| lot bastille | no altitude or depth elevation (platform widths and lengths only) |
| lot place_d_italie | corridor CR 218 at +47,85 NGF and staircases of « 5 m » without a written link (see the batch ecarts_entre_lignes) |
