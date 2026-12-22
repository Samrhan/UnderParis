// Tools placed on the map: station or hub search, predefined views, help and shortcuts,
// first-use tip, reading map (colour, line style, vertical exaggeration).
import {gradientCss, DEPTH_MAX, ELEVATED_COLOR, UNKNOWN_COLOR} from './depth';
import {trn, trl} from './i18n';
import {cardAnchored} from './layout';

export interface Place {
  id: string;
  display_name: string;
  detail: string;
  type: 'station' | 'hub';
  /** search text: name without accents, in lower case, with the lines */
  key: string;
}

export type NameView = 'departure' | 'above' | 'oblique' | 'north' | 'east' | 'south' | 'west' | 'below';

export interface CallbacksTools {
  choosePlace(l: Place): void;
  view(v: NameView): void;
  color(): 'line' | 'depth';
  toggleColor(): void;
  exag(): number;
  changeExag(delta: number): void;
  openProfile(): boolean;
  toggleProfile(): void;
}

export const noAccents = (t: string) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const fr = (v: number, of = 1) => v.toLocaleString('fr-FR', {minimumFractionDigits: of, maximumFractionDigits: of});

function el<K extends keyof HTMLElementTagNameMap>(display_name: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(display_name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
}

const VIEWS: {v: NameView; text: string; title: string; key: string}[] = [
  {v: 'departure', text: '⌂', title: trn('Back to the starting view'), key: '0'},
  {v: 'above', text: trn('Above'), title: trn('Top view, north up'), key: '1'},
  {v: 'oblique', text: 'Oblique', title: trn('Oblique view'), key: '2'},
  {v: 'north', text: 'N', title: trn('Side view, from the north (looking south)'), key: 'N'},
  {v: 'east', text: 'E', title: trn('Side view, from the east (looking west)'), key: 'E'},
  {v: 'south', text: 'S', title: trn('Side view, from the south (looking north)'), key: 'S'},
  {v: 'west', text: 'O', title: trn('Side view, from the west (looking east)'), key: 'O'},
  {v: 'below', text: trn('Below'), title: trn('Under the network, looking up'), key: '4'}
];

export function createTools(frame: HTMLElement, places: Place[], r: CallbacksTools): {majReading(): void} {
  // ---------------- search (accessible drop-down list, accent-insensitive)
  const bar = el('div', {class: 'outils-carte'});
  const box = el('div', {class: 'recherche', role: 'search'});
  const field = el('input', {type: 'search', placeholder: cardAnchored() ? trn('Station or hub…') : trn('Station or hub…  ( / )'), 'aria-label': trn('Search for a station or a hub'), role: 'combobox', 'aria-expanded': 'false', 'aria-controls': 'recherche-liste', 'aria-autocomplete': 'list', autocomplete: 'off', spellcheck: 'false'});
  const list = el('ul', {id: 'recherche-liste', role: 'listbox', 'aria-label': trn('Results')});
  list.hidden = true;
  box.append(field, list);
  let results: Place[] = [];
  let active = -1;
  const closeList = () => {
    list.hidden = true;
    field.setAttribute('aria-expanded', 'false');
    field.removeAttribute('aria-activedescendant');
  };
  const show = () => {
    list.replaceChildren();
    if (!results.length) {
      const li = el('li', {class: 'vide'}, trn('No station or hub with this name'));
      list.append(li);
    }
    results.forEach((l, i) => {
      const li = el('li', {role: 'option', id: `res-${i}`, 'aria-selected': String(i === active)});
      li.append(el('span', {class: 'nom'}, l.display_name), el('span', {class: 'detail'}, l.detail));
      li.addEventListener('pointerdown', e => {
        e.preventDefault();
        choose(i);
      });
      list.append(li);
    });
    list.hidden = false;
    field.setAttribute('aria-expanded', 'true');
    if (active >= 0) {
      field.setAttribute('aria-activedescendant', `res-${active}`);
      list.children[active]?.scrollIntoView({block: 'nearest'});
    }
  };
  const search = () => {
    const q = noAccents(field.value.trim());
    if (!q) {
      results = [];
      closeList();
      return;
    }
    const words = q.split(/\s+/);
    results = places
      .filter(l => words.every(m => l.key.includes(m)))
      .sort((a, b) => Number(!noAccents(a.display_name).startsWith(q)) - Number(!noAccents(b.display_name).startsWith(q)) || (a.type === 'hub' ? -1 : 0) - (b.type === 'hub' ? -1 : 0) || a.display_name.localeCompare(b.display_name, 'fr'))
      .slice(0, 12);
    active = results.length ? 0 : -1;
    show();
  };
  const choose = (i: number) => {
    const l = results[i];
    if (!l) return;
    field.value = l.display_name;
    closeList();
    field.blur();
    r.choosePlace(l);
  };
  field.addEventListener('input', search);
  field.addEventListener('focus', () => field.value && search());
  field.addEventListener('blur', () => setTimeout(closeList, 120));
  field.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!results.length) return;
      active = (active + (e.key === 'ArrowDown' ? 1 : -1) + results.length) % results.length;
      show();
    } else if (e.key === 'Enter') choose(active < 0 ? 0 : active);
    else if (e.key === 'Escape') {
      if (!list.hidden) closeList();
      else field.blur();
    } else return;
    e.preventDefault();
    e.stopPropagation();
  });

  // ---------------- predefined views
  const views = el('div', {class: 'vues', role: 'group', 'aria-label': trn('Predefined views')});
  for (const v of VIEWS) {
    const b = el('button', {type: 'button', title: `${v.title} (${v.key})`, 'aria-label': v.title, class: v.text.length === 1 ? 'short' : ''}, v.text);
    b.addEventListener('click', () => r.view(v.v));
    if (v.v === 'north') views.append(el('span', {class: 'sep', 'aria-hidden': 'true'}, trn('side')));
    views.append(b);
  }

  // ---------------- aide
  const buttonHelp = el('button', {type: 'button', class: 'bouton-aide', title: trn('Help: gestures and shortcuts (?)'), 'aria-label': trn('Help: gestures and shortcuts'), 'aria-expanded': 'false', 'aria-controls': 'help'}, '?');
  const help = el('div', {id: 'help', class: 'aide', role: 'dialog', 'aria-label': trn('Gestures and shortcuts')});
  help.hidden = true;
  const linesHelp: [string, string][] = cardAnchored() ? [
    [trn('One finger'), trn('pan')],
    [trn('Pinch'), trn('zoom')],
    [trn('Turn two fingers'), trn('rotate')],
    [trn('Slide two fingers up or down'), trn('tilt')],
    [trn('Tap an object'), trn('see its depth')],
    [trn('Tap a station'), trn('open the station or the hub')],
    [trn('Double-tap an object'), trn('centre the view on it (then rotate around it)')]
  ] : [
    [trn('Drag'), trn('pan')],
    [trn('Right-click + drag (or Ctrl + drag)'), trn('rotate and tilt')],
    [trn('Wheel'), trn('zoom')],
    [trn('Double-click on an object'), trn('centre the view on it (then rotate around it)')],
    [trn('Click on a station'), trn('open the station or the hub')],
    ['/', trn('search for a station or a hub')],
    ['0 · 1 · 2 · 4', trn('starting view · top · oblique · below')],
    ['N · E · S · O', trn('side view from the north, the east, the south, the west')],
    [trn('Shift + arrows'), trn('rotate and tilt')],
    ['C', trn('colour by line or by depth')],
    ['P', trn('long profile of the hovered or chosen line')],
    ['[ · ]', trn('decrease or increase the vertical exaggeration')],
    [trn('Esc'), trn('close')],
  ];
  const dl = el('dl');
  for (const [k, v] of linesHelp) dl.append(el('dt', {}, k), el('dd', {}, v));
  help.append(el('h2', {}, trn('Gestures and shortcuts')), dl);
  const toggleHelp = (open = help.hidden) => {
    help.hidden = !open;
    buttonHelp.setAttribute('aria-expanded', String(open));
  };
  buttonHelp.addEventListener('click', () => toggleHelp());

  bar.append(box, views, buttonHelp);
  frame.append(bar, help);

  // ---------------- first-use tip: disappears at the first gesture or after 15 s
  const KEY = 'underparis.astuce.vue';
  let view = false;
  try {
    view = localStorage.getItem(KEY) === '1';
  } catch {
    /* stockage indisponible */
  }
  if (!view) {
    const tip = el('div', {class: 'astuce', role: 'note'});
    const texts = cardAnchored()
      ? [trn('Tap an object: depth'), trn('Two fingers: rotate, tilt')]
      : [trn('Drag: pan'), trn('Right-click + drag: rotate, tilt'), trn('Double-click on an object: centre'), trn('?: help')];
    tip.append(...texts.map(t => el('span', {}, t)));
    frame.append(tip);
    const remove = () => {
      tip.classList.add('partie');
      setTimeout(() => tip.remove(), 400);
      try {
        localStorage.setItem(KEY, '1');
      } catch {
        /* rien */
      }
      frame.removeEventListener('pointerdown', remove, true);
    };
    frame.addEventListener('pointerdown', remove, true);
    setTimeout(remove, 15000);
  }

  // ---------------- reading map: colour, line style, exaggeration
  const reading = el('section', {class: 'lecture', 'aria-label': trn('Map reading')});
  const head = el('div', {class: 'lecture-tete'});
  const bLine = el('button', {type: 'button', 'aria-pressed': 'false'}, trn('By line'));
  const bDepth = el('button', {type: 'button', 'aria-pressed': 'false'}, trn('By depth'));
  bLine.addEventListener('click', () => r.color() !== 'line' && r.toggleColor());
  bDepth.addEventListener('click', () => r.color() !== 'depth' && r.toggleColor());
  const choiceColor = el('div', {class: 'segmente', role: 'group', 'aria-label': trn('Path colour (C)'), title: trn('Path colour (C)')});
  choiceColor.append(bLine, bDepth);
  // collapsible legend (remembered): the map stays readable on a small screen
  const collapse = el('button', {type: 'button', class: 'lecture-replier', 'aria-expanded': 'true', title: trn('Collapse the legend')}, trn('collapse'));
  head.append(el('span', {class: 'titre-lecture'}, trn('Color')), choiceColor, collapse);
  const rampe = el('div', {class: 'rampe'});
  const barRampe = el('div', {class: 'rampe-barre'});
  barRampe.style.background = gradientCss();
  const ticks = el('div', {class: 'rampe-graduations'});
  for (let p = 0; p <= DEPTH_MAX; p += p < 20 ? 5 : 10) {
    const t = el('span', {}, p === 0 ? trn('ground') : `${p}`);
    t.style.left = `${(p / DEPTH_MAX) * 100}%`;
    ticks.append(t);
  }
  const plus = el('span', {}, trl`${DEPTH_MAX} m and more`);
  plus.style.left = '100%';
  plus.className = 'fin';
  ticks.append(plus);
  const other = el('div', {class: 'rampe-autres note'});
  const badge = (c: number[], t: string) => {
    const s = el('span');
    const i = el('i');
    i.style.background = `rgb(${c.join(',')})`;
    s.append(i, t);
    return s;
  };
  other.append(badge(ELEVATED_COLOR, trn('above ground')), badge(UNKNOWN_COLOR, trn('ground unknown')));
  rampe.append(el('div', {class: 'note'}, trn('Depth below ground (m), central value')), barRampe, ticks, other);
  const strokes = el('div', {class: 'lecture-traits note'});
  strokes.innerHTML =
    trn('<span><svg viewBox="0 0 26 6" aria-hidden="true"><line x1="1" x2="25" y1="3" y2="3"/></svg>published or dimensioned</span>') +
    trn('<span><svg viewBox="0 0 26 6" aria-hidden="true"><line x1="1" x2="25" y1="3" y2="3" stroke-dasharray="6 3"/></svg>converted, interpolated</span>') +
    trn('<span><svg viewBox="0 0 26 6" aria-hidden="true"><line x1="1" x2="25" y1="3" y2="3" stroke-dasharray="1.5 2.5"/></svg>typical value</span>');
  const exag = el('div', {class: 'lecture-exag'});
  const minus = el('button', {type: 'button', 'aria-label': trn('Decrease the vertical exaggeration'), title: trn('Decrease the vertical exaggeration ( [ )')}, '−');
  const valExag = el('output', {'aria-live': 'polite'});
  const plusB = el('button', {type: 'button', 'aria-label': trn('Increase the vertical exaggeration'), title: trn('Increase the vertical exaggeration ( ] )')}, '+');
  minus.addEventListener('click', () => r.changeExag(-1));
  plusB.addEventListener('click', () => r.changeExag(1));
  const bProfile = el('button', {type: 'button', class: 'bouton-profil', 'aria-pressed': 'false', title: trn('Long profile of a line (P)')}, trn('Long profile'));
  bProfile.addEventListener('click', () => r.toggleProfile());
  exag.append(el('span', {class: 'titre-lecture'}, trn('Heights')), minus, valExag, plusB, bProfile);
  reading.append(head, rampe, strokes, exag);
  frame.append(reading);
  const KEY_LEGEND = 'underparis.legende.replie';
  const applyFallback = (folded: boolean) => {
    reading.classList.toggle('replie', folded);
    collapse.textContent = folded ? trn('legend') : trn('collapse');
    collapse.title = folded ? trn('Expand the legend') : trn('Collapse the legend');
    collapse.setAttribute('aria-expanded', String(!folded));
  };
  try {
    applyFallback(localStorage.getItem(KEY_LEGEND) === '1');
  } catch {
    /* stockage indisponible */
  }
  collapse.addEventListener('click', () => {
    const folded = !reading.classList.contains('replie');
    applyFallback(folded);
    try {
      localStorage.setItem(KEY_LEGEND, folded ? '1' : '0');
    } catch {
      /* rien */
    }
  });

  // ---------------- phone: one bar at the bottom; the legend and the views open above it, one at a time
  const barPhone = el('div', {class: 'barre-mobile', role: 'group', 'aria-label': trn('Map tools')});
  const sheets = {legende: el('button', {type: 'button', 'aria-expanded': 'false', title: trn('Legend and heights')}, trn('Legend')), vues: el('button', {type: 'button', 'aria-expanded': 'false', title: trn('Predefined views')}, trn('Views'))};
  const openSheet = (s: keyof typeof sheets | '') => {
    frame.dataset.feuille = s;
    for (const [k, b] of Object.entries(sheets)) b.setAttribute('aria-expanded', String(k === s));
  };
  for (const k of ['legende', 'vues'] as const) sheets[k].addEventListener('click', () => openSheet(frame.dataset.feuille === k ? '' : k));
  const bProfilePhone = el('button', {type: 'button', 'aria-pressed': 'false', title: trn('Long profile')}, trn('Profile'));
  bProfilePhone.addEventListener('click', () => {
    openSheet('');
    r.toggleProfile();
  });
  barPhone.append(sheets.legende, sheets.vues, bProfilePhone);
  frame.append(barPhone);
  // touching the map closes what is open above it
  frame.querySelector('.maplibregl-canvas-container')?.addEventListener('pointerdown', () => {
    openSheet('');
    if (cardAnchored()) toggleHelp(false);
  });

  // ---------------- keyboard shortcuts (outside input fields)
  document.addEventListener('keydown', e => {
    const target = e.target as HTMLElement;
    if (target.closest('input, select, textarea, [contenteditable]') || e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (k === '/') {
      field.focus();
      field.select();
    } else if (k === '?') toggleHelp();
    else if (k === 'Escape' && !help.hidden) toggleHelp(false);
    else if (k === 'c' || k === 'C') r.toggleColor();
    else if (k === 'p' || k === 'P') r.toggleProfile();
    else if (k === '[') r.changeExag(-1);
    else if (k === ']') r.changeExag(1);
    else if (!e.shiftKey && /^[0124]$/.test(k)) r.view(({'0': 'departure', '1': 'above', '2': 'oblique', '4': 'below'} as const)[k as '0']);
    else if (/^[nesoNESO]$/.test(k) && !e.shiftKey) r.view(({n: 'north', e: 'east', s: 'south', o: 'west'} as const)[k.toLowerCase() as 'n']);
    else return;
    e.preventDefault();
  });

  return {
    majReading() {
      const depth = r.color() === 'depth';
      bLine.setAttribute('aria-pressed', String(!depth));
      bDepth.setAttribute('aria-pressed', String(depth));
      rampe.hidden = !depth;
      valExag.textContent = `×${fr(r.exag(), r.exag() % 1 ? 1 : 0)}`;
      valExag.title = r.exag() === 1 ? trn('true scale') : trl`heights multiplied by ${fr(r.exag(), 1)} relative to ground distances`;
      for (const b of [bProfile, bProfilePhone]) b.setAttribute('aria-pressed', String(r.openProfile()));
    }
  };
}
