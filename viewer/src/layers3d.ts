// Building of the deck.gl layers from the visible objects.
import type {Layer} from '@deck.gl/core';
import {PathLayer, ScatterplotLayer, SolidPolygonLayer, TextLayer} from '@deck.gl/layers';
import {SimpleMeshLayer} from '@deck.gl/mesh-layers';
import {PathStyleExtension} from '@deck.gl/extensions';
import type {Geometry} from '@luma.gl/engine';
import {LAYERS, COLOR_LAYER, COLOR_TYPE, readable, M_BY_DEG_LAT, mByDegLon, mainLargeHub} from './data';
import type {LayerName, Data, MapObject, RGB, Station} from './data';
import type {State} from './state';
import {strokeOf} from './state';
import {ExtensionSection} from './section';
import {colorDepth, meanDepth, depthVertex} from './depth';
import type {SectionPlan} from './section';

type RGBA = [number, number, number, number];

export interface EltLine {
  o: MapObject;
  path: number[];
  color: RGBA;
  width: number;
  dashes: [number, number];
  /** per-vertex colour (neighbourhood faded with distance) */
  colors?: RGBA[];
}
export interface EltPoly {
  o: MapObject;
  poly: number[] | number[][][];
  h: number;
  color: RGBA;
}
export interface EltPoint {
  o: MapObject;
  pos: [number, number, number];
  color: RGBA;
  contour: RGBA;
  radius: number;
}

export interface Scene {
  lines: EltLine[];
  /** small structures to show from afar (catacombs: 1,5 m gallery): stronger minimum width in pixels */
  datums: EltLine[];
  /** secondary networks (sewers): thin lines, under the transport lines */
  fine: EltLine[];
  contours: EltLine[];
  segments: EltPoly[];
  polys: EltPoly[];
  points: EltPoint[];
  /** objects actually handed to the rendering engine, per layer (distinct identifiers) */
  stats: Record<LayerName, number>;
  zr: (o: MapObject | null, z: number) => number;
  byId: Map<string, {lines: EltLine[]; points: EltPoint[]}>;
}

const DASHES: Record<string, [number, number]> = {full: [0, 0], dashes: [5, 2.5], dotted: [1.2, 1.7]};
const VOLUMES_LINEAR = new Set(['track', 'tunnel', 'corridor', 'stair', 'escalator', 'elevator']);

function colorObject(o: MapObject): RGB {
  // catacombs: the layer colour for all its objects (the gallery is not a « tunnel de liaison »)
  if (o.layer === 'catacombs') return COLOR_LAYER.catacombs;
  if (o.layer === 'metro' || o.layer === 'rer') {
    if (o.t === 'platform') return [Math.round(o.color[0] * 0.6 + 100), Math.round(o.color[1] * 0.6 + 100), Math.round(o.color[2] * 0.6 + 100)];
    // paths: dark hues lightened to stay readable on the background (the badges keep the official colour)
    return readable(o.color);
  }
  return COLOR_TYPE[o.t] ?? COLOR_LAYER[o.layer];
}

/** Prepares the rendering geometry: exaggerated altitudes, spreading of the levels, volumes.
 * `contexte`: neighbourhood objects (outside the hub), faded; `attenuation(lon, lat)` also gives a factor
 * decreasing with the distance to the hub (1 at the edge of the hub, low far away), applied vertex by vertex. */
