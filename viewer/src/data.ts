// Loading of the static files produced by `uv run python -m pipeline.export.tiles`.
import type {FeatureCollection} from 'geojson';
import {dataText, lang, setDataTexts, trn, trl} from './i18n';

export const LAYERS = ['metro', 'rer', 'pedestrian', 'quarries', 'sewers', 'catacombs'] as const;
export type LayerName = (typeof LAYERS)[number];
export type RGB = [number, number, number];

export const CAPTION_LAYER: Record<LayerName, string> = {
  metro: trn('Metro'),
  rer: 'RER',
  pedestrian: trn('Passenger spaces'),
  quarries: trn('Quarries'),
  sewers: trn('Sewers'),
  catacombs: trn('Catacombs (public route)')
};
export const COLOR_LAYER: Record<LayerName, RGB> = {
  metro: [150, 170, 195],
  rer: [200, 150, 160],
  pedestrian: [64, 196, 170],
  quarries: [196, 150, 92],
  sewers: [120, 150, 110],
  // ivory: distinct from the brown of the quarries
  catacombs: [226, 214, 186]
};

/** Rendering colours by object type (except metro and RER tracks, which take the colour of their line). */
export const COLOR_TYPE: Partial<Record<string, RGB>> = {
  corridor: [64, 196, 170],
  hall: [84, 170, 190],
  stair: [240, 170, 70],
  escalator: [245, 130, 60],
  elevator: [180, 130, 240],
  access: [90, 220, 190],
  zone: [196, 150, 92],
  tunnel: [122, 176, 150]
};

