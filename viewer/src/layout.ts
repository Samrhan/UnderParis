import {trn} from './i18n';
// Screen layout: collapsible settings panel, collapsible and resizable track plan.
// The choices are remembered (localStorage, on this machine only), separately for wide and
// narrow windows: under 1000 px wide, the panel is collapsed by default and opens over the map, and the track
// plan moves under the 3D view.

const NARROW = '(max-width: 999px)';
/** Phone: one compact bar at the bottom, one sheet at a time (same condition as in style.css). */
export const isPhone = () => window.matchMedia('(max-width: 640px), (max-height: 480px) and (hover: none)').matches;
/** No hover (or no room for it): the object card opens on tap and is anchored at the bottom of the map. */
export const cardAnchored = () => isPhone() || window.matchMedia('(hover: none)').matches;
const read = (key: string): string | null => {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
};
const write = (key: string, v: string) => {
  try {
    localStorage.setItem(key, v);
  } catch {
    /* storage unavailable: the state is simply not remembered */
  }
};

export interface Layout {
  /** to call when the panel is rebuilt (it carries its own « Collapse » button) */
  buttonPanel(): HTMLButtonElement;
}

export function plugLayout(o: {app: HTMLElement; panel: HTMLElement; scene: HTMLElement; schema: HTMLElement; frameMap: HTMLElement}): Layout {
  const mq = window.matchMedia(NARROW);
  const category = () => (mq.matches ? 'etroit' : 'wide');
  const body = document.body;

  // ---- settings panel
  const open = h('button', {type: 'button', id: 'ouvrir-panneau', class: 'bouton-flottant', 'aria-controls': 'panneau', 'aria-expanded': 'false', title: trn('Show the settings')}, trn('☰ Settings'));
  o.frameMap.append(open);
  const background = h('div', {id: 'voile-panneau', 'aria-hidden': 'true'});
  o.app.append(background);
  const applyPanel = (folded: boolean, remember: boolean) => {
    body.classList.toggle('panneau-replie', folded);
    open.setAttribute('aria-expanded', String(!folded));
    for (const b of document.querySelectorAll('.replier-panneau')) b.setAttribute('aria-expanded', String(!folded));
    if (remember) write(`underparis.panneau.${category()}`, folded ? 'folded' : 'open');
  };
  const statePanel = () => {
    if (isPhone()) return true; // it would hide the whole map at each opening of the page
    const v = read(`underparis.panneau.${category()}`);
    return v ? v === 'folded' : mq.matches;
  };
  applyPanel(statePanel(), false);
  open.addEventListener('click', () => {
    applyPanel(false, true);
    (o.panel.querySelector('.replier-panneau') as HTMLElement | null)?.focus();
  });
  background.addEventListener('click', () => applyPanel(true, true));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && mq.matches && !body.classList.contains('panneau-replie')) {
      applyPanel(true, true);
      open.focus();
    }
  });
  mq.addEventListener('change', () => {
    applyPanel(statePanel(), false);
    applySchema();
  });

  // ---- track plan: collapse and size
  const toggleSchema = h('button', {type: 'button', class: 'schema-bascule', 'aria-controls': 'schema', title: trn('Collapse the track plan')}, '');
  o.schema.append(toggleSchema);
  const handle = h('div', {class: 'poignee-schema', role: 'separator', tabindex: '0', 'aria-label': trn('Resize the track plan (arrow keys)'), 'aria-controls': 'schema'});
  o.scene.insertBefore(handle, o.frameMap);
  const applySchema = () => {
    const folded = read(`underparis.schema.${category()}`) === 'folded';
    body.classList.toggle('schema-replie', folded);
    toggleSchema.textContent = folded ? (mq.matches ? trn('▲ Track plan') : '›') : mq.matches ? '▼' : '‹';
    toggleSchema.title = folded ? trn('Expand the track plan') : trn('Collapse the track plan');
    toggleSchema.setAttribute('aria-expanded', String(!folded));
    const size = Number(read(`underparis.schema.taille.${category()}`));
    if (size > 0) o.scene.style.setProperty('--schema-size', `${size}px`);
    else o.scene.style.removeProperty('--schema-size');
    handle.setAttribute('aria-orientation', mq.matches ? 'horizontal' : 'vertical');
  };
  applySchema();
  toggleSchema.addEventListener('click', () => {
    write(`underparis.schema.${category()}`, body.classList.contains('schema-replie') ? 'open' : 'folded');
    applySchema();
  });
  const fixSize = (px: number) => {
    const r = o.scene.getBoundingClientRect();
    const max = (mq.matches ? r.height : r.width) - 160;
    const v = Math.round(Math.max(200, Math.min(max, px)));
    o.scene.style.setProperty('--schema-size', `${v}px`);
    write(`underparis.schema.taille.${category()}`, String(v));
  };
  const currentSize = () => {
    const r = o.schema.getBoundingClientRect();
    return mq.matches ? r.height : r.width;
  };
  handle.addEventListener('pointerdown', e => {
    if (body.classList.contains('schema-replie')) return;
    e.preventDefault();
    handle.setPointerCapture(e.pointerId);
    const r = o.scene.getBoundingClientRect();
    const bouger = (ev: PointerEvent) => fixSize(mq.matches ? r.bottom - ev.clientY : ev.clientX - r.left);
    const finir = () => {
      handle.removeEventListener('pointermove', bouger);
      handle.removeEventListener('pointerup', finir);
      body.classList.remove('redimensionne');
    };
    body.classList.add('redimensionne');
    handle.addEventListener('pointermove', bouger);
    handle.addEventListener('pointerup', finir);
  });
  handle.addEventListener('keydown', e => {
    const step = e.shiftKey ? 80 : 24;
    const plus = mq.matches ? ['ArrowUp'] : ['ArrowRight'];
    const minus = mq.matches ? ['ArrowDown'] : ['ArrowLeft'];
    if (plus.includes(e.key)) fixSize(currentSize() + step);
    else if (minus.includes(e.key)) fixSize(currentSize() - step);
    else return;
    e.preventDefault();
  });

  return {
    buttonPanel() {
      const b = h('button', {type: 'button', class: 'replier-panneau', 'aria-controls': 'panneau', 'aria-expanded': String(!body.classList.contains('panneau-replie')), title: trn('Collapse the settings (Esc on small screens)')}, trn('‹ Collapse'));
      b.addEventListener('click', () => {
        applyPanel(true, true);
        open.focus();
      });
      return b;
    }
  };
}

function h<K extends keyof HTMLElementTagNameMap>(display_name: K, attrs: Record<string, string>, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(display_name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text) e.textContent = text;
  return e;
}
