// Long profile of a line: abscissa along the line, IGN ground above, rail below, named stations,
// ± σ band, line style by method (solid = published or dimensioned, dashes = converted or interpolated,
// dots = typical value), diamonds on the vertices supported by a published fact.
// The rail is drawn vertex by vertex as the model gives it: nothing is smoothed or resampled; the ground is
// read from the terrain grid (IGN DEM) every 20 m.
import type {Data, MapObject} from './data';
import {atVertex, readable, M_BY_DEG_LAT, mByDegLon, groundA} from './data';
import type {Graph} from './graph';
import {CAPTION_METHOD, strokeOf} from './state';
import type {Stroke} from './state';
import {dataText, trn, trl, lang} from './i18n';

export interface PointProfile {
  /** abscissa along the route, m */
  s: number;
  lon: number;
  lat: number;
  z: number;
  zsol: number | null;
  sigma: number | null;
  method: string;
  /** anchor index (manifeste.ancrages): vertex supported by a published fact */
  anchor: number | null;
  object: MapObject | null;
  /** index of the vertex in the object (-1: graph node without an object) */
  k: number;
}

export interface Profile {
  line: string;
  points: PointProfile[];
  ground: {s: number; z: number | null}[];
  stations: {s: number; display_name: string}[];
  length: number;
}

const memo = new Map<string, Profile | null>();

/** Longest route of the line's rail graph (double Dijkstra sweep on the longest
 * component): one track from end to end; secondary branches are not followed. */