export function buildScene(of: Data, state: State, visible: MapObject[], context: Set<number>, attenuation?: (lon: number, lat: number) => number): Scene {
  const zref = of.manifest.zref;
  const split = state.mode !== 'overview' ? state.deviation : 0;
  const zr = (o: MapObject | null, z: number) => (z - zref) * state.exag + (o ? split * o.rank : 0);
  const methods = of.manifest.methods;
  const scene: Scene = {
    lines: [], datums: [], fine: [], contours: [], segments: [], polys: [], points: [],
    stats: emptyStats(),
    zr,
    byId: new Map()
  };
  const seen = new Set<string>();
  const rec = (o: MapObject) => {
    let e = scene.byId.get(o.id);
    if (!e) scene.byId.set(o.id, (e = {lines: [], points: []}));
    return e;
  };

  const overview = state.mode === 'overview';
  const byDepth = state.color === 'depth';
  for (const o of visible) {
    const ctx = context.has(o.idx) ? 1 : null;
    // by depth: colour of the mean depth (volumes, polygons), then vertex by vertex (paths)
    const base = byDepth ? colorDepth(o.g === 'Pt' ? depthVertex(o, 0, o.rings[0][2]) : meanDepth(o)) : colorObject(o);
    // overview: sewers and quarries in the background so the transport network can be read
    const withdrawal = overview ? (o.layer === 'sewers' ? 0.42 : o.layer === 'quarries' ? 0.45 : 1) : 1;
    const alpha = (o.sup ? 0.6 : 1) * (ctx != null ? 0.55 * ctx : 1) * withdrawal;
    const dashes = DASHES[strokeOf(methods[o.m])];
    if (!seen.has(o.layer + o.id)) {
      seen.add(o.layer + o.id);
      scene.stats[o.layer]++;
    }

    const fObj = ctx != null && attenuation ? attenuation((o.bbox[0] + o.bbox[2]) / 2, (o.bbox[1] + o.bbox[3]) / 2) : 1;
    if (o.g === 'Pt') {
      const c = o.rings[0];
      const isAccess = o.t === 'access';
      const el: EltPoint = {
        o,
        pos: [c[0], c[1], zr(o, c[2])],
        color: isAccess ? [base[0], base[1], base[2], 255 * alpha * fObj] : [245, 245, 245, 255 * alpha * fObj],
        contour: isAccess ? [10, 20, 28, 255 * alpha * fObj] : [base[0], base[1], base[2], 255 * alpha * fObj],
        radius: isAccess ? 2.2 : 2.6
      };
      scene.points.push(el);
      rec(o).points.push(el);
      continue;
    }

    if (o.g === 'L') {
      const c = o.rings[0];
      const path = new Array<number>(c.length);
      for (let i = 0; i < c.length; i += 3) {
        path[i] = c[i];
        path[i + 1] = c[i + 1];
        path[i + 2] = zr(o, c[i + 2]);
      }
      const el: EltLine = {o, path, color: [base[0], base[1], base[2], 255 * alpha], width: Math.min(o.la ?? 2, 4.5), dashes};
      const attenuated = ctx != null && attenuation;
      if (attenuated || byDepth) {
        el.colors = [];
        for (let i = 0; i < c.length; i += 3) {
          const ci = byDepth ? colorDepth(depthVertex(o, i / 3, c[i + 2])) : base;
          el.colors.push([ci[0], ci[1], ci[2], 255 * alpha * (attenuated ? attenuation(c[i], c[i + 1]) : 1)]);
        }
      }
      (o.layer === 'sewers' ? scene.fine : o.layer === 'catacombs' ? scene.datums : scene.lines).push(el);
      rec(o).lines.push(el);
      // faded neighbourhood: lines only (a volume cannot fade vertex by vertex)
      // catacomb gallery: line only (a translucent 1,5 m box would cover the line and dim it; its
      // path is assumed); the stair shafts keep their column
      const strokeOnly = o.layer === 'catacombs' && o.t === 'tunnel';
      if (state.volumes && !strokeOnly && !(ctx != null && attenuation) && VOLUMES_LINEAR.has(o.t) && o.la && o.ha && o.ha >= 1 && !o.aer && o.cl !== 'surface' && o.cl !== 'elevated') {
        volumeLinear(scene, o, path, [base[0], base[1], base[2], 135 * alpha], state.exag);
      }
      continue;
    }

    // polygon: platform, hall, zone
    const top = o.ha ?? 0;
    const toBottom = o.t === 'zone'; // z at the roof for quarry zones
    const rings = o.rings.map(a => {
      const r: number[][] = [];
      for (let i = 0; i < a.length; i += 3) r.push([a[i], a[i + 1], zr(o, a[i + 2] - (toBottom ? top : 0))]);
      return r;
    });
    const transparency = o.t === 'hall' ? 150 : o.t === 'zone' ? 100 : 215;
    scene.polys.push({o, poly: rings, h: state.volumes ? top * state.exag : 0, color: [base[0], base[1], base[2], transparency * alpha * fObj]});
    // outline at the top of the volume: it carries the uncertainty style
    const dz = state.volumes ? top * state.exag : 0;
    for (const a of rings) {
      const path: number[] = [];
      for (const p of a) path.push(p[0], p[1], p[2] + dz + 0.05);
      const el: EltLine = {o, path, color: [Math.min(255, base[0] + 40), Math.min(255, base[1] + 40), Math.min(255, base[2] + 40), 255 * alpha * fObj * (overview && o.layer === 'quarries' ? 0.6 : 1)], width: 0.6, dashes};
      scene.contours.push(el);
      rec(o).lines.push(el);
    }
  }
  return scene;
}

