# DECISIONS

## D-001 Permissions (session 1)
- Context: phase 0 mentions « permissions ». Widening the agent's own allowlist would mean weakening its own safeguards.
- Options: (a) write an allowlist in .claude/settings.json; (b) change nothing.
- Choice: (b). Permissions remain the user's.
- Reason: an agent does not modify its own security settings.

## D-002 Python 3.12 via uv
- Context: system Python is 3.14; geospatial binary wheels are safer on 3.12.
- Choice: `requires-python >=3.12,<3.13`, environment managed by uv.

## D-003 Subagents
- Context: the roles in .claude/agents/ are only loaded when a session starts.
- Choice: in session 1, subagents are launched as generic agents with an instruction to read their role sheet.

## D-004 New sources declared by subagents
- Choice: each subagent writes data/interim/new_sources/<lot>.yaml; the main agent merges them into SOURCES.yaml (avoids concurrent writes).

## D-005 robots.txt and portal APIs (session 1)
- Context: the instructions forbid any circumvention of robots.txt (section 2) but also name as sources
  services whose robots.txt forbids the API path: the Opendatasoft portals of IDFM, SNCF and the
  Ville de Paris (`Disallow: /api/` and `/explore/dataset/*/download`), query.wikidata.org (`/sparql`),
  fr/en.wikipedia.org (`/w/`, `/api/`), overpass-api.de (`/api/`).
- Options: (a) literal reading everywhere, including Overpass (project impossible without changing channel);
  (b) consider that a documented public API is not covered by robots.txt and download everything;
  (c) literal reading, except for Overpass, which the instructions require by name along with its protocol.
- Choice: (c).
  - Overpass: kept. The instructions make it the foundation and themselves set the usage rule (one request at a
    time, delay, cache), which is respected: 9 requests in total, everything is replayed from the cache.
  - IDFM, SNCF, opendata.paris.fr: marked « inaccessible » (rule: « tu notes la source comme inaccessible et
    tu continues »). Substitutes: `ref:FR:STIF` carried by OSM, Apur stations + Wikidata as the reference set,
    IGN BD TOPO for the RFN tracks, Géoportail de l'urbanisme for the quarries.
  - Wikidata: obtained through `Special:EntityData` (allowed), cross-checked as identical with the QLever mirror.
  - Wikipedia: my first collection went through `/w/api.php` before the robots.txt check. That was a
    mistake; the cache was deleted and the collection redone through the `/wiki/` pages (allowed), 1 request / 2 s.
- Reason: this is the reversible choice. Lifting the ban on open data APIs is the user's decision
  (one line to change in `pipeline/adapters/download.py`; `pipeline/adapters/ods.py` is ready).
- Consequence: no IDFM entrances or elevators, no SNCF gradients, no Paris levelling data in V0.

## D-006 Substitute station reference set
- Context: criterion 3 requires 95% of the stations « du référentiel » to be matched to OSM; the IDFM reference
  set is inaccessible (D-005).
- Choice: reference set = Apur stations (metro + RER) enriched with Wikidata (`reference_substitute/stations.parquet`).
  The known IDFM identifier is the one carried by OSM (`ref:FR:STIF`).

## D-007 Depth Hunter batches
- Context: the instructions plan one batch per line (21 batches). A script first reads all the French/English
  Wikipedia pages of the stations and lines and extracts candidate sentences from them (depth, altitude, dimensions).
- Choice: 4 batches grouping the lines (M1–M4+3bis, M5–M9+7bis, M10–M14, RER A–E). Each hunter rereads the
  candidates for its lines against the page, then searches for other public documents.
- Reason: same coverage, four to five times fewer redundant reads.

## D-008 Rail graph
- Lines 15 to 18 (under construction) and Orlyval are out of scope. A way without a relation receives the lines of its
  neighbors (`neighboring_ambiguous`) or the one from its tag.
- A component of a line less than 40 m from the rest: connected by a crossover marked assumed (M2, M7, M14).
  Beyond that: discarded (4 fragments of RER C isolated by the southern clipping, 18 km).
- Vertices densified at 20 m (negative identifiers) to carry the altitudes.