export function computeProfile(of: Data, g: Graph, line: string): Profile | null {
  if (memo.has(line)) return memo.get(line)!;
  const arcs = g.arcs.filter(a => (a.line ?? '').split(';').map(x => x.trim()).includes(line));
  if (!arcs.length) {
    memo.set(line, null);
    return null;
  }
  const adj = new Map<number, {arc: number; to: number; l: number}[]>();
  const lg = (a: (typeof arcs)[number]) => a.length > 0 ? a.length : 1;
  for (const a of arcs) {
    for (const [x, y] of [[a.u, a.v], [a.v, a.u]]) {
      let l = adj.get(x);
      if (!l) adj.set(x, (l = []));
      l.push({arc: a.i, to: y, l: lg(a)});
    }
  }
  // longest component
  const comp = new Map<number, number>();
  const lengths: number[] = [];
  for (const n0 of adj.keys()) {
    if (comp.has(n0)) continue;
    const k = lengths.length;
    let tot = 0;
    const stack = [n0];
    comp.set(n0, k);
    while (stack.length) {
      const x = stack.pop()!;
      for (const e of adj.get(x)!) {
        tot += e.l / 2;
        if (!comp.has(e.to)) {
          comp.set(e.to, k);
          stack.push(e.to);
        }
      }
    }
    lengths.push(tot);
  }
  const kMax = lengths.indexOf(Math.max(...lengths));
  const nodes = [...adj.keys()].filter(n => comp.get(n) === kMax);
  const dijkstra = (src: number) => {
    const dist = new Map<number, number>([[src, 0]]);
    const prec = new Map<number, {n: number; arc: number}>();
    const facts = new Set<number>();
    // tas binaire minimal
    const heap: [number, number][] = [[0, src]];
    const up = (i: number) => {
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (heap[p][0] <= heap[i][0]) break;
        [heap[p], heap[i]] = [heap[i], heap[p]];
        i = p;
      }
    };
    const down = (i: number) => {
      for (;;) {
        const a = 2 * i + 1, b = a + 1;
        let m = i;
        if (a < heap.length && heap[a][0] < heap[m][0]) m = a;
        if (b < heap.length && heap[b][0] < heap[m][0]) m = b;
        if (m === i) break;
        [heap[m], heap[i]] = [heap[i], heap[m]];
        i = m;
      }
    };
    while (heap.length) {
      const [dx, x] = heap[0];
      const der = heap.pop()!;
      if (heap.length) {
        heap[0] = der;
        down(0);
      }
      if (facts.has(x)) continue;
      facts.add(x);
      for (const e of adj.get(x)!) {
        const nd = dx + e.l;
        if (nd < (dist.get(e.to) ?? Infinity)) {
          dist.set(e.to, nd);
          prec.set(e.to, {n: x, arc: e.arc});
          heap.push([nd, e.to]);
          up(heap.length - 1);
        }
      }
    }
    return prec;
  };
  // ends: the two nodes furthest apart as the crow flies (double sweep); a longer distance in
  // the graph would go out on one track and back on the other, via the terminus turning loop
  const kx = mByDegLon(g.nodes[nodes[0]].lat);
  const farthest = (src: number) => {
    const p0 = g.nodes[src];
    let best = src, dmax = -1;
    for (const n of nodes) {
      const q = g.nodes[n];
      const dd = ((q.lon - p0.lon) * kx) ** 2 + ((q.lat - p0.lat) * M_BY_DEG_LAT) ** 2;
      if (dd > dmax) {
        dmax = dd;
        best = n;
      }
    }
    return best;
  };
  const a = farthest(farthest(nodes[0]));
  const b = farthest(a);
  const prec = dijkstra(a);
  // path from a to b
  const stages: {from: number; arc: number}[] = [];
  for (let n = b; n !== a; ) {
    const p = prec.get(n);
    if (!p) break;
    stages.push({from: p.n, arc: p.arc});
    n = p.n;
  }
  stages.reverse();
  // west or north first: stable reading direction from one line to another
  const start = g.nodes[a], end = g.nodes[b];
  const ofLon = (end.lon - start.lon) * Math.cos((start.lat * Math.PI) / 180), ofLat = end.lat - start.lat;
  const invert = Math.abs(ofLon) >= Math.abs(ofLat) ? ofLon < 0 : ofLat > 0;

  const points: PointProfile[] = [];
  let s = 0;
  const add = (lon: number, lat: number, z: number, o: MapObject | null, k: number) => {
    const der = points[points.length - 1];
    if (der) {
      const ds = Math.hypot((lon - der.lon) * mByDegLon(lat), (lat - der.lat) * M_BY_DEG_LAT);
      if (ds < 0.05) return; // vertex shared between two edges
      s += ds;
    }
    const me = o ? of.manifest.methods[atVertex(o.me, k) ?? o.m] ?? '' : '';
    const an = o ? atVertex(o.an ?? null, k) : null;
    points.push({
      s, lon, lat, z,
      zsol: o ? atVertex(o.zs, k) ?? o.zsolAvg : groundA(of, lon, lat),
      sigma: o ? atVertex(o.sg, k) ?? o.s : null,
      method: me,
      anchor: an != null && an >= 0 ? an : null,
      object: o,
      k: o ? k : -1
    });
  };
  for (const e of stages) {
    const arc = g.arcs[e.arc];
    const u = g.nodes[e.from];
    const o = arc.object;
    if (o) {
      const c = o.rings[0];
      const n = c.length / 3;
      const d0 = (c[0] - u.lon) ** 2 + (c[1] - u.lat) ** 2;
      const d1 = (c[(n - 1) * 3] - u.lon) ** 2 + (c[(n - 1) * 3 + 1] - u.lat) ** 2;
      for (let j = 0; j < n; j++) {
        const k = d1 < d0 ? n - 1 - j : j;
        add(c[k * 3], c[k * 3 + 1], c[k * 3 + 2], o, k);
      }
    } else {
      const v = g.nodes[arc.u === e.from ? arc.v : arc.u];
      for (const nd of [u, v]) if (nd.z != null) add(nd.lon, nd.lat, nd.z, null, 0);
    }
  }
  if (points.length < 2) {
    memo.set(line, null);
    return null;
  }
  const length = points[points.length - 1].s;
  if (invert) {
    points.reverse();
    for (const p of points) p.s = length - p.s;
  }
  // IGN ground every 20 m along the route (grid reading, without smoothing)
  const ground: {s: number; z: number | null}[] = [];
  for (let i = 0, target = 0; i < points.length - 1; i++) {
    const p = points[i], q = points[i + 1];
    while (target <= q.s) {
      const t = q.s > p.s ? (target - p.s) / (q.s - p.s) : 0;
      ground.push({s: target, z: groundA(of, p.lon + (q.lon - p.lon) * t, p.lat + (q.lat - p.lat) * t)});
      target += 20;
    }
  }
  // stations of the line projected onto the route (within 250 m)
  const stations: {s: number; display_name: string}[] = [];
  for (const st of of.stations) {
    if (!st.lines.includes(line)) continue;
    const kx = mByDegLon(st.lat);
    let best = {dist: Infinity, s: 0};
    for (let i = 0; i < points.length - 1; i++) {
      const p = points[i], q = points[i + 1];
      const ax = (p.lon - st.lon) * kx, ay = (p.lat - st.lat) * M_BY_DEG_LAT;
      const bx = (q.lon - st.lon) * kx, by = (q.lat - st.lat) * M_BY_DEG_LAT;
      const vx = bx - ax, vy = by - ay, l2 = vx * vx + vy * vy;
      const t = l2 > 0 ? Math.max(0, Math.min(1, -(ax * vx + ay * vy) / l2)) : 0;
      const dist = Math.hypot(ax + vx * t, ay + vy * t);
      if (dist < best.dist) best = {dist, s: p.s + (q.s - p.s) * t};
    }
    if (best.dist < 250) stations.push({s: best.s, display_name: st.display_name});
  }
  stations.sort((x, y) => x.s - y.s);
  const r: Profile = {line, points, ground, stations, length};
  memo.set(line, r);
  return r;
}

