// Sous Paris — local 3D map. Three modes: overview, station, tracks (?mode=overview|station|tracks, &lang=en for English).
import 'maplibre-gl/dist/maplibre-gl.css';
import './style.css';
import {AttributionControl, Map as MapFreeMap, NavigationControl, ScaleControl, setWorkerUrl} from 'maplibre-gl';
import type {StyleSpecification} from 'maplibre-gl';
import urlWorker from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';
import {MapboxOverlay} from '@deck.gl/mapbox';
import {CheckOrientation, INCLINATION_MAX} from './orientation';
import {MapView, WebMercatorViewport} from '@deck.gl/core';
import type {PickingInfo} from '@deck.gl/core';
import type {Geometry} from '@luma.gl/engine';
import {atVertex, load, LAYERS, duplicateOfLargeHub, isLargeHub, CAPTION_LAYER, M_BY_DEG_LAT, memberOf, mByDegLon, datumInterior, groundA, hubStation, qualityName} from './data';
import type {LayerName, Data, MapObject, Hub, Station} from './data';
import {colorItinerary, stateInitial, CAPTION_METHOD, CAPTION_TYPE, MODES, strokeOf} from './state';
import type {State, Mode} from './state';
import {buildLayers, buildScene, emptyStats} from './layers3d';
import type {Label, Scene} from './layers3d';
import {maillageTerrain} from './terrain';
import {buildGraph, itineraries} from './graph';
import {computeProfile, PanelProfile} from './profile';
import type {PointProfile, Profile} from './profile';
import {createTools, noAccents} from './tools';
import type {Place, NameView} from './tools';
import type {Graph} from './graph';
import {SchemaTracks} from './schema';
import {createPanel, h} from './panel';
import {labelsSet, labelsHub, graduation, terminus} from './labels';
import {cardAnchored, isPhone, plugLayout} from './layout';
import type {Panel, Carried} from './panel';
import {dataText, trn, trl} from './i18n';

interface Report {
  pret: boolean;
  mode: Mode;
  stats: {layers: Record<LayerName, number>};
  errors: string[];
}
declare global {
  interface Window {
    __underparis: Report;
  }
}

const params = new URLSearchParams(location.search);
const modeRequested = params.get('mode') as Mode | null;
const modeInitial: Mode = modeRequested && MODES.includes(modeRequested) ? modeRequested : 'overview';
const report: Report = (window.__underparis = {pret: false, mode: modeInitial, stats: {layers: emptyStats()}, errors: []});

// texts of index.html (written in French there) in the interface language
document.title = trn('Sous Paris: 3D map of the metro and RER');
document.getElementById('panneau')?.setAttribute('aria-label', trn('Map settings'));
document.getElementById('schema')?.setAttribute('aria-label', trn('Track plan'));
const elBanner = document.getElementById('bandeau')!;
const elTooltip = document.getElementById('infobulle')!;
const elSchema = document.getElementById('schema')!;
const elPanel = document.getElementById('panneau')!;

function flag(message: string) {
  report.errors.push(message);
  elBanner.textContent = trl`Error: ${message}`;
  elBanner.classList.add('erreur');
}
window.addEventListener('error', e => flag(`${e.message}${e.filename ? ` (${e.filename.split('/').pop()}:${e.lineno})` : ''}`));
window.addEventListener('unhandledrejection', e => flag(trl`Promise rejected: ${e.reason instanceof Error ? e.reason.message : String(e.reason)}`));

elBanner.textContent = trn('Loading data…');

const fr = (v: number, of = 1) => v.toLocaleString('fr-FR', {minimumFractionDigits: of, maximumFractionDigits: of});

load()
  .then(start)
  .catch((e: unknown) => {
    flag(e instanceof Error ? e.message : String(e));
    elPanel.replaceChildren(h('header', {}, h('h1', {}, 'Sous Paris'), h('p', {class: 'note alerte'}, 'Map data not found. From the repository root: uv run python -m pipeline.export.tiles')));
  });