/** Relative luminance (0 = black, 1 = white). */
export function luminance(c: RGB): number {
  const f = (v: number) => {
    const x = v / 255;
    return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
}

/** Path colour readable on a dark background: dark hues (M4, M11, M12, M14, RER D…) are lightened
 * towards white up to a minimum luminance. The line badges keep the official colour. */
export function readable(c: RGB, lumMin = 0.2): RGB {
  if (luminance(c) >= lumMin) return c;
  let lo = 0, hi = 1;
  for (let k = 0; k < 14; k++) {
    const t = (lo + hi) / 2;
    const m: RGB = [c[0] + (255 - c[0]) * t, c[1] + (255 - c[1]) * t, c[2] + (255 - c[2]) * t];
    if (luminance(m) >= lumMin) hi = t;
    else lo = t;
  }
  return [Math.round(c[0] + (255 - c[0]) * hi), Math.round(c[1] + (255 - c[1]) * hi), Math.round(c[2] + (255 - c[2]) * hi)];
}

/** Black or white text depending on the background. */
export function textOn(c: RGB): RGB {
  return luminance(c) > 0.36 ? [12, 16, 22] : [255, 255, 255];
}

/** Object as written by the export (short keys). */
interface RawObject {
  id: string;
  t: string;
  g: 'L' | 'P' | 'Pt';
  c: number[] | number[][];
  zs: number | (number | null)[] | null;
  sg: number | (number | null)[] | null;
  me: number | number[];
  rg: number | number[];
  sz: number | number[];
  la: number | null;
  ha: number | null;
  nv: number | null;
  st: string | null;
  li: string | null;
  rv: string | null;
  in: string | null;
  src: string | null;
  sup: 0 | 1;
  aer: 0 | 1;
  m: number;
  s: number | null;
  cl: string | null;
  display_name: string | null;
  rep: 0 | 1;
  /** documented interchange: written length, width and sources (short text) */
  doc?: string | null;
  dp?: string | null;
  /** method label specific to the object (e.g. floor written relative to the platform) */
  ml?: string | null;
  sd?: 1;
  pa?: number;
  /** anchor index (manifeste.ancrages) per vertex or for the whole object; -1 = none */
  an?: number | number[] | null;
  /** entrance: name declared by IDFM, direction (« sortie seule »…), source of these attributes */
  nor?: string | null;
  se?: string | null;
  sa?: string | null;
  /** entrance: source and rule of the ground shape (footprint from the Plan de voirie of the Ville de Paris) */
  fs?: string | null;
  fr?: string | null;
  /** entrance added from IDFM: « déclaré par IDFM, non relié aux espaces intérieurs » */
  na?: string | null;
}

export interface MapObject extends RawObject {
  layer: LayerName;
  /** global index, stable during the session */
  idx: number;
  lines: string[];
  color: RGB;
  /** rings (polygon) or single path: flat coordinates lon, lat, z */
  rings: number[][];
  n: number;
  bbox: [number, number, number, number];
  zmin: number;
  zmax: number;
  zmoy: number;
  zsolAvg: number | null;
  /** level rank within the hub (computed when a station is selected) */
  rank: number;
}

export interface Line {
  id: string;
  color: string;
  layer: LayerName;
  n: number;
}

export interface Station {
  id: string;
  display_name: string;
  lon: number;
  lat: number;
  bbox: [number, number, number, number];
  lines: string[];
  n: number;
  layers: Partial<Record<LayerName, number>>;
  types: Record<string, number>;
  switches: number;
  zmin: number;
  zmax: number;
  zsol: number | null;
  pilot: boolean;
  /** identifier of the hub (poles.json: large hub or single station) whose interior contains the station, set at
   * loading; the name is historical: see `estGrandPole` for the real large hubs */
  largeHub?: string;
  /** station composed for a large hub: model stations that make it up */
  members?: string[];
  /** large hub represented by this composed station */
  hub?: Hub;
}

/** Hub (poles.json): OpenStreetMap passenger spaces modelled for a station or a group of stations of the
 * model. `grand_pole`: one of the historical large hubs (listed separately in the selector). */
export interface Hub {
  id: string;
  display_name: string;
  /** missing in an old export (all hubs were then large hubs) */
  large_hub?: boolean;
  station_id: string;
  station_ids: string[];
  lines: string[];
  center: [number, number];
  /** south, west, north, east */
  footprint_south_west_north_east: [number, number, number, number];
  objects_osm?: number;
  objects_models: number;
  types: Record<string, number>;
  /** « complete », « access_links_only », « fragments » or QUALITY_RECONSTRUCTED (D-026) */
  quality: string;
  /** assumed paths (links added by the model): number, share of the objects, share of the length */
  assumed?: number | null;
  assumed_part_objects?: number | null;
  assumed_part_meters?: number | null;
  /** assumed paths attested by texts (documented halls and links) and generic links; texts cited */
  assumed_documented?: number | null;
  assumed_generic?: number | null;
  texts?: string[];
  /** texts that annotate OpenStreetMap objects (OSM path, not assumed) */
  texts_annotations?: string[];
  sentence_altitudes?: string | null;
  scale_floor_levels?: string;
  source_id?: string;
  prefix_ids: string;
}

export interface TerrainMeta {
  file: string;
  nx: number;
  ny: number;
  west: number;
  south: number;
  east: number;
  north: number;
  scale: number;
  nodata: number;
  zmin: number | null;
  zmax: number | null;
}

export interface Anchor {
  id: string;
  facts: {id: string; source?: string | null; value?: string | null; object?: string | null; page?: string | null}[];
  rep: boolean;
}

export interface Manifest {
  generated: string;
  anchors?: Anchor[];
  layers: Record<LayerName, {objects: number; file: string; types: Record<string, number>; assumed: number; non_republishable: number}>;
  methods: string[];
  rules: string[];
  sources_z: string[];
  lines: Line[];
  sources: Record<string, {title: string | null; license: string | null; rep: boolean}>;
  footprint: [number, number, number, number];
  zref: number;
  terrain: TerrainMeta | null;
  pilot: {id: string; present: boolean; objects: number; tracks: string[]};
  /** identifiers of the large hubs exported in poles.json (optional) */
  hubs?: string[];
  /** entrances enriched by the open contributions (null if the extracts were missing at export) */
  contributed_accesses?: {confirmed: number; footprints: number; added: number; attributions: string[]} | null;
  /** names of the Paris streets above the rails, for the profile (pipeline.export.street_profile; null without inputs) */
  street_profile?: {file: string; method: string; attributions: string[]} | null;
  /** French of the rules and texts of the data (pipeline.export.french_texts) */
  french_texts?: string;
  gauges: Record<string, {value: number; sigma: number; status: string}>;
  files: Record<string, number>;
}

export interface RawGraph {
  nodes: {id: string[]; t: (string | null)[]; lon: number[]; lat: number[]; z: (number | null)[]; zs: (number | null)[]; li: (string | null)[]; st: (string | null)[]; sup: number[]};
  arcs: {id: string[]; u: number[]; v: number[]; t: (string | null)[]; li: (string | null)[]; st: (string | null)[]; rv: (string | null)[]; f: (string | null)[]; lg: (number | null)[]; sup: number[]};
}

export interface Data {
  manifest: Manifest;
  objects: MapObject[];
  byId: Map<string, MapObject[]>;
  graph: {rail: RawGraph; pedestrian: RawGraph};
  stations: Station[];
  stationById: Map<string, Station>;
  /** large hubs (poles.json; empty list if the file is missing) */
  hubs: Hub[];
  hubById: Map<string, Hub>;
  /** model station -> large hub that contains it */
  StationHub: Map<string, Hub>;
  terrain: {meta: TerrainMeta; z: Float32Array} | null;
  water: FeatureCollection;
  colorLine: Map<string, RGB>;
}

const BASE = `${import.meta.env.BASE_URL}data/`;

/** The export omits null keys: default values on reading. */
const DEFAULTS = {an: null, la: null, ha: null, nv: null, st: null, li: null, rv: null, in: null, src: null, sup: 0, aer: 0, s: null, cl: null, display_name: null, zs: null, sg: null} as const;

export function hexToRgb(hex: string): RGB {
  const h = hex.replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}

async function json<T>(display_name: string): Promise<T> {
  const r = await fetch(BASE + display_name);
  if (!r.ok) throw new Error(`Data file missing: data/${display_name} (HTTP ${r.status}). Run « uv run python -m pipeline.export.tiles ».`);
  return (await r.json()) as T;
}

/** Fields of an object written in English by the pipeline and shown as they are. */
const TEXTS = ['display_name', 'doc', 'dp', 'ml', 'na', 'fr'] as const;

const EMPTY_GRAPH = (): RawGraph => ({
  nodes: {id: [], t: [], lon: [], lat: [], z: [], zs: [], li: [], st: [], sup: []},
  arcs: {id: [], u: [], v: [], t: [], li: [], st: [], rv: [], f: [], lg: [], sup: []}
});

export async function load(): Promise<Data> {
  const manifest = await json<Manifest>('manifest.json');
  const french = lang === 'fr' && manifest.french_texts ? json<{rules: string[]; texts: Record<string, string>}>(manifest.french_texts) : null;
  const colorLine = new Map<string, RGB>(manifest.lines.map(l => [l.id, hexToRgb(l.color)]));
  const [layers, graph, stations, water, rawHubs, terrainBin] = await Promise.all([
    Promise.all(LAYERS.map(c => json<{layer: LayerName; common?: Partial<RawObject>; objects: RawObject[]}>(manifest.layers[c]?.file ?? `layers/${c}.json`))),
    json<{rail?: RawGraph; pedestrian?: RawGraph}>('graph.json'),
    json<Station[]>('stations.json'),
    json<FeatureCollection>('water.geojson'),
    // poles.json is optional (announced by manifeste.poles): without it, only the pilot hub has its passenger spaces
    (manifest.hubs?.length ? fetch(BASE + 'hubs.json') : Promise.reject(new Error(trn('no large hubs'))))
      .then(r => (r.ok ? (r.json() as Promise<Hub[] | {hubs?: Hub[]}>) : []))
      .then(p => (Array.isArray(p) ? p : p.hubs ?? []))
      .catch(() => [] as Hub[]),
    manifest.terrain
      ? fetch(BASE + manifest.terrain.file).then(r => {
          if (!r.ok) throw new Error(trl`Terrain missing: data/${manifest.terrain!.file}`);
          return r.arrayBuffer();
        })
      : Promise.resolve(null)
  ]);

  if (french) {
    const f = await french;
    manifest.rules = f.rules;
    setDataTexts(f.texts);
  }

  const objects: MapObject[] = [];
  const byId = new Map<string, MapObject[]>();
  layers.forEach((file, k) => {
    const layer = LAYERS[k];
    for (const raw of file.objects ?? []) {
      const b: RawObject = {...DEFAULTS, ...file.common, ...raw};
      for (const k of TEXTS) if (b[k]) b[k] = dataText(b[k]!); // in the language of the interface from here on
      const rings = (b.g === 'P' ? (b.c as number[][]) : [b.c as number[]]).filter(a => a.length >= 3);
      if (!rings.length) continue;
      let w = Infinity, s = Infinity, e = -Infinity, nn = -Infinity, zmin = Infinity, zmax = -Infinity, zs = 0, n = 0;
      for (const a of rings) {
        for (let i = 0; i < a.length; i += 3) {
          if (a[i] < w) w = a[i];
          if (a[i] > e) e = a[i];
          if (a[i + 1] < s) s = a[i + 1];
          if (a[i + 1] > nn) nn = a[i + 1];
          if (a[i + 2] < zmin) zmin = a[i + 2];
          if (a[i + 2] > zmax) zmax = a[i + 2];
          zs += a[i + 2];
          n++;
        }
      }
      let zsolAvg: number | null = null;
      if (typeof b.zs === 'number') zsolAvg = b.zs;
      else if (Array.isArray(b.zs)) {
        const v = b.zs.filter((x): x is number => x != null);
        zsolAvg = v.length ? v.reduce((p, q) => p + q, 0) / v.length : null;
      }
      const lines = (b.li ?? '').split(';').map(x => x.trim()).filter(Boolean);
      const o: MapObject = {
        ...b,
        layer,
        idx: objects.length,
        lines,
        color: (lines.length && colorLine.get(lines[0])) || COLOR_LAYER[layer],
        rings,
        n,
        bbox: [w, s, e, nn],
        zmin,
        zmax,
        zmoy: zs / n,
        zsolAvg,
        rank: 0
      };
      objects.push(o);
      const l = byId.get(o.id);
      if (l) l.push(o);
      else byId.set(o.id, [o]);
    }
  });

  let terrain: Data['terrain'] = null;
  if (manifest.terrain && terrainBin) {
    const m = manifest.terrain;
    const raw = new Int16Array(terrainBin);
    const z = new Float32Array(raw.length);
    for (let i = 0; i < raw.length; i++) z[i] = raw[i] === m.nodata ? NaN : raw[i] * m.scale;
    if (z.length === m.nx * m.ny) terrain = {meta: m, z};
  }

  const stationById = new Map(stations.map(s => [s.id, s]));
  const hubs = rawHubs.filter(p => p && p.id && p.prefix_ids && Array.isArray(p.station_ids) && p.station_ids.some(i => stationById.has(i)));
  const StationHub = new Map<string, Hub>();
  for (const p of hubs) {
    for (const i of p.station_ids) {
      if (StationHub.has(i)) continue;
      StationHub.set(i, p);
      const s = stationById.get(i);
      if (s) s.largeHub = p.id;
    }
  }

  return {
    manifest,
    objects,
    byId,
    graph: {rail: graph.rail ?? EMPTY_GRAPH(), pedestrian: graph.pedestrian ?? EMPTY_GRAPH()},
    stations,
    stationById,
    hubs,
    hubById: new Map(hubs.map(p => [p.id, p])),
    StationHub,
    terrain,
    water,
    colorLine
  };
}

/** Composed station representing a large hub: footprint = union of the footprint of the hub and of the stations that
 * make it up; the identifier is that of the main station (track plan, labels). */
export function hubStation(of: Data, p: Hub): Station {
  const members = p.station_ids.map(i => of.stationById.get(i)).filter((s): s is Station => !!s);
  const princ = of.stationById.get(p.station_id) ?? members[0];
  const [su, or, no, es] = p.footprint_south_west_north_east;
  const bbox: [number, number, number, number] = [or, su, es, no];
  for (const s of members) {
    bbox[0] = Math.min(bbox[0], s.bbox[0]);
    bbox[1] = Math.min(bbox[1], s.bbox[1]);
    bbox[2] = Math.max(bbox[2], s.bbox[2]);
    bbox[3] = Math.max(bbox[3], s.bbox[3]);
  }
  const layers: Partial<Record<LayerName, number>> = {};
  const types: Record<string, number> = {};
  for (const s of members) {
    for (const [c, n] of Object.entries(s.layers)) layers[c as LayerName] = (layers[c as LayerName] ?? 0) + (n ?? 0);
    for (const [t, n] of Object.entries(s.types)) types[t] = (types[t] ?? 0) + n;
  }
  return {
    id: princ?.id ?? p.station_id,
    display_name: p.display_name,
    lon: p.center[0],
    lat: p.center[1],
    bbox,
    lines: p.lines.length ? p.lines : [...new Set(members.flatMap(s => s.lines))],
    n: members.reduce((t, s) => t + s.n, 0),
    layers,
    types,
    switches: members.reduce((t, s) => t + s.switches, 0),
    zmin: Math.min(...members.map(s => s.zmin)),
    zmax: Math.max(...members.map(s => s.zmax)),
    zsol: princ?.zsol ?? null,
    pilot: false,
    largeHub: p.id,
    members: members.map(s => s.id),
    hub: p
  };
}

/** Is the hub a large hub (old export without the field: yes)? */
export const isLargeHub = (p: Hub | undefined): boolean => !!p && p.large_hub !== false;

/** Main station of a large hub (light blue marker in the overview). */
export function mainLargeHub(of: Data, s: Station): boolean {
  const p = s.largeHub ? of.hubById.get(s.largeHub) : undefined;
  return isLargeHub(p) && p!.station_id === s.id;
}

/** Station with the same name as the large hub that contains it (« Gare de Lyon »): a single entry, the hub's, is enough. */
export function duplicateOfLargeHub(of: Data, s: Station): boolean {
  const p = s.largeHub ? of.hubById.get(s.largeHub) : undefined;
  const norme = (t: string) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  return isLargeHub(p) && norme(p!.display_name) === norme(s.display_name);
}

/** Quality of a hub with no OSM interior, reconstructed from texts (D-026, supplement of 2026-12-14). */
export const QUALITY_RECONSTRUCTED = trn("reconstructed");

/** Label of a hub interior quality code (pipeline codes: complete, access_links_only, reconstructed, fragments). */
export function qualityName(q: string): string {
  return q === 'complete' ? trn('complete') : q === 'access_links_only' ? trn('entrances and links only')
    : q === QUALITY_RECONSTRUCTED ? trn('reconstructed from texts, positions assumed') : q === 'fragments' ? trn('fragments') : q;
}

/** Short marker of a hub's interior, for the list and the search. */
export function datumInterior(p: Hub | undefined): string {
  if (!p) return '';
  return p.quality === 'complete' ? trn('interior') : p.quality === 'fragments' ? trn('fragmentary interior')
    : p.quality === QUALITY_RECONSTRUCTED ? trn('reconstructed interior (texts)') : trn('partial interior');
}

/** Is the model station `st` part of the station (or composed hub) `s`? */
export function memberOf(s: Station, st: string | null): boolean {
  if (!st) return false;
  return s.members ? s.members.includes(st) : st === s.id;
}

/** Ground altitude (m NGF) by bilinear interpolation in the terrain grid. */
export function groundA(of: Data, lon: number, lat: number): number | null {
  const r = of.terrain;
  if (!r) return null;
  const {nx, ny, west, south, east, north} = r.meta;
  const fx = ((lon - west) / (east - west)) * (nx - 1);
  const fy = ((lat - south) / (north - south)) * (ny - 1);
  if (fx < 0 || fy < 0 || fx > nx - 1 || fy > ny - 1) return null;
  const x0 = Math.min(nx - 2, Math.floor(fx)), y0 = Math.min(ny - 2, Math.floor(fy));
  const tx = fx - x0, ty = fy - y0;
  const v = (i: number, j: number) => r.z[j * nx + i];
  const z = v(x0, y0) * (1 - tx) * (1 - ty) + v(x0 + 1, y0) * tx * (1 - ty) + v(x0, y0 + 1) * (1 - tx) * ty + v(x0 + 1, y0 + 1) * tx * ty;
  return Number.isFinite(z) ? z : null;
}

/** Per-vertex value or single value. */
export function atVertex<T>(v: T | T[] | null, i: number): T | null {
  if (Array.isArray(v)) return v[Math.min(i, v.length - 1)] ?? null;
  return v;
}

export const M_BY_DEG_LAT = 110540;
export const mByDegLon = (lat: number) => 111320 * Math.cos((lat * Math.PI) / 180);