## D-009 Access fix in the acceptance test
- Context: `tests/acceptance/test_v0.py` read the `type` column through `features.type`. On a GeoDataFrame,
  this attribute returns the geometry type (Point, LineString), not the column.
- Choice: replaced by `features["type"]` in the four places concerned. The tested requirement is unchanged.

## D-010 Reading a vanished site through web.archive.org
- Context: the RATP project site on Châtelet-Les Halles no longer exists (domain gone). The Documentalist
  read copies of it on web.archive.org (29 facts, 5 working images).
- Choice: accepted. The original site refuses nothing (it no longer exists) and the path read is not forbidden by
  web.archive.org's robots.txt: this is not a circumvention in the sense of section 2. License unknown,
  so everything that comes from it is `republishable: no` (section 5.1). The images are not reproduced.
- Reversible: removing the facts from the archived source is enough. Choice reported in the final report.

## D-011 Scope of the rule « profondeur dans la fourchette sourcée + 20 % »
- Context: the sourced ranges are depths of platforms or stations. Between stations, a tunnel
  under a hill is much deeper without being unrealistic (line 12 under Montmartre, RER C under Meudon).
- Choice: the rule is checked in platform zones. Between stations, the depth follows from the maximum
  gradients and the terrain; the maximum depth per line is given for information in reports/realism.md.

## D-012 Subagent model
- User request (session 2): have the subagents work with Opus 5.5 to save credits.
- Choice: `model: opus` in the eleven `.claude/agents/*.md` sheets and the `model: "opus"` parameter at each launch.
  The six subagents already running (launched before the request) finish on their original model: stopping them
  would lose the work they have not yet written to disk.

## D-013 Disagreement rate of the anchor batches
- Context: the Verifier marks as « desaccord » the duplicates (same information repeated by a translation or an
  infobox) and the bounds (« à plus de 36 m »), at my request, so that they do not enter the model. RER batch:
  4 disagreements out of 26 (15%), all duplicates or bounds; no misread value, no wrong quotation.
- Choice: the 10% threshold of section 12 is counted on reading errors (value, unit, object, station,
  quotation), excluding duplicates and bounds. The batch is not rerun; it is « refait » by removing these lines, which is
  what the anchor builder does (only « accord » verdicts are used). The raw rates remain in the reports.

## D-014 Antigravity (agy) as a second image reader
- User request (session 2): hand some tasks to an Antigravity agent (Pro subscription), since
  Google's models are good at reading images. Tool found: `agy` 1.4.4, non-interactive mode (`-p`), models
  Gemini 4 (neon, carbon, hydrogen).
- Test: longitudinal profile of line 11 (RGCF 1935, fig. 2), whose 12 rail elevations had been read and then
  verified by two agents. Gemini 4 Neon (medium) finds 11 of them identically and itself flags the twelfth
  as doubtful (Jourdain 76,00 read for 76,06). Duration 2 min 40 per image; a 20 MB image makes the call fail.
- Initial choice: second reader only. Corrected at the user's request (« tu le sous-utilises si tu le
  consignes uniquement comme relecteur »): Antigravity becomes a **first-hand reader**, on its own quota.
  Work assigned: (1) sweep of the digitized works without a text layer (Hervieu 1903 and 1908, Biette 1906,
  950 views): sorting the views with technical drawings on contact sheets, then reading the elevations
  (`pipeline/inference/agy_flat.py`); (2) scaled measurements on drawings (footprint of the interchange hall);
  (3) visual review of the map screenshots; (4) sections of the pilot hub's entrances.
- Safeguards unchanged: `pipeline/adapters/agy.py` only transmits page images of public documents cached
  in data/raw/ and map screenshots; nothing from data/private/ (cartometro) leaves the machine. The agent
  runs sandboxed in a temporary folder that contains only the images, with no access to the repository, and it is
  asked not to consult the web: online search remains done by our tools, which respect the
  robots.txt files and keep each download in data/raw/ (section 2). Each call is logged
  (data/interim/agy/journal.jsonl). A value read by Antigravity enters the model after the
  Verifier checks it against the page, like any elevation read on a drawing.

