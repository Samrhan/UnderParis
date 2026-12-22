// Track plan of a hub: SVG diagram drawn from the rail graph, synchronized with the 3D view.
import type {Data, Station} from './data';
import {readable, M_BY_DEG_LAT, memberOf, mByDegLon, textOn} from './data';
import type {State} from './state';
import {colorItinerary, strokeOf} from './state';
import type {Arc, Graph, Node} from './graph';
import {arcsOfHub} from './graph';
import {cardAnchored} from './layout';
import {trn, trl} from './i18n';

const SVG = 'http://www.w3.org/2000/svg';
/** margin around the hub footprint, in metres */
const MARGIN_M = 60;

/** Clips a path (alternating lon, lat) by a rectangle; returns the inner pieces (Liang-Barsky). */
function cut(trace: number[], w: number, s: number, e: number, n: number): number[][] {
  const pieces: number[][] = [];
  let current: number[] = [];
  for (let k = 0; k + 3 < trace.length; k += 2) {
    const x0 = trace[k], y0 = trace[k + 1], dx = trace[k + 2] - x0, dy = trace[k + 3] - y0;
    let t0 = 0, t1 = 1, inside = true;
    for (const [p, q] of [[-dx, x0 - w], [dx, e - x0], [-dy, y0 - s], [dy, n - y0]]) {
      if (p === 0) {
        if (q < 0) inside = false;
      } else {
        const r = q / p;
        if (p < 0) {
          if (r > t1) inside = false;
          else if (r > t0) t0 = r;
        } else {
          if (r < t0) inside = false;
          else if (r < t1) t1 = r;
        }
      }
      if (!inside) break;
    }
    if (!inside) {
      if (current.length) pieces.push(current);
      current = [];
      continue;
    }
    if (!current.length || t0 > 0) {
      if (current.length) pieces.push(current);
      current = [x0 + t0 * dx, y0 + t0 * dy];
    }
    current.push(x0 + t1 * dx, y0 + t1 * dy);
    if (t1 < 1) {
      pieces.push(current);
      current = [];
    }
  }
  if (current.length) pieces.push(current);
  return pieces.filter(m => m.length >= 4);
}
const svg = <K extends keyof SVGElementTagNameMap>(display_name: K, attrs: Record<string, string | number> = {}): SVGElementTagNameMap[K] => {
  const e = document.createElementNS(SVG, display_name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
};

export interface CallbacksSchema {
  hover(id: string | null): void;
  selection(id: string | null): void;
  switch(node: number | null): void;
  itinerary(i: number | null): void;
}

export class SchemaTracks {
  private root: HTMLElement;
  private header: HTMLElement;
  private frame: HTMLElement;
  private list: HTMLElement;
  private drawing: SVGSVGElement | null = null;
  private view: SVGGElement | null = null;
  private byObject = new Map<string, SVGElement[]>();
  private byArc = new Map<number, SVGElement>();
  private byNode = new Map<number, SVGElement>();
  /** screen path of each drawn edge (to highlight the routes) */
  private partsArc = new Map<number, string>();
  private gIti: SVGGElement | null = null;
  private transfo = {x: 0, y: 0, k: 1};
  /** edges drawn for the current hub */
  arcs: number[] = [];

  constructor(root: HTMLElement, private of: Data, private g: Graph, private callbacks: CallbacksSchema) {
    this.root = root;
    this.header = document.createElement('header');
    this.frame = document.createElement('div');
    this.frame.className = 'schema-cadre';
    this.list = document.createElement('div');
    this.list.className = 'schema-itineraires';
    root.append(this.header, this.frame, this.list);
  }

  /** Rebuilds the diagram for a hub. */
  show(station: Station | null, state: State): void {
    this.byObject.clear();
    this.byArc.clear();
    this.byNode.clear();
    this.partsArc.clear();
    this.gIti = null;
    this.frame.replaceChildren();
    this.drawing = null;
    this.transfo = {x: 0, y: 0, k: 1};
    const g = this.g;
    if (!station) {
      this.arcs = [];
      this.header.replaceChildren(title(trn('Track plan')), note(trn('No station in the exported data.')));
      this.majList(state);
      return;
    }
    const methods = this.of.manifest.methods;
    // diagram window: widened hub footprint; only the lines that serve the hub are drawn
    const kx = mByDegLon(station.lat);
    const [fw, fs, fe, fn] = [station.bbox[0] - MARGIN_M / kx, station.bbox[1] - MARGIN_M / M_BY_DEG_LAT, station.bbox[2] + MARGIN_M / kx, station.bbox[3] + MARGIN_M / M_BY_DEG_LAT];
    const inWindow = (lon: number, lat: number) => lon >= fw && lon <= fe && lat >= fs && lat <= fn;
    const linesHub = new Set(station.lines);
    const pieces = new Map<number, number[][]>();
    this.arcs = arcsOfHub(g, station.members ?? station.id, station.bbox, MARGIN_M).filter(i => {
      const a = g.arcs[i];
      const layer = a.object?.layer ?? ((a.line ?? '').startsWith('RER') ? 'rer' : 'metro');
      if (!state.layers[layer]) return false;
      const lines = (a.line ?? '').split(';').map(x => x.trim()).filter(Boolean);
      if (lines.length && lines.every(l => state.hiddenLines.has(l))) return false;
      if (!memberOf(station, a.station) && lines.length && linesHub.size && !lines.some(l => linesHub.has(l))) return false;
      const m = cut(a.trace, fw, fs, fe, fn);
      if (!m.length) return false;
      pieces.set(i, m);
      return true;
    });
    const arcs = this.arcs.map(i => g.arcs[i]);
    const nodes = new Set<number>();
    for (const a of arcs) {
      for (const i of [a.u, a.v]) if (inWindow(g.nodes[i].lon, g.nodes[i].lat)) nodes.add(i);
    }
    const nAig = [...nodes].filter(i => g.nodes[i].type === 'switch').length;

    if (!arcs.length) {
      this.header.replaceChildren(title(trl`Track plan — ${station.display_name}`), note(trn("No track of the rail graph within this hub's footprint (or layers and lines hidden).")));
      this.majList(state);
      return;
    }

    // local frame in metres, rotated to lay the main axis of the tracks horizontally
    const local = (lon: number, lat: number): [number, number] => [(lon - station.lon) * kx, (lat - station.lat) * M_BY_DEG_LAT];
    let sxx = 0, syy = 0, sxy = 0, mx = 0, my = 0, n = 0;
    const pts: [number, number][] = [];
    for (const m of pieces.values()) for (const t of m) for (let k = 0; k < t.length; k += 2) pts.push(local(t[k], t[k + 1]));
    for (const p of pts) {
      mx += p[0];
      my += p[1];
      n++;
    }
    mx /= n;
    my /= n;
    for (const p of pts) {
      sxx += (p[0] - mx) ** 2;
      syy += (p[1] - my) ** 2;
      sxy += (p[0] - mx) * (p[1] - my);
    }
    const theta = 0.5 * Math.atan2(2 * sxy, sxx - syy);
    const cos = Math.cos(theta), sin = Math.sin(theta);
    const rotates = (lon: number, lat: number): [number, number] => {
      const [x, y] = local(lon, lat);
      return [(x - mx) * cos + (y - my) * sin, -(x - mx) * sin + (y - my) * cos];
    };
    let umin = Infinity, umax = -Infinity, vmin = Infinity, vmax = -Infinity;
    for (const p of pts) {
      const u = (p[0] - mx) * cos + (p[1] - my) * sin, v = -(p[0] - mx) * sin + (p[1] - my) * cos;
      umin = Math.min(umin, u); umax = Math.max(umax, u);
      vmin = Math.min(vmin, v); vmax = Math.max(vmax, v);
    }
    const L = Math.max(this.frame.clientWidth, 320), H = Math.max(this.frame.clientHeight, 240), margin = 34;
    const of = Math.max(umax - umin, 1), dv = Math.max(vmax - vmin, 1);
    let ex = (L - 2 * margin) / of;
    // exaggerated transverse spacing (at most ×8) to separate parallel tracks
    let stretched = Math.min(8, Math.max(1, (H - 2 * margin) / dv / ex));
    if (ex * stretched * dv > H - 2 * margin) {
      ex = (H - 2 * margin) / dv / stretched;
    }
    const ey = ex * stretched;
    const ox = (L - of * ex) / 2, oy = (H - dv * ey) / 2;
    const screen = (lon: number, lat: number): [number, number] => {
      const [u, v] = rotates(lon, lat);
      return [ox + (u - umin) * ex, oy + (vmax - v) * ey];
    };

    const drawing = svg('svg', {viewBox: `0 0 ${L} ${H}`, width: '100%', height: '100%', role: 'img', 'aria-label': trl`Track plan of ${station.display_name}`});
    const view = svg('g');
    drawing.append(view);
    this.drawing = drawing;
    this.view = view;

    // platforms of the hub, in the background
    const gPlatforms = svg('g', {class: 'quais'});
    for (const o of this.of.objects) {
      if (o.t !== 'platform' || !memberOf(station, o.st) || !state.layers[o.layer]) continue;
      const a = o.rings[0];
      const p: string[] = [];
      for (let k = 0; k < a.length; k += 3) p.push(screen(a[k], a[k + 1]).map(x => x.toFixed(1)).join(','));
      const el = o.g === 'P' ? svg('polygon', {points: p.join(' ')}) : svg('polyline', {points: p.join(' '), class: 'quai-ligne'});
      if (o.sup) el.classList.add('suppose');
      const t = svg('title');
      t.textContent = o.sup
        ? trl`Assumed platform${o.li ? ' · ' + o.li : ''} — typical platform, assumed position and layout`
        : trl`Platform${o.rv ? trn(' track ') + o.rv : ''}${o.li ? ' · ' + o.li : ''}`;
      el.append(t);
      gPlatforms.append(el);
    }
    view.append(gPlatforms);

    const gArcs = svg('g', {class: 'arcs'}), gTargets = svg('g', {class: 'cibles'}), gNodes = svg('g', {class: 'noeuds'}), gTexts = svg('g', {class: 'textes'});
    const labels = new Map<string, {arc: Arc; x: number; y: number}>();
    for (const a of arcs) {
      const parts = pieces.get(a.i)!.map(t => {
        const q: [number, number][] = [];
        for (let k = 0; k < t.length; k += 2) q.push(screen(t[k], t[k + 1]));
        return q;
      });
      const points = parts.map(q => 'M' + q.map(r => r[0].toFixed(1) + ',' + r[1].toFixed(1)).join('L')).join('');
      const p = parts.reduce((a2, b2) => (b2.length > a2.length ? b2 : a2));
      const line = (a.line ?? '').split(';')[0].trim();
      const c = readable(this.of.colorLine.get(line) ?? [154, 160, 166], 0.22);
      const stroke = strokeOf(a.object ? methods[a.object.m] : undefined);
      const el = svg('path', {d: points, class: `arc ${stroke}${a.assumed ? ' suppose' : ''}`, stroke: `rgb(${c[0]},${c[1]},${c[2]})`});
      gArcs.append(el);
      const target = svg('path', {d: points, class: 'cible'});
      const id = a.object?.id ?? a.id;
      const t = svg('title');
      t.textContent = [line || 'track', a.refTrack ? trl`track ${a.refTrack}` : null, a.type === 'crossover' ? 'crossover' : null, a.assumed ? trn('assumed') : null, `${Math.round(a.length)} m`].filter(Boolean).join(' · ');
      target.append(t);
      target.addEventListener('pointerenter', () => this.callbacks.hover(id));
      target.addEventListener('pointerleave', () => this.callbacks.hover(null));
      target.addEventListener('click', () => this.callbacks.selection(id));
      gTargets.append(target);
      this.byArc.set(a.i, el);
      this.partsArc.set(a.i, points);
      const l = this.byObject.get(id);
      if (l) l.push(el);
      else this.byObject.set(id, [el]);
      if (a.refTrack) {
        const key = `${a.refTrack}|${line}`;
        const prec = labels.get(key);
        if (!prec || prec.arc.length < a.length) {
          const m = p[Math.floor(p.length / 2)];
          labels.set(key, {arc: a, x: m[0], y: m[1]});
        }
      }
    }
    for (const i of nodes) {
      const nd = g.nodes[i];
      if (nd.type === 'junction') continue;
      const [x, y] = screen(nd.lon, nd.lat);
      const el = this.markNode(nd, x, y);
      if (el) {
        gNodes.append(el);
        this.byNode.set(i, el);
      }
    }
    // labels without overlap: boxes occupied by the node markers, then by each placed label
    const occupied: {x0: number; y0: number; x1: number; y1: number}[] = [];
    for (const i of nodes) {
      const nd = g.nodes[i];
      if (nd.type === 'junction') continue;
      const [x, y] = screen(nd.lon, nd.lat);
      occupied.push({x0: x - 6, y0: y - 6, x1: x + 6, y1: y + 6});
    }
    const free = (b: {x0: number; y0: number; x1: number; y1: number}) =>
      b.x0 >= 2 && b.x1 <= L - 2 && b.y0 >= 2 && b.y1 <= H - 2 && !occupied.some(q => b.x0 < q.x1 && b.x1 > q.x0 && b.y0 < q.y1 && b.y1 > q.y0);
    const set = (x: number, y: number, l: number, ht: number): [number, number] | null => {
      // candidates: above, below, then further and further along the axis
      for (const dx of [0, -16, 16, -32, 32, -52, 52, -76, 76]) {
        for (const dy of [-9, 9, -18, 18]) {
          const b = {x0: x + dx - l / 2, y0: y + dy - ht / 2, x1: x + dx + l / 2, y1: y + dy + ht / 2};
          if (free(b)) {
            occupied.push(b);
            return [x + dx, y + dy];
          }
        }
      }
      return null;
    };
    // line names: one badge per line, at the first third of its longest path
    const byLine = new Map<string, {p: [number, number][]; lg: number}>();
    for (const a of arcs) {
      const line = (a.line ?? '').split(';')[0].trim();
      if (!line) continue;
      const parts = pieces.get(a.i)!;
      const t = parts.reduce((x, y) => (y.length > x.length ? y : x));
      const q: [number, number][] = [];
      for (let k = 0; k < t.length; k += 2) q.push(screen(t[k], t[k + 1]));
      const lg = q.reduce((s2, r, k) => (k ? s2 + Math.hypot(r[0] - q[k - 1][0], r[1] - q[k - 1][1]) : 0), 0);
      const prec = byLine.get(line);
      if (!prec || prec.lg < lg) byLine.set(line, {p: q, lg});
    }
    const gLines = svg('g', {class: 'noms-lignes'});
    for (const [line, {p}] of byLine) {
      const m = p[Math.floor(p.length / 4)];
      const caption = line.replace(/^RER /, 'RER ');
      const l = 9 + caption.length * 7.4, ht = 17;
      const or = set(m[0], m[1] - 6, l, ht);
      if (!or) continue;
      const c = this.of.colorLine.get(line) ?? [154, 160, 166];
      const gp = svg('g', {class: 'pastille-ligne', transform: `translate(${or[0].toFixed(1)},${or[1].toFixed(1)})`});
      gp.append(svg('rect', {x: (-l / 2).toFixed(1), y: -ht / 2, width: l.toFixed(1), height: ht, rx: line.startsWith('RER') ? 3 : 8, fill: `rgb(${c.join(',')})`}));
      const t = svg('text', {x: 0, y: 4.5, fill: `rgb(${textOn(c).join(',')})`});
      t.textContent = caption;
      gp.append(t);
      gLines.append(gp);
    }
    // track names (1A, 1B, 3, Z…): the free position closest to the middle of the longest section
    for (const {arc, x, y} of [...labels.values()].sort((a, b) => a.y - b.y || a.x - b.x)) {
      const txt = arc.refTrack!;
      const or = set(x, y, 8 + txt.length * 7.5, 14);
      if (!or) continue;
      const t = svg('text', {x: or[0].toFixed(1), y: (or[1] + 4).toFixed(1), class: 'voie'});
      t.textContent = txt;
      gTexts.append(t);
    }
    gTexts.append(gLines);
    this.gIti = svg('g', {class: 'itineraires'});
    view.append(gArcs, this.gIti, gTargets, gNodes, gTexts);
    // north arrow: the diagram is rotated (main axis of the tracks horizontal) and stretched crosswise
    const nx = Math.sin(theta) * ex, ny = -Math.cos(theta) * ey;
    const nl = Math.hypot(nx, ny) || 1;
    const fx = (nx / nl) * 15, fy = (ny / nl) * 15;
    const north = svg('g', {class: 'nord', transform: `translate(${L - 30},${30})`});
    north.append(
      svg('circle', {r: 21}),
      svg('path', {d: `M${(-fx).toFixed(1)},${(-fy).toFixed(1)}L${fx.toFixed(1)},${fy.toFixed(1)}`, class: 'fleche-tige'}),
      svg('path', {d: `M${fx.toFixed(1)},${fy.toFixed(1)}L${(fx * 0.45 - fy * 0.35).toFixed(1)},${(fy * 0.45 + fx * 0.35).toFixed(1)}L${(fx * 0.45 + fy * 0.35).toFixed(1)},${(fy * 0.45 - fx * 0.35).toFixed(1)}Z`, class: 'fleche-pointe'})
    );
    const tn = svg('text', {x: (fx * 1.5).toFixed(1), y: (fy * 1.5 + 4).toFixed(1)});
    tn.textContent = 'N';
    const tt = svg('title');
    tt.textContent = trl`North. The plan is rotated by ${Math.round((theta * 180) / Math.PI)}° and stretched ×${stretched.toFixed(1)} across the tracks: the angles are distorted.`;
    north.append(tn, tt);
    drawing.append(north);
    this.frame.append(drawing, legendSchema());
    this.plugNavigation(drawing, L, H);

    const lines = [...new Set(arcs.flatMap(a => (a.line ?? '').split(';').map(x => x.trim()).filter(Boolean)))];
    const bullets = document.createElement('div');
    bullets.className = 'puces';
    for (const l of lines) {
      const c = this.of.colorLine.get(l) ?? [154, 160, 166];
      const s = document.createElement('span');
      s.className = 'puce';
      s.style.setProperty('--c', `rgb(${c[0]},${c[1]},${c[2]})`);
      s.textContent = l;
      bullets.append(s);
    }
    this.header.replaceChildren(
      title(trl`Track plan — ${station.display_name}`),
      note(trl`${arcs.length} edges · ${nAig} turnout${nAig > 1 ? 's' : ''} · transverse spacing ×${stretched.toFixed(1)} · click a switch (white dot) for its routes`),
      bullets
    );
    this.majState(state);
    this.majList(state);
  }

  private markNode(nd: Node, x: number, y: number): SVGElement | null {
    const t = svg('title');
    if (nd.type === 'switch') {
      const c = svg('circle', {cx: x.toFixed(1), cy: y.toFixed(1), r: 5, class: 'aiguillage', tabindex: 0, role: 'button', 'aria-label': trl`Switch ${nd.id}: see the routes`});
      t.textContent = trl`Switch${nd.line ? ' · ' + nd.line : ''}${nd.assumed ? trn(' · assumed') : ''} — click to see the routes`;
      c.append(t);
      const activate = () => this.callbacks.switch(nd.i);
      c.addEventListener('click', activate);
      c.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          activate();
        }
      });
      return c;
    }
    if (nd.type === 'buffer_stop') {
      const r = svg('rect', {x: (x - 3.5).toFixed(1), y: (y - 3.5).toFixed(1), width: 7, height: 7, class: 'heurtoir'});
      t.textContent = trn('Buffer stop');
      r.append(t);
      return r;
    }
    if (nd.type === 'point_stop') {
      const c = svg('circle', {cx: x.toFixed(1), cy: y.toFixed(1), r: 3, class: 'point-arret'});
      t.textContent = trl`Stopping point${nd.station ? ' · ' + (this.of.stationById.get(nd.station)?.display_name ?? nd.station) : ''}`;
      c.append(t);
      return c;
    }
    if (nd.type === 'traverse') {
      const p = svg('path', {d: `M${x - 3},${y - 3}L${x + 3},${y + 3}M${x - 3},${y + 3}L${x + 3},${y - 3}`, class: 'traversee'});
      t.textContent = trn('Crossing');
      p.append(t);
      return p;
    }
    return null;
  }

  private plugNavigation(drawing: SVGSVGElement, L: number, H: number) {
    const apply = () => {
      const {x, y, k} = this.transfo;
      this.view?.setAttribute('transform', `translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${k.toFixed(3)})`);
      drawing.style.setProperty('--k', String(k));
    };
    const toView = (e: MouseEvent): [number, number] => {
      const r = drawing.getBoundingClientRect();
      return [((e.clientX - r.left) / r.width) * L, ((e.clientY - r.top) / r.height) * H];
    };
    drawing.addEventListener('wheel', e => {
      e.preventDefault();
      const [px, py] = toView(e);
      const f = Math.exp(-e.deltaY * 0.0015);
      const k = Math.min(12, Math.max(0.6, this.transfo.k * f));
      const r = k / this.transfo.k;
      this.transfo = {x: px - (px - this.transfo.x) * r, y: py - (py - this.transfo.y) * r, k};
      apply();
    }, {passive: false});
    let taken: {x: number; y: number; tx: number; ty: number} | null = null;
    drawing.addEventListener('pointerdown', e => {
      if ((e.target as Element).closest('.aiguillage')) return;
      const [x, y] = toView(e);
      taken = {x, y, tx: this.transfo.x, ty: this.transfo.y};
    });
    drawing.addEventListener('pointermove', e => {
      if (!taken || !(e.buttons & 1)) return;
      const [x, y] = toView(e);
      this.transfo.x = taken.tx + x - taken.x;
      this.transfo.y = taken.ty + y - taken.y;
      apply();
    });
    const release = () => (taken = null);
    drawing.addEventListener('pointerup', release);
    drawing.addEventListener('pointerleave', release);
    drawing.addEventListener('dblclick', () => {
      this.transfo = {x: 0, y: 0, k: 1};
      apply();
    });
  }

  /** Updates the highlights shared with the 3D view (hover, selection, routes). */
  majState(state: State): void {
    if (this.drawing) {
      for (const el of this.drawing.querySelectorAll('.survol,.selection,.iti,.iti-actif,.actif')) el.classList.remove('survol', 'selection', 'iti', 'iti-actif', 'actif');
      if (state.hover) for (const el of this.byObject.get(state.hover) ?? []) el.classList.add('survol');
      if (state.selection) for (const el of this.byObject.get(state.selection) ?? []) el.classList.add('selection');
      this.drawing.classList.toggle('avec-itineraires', state.itineraries.length > 0);
      this.drawItineraries(state);
      if (state.switch != null) this.byNode.get(state.switch)?.classList.add('actif');
    }
  }

  /** Rebuilds the list of routes (to call when the chosen switch changes). */
  majList(state: State): void {
    const l = this.list;
    l.replaceChildren();
    if (state.switch == null) {
      l.append(note(cardAnchored() ? trn('Tap a switch (white dot) to see its routes.') : trn("Click a switch (white dot) to list the routes that pass through it up to the next stopping points or buffer stops. Wheel: zoom; drag: pan; double-click: reframe.")));
      return;
    }
    const nd = this.g.nodes[state.switch];
    const t = document.createElement('div');
    t.className = 'iti-titre';
    const lib = document.createElement('strong');
    lib.textContent = trl`Switch ${(nd.line ?? '').replace(/;/g, ' / ')} — ${state.itineraries.length} route${state.itineraries.length > 1 ? 's' : ''} (hover to isolate)`;
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.textContent = trn('Clear');
    clear.addEventListener('click', () => this.callbacks.switch(null));
    t.append(lib, clear);
    l.append(t);
    if (!state.itineraries.length) {
      l.append(note(trn('No route found: the graph does not continue on either side of this switch.')));
      return;
    }
    const ol = document.createElement('ol');
    state.itineraries.forEach((it, k) => {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.className = state.activeItinerary === k ? 'actif' : '';
      const c = colorItinerary(k);
      b.style.setProperty('--c', `rgb(${c.join(',')})`);
      // end: station and track when they are known (otherwise the type of end: buffer stop, exploration limit…)
      const tip = (st: string | null, v: string | null, fallback: string) => [st, v ? trl`track ${v}` : null].filter(Boolean).join(', ') || fallback.split(' · ')[0];
      const head = document.createElement('span');
      head.className = 'iti-tete';
      const num = document.createElement('span');
      num.className = 'iti-num';
      num.textContent = String(k + 1);
      head.append(num, `${tip(it.stationOf, it.trackOf, it.from)} → ${tip(it.stationTo, it.trackTo, it.to)}`);
      const lg = document.createElement('span');
      lg.className = 'iti-longueur';
      lg.textContent = `${Math.round(it.length).toLocaleString('fr-FR')} m`;
      const detail = document.createElement('span');
      detail.className = 'iti-detail';
      detail.textContent = [it.line?.replace(/;/g, ' / '), it.via.length ? trl`via track${it.via.length > 1 ? 's' : ''} ${it.via.join(', ')}` : trn('no other named track'), `${it.arcs.length} arcs`, it.truncated ? trn('limited exploration') : null].filter(Boolean).join(' · ');
      b.append(head, lg, detail);
      b.title = `${it.from} → ${it.to}`;
      b.addEventListener('pointerenter', () => this.callbacks.itinerary(k));
      b.addEventListener('pointerleave', () => this.callbacks.itinerary(null));
      b.addEventListener('focus', () => this.callbacks.itinerary(k));
      b.addEventListener('blur', () => this.callbacks.itinerary(null));
      li.append(b);
      ol.append(li);
    });
    l.append(ol);
  }

  /** Only updates the active state of the route buttons (without rebuilding the hovered list). */
  activeMaj(state: State): void {
    this.list.querySelectorAll('ol button').forEach((b, k) => b.classList.toggle('actif', state.activeItinerary === k));
    if (!this.drawing) return;
    this.drawItineraries(state);
  }

  /** Routes drawn over the tracks, each in its colour (that of the list and of the 3D view). */
  private drawItineraries(state: State) {
    if (!this.gIti) return;
    this.gIti.replaceChildren();
    for (const el of this.drawing?.querySelectorAll('.iti,.iti-actif') ?? []) el.classList.remove('iti', 'iti-actif');
    state.itineraries.forEach((it, k) => {
      if (state.activeItinerary != null && state.activeItinerary !== k) return;
      const c = colorItinerary(k);
      const of = it.arcs.map(i => this.partsArc.get(i)).filter(Boolean).join('');
      for (const i of it.arcs) this.byArc.get(i)?.classList.add('iti');
      if (of) this.gIti!.append(svg('path', {d: of, class: state.activeItinerary === k ? 'trace-iti actif' : 'trace-iti', stroke: `rgb(${c.join(',')})`}));
    });
  }

  get visible(): boolean {
    return !this.root.hidden;
  }
}