/** Tunnel or corridor rendered as a box of section width × height: a ribbon extruded along the path. */
function volumeLinear(scene: Scene, o: MapObject, path: number[], color: RGBA, exag: number) {
  const n = path.length / 3;
  const h = (o.ha ?? 0) * exag;
  const half = (o.la ?? 0) / 2;
  const kx = mByDegLon(path[1]);
  let lg = 0;
  const dir: [number, number][] = [];
  for (let i = 0; i < n - 1; i++) {
    const dx = (path[(i + 1) * 3] - path[i * 3]) * kx, dy = (path[(i + 1) * 3 + 1] - path[i * 3 + 1]) * M_BY_DEG_LAT;
    const l = Math.hypot(dx, dy);
    lg += l;
    dir.push(l > 1e-6 ? [dx / l, dy / l] : [0, 0]);
  }
  if (lg < 0.5 || o.t === 'elevator') {
    // vertical link: a square column between the bottom and the top
    let zb = Infinity, zh = -Infinity;
    for (let i = 0; i < n; i++) {
      zb = Math.min(zb, path[i * 3 + 2]);
      zh = Math.max(zh, path[i * 3 + 2]);
    }
    const ex = half / kx, ey = half / M_BY_DEG_LAT, x = path[0], y = path[1];
    scene.segments.push({o, poly: [x - ex, y - ey, zb, x + ex, y - ey, zb, x + ex, y + ey, zb, x - ex, y + ey, zb], h: Math.max(zh - zb, 0.5), color});
    return;
  }
  // vertex normals, mitred at changes of direction
  const left: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const a = dir[Math.max(0, i - 1)], b = dir[Math.min(n - 2, i)];
    let tx = a[0] + b[0], ty = a[1] + b[1];
    const l = Math.hypot(tx, ty);
    if (l < 1e-6) {
      tx = b[0] || a[0];
      ty = b[1] || a[1];
    } else {
      tx /= l;
      ty /= l;
    }
    const cosHalf = Math.max(0.5, tx * b[0] + ty * b[1]);
    const k = half / cosHalf;
    left.push([(-ty * k) / kx, (tx * k) / M_BY_DEG_LAT]);
  }
  // a single polygon per object: left edge on the way out, right edge on the way back (no wall between segments)
  const ring: number[] = [];
  for (let i = 0; i < n; i++) ring.push(path[i * 3] + left[i][0], path[i * 3 + 1] + left[i][1], path[i * 3 + 2]);
  for (let i = n - 1; i >= 0; i--) ring.push(path[i * 3] - left[i][0], path[i * 3 + 1] - left[i][1], path[i * 3 + 2]);
  scene.segments.push({o, poly: ring, h, color});
}

export interface OptionsLayers {
  scene: Scene;
  terrain: Geometry | null;
  plan: SectionPlan;
  curtain: {poly: number[]; h: number} | null;
  stations: Station[];
  zoom: number;
  highlight: {paths: {path: number[]; color: RGBA; width: number}[]; points: {pos: [number, number, number]; color: RGBA}[]};
  /** text labels (station names, entrances, Seine), already filtered against overlaps */
  labels: Label[];
  /** line badges near the platforms (background in the official colour) */
  badges: Label[];
  /** vertical scale of the NGF altitudes */
  graduation: {strokes: {path: number[]; color: RGBA; width: number}[]; texts: Label[]} | null;
  /** overview: shafts linking each station (at ground level) to its lowest platform, rendering positions */
  shaft: {path: number[]}[];
  /** vertical marker of the probed point: from the vertex (`haut` is the vertex, in rendering elevation) down to the ground */
  probe: {vertex: [number, number, number]; ground: [number, number, number] | null; text: string} | null;
  /** ground ring at the place chosen by the search */
  datum: [number, number, number] | null;
}

