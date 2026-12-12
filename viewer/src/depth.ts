// « By depth » colour: depth below ground (IGN ground in line with the vertex − altitude of the vertex).
// The colour carries the central value; reliability is still shown by the line style (solid, dashed, dotted)
// and uncertainty by the tooltip and the long profile. Nothing is smoothed: one vertex, one colour.
import type {MapObject, RGB} from './data';
import {atVertex} from './data';

/** Sequential ramp, light at the surface and colder at depth, readable on a dark background. */
export const RAMPE_DEPTH: [number, RGB][] = [
  [0, [250, 244, 170]],
  [5, [252, 206, 90]],
  [10, [248, 150, 64]],
  [15, [236, 96, 80]],
  [20, [214, 64, 128]],
  [27, [164, 70, 190]],
  [35, [110, 104, 240]],
  [45, [70, 168, 250]]
];
export const DEPTH_MAX = RAMPE_DEPTH[RAMPE_DEPTH.length - 1][0];
/** above ground (viaducts, surface entrances) */
export const ELEVATED_COLOR: RGB = [214, 220, 228];
/** ground unknown in line with the vertex: depth cannot be computed */
export const UNKNOWN_COLOR: RGB = [110, 118, 130];

export function colorDepth(p: number | null): RGB {
  if (p == null || !Number.isFinite(p)) return UNKNOWN_COLOR;
  if (p < -0.5) return ELEVATED_COLOR;
  const r = RAMPE_DEPTH;
  if (p <= r[0][0]) return r[0][1];
  for (let i = 1; i < r.length; i++) {
    if (p <= r[i][0]) {
      const [p0, c0] = r[i - 1], [p1, c1] = r[i];
      const t = (p - p0) / (p1 - p0);
      return [Math.round(c0[0] + (c1[0] - c0[0]) * t), Math.round(c0[1] + (c1[1] - c0[1]) * t), Math.round(c0[2] + (c1[2] - c0[2]) * t)];
    }
  }
  return r[r.length - 1][1];
}

/** CSS gradient of the legend (0 to PROFONDEUR_MAX m, from left to right). */
export function gradientCss(): string {
  return `linear-gradient(90deg, ${RAMPE_DEPTH.map(([p, c]) => `rgb(${c.join(',')}) ${((p / DEPTH_MAX) * 100).toFixed(1)}%`).join(', ')})`;
}

/** Depth below ground of vertex k of a ring (null if the ground is unknown). */
export function depthVertex(o: MapObject, k: number, z: number): number | null {
  const zs = atVertex(o.zs, k) ?? o.zsolAvg;
  return zs == null ? null : zs - z;
}

/** Mean depth of an object (polygons, volumes); for a quarry zone, z is the roof. */
export function meanDepth(o: MapObject): number | null {
  return o.zsolAvg == null ? null : o.zsolAvg - o.zmoy;
}
