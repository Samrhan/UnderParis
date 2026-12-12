// Terrain: the export's lon/lat grid becomes a coloured mesh (hypsometric tint + shading).
import {Geometry} from '@luma.gl/engine';
import type {Data} from './data';
import {M_BY_DEG_LAT, mByDegLon} from './data';

const RAMPE: [number, [number, number, number]][] = [
  [20, [0.52, 0.6, 0.66]],
  [35, [0.6, 0.66, 0.64]],
  [55, [0.7, 0.72, 0.64]],
  [90, [0.8, 0.77, 0.67]],
  [130, [0.87, 0.84, 0.77]],
  [185, [0.96, 0.95, 0.93]]
];

function hue(z: number): [number, number, number] {
  if (z <= RAMPE[0][0]) return RAMPE[0][1];
  for (let i = 1; i < RAMPE.length; i++) {
    if (z <= RAMPE[i][0]) {
      const [z0, c0] = RAMPE[i - 1], [z1, c1] = RAMPE[i];
      const t = (z - z0) / (z1 - z0);
      return [c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t, c0[2] + (c1[2] - c0[2]) * t];
    }
  }
  return RAMPE[RAMPE.length - 1][1];
}

/** Terrain mesh; `zr` converts an NGF altitude into a rendering elevation. */
export function maillageTerrain(of: Data, zr: (z: number) => number): Geometry | null {
  const r = of.terrain;
  if (!r) return null;
  const {nx, ny, west, south, east, north} = r.meta;
  const dx = (east - west) / (nx - 1), dy = (north - south) / (ny - 1);
  const mx = dx * mByDegLon((south + north) / 2), my = dy * M_BY_DEG_LAT;
  const positions = new Float32Array(nx * ny * 3);
  const colors = new Float32Array(nx * ny * 3);
  const z = (i: number, j: number) => {
    const v = r.z[Math.max(0, Math.min(ny - 1, j)) * nx + Math.max(0, Math.min(nx - 1, i))];
    return Number.isFinite(v) ? v : NaN;
  };
  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const k = (j * nx + i) * 3;
      const v = z(i, j);
      positions[k] = west + i * dx;
      positions[k + 1] = south + j * dy;
      positions[k + 2] = zr(Number.isFinite(v) ? v : of.manifest.zref);
      // shading: light from the north-west, slope accentuated to stay readable on gentle terrain
      const gx = ((z(i + 1, j) - z(i - 1, j)) / (2 * mx)) || 0;
      const gy = ((z(i, j + 1) - z(i, j - 1)) / (2 * my)) || 0;
      const shadow = Math.max(0.5, Math.min(1.3, 1 + 7 * (gx * 0.7 - gy * 0.7)));
      const c = hue(Number.isFinite(v) ? v : of.manifest.zref);
      colors[k] = Math.min(1, c[0] * shadow);
      colors[k + 1] = Math.min(1, c[1] * shadow);
      colors[k + 2] = Math.min(1, c[2] * shadow);
    }
  }
  const indices = new Uint32Array((nx - 1) * (ny - 1) * 6);
  let n = 0;
  for (let j = 0; j < ny - 1; j++) {
    for (let i = 0; i < nx - 1; i++) {
      const a = j * nx + i, b = a + 1, c = a + nx, e = c + 1;
      if (![a, b, c, e].every(q => Number.isFinite(r.z[q]))) continue;
      indices[n++] = a; indices[n++] = b; indices[n++] = c;
      indices[n++] = b; indices[n++] = e; indices[n++] = c;
    }
  }
  return new Geometry({
    topology: 'triangle-list',
    attributes: {
      positions: {size: 3, value: positions},
      colors: {size: 3, value: colors}
    },
    indices: {size: 1, value: indices.subarray(0, n)}
  });
}