export interface Label {
  text: string;
  pos: [number, number, number];
  size: number;
  color: RGBA;
  background?: RGBA;
  /** larger = kept first when two labels overlap (-1000 to 1000) */
  priorite: number;
  anchor?: 'start' | 'middle' | 'end';
  offset?: [number, number];
  bold?: boolean;
}

const FONT = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';

const sectionExt = new ExtensionSection();
const dashesExt = new PathStyleExtension({dash: true, highPrecisionDash: true});
const TERRAIN_TINT = 89; // 35 % of the hypsometric colours
const ALWAYS_FRONT = {depthCompare: 'always', depthWriteEnabled: false} as const;

export function buildLayers(of: Data, state: State, opt: OptionsLayers): Layer[] {
  const {scene} = opt;
  const section = opt.plan;
  const overview = state.mode === 'overview';
  const layers: Layer[] = [];

  if (scene.segments.length) {
    layers.push(
      new SolidPolygonLayer<EltPoly>({
        id: 'volumes-lineaires',
        data: scene.segments,
        getPolygon: (e: EltPoly) => e.poly as number[],
        positionFormat: 'XYZ',
        extruded: true,
        getElevation: (e: EltPoly) => e.h,
        getFillColor: (e: EltPoly) => e.color,
        pickable: true,
        material: {ambient: 0.55, diffuse: 0.5, shininess: 8},
        extensions: [sectionExt],
        section
      } as never)
    );
  }
  if (scene.polys.length) {
    layers.push(
      new SolidPolygonLayer<EltPoly>({
        id: 'polygons',
        data: scene.polys,
        getPolygon: (e: EltPoly) => e.poly as number[][][],
        extruded: state.volumes,
        getElevation: (e: EltPoly) => e.h,
        getFillColor: (e: EltPoly) => e.color,
        pickable: true,
        material: {ambient: 0.6, diffuse: 0.45, shininess: 8},
        extensions: [sectionExt],
        section
      } as never)
    );
  }
  const layerPath = (id: string, data: EltLine[], minPx: number) =>
    new PathLayer<EltLine>({
      id,
      data,
      getPath: (e: EltLine) => e.path,
      positionFormat: 'XYZ',
      getColor: (e: EltLine) => e.colors ?? e.color,
      getWidth: (e: EltLine) => e.width,
      widthUnits: 'meters',
      widthMinPixels: minPx,
      widthMaxPixels: 14,
      jointRounded: false,
      capRounded: false,
      pickable: true,
      getDashArray: (e: EltLine) => e.dashes,
      dashJustified: false,
      dashGapPickable: true,
      extensions: [dashesExt, sectionExt],
      section
    } as never);
  if (scene.fine.length) layers.push(layerPath('lignes-fines', scene.fine, overview ? 0.6 : 1.6));
  if (scene.lines.length) layers.push(layerPath('lines', scene.lines, overview ? 2.2 : 2.4));
  if (scene.datums.length) layers.push(layerPath('lignes-reperes', scene.datums, overview ? 3.5 : 4));
  if (scene.contours.length) layers.push(layerPath('contours', scene.contours, 1.2));
  if (scene.points.length) {
    layers.push(
      new ScatterplotLayer<EltPoint>({
        id: 'points',
        data: scene.points,
        getPosition: (e: EltPoint) => e.pos,
        getRadius: (e: EltPoint) => e.radius,
        radiusUnits: 'meters',
        radiusMinPixels: overview ? 1.4 : 3,
        radiusMaxPixels: 9,
        getFillColor: (e: EltPoint) => e.color,
        getLineColor: (e: EltPoint) => e.contour,
        stroked: true,
        lineWidthUnits: 'pixels',
        getLineWidth: overview ? 0.6 : 1.5,
        billboard: true,
        pickable: true,
        extensions: [sectionExt],
        section
      } as never)
    );
  }

  if (state.terrain && opt.terrain) {
    layers.push(
      new SimpleMeshLayer({
        id: 'terrain',
        data: [0],
        mesh: opt.terrain as never,
        _instanced: false,
        getPosition: [0, 0, 0],
        // dark tint: a veil that leaves the network readable
        getColor: [TERRAIN_TINT, TERRAIN_TINT, TERRAIN_TINT, 255],
        opacity: state.opacityTerrain,
        // the mesh carries its own shading and no normals. `material: false` would not switch the lighting off
        // (luma.gl 9.4 falls back on its default material): undefined shading, a pale band near the camera
        material: {unlit: true},
        pickable: false,
        extensions: [sectionExt],
        section
      } as never)
    );
  }
  if (opt.curtain) {
    layers.push(
      new SolidPolygonLayer({
        id: 'plan-de-coupe',
        data: [opt.curtain],
        getPolygon: (r: {poly: number[]}) => r.poly,
        positionFormat: 'XYZ',
        extruded: true,
        getElevation: (r: {h: number}) => r.h,
        getFillColor: [255, 255, 255, 26],
        material: false,
        pickable: false
      } as never)
    );
  }

  if (overview && opt.stations.length) {
    const largeHub = (s: Station) => mainLargeHub(of, s);
    const zsol = (s: Station) => scene.zr(null, s.zsol ?? of.manifest.zref) + 2;
    layers.push(
      new ScatterplotLayer<Station>({
        id: 'stations',
        data: opt.stations,
        getPosition: (s: Station) => [s.lon, s.lat, zsol(s)],
        // pilot hub: thick gold border; large hubs (main station): light blue border, less heavy
        getRadius: (s: Station) => (s.pilot ? 5.5 : largeHub(s) ? 4.6 : s.lines.length >= 3 ? 4 : 2.6),
        radiusUnits: 'pixels',
        getFillColor: [16, 21, 28, 235],
        getLineColor: (s: Station) => (s.pilot ? [255, 215, 80, 255] : largeHub(s) ? [120, 200, 255, 235] : [235, 240, 245, 190]),
        stroked: true,
        lineWidthUnits: 'pixels',
        getLineWidth: (s: Station) => (s.pilot ? 2.4 : largeHub(s) ? 1.8 : 1),
        pickable: true,
        parameters: ALWAYS_FRONT,
        extensions: [sectionExt],
        section
      } as never)
    );
  }

  if (opt.graduation) {
    layers.push(
      new PathLayer({
        id: 'graduation',
        data: opt.graduation.strokes,
        getPath: (e: {path: number[]}) => e.path,
        positionFormat: 'XYZ',
        getColor: (e: {color: RGBA}) => e.color,
        getWidth: (e: {width: number}) => e.width,
        widthUnits: 'pixels',
        pickable: false,
        parameters: ALWAYS_FRONT
      } as never),
      text('graduation-textes', opt.graduation.texts)
    );
  }

  if (opt.shaft.length) {
    layers.push(
      new PathLayer({
        id: 'puits-stations',
        data: opt.shaft,
        getPath: (e: {path: number[]}) => e.path,
        positionFormat: 'XYZ',
        getColor: [225, 232, 240, 95],
        getWidth: 1,
        widthUnits: 'pixels',
        pickable: false,
        extensions: [sectionExt],
        section
      } as never)
    );
  }

  if (opt.highlight.paths.length) {
    layers.push(
      new PathLayer({
        id: 'highlight',
        data: opt.highlight.paths,
        getPath: (e: {path: number[]}) => e.path,
        positionFormat: 'XYZ',
        getColor: (e: {color: RGBA}) => e.color,
        getWidth: (e: {width: number}) => e.width,
        widthUnits: 'pixels',
        capRounded: true,
        jointRounded: true,
        pickable: false,
        parameters: ALWAYS_FRONT
      } as never)
    );
  }
  if (opt.highlight.points.length) {
    layers.push(
      new ScatterplotLayer({
        id: 'surbrillance-points',
        data: opt.highlight.points,
        getPosition: (e: {pos: [number, number, number]}) => e.pos,
        getRadius: 9,
        radiusUnits: 'pixels',
        filled: false,
        stroked: true,
        getLineColor: (e: {color: RGBA}) => e.color,
        lineWidthUnits: 'pixels',
        getLineWidth: 2.5,
        pickable: false,
        parameters: ALWAYS_FRONT
      } as never)
    );
  }
  if (opt.probe) {
    const {vertex, ground} = opt.probe;
    const yellow: RGBA = [255, 214, 70, 255];
    if (ground) {
      layers.push(
        new PathLayer({
          id: 'sonde-puits',
          // slight horizontal offset: a strictly vertical segment is not displayed
          data: [{path: [vertex[0], vertex[1], vertex[2], ground[0] + 1e-7, ground[1], ground[2]]}],
          getPath: (e: {path: number[]}) => e.path,
          positionFormat: 'XYZ',
          getColor: yellow,
          getWidth: 2,
          widthUnits: 'pixels',
          getDashArray: [4, 3],
          extensions: [dashesExt],
          pickable: false,
          parameters: ALWAYS_FRONT
        } as never)
      );
    }
    layers.push(
      new ScatterplotLayer({
        id: 'sonde-points',
        data: ground ? [{p: vertex, r: 4, full: true}, {p: ground, r: 7, full: false}] : [{p: vertex, r: 4, full: true}],
        getPosition: (e: {p: number[]}) => e.p,
        getRadius: (e: {r: number}) => e.r,
        radiusUnits: 'pixels',
        stroked: true,
        filled: true,
        getFillColor: (e: {full: boolean}) => (e.full ? yellow : [0, 0, 0, 0]),
        getLineColor: yellow,
        lineWidthUnits: 'pixels',
        getLineWidth: 2,
        pickable: false,
        parameters: ALWAYS_FRONT
      } as never),
      text('sonde-texte', [{
        text: opt.probe.text,
        pos: ground ? [(vertex[0] + ground[0]) / 2, (vertex[1] + ground[1]) / 2, (vertex[2] + ground[2]) / 2] : vertex,
        size: 13, color: [255, 226, 120, 255], priorite: 0, anchor: 'start', offset: [10, 0]
      }])
    );
  }
  if (opt.datum) {
    layers.push(
      new ScatterplotLayer({
        id: 'datum',
        data: [opt.datum],
        getPosition: (e: number[]) => e,
        getRadius: 14,
        radiusUnits: 'pixels',
        filled: false,
        stroked: true,
        getLineColor: [255, 214, 70, 255],
        lineWidthUnits: 'pixels',
        getLineWidth: 3,
        pickable: false,
        parameters: ALWAYS_FRONT
      } as never)
    );
  }
  // texts last: nothing passes over them (highlight included)
  if (state.labels && opt.labels.length) layers.push(text('labels', opt.labels));
  if (state.labels && opt.badges.length) layers.push(text('pastilles-lignes', opt.badges, true));
  return layers;
}

