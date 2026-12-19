// Rail graph: adjacency, subgraph of a hub, routes passing through a switch.
import type {Data, RawGraph, MapObject} from './data';
import {M_BY_DEG_LAT, mByDegLon} from './data';
import {trn, trl} from './i18n';

export interface Node {
  i: number;
  id: string;
  type: string;
  lon: number;
  lat: number;
  z: number | null;
  line: string | null;
  station: string | null;
  assumed: boolean;
  arcs: number[];
}

export interface Arc {
  i: number;
  id: string;
  u: number;
  v: number;
  type: string;
  line: string | null;
  station: string | null;
  refTrack: string | null;
  object: MapObject | null;
  length: number;
  assumed: boolean;
  /** plan path: alternating lon, lat, oriented from u to v */
  trace: number[];
}

export interface Graph {
  nodes: Node[];
  arcs: Arc[];
}

export interface Itinerary {
  arcs: number[];
  length: number;
  from: string;
  to: string;
  /** track (ref) at the start and at the end, and line, when the graph carries them */
  trackOf: string | null;
  trackTo: string | null;
  line: string | null;
  /** station at the end of each half-path (name), when it is known */
  stationOf: string | null;
  stationTo: string | null;
  /** tracks crossed between the two ends, in order (without repetition) */
  via: string[];
  /** true if an end is an exploration limit and not a stopping point or a buffer stop */
  truncated: boolean;
}

export function buildGraph(of: Data, raw: RawGraph): Graph {
  const n = raw.nodes, a = raw.arcs;
  const nodes: Node[] = n.id.map((id, i) => ({
    i, id, type: n.t[i] ?? 'junction', lon: n.lon[i], lat: n.lat[i], z: n.z[i], line: n.li[i], station: n.st[i], assumed: !!n.sup[i], arcs: []
  }));
  const arcs: Arc[] = [];
  for (let i = 0; i < a.id.length; i++) {
    const u = nodes[a.u[i]], v = nodes[a.v[i]];
    if (!u || !v) continue;
    const object = (a.f[i] && of.byId.get(a.f[i]!)?.find(o => o.g === 'L')) || null;
    let trace: number[] = [u.lon, u.lat, v.lon, v.lat];
    if (object) {
      const c = object.rings[0];
      const t: number[] = [];
      for (let k = 0; k < c.length; k += 3) t.push(c[k], c[k + 1]);
      // orientation: the first vertex must be on the u side
      const d0 = (t[0] - u.lon) ** 2 + (t[1] - u.lat) ** 2;
      const d1 = (t[t.length - 2] - u.lon) ** 2 + (t[t.length - 1] - u.lat) ** 2;
      if (d1 < d0) {
        const inv: number[] = [];
        for (let k = t.length - 2; k >= 0; k -= 2) inv.push(t[k], t[k + 1]);
        trace = inv;
      } else trace = t;
    }
    const arc: Arc = {
      i: arcs.length, id: a.id[i], u: u.i, v: v.i, type: a.t[i] ?? 'track', line: a.li[i], station: a.st[i], refTrack: a.rv[i],
      object, length: a.lg[i] ?? 0, assumed: !!a.sup[i], trace
    };
    arcs.push(arc);
    u.arcs.push(arc.i);
    v.arcs.push(arc.i);
  }
  return {nodes, arcs};
}

/** Direction (east, north) in metres, unit vector, of the edge when leaving the node. */
export function directionSortante(g: Graph, arc: Arc, node: number): [number, number] {
  const t = arc.trace;
  const kx = mByDegLon(g.nodes[node].lat);
  let dx: number, dy: number;
  // first distinct vertex, to avoid null directions
  if (arc.u === node) {
    let k = 2;
    while (k < t.length - 2 && Math.abs(t[k] - t[0]) + Math.abs(t[k + 1] - t[1]) < 1e-7) k += 2;
    dx = (t[k] - t[0]) * kx;
    dy = (t[k + 1] - t[1]) * M_BY_DEG_LAT;
  } else {
    const f = t.length - 2;
    let k = f - 2;
    while (k > 0 && Math.abs(t[k] - t[f]) + Math.abs(t[k + 1] - t[f + 1]) < 1e-7) k -= 2;
    dx = (t[k] - t[f]) * kx;
    dy = (t[k + 1] - t[f + 1]) * M_BY_DEG_LAT;
  }
  const l = Math.hypot(dx, dy) || 1;
  return [dx / l, dy / l];
}

/** Can a train go from edge `a` to edge `b` at the node? Yes if it does not reverse (angle > 90°). */
export function passageAllowed(g: Graph, a: Arc, b: Arc, node: number): boolean {
  if (a.i === b.i) return false;
  const da = directionSortante(g, a, node), db = directionSortante(g, b, node);
  return da[0] * db[0] + da[1] * db[1] < -0.2;
}

const TERMINAL = new Set(['point_stop', 'buffer_stop']);
const LENGTH_MAX = 3000;
const ARCS_MAX = 80;
const PATHS_MAX = 8;

interface HalfPath {
  arcs: number[];
  length: number;
  end: number;
  truncated: boolean;
}