function start(of: Data) {
  const m = of.manifest;
  const stationDefault = (m.pilot.present && of.stationById.has(m.pilot.id) ? m.pilot.id : [...of.stations].sort((a, b) => b.n - a.n)[0]?.id) ?? '';
  // deep link: `&pole=<id>` (hub from poles.json) or `&station=<id>`; a station whose interior is modelled opens its hub
  const stationRequested = params.get('station');
  const hubRequested = params.get('hub');
  const hubInitial: Hub | null = (hubRequested ? of.hubById.get(hubRequested) : undefined) ?? (stationRequested ? of.StationHub.get(stationRequested) : undefined) ?? null;
  const initialStation = stationRequested && of.stationById.has(stationRequested) ? stationRequested : hubInitial ? hubInitial.station_id : stationDefault;
  const state: State = stateInitial(modeInitial, initialStation, hubInitial?.id ?? null);
  // reading deep links: `&color=depth`, `&profile=<line>`
  if (params.get('color') === 'depth') state.color = 'depth';
  const profileRequested = params.get('profile');
  if (profileRequested && m.lines.some(l => l.id === profileRequested)) state.profile = profileRequested;
  const graph: Graph = buildGraph(of, of.graph.rail);
  const hStorey = m.gauges?.pedestrian_osm_level_height_metro?.value ?? 4.5;

  // ---- offline base map: footprint, water; the terrain is a deck.gl mesh
  const emp = m.terrain ? [m.terrain.west, m.terrain.south, m.terrain.east, m.terrain.north] : m.footprint;
  const center = (() => {
    if (!of.stations.length) return [(emp[0] + emp[2]) / 2, (emp[1] + emp[3]) / 2] as [number, number];
    const med = (v: number[]) => [...v].sort((a, b) => a - b)[Math.floor(v.length / 2)];
    return [med(of.stations.map(s => s.lon)), med(of.stations.map(s => s.lat))] as [number, number];
  })();
  const style: StyleSpecification = {
    version: 8,
    sources: {
      water: {type: 'geojson', data: of.water},
      footprint: {
        type: 'geojson',
        data: {type: 'Feature', properties: {}, geometry: {type: 'Polygon', coordinates: [[[emp[0], emp[1]], [emp[2], emp[1]], [emp[2], emp[3]], [emp[0], emp[3]], [emp[0], emp[1]]]]}}
      }
    },
    layers: [
      {id: 'background', type: 'background', paint: {'background-color': '#0c1016'}},
      {id: 'footprint', type: 'fill', source: 'footprint', paint: {'fill-color': '#141b24'}},
      {id: 'water', type: 'fill', source: 'water', paint: {'fill-color': '#1c3a55'}},
      {id: 'emprise-bord', type: 'line', source: 'footprint', paint: {'line-color': '#3a4656', 'line-width': 1, 'line-dasharray': [3, 3]}}
    ]
  };
  setWorkerUrl(urlWorker);
  const map = new MapFreeMap({
    container: 'carte',
    style,
    center: center,
    zoom: 12,
    pitch: 50,
    bearing: -12,
    maxPitch: INCLINATION_MAX,
    minZoom: 9,
    maxZoom: 20,
    attributionControl: false,
    hash: false
  });
  map.addControl(new NavigationControl({visualizePitch: true}), 'top-right');
  const orientation = new CheckOrientation(['footprint', 'water', 'emprise-bord', 'osm']);
  map.addControl(orientation, 'top-right');
  Object.defineProperty(window, '__orientation', {value: orientation, configurable: true}); // for the trials
  // double-click recentres on the targeted object (see below); elsewhere it zooms, as usual
  map.doubleClickZoom.disable();
  Object.defineProperty(window, '__map', {value: map, configurable: true}); // for the trials and the captures
  map.addControl(new ScaleControl({unit: 'metric', maxWidth: isPhone() ? 64 : 100}), 'bottom-right');
  // source credits, always visible (ODbL, Licence Ouverte); the online OSM background adds its own.
  // On a phone: shown for 8 s at the start, then folded behind « i » (or at the first movement)
  map.addControl(new AttributionControl({compact: isPhone(), customAttribution: [
    trn('© OpenStreetMap contributors (ODbL), IGN, Apur, Ville de Paris, IDFM, Wikidata, Wikipedia'),
    `<a href="https://github.com/Samrhan/UnderParis/blob/main/DATA_LICENSES.md" target="_blank" rel="noopener">${trn('licenses')}</a>`,
    `<a href="https://github.com/Samrhan/UnderParis/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">${trn('contribute')}</a>`,
    trn('estimated altitudes')
  ]}), 'bottom-right');
  if (isPhone()) setTimeout(() => {
    const credits = document.querySelector('#carte .maplibregl-ctrl-attrib');
    credits?.classList.remove('maplibregl-compact-show');
    credits?.removeAttribute('open');
  }, 8000);
  map.on('error', e => flag(`MapLibre : ${e.error?.message ?? trn('unknown error')}`));

  let nRendered = 0;
  const overlay = new MapboxOverlay({
    interleaved: false,
    layers: [],
    pickingRadius: cardAnchored() ? 14 : 4, // a finger is less precise than a pointer
    onHover: (info: PickingInfo) => {
      if (!cardAnchored()) survol3d(info); // no hover on a touch screen: the card opens on tap (clic3d)
    },
    onClick: (info: PickingInfo) => clic3d(info),
    getCursor: ({isHovering}: {isHovering: boolean}) => (isHovering ? 'pointer' : 'grab'),
    onAfterRender: () => {
      nRendered++;
    },
    onError: (e: Error) => flag(`deck.gl : ${e.message}`)
  } as never);
  map.addControl(overlay);
  /** field of view: 36,87° (MapLibre default) or 2° (quasi-orthographic); deck.gl follows the same. */
  const FOV_NORMAL = 36.87, FOV_ORTHO = 2;
  function majProjection() {
    const fov = state.ortho ? FOV_ORTHO : FOV_NORMAL;
    if (Math.abs(map.getVerticalFieldOfView() - fov) > 0.01) map.setVerticalFieldOfView(fov);
    // default deck.gl view in normal perspective (an explicit view distorts the pixel sizes there);
    // reduced-field view only in quasi-orthographic projection
    overlay.setProps({views: state.ortho ? [new MapView({id: 'mapbox', fovy: fov} as never)] : undefined} as never);
  }
  let mapLoaded = false;
  map.once('load', () => (mapLoaded = true));

  // ---- current view: visible objects, neighbourhood, levels
  let scene: Scene = buildScene(of, state, [], new Set());
  let terrain: {key: string; geo: Geometry | null} = {key: '', geo: null};
  let hub: {id: string; objects: MapObject[]; neighbors: MapObject[]} = {id: '', objects: [], neighbors: []};
  let floor_levels: {rank: number; n: number}[] = [];
  /** long profile displayed (computed once per line) */
  let currentProfile: Profile | null = null;
  let tools: {majReading(): void} | null = null;
  const tips = terminus(of);
  // bottom of each station (lowest platform, otherwise track): foot of the shafts in the overview
  const backgroundStation = new Map<string, number>();
  for (const pass of ['platform', 'track']) {
    const seen = new Set(backgroundStation.keys());
    for (const o of of.objects) {
      if (o.t !== pass || !o.st || seen.has(o.st) || (o.layer !== 'metro' && o.layer !== 'rer')) continue;
      const v = backgroundStation.get(o.st);
      if (v == null || o.zmin < v) backgroundStation.set(o.st, o.zmin);
    }
  }

  // composed station of a large hub, built once per hub
  const composed = new Map<string, Station>();
  const station = (): Station | null => {
    const p = state.hub ? of.hubById.get(state.hub) : undefined;
    if (p) {
      let s = composed.get(p.id);
      if (!s) composed.set(p.id, (s = hubStation(of, p)));
      return s;
    }
    return of.stationById.get(state.station) ?? null;
  };
  /** Chooses a station; if it belongs to a large hub, the whole hub is displayed. */
  const chooseStation = (id: string) => {
    state.station = id;
    state.hub = of.StationHub.get(id)?.id ?? null;
  };
  const filter = (o: MapObject) => state.layers[o.layer] && (o.lines.length === 0 || o.lines.some(l => !state.hiddenLines.has(l)));
  const rankOf = (o: MapObject): number => {
    if (o.nv != null) return Math.round(o.nv);
    if (o.aer) return 1;
    if (o.zsolAvg == null) return 0;
    const depth = o.zsolAvg - o.zmoy;
    return depth < 1.5 ? 0 : -Math.max(1, Math.round(depth / hStorey));
  };

  function prepareHub() {
    const s = station();
    const margin = 200;
    const key = `${state.hub ?? ''}|${state.station}|${margin}`;
    if (hub.id === key) return;
    hub = {id: key, objects: [], neighbors: []};
    if (!s) return;
    const mx = margin / mByDegLon(s.lat), my = margin / M_BY_DEG_LAT;
    const [w, su, e, n] = [s.bbox[0] - mx, s.bbox[1] - my, s.bbox[2] + mx, s.bbox[3] + my];
    // large hub: its passenger spaces (identifiers prefixed `poles:<hub>:`) and everything that, outside the other
    // hubs, is attached to one of its stations (tracks, platforms, tunnels, entrances); otherwise: the station alone
    const prefix = s.hub?.prefix_ids;
    const inHub = prefix
      ? (o: MapObject) => o.id.startsWith(prefix) || (!o.id.startsWith('poles:') && memberOf(s, o.st))
      : (o: MapObject) => o.st === s.id;
    for (const o of of.objects) {
      if (inHub(o)) hub.objects.push(o);
      else if (o.bbox[0] <= e && o.bbox[2] >= w && o.bbox[1] <= n && o.bbox[3] >= su) hub.neighbors.push(o);
      else continue;
      o.rank = rankOf(o);
    }
  }

  /** Fading of the neighbourhood with the horizontal distance to the hub: 1 at the edge, 0,08 beyond 260 m. */
  function attenuationHub(s: Station) {
    const kx = mByDegLon(s.lat);
    return (lon: number, lat: number) => {
      const dx = Math.max(s.bbox[0] - lon, 0, lon - s.bbox[2]) * kx;
      const dy = Math.max(s.bbox[1] - lat, 0, lat - s.bbox[3]) * M_BY_DEG_LAT;
      return Math.max(0.08, 1 - Math.hypot(dx, dy) / 260);
    };
  }

  function computeView(): {visible: MapObject[]; context: Set<number>} {
    const context = new Set<number>();
    if (state.mode === 'overview') {
      floor_levels = [];
      return {visible: of.objects.filter(filter), context};
    }
    prepareHub();
    const candidates = [...hub.objects.filter(filter), ...(state.context ? hub.neighbors.filter(filter) : [])];
    const histo = new Map<number, number>();
    for (const o of candidates) histo.set(o.rank, (histo.get(o.rank) ?? 0) + 1);
    floor_levels = [...histo].map(([rank, n]) => ({rank, n})).sort((a, b) => b.rank - a.rank);
    if (state.floor_level != null && !histo.has(state.floor_level)) state.floor_level = null;
    const visible = candidates.filter(o => state.floor_level == null || o.rank === state.floor_level);
    // catacombs: attached to no station, they are not a mere neighbourhood to fade (gallery of
    // 585 m drawn, which would fall almost entirely outside the fading radius)
    for (const o of hub.neighbors) if (o.layer !== 'catacombs') context.add(o.idx);
    return {visible, context};
  }

  // ---- section plane
  function sectionPlan() {
    const s = state.mode === 'overview' ? null : station();
    const c: [number, number] = s ? [s.lon, s.lat] : center;
    const radius = s ? Math.max(250, Math.hypot((s.bbox[2] - s.bbox[0]) * mByDegLon(s.lat), (s.bbox[3] - s.bbox[1]) * M_BY_DEG_LAT) / 2 + 150) : 9000;
    const az = (state.section.azimut * Math.PI) / 180;
    const kx = mByDegLon(c[1]);
    const point: [number, number] = [c[0] + (Math.sin(az) * state.section.position * radius) / kx, c[1] + (Math.cos(az) * state.section.position * radius) / M_BY_DEG_LAT];
    let curtain: {poly: number[]; h: number} | null = null;
    if (state.section.active) {
      // plan trace: a very thin rectangle, extruded from the lowest point to the highest point
      const tx = Math.cos(az), ty = -Math.sin(az); // direction of the plan (perpendicular to the azimuth)
      const e = 0.4;
      const corner = (a: number, b: number) => [point[0] + (tx * a + Math.sin(az) * b) / kx, point[1] + (ty * a + Math.cos(az) * b) / M_BY_DEG_LAT];
      let zb = Infinity, zh = -Infinity;
      for (const l of scene.lines) for (let i = 2; i < l.path.length; i += 3) { zb = Math.min(zb, l.path[i]); zh = Math.max(zh, l.path[i]); }
      if (!Number.isFinite(zb)) { zb = scene.zr(null, m.zref - 30); zh = scene.zr(null, m.zref + 30); }
      zb -= 5 * state.exag;
      zh += 12 * state.exag;
      const p = [corner(-radius, -e), corner(radius, -e), corner(radius, e), corner(-radius, e)];
      curtain = {poly: p.flatMap(q => [q[0], q[1], zb]), h: zh - zb};
    }
    return {plan: {active: state.section.active, point, azimut: state.section.azimut}, curtain};
  }

  // ---- shared highlight (hover, selection, routes)
  type RGBA = [number, number, number, number];
  function highlight() {
    const paths: {path: number[]; color: RGBA; width: number}[] = [];
    const points: {pos: [number, number, number]; color: RGBA}[] = [];
    const add = (id: string, color: RGBA, width: number) => {
      const e = scene.byId.get(id);
      if (e) {
        for (const l of e.lines) paths.push({path: l.path, color, width});
        for (const p of e.points) points.push({pos: p.pos, color});
        return;
      }
      for (const o of of.byId.get(id) ?? []) {
        if (o.g === 'Pt') points.push({pos: [o.rings[0][0], o.rings[0][1], scene.zr(o, o.rings[0][2])], color});
        else for (const a of o.rings) paths.push({path: a.map((v, i) => (i % 3 === 2 ? scene.zr(o, v) : v)), color, width});
      }
    };
    // one colour per route, the same as in the list and on the diagram; the hovered route alone, thicker
    state.itineraries.forEach((it, k) => {
      if (state.activeItinerary != null && state.activeItinerary !== k) return;
      const active = state.activeItinerary === k;
      const c = colorItinerary(k);
      const color: RGBA = [c[0], c[1], c[2], active ? 255 : 220];
      for (const i of it.arcs) {
        const a = graph.arcs[i];
        if (a.object) add(a.object.id, color, active ? 7 : 4);
        else {
          const u = graph.nodes[a.u], v = graph.nodes[a.v];
          paths.push({path: [u.lon, u.lat, scene.zr(null, u.z ?? m.zref), v.lon, v.lat, scene.zr(null, v.z ?? m.zref)], color, width: active ? 7 : 4});
        }
      }
    });
    if (state.switch != null) {
      const n = graph.nodes[state.switch];
      points.push({pos: [n.lon, n.lat, scene.zr(null, n.z ?? m.zref)], color: [255, 221, 60, 255]});
    }
    // long-profile route: the track followed, recalled in the 3D view (levels not spread only)
    if (currentProfile && (state.mode === 'overview' || !state.deviation)) {
      const path: number[] = [];
      for (const q of currentProfile.points) path.push(q.lon, q.lat, scene.zr(null, q.z));
      paths.push({path, color: [255, 255, 255, 150], width: 2});
    }
    if (state.selection) add(state.selection, [80, 220, 255, 255], 5);
    if (state.hover && state.hover !== state.selection) add(state.hover, [255, 255, 255, 255], 4);
    return {paths, points};
  }

  // ---- rendu
  let token = 0;
  function attendreRender() {
    report.pret = false;
    const j = ++token, r0 = nRendered;
    const verify = () => {
      if (j !== token) return;
      if (nRendered > r0 && mapLoaded && !map.isMoving()) {
        requestAnimationFrame(() => requestAnimationFrame(() => {
          if (j === token) report.pret = true;
        }));
      } else requestAnimationFrame(verify);
    };
    requestAnimationFrame(verify);
  }

  function majLayers(attendre = true) {
    const keyTerrain = `${state.exag}`;
    if (state.terrain && terrain.key !== keyTerrain) terrain = {key: keyTerrain, geo: maillageTerrain(of, z => scene.zr(null, z))};
    const {plan, curtain} = sectionPlan();
    const s = station();
    let lbl: ReturnType<typeof labelsHub> = {labels: [], badges: []};
    let grad: ReturnType<typeof graduation> = null;
    if (state.mode === 'overview') lbl.labels = labelsSet(of, scene, map.getZoom(), tips);
    else if (s) {
      if (state.labels) lbl = labelsHub(of, scene, s, hub.objects.filter(filter));
      // the scale only makes sense if the levels are not spread (otherwise the altitudes would be wrong);
      // its mast is placed on the ground at the left edge of the current view, to stay visible
      if (state.graduation && !state.deviation) {
        const vp = view();
        const foot = vp.unproject([Math.max(72, Math.min(90, vp.width * 0.1)), vp.height * 0.62]);
        if (Number.isFinite(foot[0])) grad = graduation(of, scene, s, hub.objects.filter(filter), [foot[0], foot[1]]);
      }
    }
    // badges and scale first (moved or with priority), then the names in the remaining space
    const PRIO = 5000;
    const kept = noOverlap([
      ...lbl.badges.map(p => ({...p, priorite: PRIO + p.priorite})),
      ...(grad?.texts ?? []).map(t => ({...t, priorite: PRIO / 2 + t.priorite})),
      ...lbl.labels
    ]);
    if (grad) grad.texts = kept.filter(e => e.priorite >= PRIO / 2 && e.priorite < PRIO).map(e => ({...e, priorite: e.priorite - PRIO / 2}));
    // station shafts (overview, metro or RER displayed): from the ground to the lowest platform
    const shaft: {path: number[]}[] = [];
    if (state.mode === 'overview' && (state.layers.metro || state.layers.rer)) {
      for (const st of of.stations) {
        const background = backgroundStation.get(st.id);
        if (background == null || st.zsol == null || st.zsol - background < 1) continue;
        if (st.lines.length && st.lines.every(l => state.hiddenLines.has(l))) continue;
        shaft.push({path: [st.lon, st.lat, scene.zr(null, st.zsol) + 2, st.lon + 1e-7, st.lat, scene.zr(null, background)]});
      }
    }
    let probe: {vertex: [number, number, number]; ground: [number, number, number] | null; text: string} | null = null;
    if (state.probe) {
      const q = state.probe;
      const dz = state.mode !== 'overview' ? state.deviation * q.rank : 0;
      const depth = q.zsol != null ? q.zsol - q.z : null;
      probe = {
        vertex: [q.lon, q.lat, scene.zr(null, q.z) + dz],
        ground: q.zsol != null ? [q.lon, q.lat, scene.zr(null, q.zsol) + dz] : null,
        text: cardAnchored() ? '' /* said by the card, or by the profile */ : depth == null ? trn('ground unknown') : trl`${q.estimated ? '≈ ' : ''}${fr(Math.abs(depth))} m ${depth >= 0 ? trn('below the ground') : trn('above the ground')}`
      };
    }
    const datum: [number, number, number] | null = state.datum ? [state.datum[0], state.datum[1], scene.zr(null, groundA(of, state.datum[0], state.datum[1]) ?? m.zref) + 2] : null;
    overlay.setProps({
      layers: buildLayers(of, state, {scene, terrain: terrain.geo, plan, curtain, stations: of.stations, zoom: map.getZoom(), highlight: highlight(), shaft, probe, datum,
        labels: kept.filter(e => e.priorite < PRIO / 2),
        badges: kept.filter(e => e.priorite >= PRIO).map(e => ({...e, priorite: e.priorite - PRIO})),
        graduation: grad})
    });
    if (attendre) attendreRender();
  }

  /** Keeps the labels that do not overlap on screen, by decreasing priority (boxes estimated
   * from the font size; projection by the current view, altitude included). */
  const view = () =>
    new WebMercatorViewport({
      width: map.getCanvas().clientWidth, height: map.getCanvas().clientHeight,
      longitude: map.getCenter().lng, latitude: map.getCenter().lat, zoom: map.getZoom(),
      pitch: map.getPitch(), bearing: map.getBearing(), fovy: map.getVerticalFieldOfView()
    } as never);
  const MOVES: [number, number][] = [[0, 0], [0, -22], [0, 22], [46, 0], [-46, 0], [40, -22], [-40, -22], [40, 22], [-40, 22], [0, -44], [0, 44]];
  function noOverlap(list: Label[]): Label[] {
    const vp = view();
    const W = vp.width, H = vp.height;
    const boxes: number[][] = [];
    const out: Label[] = [];
    for (const e of [...list].sort((a, b) => b.priorite - a.priorite)) {
      const p = vp.project(e.pos);
      if (!Number.isFinite(p[0]) || p[0] < -50 || p[0] > W + 50 || p[1] < -50 || p[1] > H + 50) continue;
      const l = e.text.length * e.size * 0.62 + (e.background ? 14 : 8), ht = e.size * 1.3 + (e.background ? 6 : 2);
      // a line badge moves rather than disappears; a text in the way is omitted
      for (const [dx, dy] of e.background ? MOVES : [[0, 0]]) {
        const [ox, oy] = [(e.offset?.[0] ?? 0) + dx, (e.offset?.[1] ?? 0) + dy];
        const x0 = p[0] + ox - (e.anchor === 'start' ? 0 : e.anchor === 'end' ? l : l / 2), y0 = p[1] + oy - ht / 2;
        const b = [x0, y0, x0 + l, y0 + ht];
        if (boxes.some(q => b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1])) continue;
        boxes.push(b);
        out.push(dx || dy ? {...e, offset: [ox, oy]} : e);
        break;
      }
    }
    return out;
  }

  function majScene() {
    const {visible, context} = computeView();
    const s = station();
    scene = buildScene(of, state, visible, context, state.mode !== 'overview' && s ? attenuationHub(s) : undefined);
    report.stats = {layers: {...scene.stats}};
    report.mode = state.mode;
    panel.refresh(scene.stats, floor_levels);
    majBanner();
    majLayers();
  }

  function majBanner() {
    tools?.majReading();
    if (report.errors.length) return;
    const total = LAYERS.reduce((s, c) => s + scene.stats[c], 0);
    const missing = LAYERS.filter(c => !(m.layers[c]?.objects > 0)).map(c => CAPTION_LAYER[c].toLowerCase());
    const s = station();
    const head = state.mode === 'overview' ? trn('Overview') : trl`${state.mode === 'station' ? trn('Station') : trn('Track plan')} · ${s ? s.display_name : trn('no station')}`;
    const detail = trl` · ${total.toLocaleString('fr-FR')} objects rendered · exaggeration ×${fr(state.exag)}` +
      (state.mode !== 'overview' && state.deviation ? trl` · levels spread by ${state.deviation} m (NGF scale hidden)` : '') +
      (state.ortho ? trn(' · near-orthographic projection') : '') +
      (missing.length ? trl` · layers missing from the data: ${missing.join(', ')}` : '');
    elBanner.replaceChildren(head, h('span', {class: 'detail'}, detail));
    elBanner.classList.add('courant'); // reduced on a phone
  }

  /** Starting view of the current mode. */
  function framing(): {center: [number, number]; zoom: number; pitch: number; bearing: number} {
    const departure = {center: center, zoom: 12, pitch: 50, bearing: -12};
    if (state.mode === 'overview') return departure;
    const s = station();
    if (!s) return departure;
    const mx = 60 / mByDegLon(s.lat), my = 60 / M_BY_DEG_LAT;
    // large hub: framed on the footprint of its passenger spaces (the tracks of its stations may extend beyond)
    const b: [number, number, number, number] = s.hub
      ? [s.hub.footprint_south_west_north_east[1], s.hub.footprint_south_west_north_east[0], s.hub.footprint_south_west_north_east[3], s.hub.footprint_south_west_north_east[2]]
      : s.bbox;
    const cam = map.cameraForBounds([[b[0] - mx, b[1] - my], [b[2] + mx, b[3] + my]], {padding: 50, maxZoom: 17.6});
    const c = cam?.center as {lng: number; lat: number} | undefined;
    return {center: c ? [c.lng, c.lat] : [s.lon, s.lat], zoom: Math.min((cam?.zoom ?? 16) + 0.35, 17.8), pitch: 58, bearing: -28};
  }

  function frame() {
    map.resize();
    map.jumpTo(framing());
  }

  /** Predefined views, with a smooth transition (also below the horizon). */
  function goView(v: NameView) {
    // from the side: the camera approaches the horizontal; in a station, it moves back a little to keep the whole hub
    const elevation = (bearing: number) => orientation.goA({pitch: 84, bearing, zoom: state.mode === 'overview' ? map.getZoom() : Math.min(map.getZoom(), framing().zoom - 0.4)}, 900);
    if (v === 'departure') orientation.goA(framing(), 900);
    else if (v === 'above') orientation.goA({pitch: 0, bearing: 0}, 800);
    else if (v === 'oblique') orientation.goA({pitch: 58}, 800);
    else if (v === 'below') orientation.goA({pitch: 125}, 900);
    // « from the north »: the camera is to the north and looks south
    else elevation({north: 180, east: 270, south: 0, west: 90}[v]);
  }

  function majBackground() {
    const present = !!map.getSource('osm');
    if (state.backgroundOsm && !present) {
      map.addSource('osm', {type: 'raster', tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'], tileSize: 256, maxzoom: 19, attribution: trn('© OpenStreetMap contributors')});
      map.addLayer({id: 'osm', type: 'raster', source: 'osm', paint: {'raster-opacity': 0.55, 'raster-saturation': -0.7, 'raster-brightness-max': 0.75}}, 'emprise-bord');
    } else if (!state.backgroundOsm && present) {
      map.removeLayer('osm');
      map.removeSource('osm');
    }
  }

  function majUrl() {
    const p = new URLSearchParams(location.search);
    p.set('mode', state.mode);
    if (state.mode === 'overview') {
      p.delete('station');
      p.delete('hub');
    } else if (state.hub && isLargeHub(of.hubById.get(state.hub))) {
      p.set('hub', state.hub);
      p.delete('station');
    } else {
      p.set('station', state.station);
      p.delete('hub');
    }
    if (state.color === 'depth') p.set('color', 'depth');
    else p.delete('color');
    if (state.profile) p.set('profile', state.profile);
    else p.delete('profile');
    history.replaceState(null, '', `${location.pathname}?${p}`);
  }

  function changeMode() {
    document.body.dataset.mode = state.mode;
    closeCard();
    elSchema.hidden = state.mode !== 'tracks';
    state.switch = null;
    state.itineraries = [];
    state.activeItinerary = null;
    state.selection = null;
    state.hover = null;
    state.floor_level = null;
    majUrl();
    majProjection();
    frame();
    majScene();
    if (state.mode === 'tracks') showSchema();
  }

  function apply(p: Carried) {
    if (p === 'mode') {
      // default settings specific to the mode: volumes in a station, lines only on the whole network
      state.volumes = state.mode !== 'overview';
      state.exag = state.mode === 'overview' ? 4 : 2;
      state.opacityTerrain = state.mode === 'overview' ? 0.32 : 0.16;
      changeMode();
    } else if (p === 'station') changeMode();
    else if (p === 'scene') {
      majScene();
      if (state.mode === 'tracks') showSchema();
    } else if (p === 'projection') {
      majProjection();
      majBanner();
      panel.refresh(scene.stats, floor_levels);
      majLayers();
    } else if (p === 'background') {
      majBackground();
      panel.refresh(scene.stats, floor_levels);
    } else {
      panel.refresh(scene.stats, floor_levels);
      majLayers();
    }
  }

  // ---- interactions 3D
  function objectOf(info: PickingInfo): MapObject | null {
    const o = (info.object as {o?: MapObject} | null)?.o;
    return o ?? null;
  }

  function survol3d(info: PickingInfo) {
    if (info.layer?.id === 'stations' && info.object) {
      const s = info.object as Station;
      const gp = of.StationHub.get(s.id);
      showTooltip(info.x, info.y, [
        h('strong', {}, s.display_name),
        h('div', {}, s.lines.join(' · ') || trn('line not specified')),
        h('div', {class: 'note'}, trl`${s.n} objects · altitudes ${fr(s.zmin)} to ${fr(s.zmax)} m NGF${s.zsol != null ? ` · sol ${fr(s.zsol)} m` : ''}`),
        s.pilot ? h('div', {class: 'note'}, trn('Pilot hub: passenger spaces in 3D')) : null,
        gp ? h('div', {class: 'note'}, trl`${isLargeHub(gp) ? trl`Large hub « ${gp.display_name} »` : gp.station_ids.length > 1 ? trl`Group « ${gp.display_name} »` : trn('Interior')}: ${gp.objects_models} passenger spaces in 3D${gp.quality !== 'complete' ? ` (${qualityName(gp.quality)})` : ''}`) : null,
        !gp && !s.pilot ? h('div', {class: 'note'}, trn('Passenger spaces not described in OpenStreetMap')) : null,
        h('div', {class: 'note'}, gp && isLargeHub(gp) ? trn('Click to open the hub') : trn('Click to open the station'))
      ].filter((x): x is HTMLElement => !!x));
      defineHover(null);
      return;
    }
    const o = objectOf(info);
    if (!o) {
      elTooltip.hidden = true;
      const had = state.probe != null;
      state.probe = null;
      if (state.hover) defineHover(null);
      else if (had) majLayers(false);
      return;
    }
    const p = vertexClose(o, info);
    const zsol = atVertex(o.zs, p.k) ?? o.zsolAvg;
    const old = state.probe;
    state.probe = {lon: p.lon, lat: p.lat, z: p.z, zsol, rank: o.rank, estimated: strokeOf(m.methods[atVertex(o.me, p.k) ?? o.m]) !== 'full'};
    if (state.hover !== o.id) defineHover(o.id);
    else if (!old || old.lon !== p.lon || old.lat !== p.lat || old.z !== p.z) majLayers(false);
    showTooltip(info.x, info.y, contentTooltip(o, p.k, p.z));
  }

  /** Vertex of the object closest to the pointer, in pixels (global index over all the rings). */
  function vertexClose(o: MapObject, info: PickingInfo): {k: number; lon: number; lat: number; z: number} {
    let r = {k: 0, lon: o.rings[0][0], lat: o.rings[0][1], z: o.rings[0][2]}, dmin = Infinity, k = 0;
    const vp = info.viewport;
    for (const a of o.rings) {
      for (let i = 0; i < a.length; i += 3, k++) {
        if (!vp) continue;
        const q = vp.project([a[i], a[i + 1], scene.zr(o, a[i + 2])]);
        const dd = (q[0] - info.x) ** 2 + (q[1] - info.y) ** 2;
        if (dd < dmin) {
          dmin = dd;
          r = {k, lon: a[i], lat: a[i + 1], z: a[i + 2]};
        }
      }
    }
    return r;
  }

  function defineHover(id: string | null) {
    if (state.hover === id) return;
    state.hover = id;
    majLayers(false);
    if (state.mode === 'tracks') schema.majState(state);
  }

  function clic3d(info: PickingInfo) {
    if (info.layer?.id === 'stations' && info.object) {
      chooseStation((info.object as Station).id);
      state.mode = 'station';
      apply('mode');
      return;
    }
    const o = objectOf(info);
    state.selection = o && state.selection !== o.id ? o.id : null;
    if (cardAnchored()) {
      if (state.selection) survol3d(info);
      else closeCard();
    }
    // profile open: clicking a track of another line shows the profile of that line
    if (o && state.profile && o.lines.length && !o.lines.includes(state.profile) && (o.layer === 'metro' || o.layer === 'rer')) {
      state.profile = o.lines[0];
      majProfile();
    }
    if (o && o.t === 'switch' && state.mode === 'tracks') {
      const n = graph.nodes.find(x => x.id === o.id) ?? nearestNode(o);
      if (n) return chooseSwitch(n.i);
    }
    majLayers(false);
    if (state.mode === 'tracks') schema.majState(state);
  }

  function nearestNode(o: MapObject) {
    const [lon, lat] = o.rings[0];
    let best: {i: number; of: number} | null = null;
    for (const n of graph.nodes) {
      if (n.type !== 'switch') continue;
      const dd = Math.hypot((n.lon - lon) * mByDegLon(lat), (n.lat - lat) * M_BY_DEG_LAT);
      if (dd < 3 && (!best || dd < best.of)) best = {i: n.i, of: dd};
    }
    return best ? graph.nodes[best.i] : null;
  }

  function chooseSwitch(i: number | null) {
    state.switch = i;
    state.itineraries = i == null ? [] : itineraries(of, graph, i);
    state.activeItinerary = null;
    majLayers(false);
    schema.majState(state);
    schema.majList(state);
  }

  function contentTooltip(o: MapObject, best: number, zsommet: number): Node[] {
    const zsol = atVertex(o.zs, best);
    const sigma = atVertex(o.sg, best) ?? o.s;
    const method = m.methods[atVertex(o.me, best) ?? o.m] ?? '';
    const rule = m.rules[atVertex(o.rg, best) ?? -1] ?? '';
    const sourceZ = m.sources_z[atVertex(o.sz, best) ?? -1] ?? '';
    const st = o.st ? of.stationById.get(o.st)?.display_name ?? o.st : null;
    // object of a large hub: identifier `poles:<hub>:…`
    const gp = o.id.startsWith('poles:') ? of.hubById.get(o.id.split(':')[1]) : undefined;
    const anchored = cardAnchored(); // short card: nothing said twice
    const title = [CAPTION_TYPE[o.t] ?? o.t, o.li?.replace(/;/g, ' / '), o.rv ? trl`track ${o.rv}` : null].filter(Boolean).join(' · ');
    const lines: Node[] = [h('strong', {}, title)];
    const underTitle = [o.display_name && o.display_name !== o.li && !(anchored && o.display_name === `Métro ${o.li?.slice(1)}`) ? o.display_name : null, st].filter(Boolean).join(' — ');
    if (underTitle) lines.push(h('div', {}, underTitle));
    // at the top: the depth, in large type; « ≈ » and the method when it is not a published or dimensioned value
    const strokeM = strokeOf(method);
    const big = h('div', {class: `prof-gros ${strokeM}`});
    if (zsol != null) {
      const depth = zsol - zsommet;
      big.append(
        h('span', {class: 'valeur'}, `${strokeM !== 'full' ? '≈ ' : ''}${fr(Math.abs(depth))} m`),
        h('span', {class: 'unite'}, depth >= 0 ? trn(' below ground') : trn(' above ground'))
      );
      if (sigma != null) big.append(h('span', {class: 'sigma'}, ` ± ${fr(sigma, 1)} m`));
    } else big.append(h('span', {class: 'unite'}, trn('unknown depth (no DEM ground here)')));
    const nature = strokeM === 'full' ? trn('published or dimensioned value') : strokeM === 'dashes' ? trn('converted or interpolated value') : trn('estimated typical value, not a measurement');
    lines.push(big, h('div', {class: `nature ${strokeM}`}, h('i', {}), nature));
    const dl = h('dl', {});
    const add = (term: string, value: string | null) => {
      if (value) dl.append(h('dt', {}, term), h('dd', {}, value));
    };
    // always the same headings, in the same order: a missing value is stated as missing
    const MISSING = trn('not specified');
    add(trn('Altitude'), `${fr(zsommet, 2)} m NGF${o.n > 1 && o.zmax - o.zmin > 0.05 ? trl` (object: ${fr(o.zmin)} to ${fr(o.zmax)})` : ''}`);
    add(trn('Ground'), zsol != null ? trl`${fr(zsol)} m NGF (IGN DEM)` : trn('unknown (no DEM ground here)'));
    add(trn('Uncertainty'), sigma != null ? trl`± ${fr(sigma, 2)} m (from ${fr(zsommet - sigma, 2)} to ${fr(zsommet + sigma, 2)} m)` : MISSING);
    const stroke = strokeOf(method);
    add(trn('Method'), trl`${o.ml ?? CAPTION_METHOD[method] ?? (method || MISSING)} — ${stroke === 'full' ? trn('solid line') : stroke === 'dashes' ? trn('dashed line') : trn('dotted line')}`);
    // catacombs: number of steps and length of the real route, read from the object's text (nothing is
    // fixed here), shown early: the gallery tooltip is long
    const cata = o.layer === 'catacombs';
    const treads = cata ? o.doc?.match(/(\d+) (?:marches|steps) ((?:à|going) \p{L}+)( \([^)]*\))?/u) : null;
    const route = cata ? o.doc?.match(/(?:parcours réel fait environ|real route is about) ([\d,.]+ ?k?m)/) : null;
    const labelTrace = route ? trl`assumed path: real route of about ${route[1]}, path not known` : null;
    if (treads) add(trn('Steps'), `${treads[1]} ${treads[2]}${treads[3] ?? ''}`);
    if (route) add(trn('Path'), trl`assumed — real route of about ${route[1]}, path not known`);
    // anchor: published fact (depth or altitude) on which this altitude rests
    const iAn = atVertex(o.an ?? null, best);
    const an = iAn != null && iAn >= 0 ? m.anchors?.[iAn] : undefined;
    if (an) {
      const desc = an.facts.map(f => [f.value && dataText(f.value).replace(/_/g, ' ').replace(/^altitude ngf /i, trn('altitude ')).replace(/^altitude floor level /i, trn('altitude of level ')), f.object && f.object !== 'unknown' ? `(${dataText(f.object)})` : null, f.source ? `— ${f.source}${f.page ? ` p. ${f.page}` : ''}` : null, `[${f.id}]`].filter(Boolean).join(' ')).join(' ; ');
      const direct = method === 'cited' || method === 'elevation_document';
      add(direct ? trn('Published depth') : trn('Based on'), trl`${direct ? '' : trn('published value: ')}${desc}${an.rep ? '' : trn(' (document with unstated licence: only the value is reused)')}`);
    }
    add(trn('Rule'), rule || (method === 'cited' ? trn('value taken as published') : MISSING));
    add(trn('Altitude source'), sourceZ || MISSING);
    add(trn('Path source'), o.src ?? MISSING);
    // catacombs: the text mixes what is written and what is assumed, hence « What is known » rather than « Published text »
    if (o.doc) add(cata ? trn('What is known') : trn('Published text'), !cata && o.t !== 'hall' && o.sup ? trl`${o.doc} — assumed path` : o.doc);
    // documented halls and corridors: what is written, what is assumed (position, footprint, level, path)
    if (o.dp) add(trn('Written / assumed'), o.dp);
    if (o.t === 'access') {
      // open contributions: name and direction declared by IDFM, ground shape from the Plan de voirie (pipeline.export.contributed_accesses)
      const titleSrc = (ids: string | null | undefined) => (ids ?? '').split('+').filter(Boolean).map(i => {
        const s = m.sources[i];
        return s ? `${s.title ?? i}${s.license ? ` (${s.license})` : ''}` : i;
      }).join(' ; ');
      if (o.nor) add(trn('Name declared by IDFM'), o.nor);
      if (o.na) add(trn('Entrance'), trl`${o.na}${o.se ? ` · ${o.se}` : ''} — no stairway or corridor drawn`);
      else if (o.nor) add(trn('Entrance'), trl`confirmed by IDFM${o.se ? ` · ${o.se}` : ''}`);
      if (o.sa) add(trn('Attribute source'), titleSrc(o.sa));
      if (o.fs) add(trn('Ground shape'), trl`stair footprint, Plan de voirie of the Ville de Paris (${o.fr ?? trn('unambiguous match')}) — ${titleSrc(o.fs)}; entrance altitude unchanged`);
    }
    if (o.la != null || o.ha != null) add(trn('Section'), trl`${o.la != null ? fr(o.la) : '?'} × ${o.ha != null ? fr(o.ha) : '?'} m${o.sd ? trn(' (default display value)') : ''}`);
    const docHall = o.t === 'hall' && !!o.dp;   // hall documented by a text: level set by the project, not by OSM
    if (o.nv != null) add(gp ? trn('Level') : trn('OSM level'), gp ? trl`${fr(o.nv, Number.isInteger(o.nv) ? 0 : 1)} (${docHall ? trn('storey chosen by the project, see « Written / assumed »') : trn('OpenStreetMap storey')}; displayed rank ${o.rank > 0 ? '+' : ''}${o.rank})` : String(o.nv));
    if (gp) add(isLargeHub(gp) ? trn('Hub') : trn('Interior'), trl`${gp.display_name} — ${docHall ? trn('hall missing from OpenStreetMap, known from texts: floor according to « Written / assumed »') : trn('floor inferred from the OSM storey, fitted to the ground and the model platforms')}: not a measured elevation`);
    const marks = [o.sup ? (labelTrace ?? (cata && /footprint of the shaft unknown|emprise du puits non connues/.test(o.doc ?? '') ? trn('assumed shaft: shape and footprint not known') : trn('assumed path'))) : null, method === 'heuristic' && !anchored ? trn('estimated altitude (typical value), not a measurement') : null, o.aer ? trn('elevated') : null, o.cl && !(anchored && o.cl === 'underground') ? trn(o.cl) : null, o.rep ? null : trn('path not republishable (source licence)')].filter(Boolean).join(' · ');
    const elMarks = marks ? h('div', {class: o.sup || !o.rep ? 'note alerte' : 'note'}, marks) : null;
    // anchored card: what matters first (depth, its nature, what is assumed), the rest on request
    if (anchored) lines.push(...(elMarks ? [elMarks] : []), h('details', {}, h('summary', {}, trn('Details and sources')), dl));
    else lines.push(dl, ...(elMarks ? [elMarks] : []));
    return lines;
  }

  function showTooltip(x: number, y: number, content: Node[]) {
    const anchored = cardAnchored();
    elTooltip.replaceChildren(...content);
    elTooltip.hidden = false;
    elTooltip.classList.toggle('ancree', anchored);
    elTooltip.setAttribute('role', anchored ? 'region' : 'tooltip');
    if (anchored) {
      elTooltip.setAttribute('aria-label', trn('Object card'));
      elTooltip.prepend(h('button', {type: 'button', class: 'fermer-fiche', 'aria-label': trn('Close the card'), onclick: () => {
        state.selection = null;
        closeCard();
        majLayers(false);
      }}, '×'));
      elTooltip.style.left = elTooltip.style.top = '';
      elTooltip.scrollTop = 0;
      // the touched point stays visible above the card
      const hidden = y - (elTooltip.offsetTop - 30);
      if (hidden > 0 && !orientation.underHorizon) map.panBy([0, hidden], {duration: 300});
      return;
    }
    const frame = elTooltip.parentElement!.getBoundingClientRect();
    const l = elTooltip.offsetWidth, ht = elTooltip.offsetHeight;
    elTooltip.style.left = `${Math.max(8, Math.min(x + 14, frame.width - l - 8))}px`;
    elTooltip.style.top = `${Math.max(8, Math.min(y + 14, frame.height - ht - 8))}px`;
  }

  /** Closes the anchored card and forgets the point it described. */
  function closeCard() {
    elTooltip.hidden = true;
    state.hover = null;
    if (!state.profile) state.probe = null;
  }
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || !cardAnchored() || elTooltip.hidden) return;
    state.selection = null;
    closeCard();
    majLayers(false);
  });

  // ---- track plan
  let sizeSchema = '';
  const sizeFrameSchema = () => {
    const c = elSchema.querySelector('.schema-cadre') as HTMLElement | null;
    return c && c.clientWidth > 0 ? `${c.clientWidth}x${c.clientHeight}` : '';
  };
  function showSchema() {
    sizeSchema = sizeFrameSchema();
    schema.show(station(), state);
  }
  const schema = new SchemaTracks(elSchema, of, graph, {
    hover: id => {
      if (state.hover === id) return;
      state.hover = id;
      majLayers(false);
      schema.majState(state);
    },
    selection: id => {
      state.selection = state.selection === id ? null : id;
      majLayers(false);
      schema.majState(state);
    },
    switch: i => chooseSwitch(i),
    itinerary: k => {
      if (state.activeItinerary === k) return;
      state.activeItinerary = k;
      majLayers(false);
      schema.activeMaj(state);
    }
  });

  const layout = plugLayout({app: document.getElementById('app')!, panel: elPanel, scene: document.getElementById('scene')!, schema: elSchema, frameMap: document.getElementById('carte-cadre')!});
  const panel: Panel = createPanel(elPanel, of, state, apply, layout.buttonPanel(), chooseStation);

  // labels recomputed at the end of each movement (zoom thresholds, overlaps)
  // deferred: transitions and gestures below the horizon proceed by `jumpTo` frame by frame, and each
  // `jumpTo` emits a « moveend »; we wait for the view to settle
  let waitingMovement: number | undefined;
  map.on('moveend', () => {
    clearTimeout(waitingMovement);
    waitingMovement = window.setTimeout(() => majLayers(false), 120);
  });
  map.on('mouseout', () => {
    if (cardAnchored()) return;
    elTooltip.hidden = true;
    if (state.probe && !state.profile) {
      state.probe = null;
      majLayers(false);
    }
  });

  // ---- double-click: centre the view on the targeted object (then rotate around it); elsewhere, zoom
  map.getContainer().addEventListener('dblclick', e => {
    if ((e.target as HTMLElement).closest('.maplibregl-ctrl, .outils-carte, .lecture, .aide, .astuce')) return;
    const r = map.getCanvas().getBoundingClientRect();
    const x = e.clientX - r.left, y = e.clientY - r.top;
    const info = overlay.pickObject({x, y, radius: 6}) as PickingInfo | null;
    const o = info ? objectOf(info) : null;
    e.preventDefault();
    if (o && info) {
      const p = vertexClose(o, info);
      state.selection = o.id; // the two clicks of the double-click toggled the selection: it is restored
      majLayers(false);
      orientation.goA({center: [p.lon, p.lat], zoom: Math.max(map.getZoom(), state.mode === 'overview' ? 14.5 : map.getZoom())}, 700);
    } else if (!orientation.underHorizon) map.easeTo({zoom: map.getZoom() + 1, around: map.unproject([x, y]), duration: 300});
  });

  // ---- long profile (panel under the 3D view)
  const elProfile = document.createElement('section');
  elProfile.id = 'profile';
  elProfile.setAttribute('aria-label', trn('Long profile'));
  elProfile.hidden = true;
  document.getElementById('carte-cadre')!.append(elProfile);
  const profileProbe = (q: PointProfile | null) => {
    state.probe = q ? {lon: q.lon, lat: q.lat, z: q.z, zsol: q.zsol, rank: q.object?.rank ?? 0, estimated: strokeOf(q.method) !== 'full'} : null;
    majLayers(false);
  };
  const panelProfile = new PanelProfile(elProfile, of, graph, {
    probe: profileProbe,
    go: q => orientation.goA({center: [q.lon, q.lat], zoom: Math.max(map.getZoom(), 14)}, 700),
    choose: l => {
      state.profile = l;
      state.probe = null;
      majProfile();
    }
  });
  function majProfile() {
    document.body.classList.toggle('profil-ouvert', !!state.profile);
    currentProfile = state.profile ? computeProfile(of, graph, state.profile) : null;
    panelProfile.show(state.profile);
    if (!state.profile) state.probe = null;
    map.resize();
    majUrl();
    tools?.majReading();
    majLayers(false);
  }
  /** Line proposed when the profile opens: that of the hovered or chosen object, otherwise of the displayed hub. */
  function lineByDefault(): string {
    for (const id of [state.hover, state.selection]) {
      const o = id ? of.byId.get(id)?.[0] : undefined;
      const l = o?.lines.find(x => m.lines.some(y => y.id === x));
      if (l) return l;
    }
    const s = state.mode !== 'overview' ? station() : null;
    return s?.lines.find(x => m.lines.some(y => y.id === x)) ?? m.lines[0]?.id ?? 'M1';
  }

  // ---- tools placed on the map: search, views, help, reading map
  const places: Place[] = [
    // large hubs only: a station whose interior is modelled remains a « station » entry (which opens it)
    ...of.hubs.filter(p => isLargeHub(p)).map(p => ({id: p.id, display_name: p.display_name, detail: trl`hub · ${p.lines.join(', ')}`, type: 'hub' as const, key: noAccents(`${p.display_name} ${p.lines.join(' ')}`)})),
    // (a station with the same name as its large hub, such as « Gare de Lyon », is not proposed twice)
    ...of.stations.filter(st => !duplicateOfLargeHub(of, st)).map(st => {
      const p = st.largeHub ? of.hubById.get(st.largeHub) : undefined;
      const rep = isLargeHub(p) ? trn('in a large hub') : datumInterior(p);
      return {id: st.id, display_name: st.display_name, detail: [st.lines.join(', ') || 'station', rep].filter(Boolean).join(' · '), type: 'station' as const, key: noAccents(`${st.display_name} ${st.lines.join(' ')}`)};
    })
  ];
  const STEP_EXAG = [1, 1.5, 2, 3, 4, 5, 6, 8, 10];
  tools = createTools(document.getElementById('carte-cadre')!, places, {
    choosePlace: l => {
      const p = l.type === 'hub' ? of.hubById.get(l.id) : undefined;
      const st = l.type === 'station' ? of.stationById.get(l.id) : undefined;
      if (state.mode === 'overview') {
        const c: [number, number] | null = p ? p.center : st ? [st.lon, st.lat] : null;
        if (!c) return;
        state.datum = c;
        majLayers(false);
        orientation.goA({center: c, zoom: 15}, 1000);
        elBanner.classList.remove('courant');
        elBanner.textContent = trl`${l.display_name}: click its station (circled dot) to open it`;
        return;
      }
      state.datum = null;
      if (p) {
        state.hub = p.id;
        state.station = p.station_id;
      } else if (st) chooseStation(st.id);
      apply('station');
    },
    view: goView,
    color: () => state.color,
    toggleColor: () => {
      state.color = state.color === 'line' ? 'depth' : 'line';
      majUrl();
      apply('scene');
    },
    exag: () => state.exag,
    changeExag: sens => {
      const i = STEP_EXAG.findIndex(v => v >= state.exag - 1e-6);
      const j = sens > 0 ? (STEP_EXAG[i] > state.exag + 1e-6 ? i : i + 1) : i - 1;
      state.exag = STEP_EXAG[Math.max(0, Math.min(STEP_EXAG.length - 1, j < 0 ? 0 : j))];
      apply('scene');
    },
    openProfile: () => !!state.profile,
    toggleProfile: () => {
      state.profile = state.profile ? null : lineByDefault();
      majProfile();
    }
  });
  // the map follows the size of its frame (panel collapsed, track plan resized, window);
  // the track plan is redrawn at its new size
  let resize: number | undefined;
  const observer = new ResizeObserver(() => {
    map.resize();
    clearTimeout(resize);
    resize = window.setTimeout(() => {
      if (state.mode === 'tracks' && sizeFrameSchema() !== sizeSchema) showSchema();
    }, 150);
  });
  observer.observe(document.getElementById('carte-cadre')!);
  observer.observe(elSchema);

  changeMode();
  if (state.profile) majProfile();
}
