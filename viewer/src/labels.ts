// Labels of the 3D scene (system font, no request) and vertical scale of the NGF altitudes.
import type {Data, MapObject, RGB, Station} from './data';
import {M_BY_DEG_LAT, memberOf, mByDegLon, mainLargeHub, groundA, textOn} from './data';
import type {Label, Scene} from './layers3d';
import {trn, trl} from './i18n';

type RGBA = [number, number, number, number];
const WHITE: RGBA = [236, 240, 245, 255];

/** End stations of metro lines (geometric estimate: their two nearest neighbours on the line
 * are on the same side). Only used to give priority to the labels; nothing is displayed as « terminus ». */
export function terminus(of: Data): Set<string> {
  const byLine = new Map<string, Station[]>();
  for (const s of of.stations) {
    for (const l of s.lines) {
      if (!/^M\d/.test(l)) continue;
      const v = byLine.get(l);
      if (v) v.push(s);
      else byLine.set(l, [s]);
    }
  }
  const out = new Set<string>();
  for (const sts of byLine.values()) {
    if (sts.length <= 2) {
      sts.forEach(s => out.add(s.id));
      continue;
    }
    for (const s of sts) {
      const kx = mByDegLon(s.lat);
      const v = sts
        .filter(t => t !== s)
        .map(t => {
          const dx = (t.lon - s.lon) * kx, dy = (t.lat - s.lat) * M_BY_DEG_LAT;
          return {dx, dy, l: Math.hypot(dx, dy)};
        })
        .sort((a, b) => a.l - b.l)
        .slice(0, 2);
      if (v.length < 2 || v[0].l < 1 || v[1].l < 1) continue;
      const cos = (v[0].dx * v[1].dx + v[0].dy * v[1].dy) / (v[0].l * v[1].l);
      if (cos > 0.5) out.add(s.id);
    }
  }
  return out;
}

/** Station names, progressive with zoom: hubs and line ends from afar, all stations up close.
 * Overlap is resolved at render time by priority (CollisionFilterExtension). */
export function labelsSet(of: Data, scene: Scene, zoom: number, tips: Set<string>): Label[] {
  const out: Label[] = [];
  for (const s of of.stations) {
    const n = s.lines.length;
    const tip = tips.has(s.id);
    // main station of a large hub: named from zoom 11,2, in light blue (the pilot keeps gold)
    const gp = mainLargeHub(of, s);
    const guard = s.pilot || zoom >= 13.2 || (zoom >= 12.2 ? n >= 2 || tip || gp : zoom >= 11.2 ? n >= 3 || tip || gp : n >= 4);
    if (!guard) continue;
    const priorite = s.pilot ? 1000 : Math.min(950, n * 120 + (tip ? 150 : 0) + Math.min(60, s.n / 10) + (gp ? 200 : 0));
    out.push({
      text: s.display_name,
      pos: [s.lon, s.lat, scene.zr(null, s.zsol ?? of.manifest.zref) + 2],
      size: s.pilot || n >= 4 ? 13 : 12,
      color: s.pilot ? [255, 222, 120, 255] : gp ? [170, 220, 255, 255] : WHITE,
      priorite,
      offset: [0, -14]
    });
  }
  return out;
}

const short = (l: string) => l.replace(/^RER /, 'RER ');