function explorer(g: Graph, departure: number, first: Arc): HalfPath[] {
  const out: HalfPath[] = [];
  const stack: {arcs: number[]; length: number; node: number}[] = [
    {arcs: [first.i], length: first.length, node: first.u === departure ? first.v : first.u}
  ];
  while (stack.length && out.length < PATHS_MAX) {
    const e = stack.pop()!;
    const n = g.nodes[e.node];
    const last = g.arcs[e.arcs[e.arcs.length - 1]];
    if (TERMINAL.has(n.type)) {
      out.push({arcs: e.arcs, length: e.length, end: n.i, truncated: false});
      continue;
    }
    const sequels = n.arcs.map(i => g.arcs[i]).filter(b => !e.arcs.includes(b.i) && passageAllowed(g, last, b, n.i));
    if (!sequels.length || e.length > LENGTH_MAX || e.arcs.length > ARCS_MAX) {
      out.push({arcs: e.arcs, length: e.length, end: n.i, truncated: sequels.length > 0});
      continue;
    }
    for (const b of sequels) stack.push({arcs: [...e.arcs, b.i], length: e.length + b.length, node: b.u === n.i ? b.v : b.u});
  }
  return out;
}

/** Last track reference met going back up the half-path from its end. */
function trackEnd(g: Graph, c: HalfPath): string | null {
  for (let k = c.arcs.length - 1; k >= 0; k--) {
    const r = g.arcs[c.arcs[k]].refTrack;
    if (r) return r;
  }
  return null;
}

function stationEnd(of: Data, g: Graph, c: HalfPath): string | null {
  const st = g.nodes[c.end].station ?? g.arcs[c.arcs[c.arcs.length - 1]].station;
  return st ? of.stationById.get(st)?.display_name ?? st : null;
}

function viaOf(g: Graph, arcs: number[], from: string | null, to: string | null): string[] {
  const out: string[] = [];
  for (const i of arcs) {
    const r = g.arcs[i].refTrack;
    if (r && out[out.length - 1] !== r) out.push(r);
  }
  if (out[0] === from) out.shift();
  if (out[out.length - 1] === to) out.pop();
  return [...new Set(out)];
}

function captionEnd(of: Data, g: Graph, c: HalfPath): string {
  const n = g.nodes[c.end];
  const last = g.arcs[c.arcs[c.arcs.length - 1]];
  const track = last.refTrack ? trl`track ${last.refTrack}` : null;
  const st = n.station ?? last.station;
  const nameSt = st ? of.stationById.get(st)?.display_name ?? st : null;
  const line = last.line ?? n.line;
  const what = n.type === 'point_stop' ? trn("stopping point") : n.type === 'buffer_stop' ? 'buffer_stop' : c.truncated ? trl`beyond ${Math.round(c.length)} m` : trn('end of the graph');
  return [what, nameSt, track, line].filter(Boolean).join(' · ');
}

/** Routes passing through the node: paths up to the next stopping points or buffer stops on either side. */
export function itineraries(of: Data, g: Graph, node: number, max = 24): Itinerary[] {
  const n = g.nodes[node];
  const inc = n.arcs.map(i => g.arcs[i]);
  const halves = new Map<number, HalfPath[]>();
  for (const a of inc) halves.set(a.i, explorer(g, node, a));
  const out: Itinerary[] = [];
  for (let i = 0; i < inc.length; i++) {
    for (let j = i + 1; j < inc.length; j++) {
      if (!passageAllowed(g, inc[i], inc[j], node)) continue;
      for (const p of halves.get(inc[i].i)!) {
        for (const q of halves.get(inc[j].i)!) {
          if (out.length >= max) return out;
          if (p.arcs.some(x => q.arcs.includes(x))) continue;
          out.push({
            arcs: [...[...p.arcs].reverse(), ...q.arcs],
            length: p.length + q.length,
            from: captionEnd(of, g, p),
            to: captionEnd(of, g, q),
            trackOf: trackEnd(g, p),
            trackTo: trackEnd(g, q),
            line: inc[i].line ?? inc[j].line ?? n.line,
            stationOf: stationEnd(of, g, p),
            stationTo: stationEnd(of, g, q),
            via: viaOf(g, [...[...p.arcs].reverse(), ...q.arcs], trackEnd(g, p), trackEnd(g, q)),
            truncated: p.truncated || q.truncated
          });
        }
      }
    }
  }
  // a switch at the end of the graph (a single edge): show at least the track leaving it
  if (!out.length && inc.length === 1) {
    for (const p of halves.get(inc[0].i)!) out.push({arcs: p.arcs, length: p.length, from: 'switch', to: captionEnd(of, g, p), trackOf: inc[0].refTrack, trackTo: trackEnd(g, p), line: inc[0].line ?? n.line, stationOf: null, stationTo: stationEnd(of, g, p), via: viaOf(g, p.arcs, inc[0].refTrack, trackEnd(g, p)), truncated: p.truncated});
  }
  return out.sort((a, b) => a.length - b.length);
}

/** Edges of a hub's track plan: edges attached to the station or touching its widened footprint. */
export function arcsOfHub(g: Graph, station: string | string[], bbox: [number, number, number, number], marginM = 180): number[] {
  const lat0 = (bbox[1] + bbox[3]) / 2;
  const mx = marginM / mByDegLon(lat0), my = marginM / M_BY_DEG_LAT;
  const [w, s, e, n] = [bbox[0] - mx, bbox[1] - my, bbox[2] + mx, bbox[3] + my];
  const inside = (lon: number, lat: number) => lon >= w && lon <= e && lat >= s && lat <= n;
  const out: number[] = [];
  const members = new Set(Array.isArray(station) ? station : [station]);
  for (const a of g.arcs) {
    if (a.station != null && members.has(a.station)) {
      out.push(a.i);
      continue;
    }
    const t = a.trace;
    for (let k = 0; k < t.length; k += 2) {
      if (inside(t[k], t[k + 1])) {
        out.push(a.i);
        break;
      }
    }
  }
  return out;
}