/** Point of the profile closest to abscissa s (binary search). */
export function pointA(p: Profile, s: number): PointProfile {
  let lo = 0, hi = p.points.length - 1;
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (p.points[m].s < s) lo = m;
    else hi = m;
  }
  return Math.abs(p.points[lo].s - s) <= Math.abs(p.points[hi].s - s) ? p.points[lo] : p.points[hi];
}

// ---------------------------------------------------------------- Paris streets above the rails

/** Mentions « sous la rue de Rivoli », « croise le boulevard de Sébastopol », « au-dessus du boulevard de Grenelle »,
 * computed by pipeline.export.street_profile (geometric inference, Paris only): per object, runs of vertices
 * [k0, k1, sentence index, ...]. Optional file: without it, the tooltip has no street name. */
export interface Streets {
  sentences: string[];
  objects: Record<string, number[]>;
}

export async function loadStreets(of: Data): Promise<Streets | null> {
  const f = of.manifest.street_profile?.file;
  if (!f) return null;
  try {
    const r = await fetch(`${import.meta.env.BASE_URL}data/${f}`);
    return r.ok ? ((await r.json()) as Streets) : null;
  } catch {
    return null;
  }
}

export function streetA(r: Streets | null, p: PointProfile): string | null {
  if (!r || !p.object || p.k < 0) return null;
  const v = r.objects[p.object.id];
  if (!v) return null;
  for (let i = 0; i + 2 < v.length; i += 3) if (p.k >= v[i] && p.k < v[i + 1]) return r.sentences[v[i + 2]] ?? null;
  return null;
}

// ---------------------------------------------------------------- panneau

