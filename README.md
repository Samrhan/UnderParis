# UnderParis: the Paris underground in 3D

A local, approximate 3D map of what lies beneath Paris: the whole metro and RER network with estimated depths, the
interior of the stations that OpenStreetMap describes (Châtelet-Les Halles, a dozen large hubs and about 180 other
stations, often only in part), and, in the background, the zones of former quarries and the sewers. It is built only from
data that is already public.

![Overview, colored by depth](reports/captures/depth_color.png)

| A large hub seen from below | The long profile of a line |
|---|---|
| ![Gare de Lyon](reports/captures/hub_gare_de_lyon.png) | ![Long profile](reports/captures/section_line.png) |

## What the map says, and what it does not

**This is an estimate, not a survey.** Nobody publishes the depth of every tunnel in Paris. The horizontal layout
comes from OpenStreetMap and the ground level from IGN; the depth, however, is computed:

- where an elevation or a depth has been published (old drawings from Le Génie civil, public inquiry documents,
  Wikipedia pages, Wikidata), the value is taken with its source, its page and a quotation, then reread by a second
  agent before it enters the model;
- between these supports, altitudes are fitted by constrained least squares: plausible gradients, vertical order of
  structures that cross, passage under the Seine and the canals, ground never exceeded;
- everywhere else, it is a typical value by era and by structure family.

Each altitude carries its method (`elevation_document`, `cited`, `interpolation`, `heuristic`…) and an uncertainty in
meters. **An inferred value is never passed off as a measurement**, and an assumed path (a corridor whose existence
alone is attested) is shown as such. The actual error is measured by cross-validation: a known station is removed,
recomputed, and compared. The current figures are in [reports/final.md](reports/final.md), the known gaps in
[GAPS.md](GAPS.md).

Do not use this map for construction work, exploration or any decision where the actual position of a structure
matters.

## Running the map

You need [uv](https://docs.astral.sh/uv/) (Python 3.12) and Node.js 20 or later.

```bash
uv sync
uv run python -m pipeline.export.tiles
cd viewer && npm install && npm run dev
```

The map opens at `http://127.0.0.1:5173`. The precomputed model is in `data/canonical/`: the second command converts
it into files for the map, without downloading anything. Useful shortcuts: `C` colors by depth, `P` opens the long
profile of a line, `/` searches for a station, `?` shows the help.

## Recomputing

```bash
uv run python -m pipeline.inference.anchors
uv run python -m pipeline.inference.altitudes
uv run python -m pipeline.export.network
uv run python -m pipeline.export.canonical
uv run python -m pipeline.checks
uv run pytest tests -q
```

The full order and its variants are at the end of [reports/final.md](reports/final.md). Computing the altitudes with
cross-validation takes about an hour. Redoing the downloads (`pipeline/adapters/`) requires the network; the
downloaded documents go into `data/raw/`, which is not in the repository.

## Repository layout

| Path | Contents |
|---|---|
| `pipeline/adapters/` | downloading and formatting of sources (OSM via Overpass, IGN, Apur, Wikidata, Wikipedia, documents) |
| `pipeline/inference/` | track graph, supports, altitude fitting, cross-validation |
| `pipeline/export/` | canonical model, hub interiors, map files, report |
| `pipeline/checks/` | realism checks (gradients, crossings, ground, water) |
| `pipeline/publication.py` | check of what can be published |
| `viewer/` | the map (TypeScript, Vite, MapLibre GL, deck.gl) |
| `tests/` | acceptance tests and unit tests |
| `data/canonical/` | the 3D model (GeoParquet): objects, altitudes, graphs, sources |
| `data/interim/` | intermediate products and batches of collected values, each with its source |
| `reports/` | final report, verifications, captures |
| `SOURCES.yaml`, `ENTITIES.yaml` | register of sources (license, date, fingerprint) and of stations |
| `DECISIONS.md`, `JOURNAL.md`, `PLAN.md`, `GAPS.md`, `V1_BACKLOG.md` | choices made, work log, status, gaps, possible next steps |
| `CONSIGNE.md`, `.claude/agents/` | the initial brief and the roles of the agents that did the work |

## Contributing

Published depths, altitudes and station layouts are the most useful contributions. See
[CONTRIBUTING.md](CONTRIBUTING.md) for what helps, the fact format and the rules (public documents only, NGF only
when the document writes it).

## How this project was made

The project was run by a main agent (Claude Code) and specialized subagents: searchers for published values,
document readers, verifiers with a fresh context, modelers. The rules of the game are in
[CONSIGNE.md](CONSIGNE.md); each choice made on an ambiguity is recorded in [DECISIONS.md](DECISIONS.md).

## Licenses

- **Code**: Apache 2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
- **Data**: it keeps the license of its sources, including the OpenStreetMap ODbL (share-alike). See
  [DATA_LICENSES.md](DATA_LICENSES.md).

© OpenStreetMap contributors, IGN, Apur, Ville de Paris, Île-de-France Mobilités, Wikidata, Wikipedia
authors.
