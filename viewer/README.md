# Local 3D map — Sous Paris (V0)

Local web application: TypeScript, Vite, MapLibre GL, deck.gl. No deployment, no telemetry,
no third-party service requiring a key. Offline by default: the background (water, footprint, terrain) comes from our data.

## Running

```sh
# from the repository root: exports the canonical model to viewer/public/data/ (rerun whenever it changes)
uv run python -m pipeline.export.tiles
uv run python -m pipeline.export.french_texts   # texts_fr.json: French of the rules and texts of the data (default interface)
cd viewer
npm install        # once
npm run dev        # http://127.0.0.1:5173
npm run build      # checks the types then builds viewer/dist/
npm run captures   # builds, opens the three modes in a driven Chrome, writes reports/captures/*.png
                   # and reports/viewer_check.json (what the browser actually rendered)
```

`npm run captures` uses Google Chrome if it is installed (otherwise: `npx playwright-core install chromium`).

## Language

The interface is bilingual: French by default, English with the « English » switch under the title of the
panel or with `?lang=en` (`?lang=fr` goes back). The choice is remembered in the browser (`localStorage`). Station,
street and place names are not translated. The interface texts and the codes of the map data (quality, method,
type) are shown in the chosen language through `src/i18n.ts` (lookup keyed by the English text) and
`src/i18n_fr.ts` (French dictionary). Free texts written into the data stay in their language: the notes produced by
the pipeline are in English, the quotes and the notes collected from French documents are in French.

## Modes (`?mode=overview|station|tracks`, `&station=<id>` or `&hub=<id>`, `&color=depth`, `&profile=<line>`)

- **Overview**: the whole network under the semi-transparent terrain; filters by layer and by line, vertical
  exaggeration, vertical section plane (azimuth and position), optional volumes; click on a station to open it.
- **Station**: an isolated hub (by default `chatelet_les_halles`) and its dimmed surroundings; level slider,
  exploded view (vertical spread per level), tunnels as width × height boxes, extruded platforms and halls.
- **Tracks**: track plan of the hub (rail graph, main axis laid flat, exaggerated transverse spacing)
  next to the 3D; shared hover and selection; click on a switch = routes to the next
  stopping points or buffer stops, without reversing.

## Large hubs