/** Station mode: badge of each line near its platforms, named entrances, nearby named bodies of water. */
export function labelsHub(of: Data, scene: Scene, s: Station, objects: MapObject[]): {labels: Label[]; badges: Label[]} {
  const labels: Label[] = [];
  const badges: Label[] = [];
  // lines: barycentre of the platforms (otherwise of the tracks) of the line in the hub, above the highest platform
  const byLine = new Map<string, {x: number; y: number; n: number; z: number}>();
  for (const pass of ['platform', 'track']) {
    const alreadyViews = new Set(byLine.keys());
    for (const o of objects) {
      if (o.t !== pass || !memberOf(s, o.st)) continue;
      for (const l of o.lines) {
        if (alreadyViews.has(l)) continue; // line already placed by its platforms
        let a = byLine.get(l);
        if (!a) byLine.set(l, (a = {x: 0, y: 0, n: 0, z: -Infinity}));
        const c = o.rings[0];
        for (let i = 0; i < c.length; i += 3) {
          a.x += c[i];
          a.y += c[i + 1];
          a.n++;
          a.z = Math.max(a.z, scene.zr(o, c[i + 2]));
        }
      }
    }
  }
  for (const [l, a] of byLine) {
    if (!a.n) continue;
    const c: RGB = of.colorLine.get(l) ?? [154, 160, 166];
    badges.push({
      text: short(l),
      pos: [a.x / a.n, a.y / a.n, a.z + 8],
      size: 13,
      color: [...textOn(c), 255] as RGBA,
      background: [c[0], c[1], c[2], 245],
      priorite: 900,
      bold: true
    });
  }
  // named entrances (each name once)
  const seen = new Set<string>();
  for (const o of objects) {
    if (o.t !== 'access' || !o.display_name || seen.has(o.display_name)) continue;
    seen.add(o.display_name);
    const c = o.rings[0];
    labels.push({text: o.display_name, pos: [c[0], c[1], scene.zr(o, c[2]) + 3], size: 11, color: [150, 235, 210, 255], priorite: 200, offset: [0, -12]});
  }
  // named bodies of water: bank point closest to the hub, within a radius of 600 m
  const kx = mByDegLon(s.lat);
  const close = new Map<string, {lon: number; lat: number; dist: number}>();
  for (const f of of.water.features) {
    const display_name = (f.properties as {display_name?: string | null} | null)?.display_name;
    if (!display_name || !f.geometry) continue;
    const rings: number[][][] = f.geometry.type === 'Polygon' ? (f.geometry.coordinates as number[][][]) : f.geometry.type === 'MultiPolygon' ? (f.geometry.coordinates as number[][][][]).flat() : [];
    for (const r of rings) {
      for (const p of r) {
        const dist = Math.hypot((p[0] - s.lon) * kx, (p[1] - s.lat) * M_BY_DEG_LAT);
        if (dist > 600) continue;
        const prec = close.get(display_name);
        if (!prec || dist < prec.dist) close.set(display_name, {lon: p[0], lat: p[1], dist});
      }
    }
  }
  for (const [display_name, p] of close) {
    const z = groundA(of, p.lon, p.lat) ?? of.manifest.zref;
    labels.push({text: display_name, pos: [p.lon, p.lat, scene.zr(null, z)], size: 14, color: [120, 190, 255, 255], priorite: 500, offset: [0, 0]});
  }
  return {labels, badges};
}

/** Vertical scale at the edge of the scene (`pied`: lon, lat of the mast): from the lowest altitude of the hub to the
 * ground, a tick every 5 m (10 m if the range exceeds 60 m), labels in m NGF. The altitudes displayed are
 * true; the height of the mast follows the vertical exaggeration. Labels at multiples of 10 m have priority. */
export function graduation(of: Data, scene: Scene, s: Station, objects: MapObject[], foot: [number, number]): {strokes: {path: number[]; color: RGBA; width: number}[]; texts: Label[]} | null {
  if (!objects.length) return null;
  let zb = Infinity, zh = -Infinity;
  for (const o of objects) {
    if (!memberOf(s, o.st)) continue;
    zb = Math.min(zb, o.zmin);
    zh = Math.max(zh, o.zmax);
  }
  if (!Number.isFinite(zb)) return null;
  const ground = s.zsol ?? groundA(of, s.lon, s.lat);
  if (ground != null) zh = Math.max(zh, ground);
  const step = zh - zb > 60 ? 10 : 5;
  const bottom = Math.floor(zb / step) * step, top = Math.ceil(zh / step) * step;
  const kx = mByDegLon(s.lat);
  const [lon, lat] = foot;
  const tick = Math.max(10, (s.bbox[2] - s.bbox[0]) * kx * 0.02) / kx;
  const strokes: {path: number[]; color: RGBA; width: number}[] = [
    // slight horizontal offset of the top: a strictly vertical segment was not displayed
    {path: [lon, lat, scene.zr(null, bottom), lon + 1e-7, lat, scene.zr(null, top)], color: [230, 236, 244, 230], width: 2}
  ];
  const texts: Label[] = [];
  for (let z = bottom; z <= top + 1e-6; z += step) {
    const zz = scene.zr(null, z);
    strokes.push({path: [lon - tick, lat, zz, lon + tick, lat, zz], color: [230, 236, 244, 230], width: 1.5});
    texts.push({text: `${z} m`, pos: [lon - tick, lat, zz], size: 11, color: [210, 220, 232, 255], priorite: z % 10 === 0 ? 100 : 50, anchor: 'end', offset: [-4, 0]});
  }
  if (ground != null) {
    const zz = scene.zr(null, ground);
    strokes.push({path: [lon - tick * 2, lat, zz, lon + tick * 2, lat, zz], color: [255, 210, 60, 255], width: 2.5});
    texts.push({text: trl`ground ${ground.toFixed(1).replace('.', ',')} m`, pos: [lon + tick * 2, lat, zz], size: 11, color: [255, 222, 120, 255], priorite: 300, anchor: 'start', offset: [4, 0]});
  }
  texts.push({text: trn('elevations m NGF'), pos: [lon, lat, scene.zr(null, top)], size: 11, color: [180, 192, 206, 255], priorite: 200, offset: [0, -16]});
  return {strokes, texts};
}