const SVG = 'http://www.w3.org/2000/svg';
const svg = <K extends keyof SVGElementTagNameMap>(display_name: K, attrs: Record<string, string | number> = {}): SVGElementTagNameMap[K] => {
  const e = document.createElementNS(SVG, display_name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
};
const fr = (v: number, of = 1) => v.toLocaleString('fr-FR', {minimumFractionDigits: of, maximumFractionDigits: of});
const DASHES_SVG: Record<Stroke, string> = {full: '', dashes: '7 4', dotted: '1.5 3'};
const RANK_STROKE: Record<Stroke, number> = {full: 0, dashes: 1, dotted: 2};

export interface CallbacksProfile {
  /** point hovered in the profile (null: left the profile) */
  probe(p: PointProfile | null): void;
  /** click: centre the 3D view on this point */
  go(p: PointProfile): void;
  choose(line: string | null): void;
}

export class PanelProfile {
  private profile: Profile | null = null;
  private readonly choice: HTMLSelectElement;
  private readonly resume: HTMLElement;
  private readonly frame: HTMLElement;
  private readonly reading: HTMLElement;
  private readonly obs: ResizeObserver;
  private size = '';
  private cursor: SVGGElement | null = null;
  private scale: {x: (s: number) => number; y: (z: number) => number; sOf: (x: number) => number} | null = null;
  private streets: Streets | null = null;

  constructor(private readonly root: HTMLElement, private readonly of: Data, private readonly g: Graph, private readonly callbacks: CallbacksProfile) {
    root.replaceChildren();
    const head = document.createElement('header');
    const title = document.createElement('h2');
    title.textContent = trn('Long profile');
    this.choice = document.createElement('select');
    this.choice.setAttribute('aria-label', trn('Profile line'));
    for (const l of of.manifest.lines) {
      const o = document.createElement('option');
      o.value = l.id;
      o.textContent = l.id;
      this.choice.append(o);
    }
    this.choice.addEventListener('change', () => callbacks.choose(this.choice.value));
    this.resume = document.createElement('p');
    this.resume.className = 'note';
    const close = document.createElement('button');
    close.type = 'button';
    close.className = 'profil-fermer';
    close.textContent = '×';
    close.title = trn('Close the profile (P)');
    close.setAttribute('aria-label', trn('Close the long profile'));
    close.addEventListener('click', () => callbacks.choose(null));
    const legend = document.createElement('p');
    legend.className = 'profil-legende note';
    legend.innerHTML =
      trn('<span><svg viewBox="0 0 30 6" aria-hidden="true"><line x1="1" x2="29" y1="3" y2="3" class="l"/></svg>published or dimensioned</span>') +
      trn('<span><svg viewBox="0 0 30 6" aria-hidden="true"><line x1="1" x2="29" y1="3" y2="3" class="l" stroke-dasharray="7 4"/></svg>converted or interpolated</span>') +
      trn('<span><svg viewBox="0 0 30 6" aria-hidden="true"><line x1="1" x2="29" y1="3" y2="3" class="l" stroke-dasharray="1.5 3"/></svg>typical value (estimated)</span>') +
      trn('<span><i class="bande"></i>± σ</span><span><i class="losange"></i>published fact</span><span><i class="sol"></i>ground (IGN DEM)</span>');
    if (of.manifest.street_profile) {
      const r = document.createElement('span');
      r.className = 'profil-rues';
      r.textContent = trn('street name: inferred from the map, Paris only');
      r.title = trl`The name of the street above the rail (« sous la rue… », « croise… », « au-dessus du boulevard… ») is a ${dataText(of.manifest.street_profile.method)}. Nothing is shown when the rule is not certain (under buildings, outside Paris).`;
      legend.append(r);
      void loadStreets(of).then(x => (this.streets = x));
    }
    head.append(title, this.choice, this.resume, legend, close);
    this.frame = document.createElement('div');
    this.frame.className = 'profil-cadre';
    this.reading = document.createElement('div');
    this.reading.className = 'profil-lecture';
    this.reading.hidden = true;
    this.frame.append(this.reading);
    root.append(head, this.frame);
    this.frame.addEventListener('pointermove', e => this.hover(e));
    this.frame.addEventListener('pointerleave', () => this.hover(null));
    this.frame.addEventListener('click', e => {
      const p = this.pointUnder(e);
      if (p) callbacks.go(p);
    });
    this.obs = new ResizeObserver(() => {
      const t = `${this.frame.clientWidth}x${this.frame.clientHeight}`;
      if (t !== this.size && this.profile) this.draw();
    });
    this.obs.observe(this.frame);
  }

  /** Shows the profile of the line (null: closes it). */
  show(line: string | null) {
    this.root.hidden = !line;
    if (!line) {
      this.profile = null;
      return;
    }
    this.choice.value = line;
    this.reading.hidden = true;
    this.profile = computeProfile(this.of, this.g, line);
    this.draw();
  }

  private draw() {
    const p = this.profile;
    this.size = `${this.frame.clientWidth}x${this.frame.clientHeight}`;
    this.frame.querySelector('svg')?.remove();
    this.cursor = null;
    this.scale = null;
    if (!p) {
      this.resume.textContent = trn('No track graph for this line.');
      return;
    }
    const W = Math.max(300, this.frame.clientWidth), H = Math.max(120, this.frame.clientHeight);
    const mg = {g: 58, of: 14, h: 70, b: 22};
    let zb = Infinity, zh = -Infinity;
    for (const q of p.points) {
      zb = Math.min(zb, q.z - (q.sigma ?? 0));
      zh = Math.max(zh, q.z + (q.sigma ?? 0), q.zsol ?? -Infinity);
    }
    for (const q of p.ground) if (q.z != null) zh = Math.max(zh, q.z);
    const stepZ = zh - zb > 80 ? 20 : 10;
    zb = Math.floor((zb - 2) / stepZ) * stepZ;
    zh = Math.ceil((zh + 2) / stepZ) * stepZ;
    const x = (s: number) => mg.g + (s / p.length) * (W - mg.g - mg.of);
    const y = (z: number) => mg.h + ((zh - z) / (zh - zb)) * (H - mg.h - mg.b);
    const sOf = (px: number) => ((px - mg.g) / (W - mg.g - mg.of)) * p.length;
    this.scale = {x, y, sOf};
    const ex = ((H - mg.h - mg.b) / (zh - zb)) / ((W - mg.g - mg.of) / p.length);
    const col = readable(this.of.colorLine.get(p.line) ?? [190, 190, 190]);
    const cl = `rgb(${col.join(',')})`;
    const nPub = p.points.filter(q => strokeOf(q.method) === 'full').length;
    const nType = p.points.filter(q => strokeOf(q.method) === 'dotted').length;
    this.resume.textContent = trl`${fr(p.length / 1000)} km · ${p.stations.length} stations · ${p.points.length} vertices: ${nPub} published or dimensioned, ${nType} as typical value · heights ×${fr(ex, 0)} · hover to read, click to centre the 3D view`;
    this.resume.title = trn('One track from end to end, between the two points of the line furthest apart; the other branches are not followed. The rail is drawn vertex by vertex, without smoothing; the ground is read from the IGN DEM every 20 m.');

    const s = svg('svg', {width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': trl`Long profile of line ${p.line}`});
    // earth: below the IGN ground
    let earth = '';
    let open = false;
    const closeEarth = (sEnd: number) => {
      if (open) earth += `L${x(sEnd).toFixed(1)},${H - mg.b}Z`;
      open = false;
    };
    let lastS = 0;
    for (const q of p.ground) {
      if (q.z == null) {
        closeEarth(lastS);
        continue;
      }
      if (!open) {
        earth += `M${x(q.s).toFixed(1)},${H - mg.b}L${x(q.s).toFixed(1)},${y(q.z).toFixed(1)}`;
        open = true;
      } else earth += `L${x(q.s).toFixed(1)},${y(q.z).toFixed(1)}`;
      lastS = q.s;
    }
    closeEarth(lastS);
    s.append(svg('path', {d: earth, class: 'terre'}));
    // graduations
    const axes = svg('g', {class: 'axes'});
    for (let z = zb; z <= zh + 1e-6; z += stepZ) {
      axes.append(svg('line', {x1: mg.g, x2: W - mg.of, y1: y(z), y2: y(z)}));
      const t = svg('text', {x: mg.g - 6, y: y(z) + 4, 'text-anchor': 'end'});
      t.textContent = `${z} m`;
      axes.append(t);
    }
    const tNgf = svg('text', {x: 4, y: mg.h - 8});
    tNgf.textContent = 'm NGF';
    axes.append(tNgf);
    const stepKm = p.length > 40000 ? 10000 : p.length > 15000 ? 5000 : p.length > 6000 ? 2000 : 1000;
    for (let k = 0; k <= p.length; k += stepKm) {
      const t = svg('text', {x: x(k), y: H - 6, 'text-anchor': 'middle'});
      t.textContent = `${k / 1000} km`;
      axes.append(t);
    }
    s.append(axes);
    // ground line
    let ofGround = '';
    let lev = true;
    for (const q of p.ground) {
      if (q.z == null) {
        lev = true;
        continue;
      }
      ofGround += `${lev ? 'M' : 'L'}${x(q.s).toFixed(1)},${y(q.z).toFixed(1)}`;
      lev = false;
    }
    s.append(svg('path', {d: ofGround, class: 'sol'}));
    // stations: line from the ground to the rail, slanted name above
    const gSt = svg('g', {class: 'stations'});
    let xLast = -Infinity;
    for (const st of p.stations) {
      const q = pointA(p, st.s);
      const ground = p.ground[Math.min(p.ground.length - 1, Math.round(st.s / 20))]?.z ?? q.zsol;
      const xx = x(st.s);
      gSt.append(svg('line', {x1: xx, x2: xx, y1: y(ground ?? q.z), y2: y(q.z)}));
      if (xx - xLast < 13) continue; // names too close together: the line stays, the name is omitted
      xLast = xx;
      const t = svg('text', {x: xx, y: mg.h - 6, transform: `rotate(-35 ${xx} ${mg.h - 6})`});
      t.textContent = st.display_name.length > 22 ? `${st.display_name.slice(0, 21)}…` : st.display_name;
      const title = svg('title');
      title.textContent = st.display_name;
      t.append(title);
      gSt.append(t);
    }
    s.append(gSt);
    // bande ± σ
    let band = '';
    let seg: PointProfile[] = [];
    const clear = () => {
      if (seg.length > 1) {
        band += `M${seg.map(q => `${x(q.s).toFixed(1)},${y(q.z + q.sigma!).toFixed(1)}`).join('L')}`;
        band += `L${[...seg].reverse().map(q => `${x(q.s).toFixed(1)},${y(q.z - q.sigma!).toFixed(1)}`).join('L')}Z`;
      }
      seg = [];
    };
    for (const q of p.points) {
      if (q.sigma == null) clear();
      else seg.push(q);
    }
    clear();
    s.append(svg('path', {d: band, class: 'bande', fill: cl}));
    // rail: one section per run of segments of the same style; a segment takes the least reliable style of its two ends
    const gRail = svg('g', {class: 'rail', stroke: cl});
    let current: Stroke | null = null, ofRail = '';
    const push = () => {
      if (ofRail && current) gRail.append(svg('path', {d: ofRail, 'stroke-dasharray': DASHES_SVG[current]}));
      ofRail = '';
    };
    for (let i = 0; i < p.points.length - 1; i++) {
      const a = p.points[i], b = p.points[i + 1];
      const ta = strokeOf(a.method), tb = strokeOf(b.method);
      const t = RANK_STROKE[ta] >= RANK_STROKE[tb] ? ta : tb;
      if (t !== current) {
        push();
        current = t;
        ofRail = `M${x(a.s).toFixed(1)},${y(a.z).toFixed(1)}`;
      }
      ofRail += `L${x(b.s).toFixed(1)},${y(b.z).toFixed(1)}`;
    }
    push();
    s.append(gRail);
    // published facts
    const gAn = svg('g', {class: 'ancrages'});
    for (const q of p.points) {
      if (q.anchor == null) continue;
      const xx = x(q.s), yy = y(q.z);
      gAn.append(svg('path', {d: `M${xx},${yy - 5}L${xx + 4},${yy}L${xx},${yy + 5}L${xx - 4},${yy}Z`}));
    }
    s.append(gAn);
    this.cursor = svg('g', {class: 'curseur', visibility: 'hidden'});
    this.cursor.append(svg('line', {y1: mg.h - 4, y2: H - mg.b}), svg('circle', {r: 4.5, class: 'pt-rail'}), svg('circle', {r: 4, class: 'pt-sol'}));
    s.append(this.cursor);
    this.frame.prepend(s);
  }

  private pointUnder(e: MouseEvent): PointProfile | null {
    if (!this.profile || !this.scale) return null;
    const r = this.frame.getBoundingClientRect();
    const sx = this.scale.sOf(e.clientX - r.left);
    if (sx < -50 || sx > this.profile.length + 50) return null;
    return pointA(this.profile, Math.max(0, Math.min(this.profile.length, sx)));
  }

  private hover(e: PointerEvent | null) {
    const q = e ? this.pointUnder(e) : null;
    const c = this.cursor, ech = this.scale, p = this.profile;
    if (!q || !c || !ech || !p) {
      c?.setAttribute('visibility', 'hidden');
      this.reading.hidden = true;
      this.callbacks.probe(null);
      return;
    }
    const xx = ech.x(q.s);
    c.setAttribute('visibility', 'visible');
    c.querySelector('line')!.setAttribute('x1', String(xx));
    c.querySelector('line')!.setAttribute('x2', String(xx));
    const pr = c.querySelector('.pt-rail')!, ps = c.querySelector('.pt-sol')!;
    pr.setAttribute('cx', String(xx));
    pr.setAttribute('cy', String(ech.y(q.z)));
    ps.setAttribute('visibility', q.zsol != null ? 'visible' : 'hidden');
    if (q.zsol != null) {
      ps.setAttribute('cx', String(xx));
      ps.setAttribute('cy', String(ech.y(q.zsol)));
    }
    // nearest station
    let st: {s: number; display_name: string} | null = null;
    for (const x of p.stations) if (!st || Math.abs(x.s - q.s) < Math.abs(st.s - q.s)) st = x;
    const stroke = strokeOf(q.method);
    const estimated = stroke !== 'full';
    const depth = q.zsol != null ? q.zsol - q.z : null;
    const an = q.anchor != null ? this.of.manifest.anchors?.[q.anchor] : undefined;
    this.reading.replaceChildren();
    const l = (cls: string, t: string) => {
      const el = document.createElement('div');
      el.className = cls;
      el.textContent = t;
      this.reading.append(el);
    };
    l('gros', depth != null ? trl`${estimated ? '≈ ' : ''}${fr(Math.abs(depth))} m ${depth >= 0 ? trn('below the ground') : trn('above the ground')}` : trn('unknown depth (no ground)'));
    l('', `rail ${fr(q.z, 1)} m NGF${q.sigma != null ? ` ± ${fr(q.sigma, 1)} m` : ''}${q.zsol != null ? trl` · ground ${fr(q.zsol, 1)} m` : ''}`);
    l('', trl`${CAPTION_METHOD[q.method] ?? (q.method || trn('method not given'))}`);
    if (an) l('', trl`supported by a published fact [${an.facts.map(f => f.id).join(', ')}]`);
    const street = streetA(this.streets, q);
    l('note', `km ${fr(q.s / 1000, 2)}${street ? ` · ${street}` : ''}${st && Math.abs(st.s - q.s) < 400 ? (lang === 'fr' ? ` · près ${/^[AÀÂEÉÈÊIÎOÔUY]/i.test(st.display_name) ? 'd’' : 'de '}${st.display_name}` : ` · near ${st.display_name}`) : ''}`);
    this.reading.hidden = false;
    const larg = this.reading.offsetWidth;
    this.reading.style.left = `${Math.min(this.frame.clientWidth - larg - 6, xx + 12)}px`;
    this.callbacks.probe(q);
  }
}