Besides the pilot hub (Châtelet-Les Halles), twelve large hubs have their passenger spaces in 3D: Gare de Lyon,
Gare du Nord - Magenta - La Chapelle, Saint-Lazare - Haussmann - Auber - Opéra, Montparnasse, Gare de l'Est,
La Défense, République, Bibliothèque François-Mitterrand, Invalides, and, partially ("entrances and links
only": about ten objects), Nation, Charles de Gaulle - Étoile and Saint-Michel - Notre-Dame. They come from
`data/hubs.json` (optional, announced by `manifest.hubs`); their objects are in `layers/pedestrian.json`, with an
identifier prefixed `poles:<hub>:`. A hub groups several stations of the model: opening it (the "Large hubs" group
of the selector, a click on its main station circled in light blue in the overview, or the link
`?mode=station&hub=gare_de_lyon`) shows its passenger spaces plus the tracks, platforms, tunnels and entrances of all its
stations, framed on its footprint; choosing one of its stations (for example Magenta) opens the whole hub. The panel
gives its lines, its spaces by type and the nature of the altitudes: floors inferred from the OpenStreetMap storeys
(`level`) and fitted to the ground and the platforms of the model, not measured elevations ("converted level" method, dashed, or
"heuristic", dotted, σ of several meters, detailed in the tooltip with the level). The track plan
of a hub covers the edges of all its stations.

## Usability

- Collapsible settings panel ("Collapse" / "Settings" button); below 1000 px wide it is collapsed by
  default and opens over the map (Esc closes it). Collapsible and resizable track plan (handle,
  keyboard arrows); below 1000 px it moves under the 3D. These choices are remembered in the browser (localStorage).
- Labels in the system font (no request): station names appear progressively with zoom, without overlap;
  in a station, line badges near the platforms, named entrances, named water bodies.
- Reading the depth: surroundings faded with distance from the hub, vertical scale in m NGF at the edge of
  the view (hidden in exploded view), "quasi-orthographic projection" option (2° field of view).
- Orientation: ↺ ↻ (rotate), ⤒ ⤓ (tilt) and "Below" buttons under the zoom buttons; right-click + drag
  (or Ctrl + drag) and Shift + arrows do the same. "Below" moves the camera under the network, looking up
  (tilt up to 155°). Since MapLibre keeps its camera above level zero, the center of its view is then
  raised, its background layers hidden and its gestures replaced by those of `src/orientation.ts`.
- Tooltip: for an altitude supported by a published fact, the "Published depth" (or "Supported
  by") section gives the value, the source and the fact identifier (`manifest.anchors`, exported from
  `z_values.anchor` and `facts.parquet`, without a quotation).

## Reading the depth, navigating, choosing layers

- **Color by depth** (reading map at the bottom left, `C` key, `&color=depth`): each vertex
  takes the color of its depth below the IGN ground (graduated ramp from 0 to 45 m and more; light gray above the ground,
  dark gray if the ground is unknown). The color carries the central value; the line style (solid, dashed,
  dotted) still tells the reliability. Volumes and polygons: mean depth of the object.
- **Vertical markers**: when hovering over an object, a yellow line links the targeted vertex to the ground, with the depth written
  ("≈" if the value is not published or dimensioned); in the overview, a thin shaft links each station to the ground at
  its lowest platform.
- **Long profile** ("Long profile" button, `P` key, `&profile=M14`): under the 3D, the line from end to end
  (shortest path in the line's rail graph between its two most distant points; the other branches are not
  followed). Ground read from the DEM every 20 m, rail vertex by vertex without smoothing, ± σ band, line style according to the
  method, diamonds on the vertices supported by a published fact, named stations. Hover: reading of the point and marker
  in the 3D; click: the 3D centers on that point. Clicking a track of another line in the 3D switches the profile.
- **Vertical exaggeration**: always shown in the reading map (− / +, `[` `]` keys) and in the banner.
- **Preset views** (bar at the top): ⌂ start (`0`), top (`1`), oblique (`2`), from the side looking from the north, east,
  south or west (`N` `E` `S` `O`), below (`4`). Frame-by-frame transitions (`CheckOrientation.goA`), which
  also work below the horizon.
- **Double-click on an object**: the view centers on it (you then rotate around it); elsewhere, zoom.
- **Search** (`/`): station or large hub, accent-insensitive; in the overview the map goes there and circles it,
  in a station it opens it. `?`: help on gestures and shortcuts. A three-gesture tip is shown on the first
  visit and disappears at the first gesture.
- **Layers**: "isolate" button per layer (second click: back to the previous layers). The sewers (assumed paths
  under the street axis) are off at the start of the overview.
- The tooltip starts with the depth, in large type, and the nature of the value (published, converted or interpolated,
  typical value), then the details (altitude, ground, ± σ, method, rule, sources).

## Uncertainty

Solid line: `cited` or `elevation_document` altitude; dashed: `floor_level_converted` or `interpolated`; dotted:
`heuristic`. `assumed` objects are pale. On hover: NGF altitude at the nearest vertex, depth below
the ground, ± σ range, method, rule, sources. An inferred value is never presented as a measurement.

## Data

`viewer/public/data/` can be regenerated and is ignored by Git (like `dist/`, which contains a copy of it):
`manifest.json`, `layers/<layer>.json`, `graph.json`, `stations.json`, `terrain.bin`, `water.geojson`.
Each object carries `rep` (republishable). As long as the manifest counts non-republishable objects, neither
`public/data/` nor `dist/` may leave the machine; `--republishable-only` excludes them at export.

`window.__underparis = {pret, mode, stats: {layers}, errors}` exposes the state to the captures script:
`stats.layers` counts the objects handed to the rendering engine after filters (the section plane, applied by the
graphics processor, is not counted).

The OpenStreetMap background (checkbox, off by default) is the only feature that calls the network.
