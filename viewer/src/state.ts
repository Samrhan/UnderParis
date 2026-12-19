// Application state, shared between the 3D view, the panel and the track plan.
import type {LayerName} from './data';
import type {Itinerary} from './graph';
import {trn} from './i18n';

export type Mode = 'overview' | 'station' | 'tracks';
export const MODES: Mode[] = ['overview', 'station', 'tracks'];

export interface State {
  mode: Mode;
  station: string;
  /** displayed large hub (poles.json); null = single station (or pilot hub). `station` is then its main station */
  hub: string | null;
  layers: Record<LayerName, boolean>;
  hiddenLines: Set<string>;
  /** vertical exaggeration (1 = true scale) */
  exag: number;
  terrain: boolean;
  opacityTerrain: number;
  volumes: boolean;
  backgroundOsm: boolean;
  labels: boolean;
  section: {active: boolean; azimut: number; position: number};
  /** level rank shown alone in station mode; null = all */
  floor_level: number | null;
  /** vertical spacing between levels, in metres (exploded view) */
  deviation: number;
  context: boolean;
  /** quasi-orthographic projection (narrow field of view): depth no longer depends on distance */
  ortho: boolean;
  /** vertical scale of the NGF altitudes at the edge of the hub */
  graduation: boolean;
  hover: string | null;
  selection: string | null;
  switch: number | null;
  itineraries: Itinerary[];
  activeItinerary: number | null;
  /** path colour: by line (official colour) or by depth below ground */
  color: 'line' | 'depth';
  /** line whose long profile is displayed (null = profile closed) */
  profile: string | null;
  /** probed point (3D hover or profile cursor): vertical marker from the vertex down to the ground, written depth */
  probe: Probe | null;
  /** point located by the search (ground ring) */
  datum: [number, number] | null;
}

export interface Probe {
  lon: number;
  lat: number;
  /** altitude of the vertex, m NGF */
  z: number;
  /** ground in line with the vertex, m NGF (null: unknown) */
  zsol: number | null;
  /** probed object (for the level spacing in exploded view) */
  rank: number;
  /** estimated rather than published value: the label says so (≈) */
  estimated: boolean;
}

export function stateInitial(mode: Mode, station: string, hub: string | null = null): State {
  return {
    mode,
    station,
    hub,
    // overview: the 23 000 assumed sewers (under the street axes) drown the network; off by default
    layers: {metro: true, rer: true, pedestrian: true, quarries: true, sewers: mode !== 'overview', catacombs: true},
    hiddenLines: new Set(),
    exag: mode === 'overview' ? 4 : 2,
    terrain: true,
    opacityTerrain: mode === 'overview' ? 0.32 : 0.16,
    volumes: mode !== 'overview',
    backgroundOsm: false,
    labels: true,
    section: {active: false, azimut: 90, position: 0},
    floor_level: null,
    deviation: 0,
    context: true,
    ortho: false,
    graduation: true,
    hover: null,
    selection: null,
    switch: null,
    itineraries: [],
    activeItinerary: null,
    color: 'line',
    profile: null,
    probe: null,
    datum: null
  };
}

/** Line style according to the method used to obtain the altitude. */
export type Stroke = 'full' | 'dashes' | 'dotted';
export function strokeOf(method: string | undefined): Stroke {
  if (method === 'cited' || method === 'elevation_document') return 'full';
  if (method === 'floor_level_converted' || method === 'interpolated') return 'dashes';
  return 'dotted'; // heuristic, or method missing: never presented as a measurement
}

export const CAPTION_METHOD: Record<string, string> = {
  cited: trn('cited (published altitude or depth)'),
  elevation_document: trn('elevation read from a document'),
  floor_level_converted: trn('OSM level converted to metres'),
  interpolated: trn('interpolated under constraints'),
  heuristic: trn('heuristic (typical value)')
};

export const CAPTION_TYPE: Record<string, string> = {
  track: trn('Track'),
  switch: trn('Switch'),
  platform: trn('Platform'),
  corridor: trn('Corridor'),
  stair: trn('Stair'),
  escalator: trn('Escalator'),
  elevator: trn('Elevator'),
  hall: trn('Hall'),
  access: trn('Entrance'),
  tunnel: trn('Tunnel'),
  zone: trn('Zone')
};

/** One colour per route, used in the list, on the diagram and in the 3D view. */
export const PALETTE_ITINERARIES: [number, number, number][] = [
  [255, 196, 40],
  [80, 220, 255],
  [255, 110, 180],
  [140, 235, 110],
  [255, 140, 60],
  [190, 150, 255],
  [255, 245, 150],
  [90, 255, 200]
];
export const colorItinerary = (k: number) => PALETTE_ITINERARIES[k % PALETTE_ITINERARIES.length];