## D-015: an altitude measured on a scale drawing is not a written elevation

The folded longitudinal profiles of the 1903 work have illegible figures but a scale drawing. The altitudes
obtained from them by graphical measurement (location by Antigravity, pixel measurement by `pipeline.inference.measured_profiles`,
calibration on the comparison drawing and on today's ground) are neither quoted nor written. Choice: evidence
« mesure_sur_plan », method « niveau_converti » (one notch below « cote_document », since the list of methods in section 7
is closed), displayed rule « altitude mesurée sur un profil en long à l'échelle (pas de cote écrite) », uncertainty
of at least 1 m, and check by the Verifier as for a written elevation. They only serve as anchors if the Verifier
confirms them by an independent measurement.

## D-016: what « non republiable » (non-republishable) means (user remark, 12 December 2026)

Finding: the notice was displayed on hundreds of underground objects. Two defects contributed to it (source
identifiers truncated to 12 characters in the fit; field `republishable: oui (…)` read as « non » when merging the
registry) and are fixed. What remained was the rule itself, too broad. User remark: these are public data
about public space.

Rule adopted:
- an object is **non republishable** if its LAYOUT (its geometry) comes from a source with a restrictive or unknown license,
  or if one of its sources is a private reading (`data/private`, cartometro: section 2 of the instructions, unchanged);
- an **altitude taken over as a plain value** from a cited document (a written elevation, a depth) does not make the object non
  republishable: it is a fact, the exact quotation is not exported, the source and its license remain displayed on
  hover (« document à licence non précisée : seule la valeur est reprise »); for documents from administrations,
  the reuse of public information is moreover free by default (CRPA, art. L321-1), subject to third-party
  rights on the drawings, which the project does not reproduce;
- the source registry keeps, document by document, `republishable: no` when the license is unknown: this applies
  to the republication of the DOCUMENT, not of the values read in it. This point clarifies D-010 (documents read through
  web.archive.org);
- quarries: the PLU perimeters come from the Géoportail de l'urbanisme, whose data IGN states are
  under the open license (API Carto GPU service sheet on data.gouv.fr, read on 12 December 2026): `republishable: yes`,
  with the source credited. The same dataset exists under ODbL on opendata.paris.fr (closed to robots); the user offers
  to download it themselves, which would remove the last doubt.
This is a cautious engineer's reading, not legal advice; no publication takes place in V0, the flag only
serves to prepare a V1. To go back to the broad rule: `pipeline/export/tiles.py`, block « D-016 ».

## D-017: the 10% rule applies to reading errors (wave 4, 12 December 2026)

Section 12: a batch in which more than 10% of the values are in disagreement is redone. In wave 4, the Verifier
found 100% exact quotations in the `v4_rer_a` and `v4_m13` batches, but rejected some of the lines for their
USE (average altitude from an inventory with no stated object, upper bound presented as a value, qualitative
inference). Redoing the search would change nothing for these lines. Choice: the 10% rule applies to reading
errors (case of the `agy_plates` batch, 62%, redone); a disagreement on use discards the line concerned, not the batch
(this is already what `pipeline/inference/anchors.py` does: only « accord » lines enter). Same treatment as the
`gc42_m3` batch (15 agreements, 5 lines discarded without a reading error). The discarded lines remain in the batches, with
the Verifier's reason, and the bounds from Soyer 1955 (invert at 15 m at most, line 13 north) are noted for V1: the
model already respects them, they would constrain nothing today.

## D-018: published version of the repository (user request, 12 December 2026)

The user lifts the instructions' publication ban for one specific thing: « range le repo, fais en un repo
opensource, licence Apache, puis push (je rendrai moi-même le repo public). Filtre donc tous les objets non
publiables ». The other bans remain (no writing to OpenStreetMap or anywhere else, no data requests,
no circumvention). What « publiable » means here, and what was done:

1. **Licenses.** The code is under Apache 2.0 (`LICENSE`, `NOTICE`). The data keep the license of their sources
   (ODbL for what derives from OpenStreetMap and Apur, Licence Ouverte for IGN, CC BY-SA for the
   Wikipedia sentences): an Apache license on data derived from OSM would be wrong. Everything is stated in
   `DATA_LICENSES.md`.
2. **Private reading.** Everything that derived from the private reading of the copyrighted track plan is removed from the published
   version: the assumed objects that had been inferred from it, the reading notes, and any description of what the
   plan shows. The Track Topologist's complete file remains in `data/private/derive/`, outside the repository. By default the pipeline
   only reads the public version; `SOUS_PARIS_LECTURE_PRIVEE=1` restores local use. No acceptance test
   depended on these objects.
3. **Assumed objects.** Six assumed pedestrian links in the pilot (towards the M7 and M11 platforms) had as their source the
   public document attesting their existence, whose license is unspecified, and were therefore marked non republishable. Their
   layout is the project's, not the document's: under D-016, an assumed object is non publishable
   only if it comes from a private reading. They remain, labeled « supposé », like the assumed links of the other
   hubs.
4. **Export.** `pipeline.export.tiles` now discards by default any non publishable object (`--all` for local
   use). After these three points, the canonical model no longer contains any.
5. **Documents.** `data/raw/` (downloaded documents, often with unspecified licenses) and `data/private/` are not
   in the repository and never have been. The batches only carry values and quotations of a few words
   (88 characters at most), with the source and the page.
6. **History.** The working history contained the objects of point 2 and the machine's name in the commit
   identity. The pushed version therefore starts again from a single commit, placed on the initial commit of the remote repository; the complete
   history remains local, in the `historique-local` branch, which must not be pushed.
7. **Check.** `uv run python -m pipeline.publication verify` fails if a file tracked by git carries an element
   of private reading, a non publishable object, a machine path or a personal address.

To go back: `pipeline/publication.py` (cleanup and check), `object_republishable` in
`pipeline/export/tiles.py` (point 3).

## D-019: interiors of all stations (user request, 13 December 2026)

Request: « ajoute les reliefs des autres stations, toutes celles que tu peux trouver ». The OSM extraction of
interiors, limited to 12 large hubs, now covers all the stations in the model (397 hubs: the 12, plus
385 stations or small groups of stations). Rules adopted:

1. **Extraction.** Overpass requests in batches of 11 to 12 bounding boxes (32 batches, main server only, one request at a
   time, immutable cache), then local distribution among stations. Two `station_id` form the same hub if they are
   less than 400 m apart and share the OSM `stop_area_group` relation or the root of their name (9 groups); distance
   alone is not enough.
2. **Existence.** A station only has an interior (and an entry in `hubs.json`) if OpenStreetMap describes there at
   least 3 underground passenger objects (hall, corridor, stair, escalator, elevator), counted before any
   repair. Below that, nothing is exported: no typical interior, no passage between platforms, no assumed link.
   The project does not invent the interior of a station that no open source describes.
3. **Displayed quality.** « complet »: at least 20 underground OSM objects, at most 25% assumed objects, and all
   underground lines have a platform connected to the surface. « fragments »: assumed objects in the majority, or nothing opens
   onto the surface, or no platform connected to the surface. « accès et liaisons seulement »: the rest.
4. **Assumed links (all hubs).** Always based on an attested connection (Apur, Wikipedia), with a project
   layout labeled « supposé ». New safeguards: no more than 300 m in plan; no layout that would cross a track
   of the model less than 3.1 m below the rail or 4.4 m above. A link that finds no admissible layout is
   refused and listed (29 outside the large hubs); the station remains in several pieces.
5. **Object present in several bounding boxes.** Attached to the hub whose bounding box contains it, otherwise to the nearest station
   (station point or platforms). Consequence for the 12 hubs: 70 objects move to the neighboring station
   now extracted (Château-Landon underpass, halls of Madeleine, two halls of Falguière). Objects already
   modeled by the pilot are not taken over.
6. **Altitudes.** Unchanged: `floor_level_converted`, `heuristic` or `interpolated`, never `cited` or `elevation_document`; a
   platform of the model is never moved.

To go back: `pipeline/adapters/osm_hubs.py` (batches, groups), existence and quality constants at the
top of `pipeline/export/hub_interiors.py`.