/** Text layer in system font (no downloaded font), always readable in front of the scene. */
function text(id: string, data: Label[], background = false): Layer {
  return new TextLayer<Label>({
    id,
    data,
    getPosition: (e: Label) => e.pos,
    getText: (e: Label) => e.text,
    getSize: (e: Label) => e.size,
    getColor: (e: Label) => e.color,
    getPixelOffset: (e: Label) => e.offset ?? [0, 0],
    getTextAnchor: (e: Label) => e.anchor ?? 'middle',
    getAlignmentBaseline: 'center',
    fontFamily: FONT,
    fontWeight: 600,
    characterSet: 'auto',
    fontSettings: {sdf: true, radius: 8, cutoff: 0.2},
    outlineWidth: background ? 0 : 3,
    outlineColor: [10, 14, 20, 235],
    background: background,
    getBackgroundColor: (e: Label) => e.background ?? [0, 0, 0, 0],
    backgroundPadding: [5, 2, 5, 2],
    backgroundBorderRadius: 4,
    getBorderColor: [10, 14, 20, 220],
    getBorderWidth: background ? 1 : 0,
    pickable: false,
    parameters: ALWAYS_FRONT,
    updateTriggers: {getText: data.length, getPosition: data}
  } as never);
}

export function emptyStats(): Record<LayerName, number> {
  return Object.fromEntries(LAYERS.map(c => [c, 0])) as Record<LayerName, number>;
}
