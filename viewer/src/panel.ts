// Settings panel: modes, filters, exaggeration, section plane, levels, legend.
import {LAYERS, COLOR_LAYER, COLOR_TYPE, duplicateOfLargeHub, isLargeHub, hexToRgb, CAPTION_LAYER, datumInterior, textOn, qualityName} from './data';
import type {LayerName, Data} from './data';
import type {State, Mode} from './state';
import type {Lang} from './i18n';
import {isPhone} from './layout';
import {dataText, trn, trl, lang, setLang} from './i18n';

type Child = Node | string | null | undefined | false;

/** Language switch button (French by default; the page reloads in the chosen language). */
function langButton(l: Lang, text: string): HTMLButtonElement {
  return h('button', {type: 'button', class: 'bouton-langue', lang: l, 'aria-pressed': String(lang === l), onclick: () => { if (lang !== l) setLang(l); }}, text);
}

export function h<K extends keyof HTMLElementTagNameMap>(display_name: K, attrs: Record<string, unknown> = {}, ...children: Child[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(display_name);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v as EventListener);
    else if (k === 'class') e.className = String(v);
    else if (k in e && typeof v !== 'string') (e as unknown as Record<string, unknown>)[k] = v;
    else e.setAttribute(k, String(v));
  }
  for (const c of children) if (c) e.append(c);
  return e;
}

/** What to recompute after a setting change. */
export type Carried = 'mode' | 'station' | 'scene' | 'layers' | 'background' | 'projection';

export interface Panel {
  /** Updates what depends on the state: counters, slider labels, mode-specific sections. */
  refresh(stats: Record<LayerName, number>, floor_levels: {rank: number; n: number}[]): void;
}

const fr = (v: number, of = 0) => v.toLocaleString('fr-FR', {minimumFractionDigits: of, maximumFractionDigits: of});