/** Legend of the diagram symbols, overlaid in a corner (collapsible). */
function legendSchema(): HTMLElement {
  const of = document.createElement('details');
  of.className = 'legende-schema';
  of.open = !window.matchMedia('(max-width: 999px)').matches;
  const r = document.createElement('summary');
  r.textContent = trn('Legend');
  const grid = document.createElement('div');
  grid.className = 'grille';
  of.append(r, grid);
  const line = (drawing: string, text: string) => {
    const e = document.createElement('div');
    e.className = 'ligne-legende';
    const s = document.createElementNS(SVG, 'svg');
    s.setAttribute('viewBox', '0 0 30 14');
    s.setAttribute('aria-hidden', 'true');
    s.innerHTML = drawing;
    const t = document.createElement('span');
    t.textContent = text;
    e.append(s, t);
    grid.append(e);
  };
  line('<circle cx="15" cy="7" r="5" class="aiguillage" style="transform:none"/>', trn('switch (clickable)'));
  line('<path d="M2 7H28" stroke="#9aa7b6" stroke-width="2"/><circle cx="15" cy="7" r="3" class="point-arret"/>', trn("stopping point"));
  line('<path d="M2 7H20" stroke="#9aa7b6" stroke-width="2"/><rect x="18" y="3.5" width="7" height="7" class="heurtoir"/>', trn('buffer stop'));
  line('<path d="M12 4L18 10M12 10L18 4" class="traversee"/>', trn('crossing'));
  line('<path d="M2 7H28" stroke="#e6ebf1" stroke-width="3"/>', trn('cited or dimensioned altitude'));
  line('<path d="M2 7H28" stroke="#e6ebf1" stroke-width="3" stroke-dasharray="6 3"/>', trn('converted or interpolated'));
  line('<path d="M2 7H28" stroke="#e6ebf1" stroke-width="3" stroke-dasharray="0.1 5" stroke-linecap="round"/>', trn('heuristic'));
  line('<path d="M2 7H28" stroke="#e6ebf1" stroke-width="3" opacity="0.4"/>', trn('assumed track (pale)'));
  line('<rect x="2" y="3" width="26" height="8" fill="#2a3442" stroke="#4a5a70"/>', trn('platform'));
  line('<rect x="2" y="3" width="26" height="8" fill="#2a3442" stroke="#4a5a70" stroke-dasharray="3 2" opacity="0.55"/>', trn('assumed platform (typical platform)'));
  return of;
}

function title(t: string): HTMLElement {
  const e = document.createElement('h2');
  e.textContent = t;
  return e;
}
function note(t: string): HTMLElement {
  const e = document.createElement('p');
  e.className = 'note';
  e.textContent = t;
  return e;
}