export function createPanel(root: HTMLElement, of: Data, state: State, maj: (p: Carried) => void, buttonCollapse?: HTMLElement, chooseStation?: (id: string) => void): Panel {
  const m = of.manifest;

  // modes
  const tabs = (['overview', 'station', 'tracks'] as Mode[]).map(mode =>
    h('button', {type: 'button', role: 'tab', 'data-mode': mode, onclick: () => { state.mode = mode; maj('mode'); }},
      mode === 'overview' ? trn('Overview') : mode === 'station' ? trn('Station') : trn('Tracks'))
  );

  // station: pilot hub, large hubs (poles.json), then the other stations; a station whose interior OpenStreetMap
  // describes carries a discreet marker (« interior », « partial », « fragmentary ») and opens it
  const choice = h('select', {id: 'choix-station', onchange: () => {
    const v = choice.value;
    if (v.startsWith('pole:') && of.hubById.has(v.slice(5))) {
      const p = of.hubById.get(v.slice(5))!;
      state.hub = p.id;
      state.station = p.station_id;
    } else if (chooseStation) chooseStation(v);
    else {
      state.station = v;
      state.hub = null;
    }
    maj('station');
  }});
  const pilot = of.stations.filter(s => s.pilot), other = of.stations.filter(s => !s.pilot);
  const large = of.hubs.filter(p => isLargeHub(p));
  const partial = (q: string) => q !== 'complete';
  if (pilot.length) choice.append(h('optgroup', {label: trn('Pilot hub')}, ...pilot.map(s => h('option', {value: s.id}, s.display_name))));
  if (large.length) {
    choice.append(h('optgroup', {label: trn('Large hubs')}, ...large.map(p =>
      h('option', {value: `pole:${p.id}`, title: trl`${p.objects_models} modelled passenger spaces${partial(p.quality) ? ` (${p.quality})` : ''}`},
        `${p.display_name}${p.lines.length ? ' — ' + p.lines.join(', ') : ''}${partial(p.quality) ? trn(' (partial)') : ''}`))));
  }
  const nInt = other.filter(s => s.largeHub && !isLargeHub(of.hubById.get(s.largeHub))).length;
  choice.append(h('optgroup', {label: trl`Stations (${nInt} with interior)`}, ...other.filter(s => !duplicateOfLargeHub(of, s)).map(s => {
    const p = s.largeHub ? of.hubById.get(s.largeHub) : undefined;
    const large = isLargeHub(p);
    const rep = large ? trn(' ↗ hub') : p ? ` · ${datumInterior(p)}` : '';
    const title = large ? trl`opens the hub ${p!.display_name}` : p ? trl`${p.objects_models} passenger spaces (${qualityName(p.quality)})${p.station_ids.length > 1 ? trl`; opens the group ${p.display_name}` : ''}` : trn('OpenStreetMap does not describe the passenger spaces here');
    return h('option', {value: s.id, title: title}, `${s.display_name}${s.lines.length ? ' — ' + s.lines.join(', ') : ''}${rep}`);
  })));

  // sheet of the displayed station or hub: what is shown, and how reliable it is
  const cardHub = h('div', {class: 'fiche-pole'});
  let cardOf = '';
  const LIB_TYPES: [string, string, string][] = [['corridor', trn('corridor'), trn('corridors')], ['hall', trn('hall'), trn('halls')], ['stair', trn('stair'), trn('stairs')], ['escalator', trn('escalator'), trn('escalators')], ['elevator', trn('elevator'), trn('elevators')]];
  const QUALITY: Record<string, string> = {
    'complete': trn('Complete interior: from the street, each underground platform is reached through spaces described in OpenStreetMap, with few assumed links.'),
    'access_links_only': trn('Partial interior (entrances and links only): the street is linked to at least one platform, but there are missing spaces, unlinked platforms or too many assumed links to speak of a complete interior.'),
    'fragments': trn('Fragmentary interior: OpenStreetMap only describes pieces, with no continuous route from the street to the platforms, or with a large share of assumed links.'),
    "reconstructed": trn('Interior reconstructed from texts, assumed positions: OpenStreetMap does not describe the passenger spaces here; public documents write the level of at least one space and its links to the platforms. The written levels are used; the position and path of each object are assumed.')
  };

  const pc = (v: number) => `${Math.round(v * 100)} %`;
  // origin of the assumed paths: objects attested by texts (halls, documented links) or generic links
  const assumedOrigin = (p: {assumed_documented?: number | null; assumed_generic?: number | null; objects_models: number}, nSup: number) => {
    const nd = p.assumed_documented, ng = p.assumed_generic;
    if (nd == null || ng == null) return trn(': links added where OpenStreetMap does not connect two spaces');
    const parts = [
      nd > 0 ? trl`${nd} documented object${nd > 1 ? 's' : ''} attested by texts (halls or written links, assumed position and path)` : null,
      ng > 0 ? trl`${ng} generic link${ng > 1 ? 's' : ''} (connection${ng > 1 ? 's' : ''} added where OpenStreetMap does not connect two spaces, path${ng > 1 ? 's' : ''} assumed)` : null
    ].filter(Boolean);
    return trl`; ${p.objects_models - nSup} path${p.objects_models - nSup > 1 ? 's' : ''} from OpenStreetMap; ${parts.join(', ')}`;
  };
  const bulletsLines = (lines: string[]) => {
    const bullets = h('div', {class: 'puces'});
    for (const l of lines) {
      const info = m.lines.find(x => x.id === l);
      const b = h('span', {class: `puce statique${l.startsWith('RER') ? ' rer' : ''}`}, l.replace('RER ', ''));
      if (info) {
        b.style.setProperty('--c', info.color);
        b.style.setProperty('--t', `rgb(${textOn(hexToRgb(info.color)).join(',')})`);
      }
      bullets.append(b);
    }
    return bullets;
  };
  const majCard = () => {
    const p = state.hub ? of.hubById.get(state.hub) : undefined;
    const st = of.stationById.get(state.station);
    const key = p ? `pole:${p.id}` : st ? `st:${st.id}` : '';
    if (key === cardOf) return;
    cardOf = key;
    if (!p && !st) {
      cardHub.replaceChildren();
      return;
    }
    if (!p) {
      cardHub.replaceChildren(...([
        bulletsLines(st!.lines),
        st!.pilot
          ? h('p', {class: 'note'}, trn('Pilot hub: passenger spaces mostly from OpenStreetMap, modelled separately; hover over an object to see the nature of its altitude.'))
          : h('p', {class: 'note'}, trn('OpenStreetMap does not describe the underground passenger spaces of this station: only the entrances, platforms, tracks and tunnels are shown.'))
      ]));
      return;
    }
    const nTypes = LIB_TYPES.reduce((t, [k]) => t + (p.types[k] ?? 0), 0);
    const types = LIB_TYPES.filter(([t]) => (p.types[t] ?? 0) > 0).map(([t, a, plu]) => `${p.types[t]} ${p.types[t] > 1 ? plu : a}`).join(' · ');
    const members = p.station_ids.map(i => of.stationById.get(i)?.display_name ?? i);
    const nSup = p.assumed ?? null;
    const assumed = nSup == null ? null
      : nSup === 0 ? trn('No assumed path: all the spaces shown are drawn in OpenStreetMap.')
      : trl`${nSup} assumed path${nSup > 1 ? 's' : ''} out of ${p.objects_models} (${pc(p.assumed_part_objects ?? nSup / Math.max(1, p.objects_models))} of the spaces${p.assumed_part_meters != null ? `, ${pc(p.assumed_part_meters)} ${trn('of the length')}` : ''}), drawn as pale line${nSup > 1 ? 's' : ''}${assumedOrigin(p, nSup)}.`;
    const src = p.source_id ? m.sources[p.source_id] : undefined;
    const texts = p.texts ?? [], textsAnnot = p.texts_annotations ?? [];
    // what is assumed and where it comes from: on request on a phone, in full elsewhere
    const origin = [
      assumed ? h('p', {class: 'note'}, assumed) : null,
      h('p', {class: 'note'}, trl`Path source: OpenStreetMap${src?.license ? ` — ${src.license}` : ' (ODbL)'}${texts.length ? trl`; objects added from texts (position and path assumed): ${texts.join(' ; ')}` : ''}${textsAnnot.length ? trl`; OpenStreetMap objects annotated by texts: ${textsAnnot.join(' ; ')}` : ''}.`),
      h('p', {class: 'note'}, p.sentence_altitudes ? dataText(p.sentence_altitudes) : trn('Altitudes inferred from the OpenStreetMap floors, fitted on the ground and the platforms: not measured elevations (uncertainty from a few metres to more than 15 m, see the tooltip).'))
    ].filter(x => x != null);
    cardHub.replaceChildren(...([
      bulletsLines(p.lines),
      h('p', {class: 'note'}, trl`${nTypes || p.objects_models} passenger spaces shown${types ? ' : ' + types : ''}.`),
      members.length > 1 ? h('p', {class: 'note'}, trl`Groups ${members.length} model stations: ${members.join(', ')}.`) : null,
      h('p', {class: partial(p.quality) ? 'note alerte' : 'note'}, QUALITY[p.quality] ?? trl`Quality: ${p.quality}.`),
      ...(isPhone() ? [h('details', {}, h('summary', {}, trn('Details and sources')), ...origin)] : origin)
    ] as (HTMLElement | null)[]).filter((x): x is HTMLElement => !!x));
  };
  const blockStation = h('section', {class: 'bloc'}, h('label', {for: 'choix-station', class: 'titre'}, trn('Displayed station or hub')), choice, cardHub);

  // couches
  const counters = {} as Record<LayerName, HTMLElement>;
  const buttonsSolo = {} as Record<LayerName, HTMLButtonElement>;
  const cellsC = {} as Record<LayerName, HTMLInputElement>;
  let beforeSolo: Record<LayerName, boolean> | null = null;
  let soloOf: LayerName | null = null;
  const noteSewers = h('p', {class: 'note'}, trn('Sewers switched off at the start of the overview: thousands of assumed paths under the street axes, which would drown the metro.'));
  const cellsLayers = LAYERS.map(c => {
    counters[c] = h('span', {class: 'compte'}, '0');
    const cb = h('input', {type: 'checkbox', checked: state.layers[c], onchange: () => { state.layers[c] = cb.checked; beforeSolo = null; soloOf = null; maj('scene'); }});
    // legend badge: colour of the layer (metro and RER take the colour of each line)
    const badge = h('span', {class: 'pastille-couche', title: c === 'metro' || c === 'rer' ? trn('colour of each line (see Lines)') : trn('layer colour')});
    if (c === 'metro' || c === 'rer') badge.classList.add('multi');
    else badge.style.background = `rgb(${COLOR_LAYER[c].join(',')})`;
    // « isolate »: show only this layer; second click: back to the previous layers
    const solo = h('button', {type: 'button', class: 'solo', title: trl`Show only: ${CAPTION_LAYER[c]}`, 'aria-label': trl`Isolate the layer ${CAPTION_LAYER[c]}`, 'aria-pressed': 'false', onclick: () => {
      if (beforeSolo && soloOf === c) {
        Object.assign(state.layers, beforeSolo);
        beforeSolo = null;
        soloOf = null;
      } else {
        if (!beforeSolo) beforeSolo = {...state.layers};
        soloOf = c;
        for (const k of LAYERS) state.layers[k] = k === c;
      }
      maj('scene');
    }}, trn('isolate'));
    buttonsSolo[c] = solo;
    cellsC[c] = cb;
    return h('div', {class: 'ligne-couche'}, h('label', {class: 'case'}, cb, badge, h('span', {}, CAPTION_LAYER[c]), counters[c]), solo);
  });

  // lignes
  const bullets = new Map<string, HTMLButtonElement>();
  const majBullets = () => bullets.forEach((b, id) => b.setAttribute('aria-pressed', String(!state.hiddenLines.has(id))));
  const blockLines = h('div', {class: 'puces'});
  for (const l of m.lines) {
    const b = h('button', {
      type: 'button', class: 'puce', 'aria-pressed': 'true', title: trl`${l.id}: ${l.n} objects`,
      onclick: () => {
        if (state.hiddenLines.has(l.id)) state.hiddenLines.delete(l.id);
        else state.hiddenLines.add(l.id);
        majBullets();
        maj('scene');
      }
    }, l.id.replace('RER ', ''));
    b.style.setProperty('--c', l.color);
    b.style.setProperty('--t', `rgb(${textOn(hexToRgb(l.color)).join(',')})`);
    if (l.id.startsWith('RER')) b.classList.add('rer');
    bullets.set(l.id, b);
    blockLines.append(b);
  }
  const all = h('button', {type: 'button', class: 'lien', onclick: () => { state.hiddenLines.clear(); majBullets(); maj('scene'); }}, trn('all'));
  const none = h('button', {type: 'button', class: 'lien', onclick: () => { m.lines.forEach(l => state.hiddenLines.add(l.id)); majBullets(); maj('scene'); }}, trn('none'));

  // curseurs
  const cursor = (id: string, caption: string, min: number, max: number, step: number, read: () => number, write: (v: number) => void, format: (v: number) => string, carried: Carried) => {
    const val = h('output', {for: id}, format(read()));
    const input = h('input', {type: 'range', id, min: String(min), max: String(max), step: String(step), value: String(read()),
      oninput: () => { write(Number(input.value)); val.textContent = format(read()); maj(carried); }});
    return {block: h('div', {class: 'curseur'}, h('label', {for: id}, caption), val, input), input, val, format, read};
  };
  const cExag = cursor('exag', trn('Vertical exaggeration'), 1, 10, 0.5, () => state.exag, v => (state.exag = v), v => `×${fr(v, 1)}`, 'scene');
  const cTerrain = cursor('opacite-relief', trn('Terrain opacity'), 0, 1, 0.05, () => state.opacityTerrain, v => (state.opacityTerrain = v), v => `${Math.round(v * 100)} %`, 'layers');
  const caseA = (caption: string, read: () => boolean, write: (v: boolean) => void, carried: Carried, help?: string) => {
    const cb = h('input', {type: 'checkbox', checked: read(), onchange: () => { write(cb.checked); maj(carried); }});
    return {block: h('label', {class: 'case', title: help}, cb, h('span', {}, caption)), cb, read};
  };
  const kTerrain = caseA(trn('Semi-transparent terrain'), () => state.terrain, v => (state.terrain = v), 'layers');
  const kVolumes = caseA(trn('Volumes (tunnels, platforms, halls)'), () => state.volumes, v => (state.volumes = v), 'scene', trn('Tunnels as boxes of section width × height, platforms and halls extruded'));
  const kNames = caseA(trn('Names and labels'), () => state.labels, v => (state.labels = v), 'layers', trn('Overview: station names, more and more of them as you zoom in. Station: line badges near the platforms, named entrances, bodies of water.'));
  const kOrtho = caseA(trn('Near-orthographic projection'), () => state.ortho, v => (state.ortho = v), 'projection', trn('Field of view reduced to 2°: distant objects no longer shrink, a horizontal tunnel no longer seems to rise towards the horizon.'));
  const kOsm = caseA(trn('OpenStreetMap background (online)'), () => state.backgroundOsm, v => (state.backgroundOsm = v), 'background', trn('Off by default: the map works offline. When checked, it loads tiles from tile.openstreetmap.org.'));

  // coupe
  const kSection = caseA(trn('Vertical section plane'), () => state.section.active, v => (state.section.active = v), 'layers', trn('Hides everything on the side of the chosen azimuth'));
  const cAz = cursor('coupe-azimut', trn('Hidden side (azimuth)'), 0, 355, 5, () => state.section.azimut, v => (state.section.azimut = v), v => `${fr(v)}° ${cardinal(v)}`, 'layers');
  const cPos = cursor('coupe-position', trn('Plane position'), -1, 1, 0.01, () => state.section.position, v => (state.section.position = v), v => `${v > 0 ? '+' : ''}${Math.round(v * 100)} %`, 'layers');
  const settingsSection = h('div', {class: 'sous-bloc'}, cAz.block, cPos.block);

  // levels (station, tracks)
  let floor_levels: {rank: number; n: number}[] = [];
  const valFloorLevel = h('output', {for: 'floor_level'}, trn('all'));
  const inFloorLevel = h('input', {type: 'range', id: 'floor_level', min: '0', max: '0', step: '1', value: '0',
    oninput: () => {
      const k = Number(inFloorLevel.value);
      state.floor_level = k === 0 ? null : floor_levels[k - 1]?.rank ?? null;
      maj('scene');
    }});
  const cDeviation = cursor('deviation', trn('Exploded view (spacing per level)'), 0, 40, 1, () => state.deviation, v => (state.deviation = v), v => (v ? `+${fr(v)} m` : trn('no gap')), 'scene');
  const kContext = caseA(trn('Neighbourhood (outside the hub, faded with distance)'), () => state.context, v => (state.context = v), 'scene', trn('Objects outside the hub: paler and paler as they get further from the hub (transparent beyond 260 m), lines only.'));
  const kGrad = caseA(trn('Altitude scale (m NGF)'), () => state.graduation, v => (state.graduation = v), 'layers', trn('Graduated mast at the south-west corner of the hub: read the altitude without relying on the perspective. Hidden in exploded view.'));
  const blockFloorLevels = h('section', {class: 'bloc'},
    h('h2', {class: 'titre'}, trn('Hub levels')),
    h('div', {class: 'curseur'}, h('label', {for: 'floor_level'}, trn('Level shown')), valFloorLevel, inFloorLevel),
    cDeviation.block, kContext.block, kGrad.block,
    h('p', {class: 'note'}, trn('Rank = OSM level if it exists, otherwise depth divided by a typical floor height (estimate).')));

  const legend = h('section', {class: 'bloc legende'},
    h('h2', {class: 'titre'}, trn('Altitude uncertainty')),
    lineLegend('full', trn('cited or dimensioned in a document')),
    lineLegend('dashes', trn('converted level or interpolated')),
    lineLegend('dotted', trn('heuristic (typical value)')),
    lineLegend('plein suppose', trn('assumed path (pale)')),
    h('p', {class: 'note'}, trn('Hover over an object: NGF altitude, depth, ± σ range, method, source or rule.')));

  // legend of the object types, with the colours actually used by the rendering
  const palette = (c: string, text: string, shape = 'carre') => h('div', {class: 'ligne-legende'}, h('span', {class: `nuance ${shape}`, style: `--c:${c}`}), h('span', {}, text));
  const rgb = (t: string) => `rgb(${(COLOR_TYPE[t] ?? [150, 150, 150]).join(',')})`;
  const legendTypes = h('section', {class: 'bloc legende'},
    h('h2', {class: 'titre'}, trn('Object types')),
    palette('linear-gradient(90deg,#ffcd00 0 25%,#e3051c 25% 50%,#5291ce 50% 75%,#b6bd00 75%)', trn('line tracks and tunnels: colour of the line (dark hues lightened)'), 'stroke'),
    palette('linear-gradient(90deg,#ffeb99 0 50%,#ee8f9a 50%)', trn('platforms: colour of the line, lighter')),
    palette(rgb('hall'), trn('halls')),
    palette(rgb('corridor'), trn('corridors')),
    palette(rgb('stair'), trn('stairs')),
    palette(rgb('escalator'), trn('escalators')),
    palette(rgb('elevator'), trn('elevators')),
    palette(rgb('access'), trn('entrances (point, or stair footprint when the Paris Plan de voirie gives it)'), 'round'),
    palette(rgb('tunnel'), trn('connecting tunnels (no line)')),
    palette(rgb('zone'), trn('quarries (zones)')),
    palette(`rgb(${COLOR_LAYER.sewers.join(',')})`, trn('sewers (thin lines)'), 'stroke'),
    palette(`rgb(${COLOR_LAYER.catacombs.join(',')})`, trn('catacombs, public route: assumed path, written level'), 'stroke'),
    palette('#f5f5f5', trn('switches and points (white dot)'), 'round'));

  // scroll hint, always visible as long as there is content further down (the scroll bars
  // are hidden by default on macOS)
  const index = h('button', {type: 'button', class: 'indice-suite', title: trn('Scroll the settings'), onclick: () => root.scrollBy({top: root.clientHeight * 0.7, behavior: 'smooth'})}, trn('▼ more settings'));
  const majIndex = () => {
    index.hidden = root.scrollTop + root.clientHeight >= root.scrollHeight - 6;
  };
  const date = m.generated ? new Date(m.generated).toLocaleString(lang === 'fr' ? 'fr-FR' : 'en-GB', {dateStyle: 'medium', timeStyle: 'short'}) : '—';
  const nonRep = LAYERS.reduce((s, c) => s + (m.layers[c]?.non_republishable ?? 0), 0);
  const foot = h('footer', {},
    h('p', {class: 'note'}, trl`Data exported on ${date}. Sources: OpenStreetMap contributors (ODbL), IGN RGE ALTI, project register.`),
    ...(m.contributed_accesses?.attributions ?? []).map(t => h('p', {class: 'note'}, `${dataText(t)}.`)),
    ...(m.street_profile?.attributions ?? []).map(t => h('p', {class: 'note'}, `${dataText(t)}.`)),
    nonRep ? h('p', {class: 'note alerte'}, trl`${nonRep} object${nonRep > 1 ? 's' : ''} whose path comes from a non-republishable source: to be removed before any publication online.`) : null);

  root.replaceChildren(
    h('header', {class: 'entete-panneau'}, h('div', {}, h('h1', {}, 'Sous Paris'), h('p', {class: 'note'}, trn('3D map of the metro and RER, with estimated depths. Altitudes in metres NGF.')),
      h('p', {class: 'note langue', role: 'group', 'aria-label': trn('Language')}, langButton('fr', 'Français'), ' · ', langButton('en', 'English'), ' · ',
        h('a', {href: 'https://github.com/Samrhan/UnderParis/blob/main/CONTRIBUTING.md', target: '_blank', rel: 'noopener'}, trn('Contribute')))), buttonCollapse ?? null),
    h('nav', {class: 'onglets', role: 'tablist', 'aria-label': trn('Mode')}, ...tabs),
    blockStation,
    h('section', {class: 'bloc'}, h('h2', {class: 'titre'}, trn('Layers '), h('span', {class: 'note'}, trn('(rendered objects)'))), ...cellsLayers,
      noteSewers),
    h('section', {class: 'bloc'}, h('h2', {class: 'titre'}, trn('Lines '), all, ' · ', none), blockLines),
    blockFloorLevels,
    h('section', {class: 'bloc'}, h('h2', {class: 'titre'}, trn('Display')), cExag.block, kVolumes.block, kTerrain.block, cTerrain.block, kNames.block, kOrtho.block, kOsm.block),
    h('section', {class: 'bloc'}, h('h2', {class: 'titre'}, trn('Section')), kSection.block, settingsSection),
    legend,
    legendTypes,
    foot,
    index
  );
  root.addEventListener('scroll', majIndex, {passive: true});
  new ResizeObserver(majIndex).observe(root);

  return {
    refresh(stats, nv) {
      for (const b of tabs) b.setAttribute('aria-selected', String(b.dataset.mode === state.mode));
      const station = state.mode !== 'overview';
      blockStation.hidden = !station;
      blockFloorLevels.hidden = !station;
      const value = state.hub && isLargeHub(of.hubById.get(state.hub)) ? `pole:${state.hub}` : state.station;
      if (choice.value !== value) choice.value = value;
      majCard();
      noteSewers.hidden = !(state.mode === 'overview' && !state.layers.sewers);
      for (const c of LAYERS) {
        cellsC[c].checked = state.layers[c];
        buttonsSolo[c].setAttribute('aria-pressed', String(soloOf === c));
        buttonsSolo[c].textContent = soloOf === c ? trn('all') : trn('isolate');
        buttonsSolo[c].title = soloOf === c ? trn('Back to the layers shown before') : trl`Show only: ${CAPTION_LAYER[c]}`;
        counters[c].textContent = fr(stats[c]);
        counters[c].classList.toggle('vide', stats[c] === 0);
      }
      majBullets();
      for (const c of [cExag, cTerrain, cAz, cPos, cDeviation]) {
        c.input.value = String(c.read());
        c.val.textContent = c.format(c.read());
      }
      for (const k of [kTerrain, kVolumes, kNames, kOrtho, kOsm, kSection, kContext, kGrad]) k.cb.checked = k.read();
      settingsSection.hidden = !state.section.active;
      cTerrain.block.hidden = !state.terrain;
      floor_levels = nv;
      inFloorLevel.max = String(nv.length);
      const k = state.floor_level == null ? 0 : nv.findIndex(x => x.rank === state.floor_level) + 1;
      inFloorLevel.value = String(k);
      inFloorLevel.disabled = nv.length < 2;
      requestAnimationFrame(majIndex);
      valFloorLevel.textContent = k === 0 ? trl`all (${nv.length})` : trl`${nv[k - 1].rank > 0 ? '+' : ''}${nv[k - 1].rank} · ${nv[k - 1].n} object${nv[k - 1].n > 1 ? 's' : ''}`;
    }
  };
}

function cardinal(az: number): string {
  return ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'][Math.round(az / 45) % 8];
}

function lineLegend(category: string, text: string): HTMLElement {
  const NS = 'http://www.w3.org/2000/svg';
  const s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 44 8');
  s.setAttribute('aria-hidden', 'true');
  const l = document.createElementNS(NS, 'line');
  l.setAttribute('x1', '2'); l.setAttribute('x2', '42'); l.setAttribute('y1', '4'); l.setAttribute('y2', '4');
  l.setAttribute('class', `trait ${category}`);
  s.append(l);
  return h('div', {class: 'ligne-legende'}, s as unknown as Node, h('span', {}, text));
}
