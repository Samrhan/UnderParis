/**
 * Orientation control: rotate around the vertical, tilt, and go under the network.
 * Beyond 90° of tilt the camera is below the reference level and looks up:
 * the structures are seen from below.
 */
import type {IControl, Map as Map} from 'maplibre-gl';
import {trn} from './i18n';

/** maximum tilt: 90° = horizontal, 180° = vertical under the network */
export const INCLINATION_MAX = 155;
const ABOVE = 58, BELOW = 125, STEP_ROTATION = 30, STEP_TOGGLE = 15;

/**
 * MapLibre keeps its camera above level zero: the tilt stops at 90° as long as the centre of the view is on the
 * ground. To go below, the centre of the base map view is raised (deck.gl, for its part, always aims at level
 * zero: the 3D scene does not move). The base map would then be offset: its layers are hidden in the meantime.
 */
const THRESHOLD_RAISING = 88, RAISING_M = 400_000;

export class CheckOrientation implements IControl {
  private el?: HTMLElement;
  private map?: Map;
  private buttonBelow?: HTMLButtonElement;
  private raised = false;
  /** an animation started from here rises towards the underside: the centre stays raised until it ends */
  private inAscent = false;
  private readonly follow = () => {
    const c = this.map;
    if (c) this.raise(c.getPitch() >= THRESHOLD_RAISING || this.inAscent);
    this.refresh();
  };
  private readonly endMovement = () => {
    this.inAscent = false;
    this.follow();
  };

  /** @param couchesFond base map layers to hide when the view goes below the horizon */
  constructor(private readonly layersBackground: string[] = []) {}

  private raise(yes: boolean) {
    const c = this.map;
    if (!c || yes === this.raised) return;
    this.raised = yes;
    c.setCenterClampedToGround(!yes);
    c.setCenterElevation(yes ? RAISING_M : 0);
    for (const id of this.layersBackground)
      if (c.getLayer(id)) c.setLayoutProperty(id, 'visibility', yes ? 'none' : 'visible');
    // Raised centre: MapLibre gestures (drag, wheel, keyboard) move the view disproportionately.
    // They are disabled and replaced by those of this control, which go through `jumpTo`.
    // (double-click is handled by the map itself: recentring on the targeted object, see main.ts)
    for (const g of [c.dragPan, c.dragRotate, c.scrollZoom, c.keyboard, c.touchZoomRotate, c.touchPitch, c.boxZoom])
      if (yes) g.disable();
      else g.enable();
  }

  // ---- gestes sous l'horizon ----
  private gesture?: {id: number; x: number; y: number; pivot: boolean};

  private readonly support = (e: PointerEvent) => {
    const c = this.map;
    if (!c || !this.raised || (e.target as HTMLElement).closest('.maplibregl-ctrl')) return;
    this.gesture = {id: e.pointerId, x: e.clientX, y: e.clientY, pivot: e.button === 2 || e.ctrlKey || e.shiftKey};
    c.getContainer().setPointerCapture(e.pointerId);
    e.preventDefault();
  };

  private readonly slides = (e: PointerEvent) => {
    const c = this.map, g = this.gesture;
    if (!c || !g || e.pointerId !== g.id) return;
    const dx = e.clientX - g.x, dy = e.clientY - g.y;
    g.x = e.clientX;
    g.y = e.clientY;
    if (g.pivot) {
      // same directions as MapLibre: dragging right rotates, dragging up tilts further
      c.jumpTo({bearing: c.getBearing() + dx * 0.5, pitch: Math.max(0, Math.min(INCLINATION_MAX, c.getPitch() - dy * 0.35))});
      return;
    }
    // panning: the content follows the pointer; below the horizon, the top of the screen points backwards
    const ctr = c.getCenter(), cap = (c.getBearing() * Math.PI) / 180, inc = (c.getPitch() * Math.PI) / 180;
    const mpp = (78271.517 * Math.cos((ctr.lat * Math.PI) / 180)) / 2 ** c.getZoom();
    const sens = Math.cos(inc) >= 0 ? 1 : -1, stretched = 1 / Math.max(0.35, Math.abs(Math.cos(inc)));
    const east = mpp * (-dx * Math.cos(cap) + sens * stretched * dy * Math.sin(cap));
    const north = mpp * (dx * Math.sin(cap) + sens * stretched * dy * Math.cos(cap));
    c.jumpTo({center: [ctr.lng + east / (111320 * Math.cos((ctr.lat * Math.PI) / 180)), ctr.lat + north / 110540]});
  };

  private readonly released = (e: PointerEvent) => {
    if (this.gesture?.id !== e.pointerId) return;
    this.gesture = undefined;
    this.map?.getContainer().releasePointerCapture(e.pointerId);
  };

  private readonly wheel = (e: WheelEvent) => {
    const c = this.map;
    if (!c || !this.raised || (e.target as HTMLElement).closest('.maplibregl-ctrl')) return;
    e.preventDefault();
    c.jumpTo({zoom: Math.max(c.getMinZoom(), Math.min(c.getMaxZoom(), c.getZoom() - e.deltaY / 400))});
  };

  private readonly key = (e: KeyboardEvent) => {
    const c = this.map;
    if (!c || !this.raised || (e.target as HTMLElement).closest('input, select, textarea, button')) return;
    const step = e.shiftKey ? 1 : 0;
    if (e.key === 'ArrowLeft' && step) this.rotate(-15);
    else if (e.key === 'ArrowRight' && step) this.rotate(15);
    else if (e.key === 'ArrowUp' && step) this.toggle(10);
    else if (e.key === 'ArrowDown' && step) this.toggle(-10);
    else if (e.key === '+' || e.key === '=') c.jumpTo({zoom: Math.min(c.getMaxZoom(), c.getZoom() + 0.5)});
    else if (e.key === '-') c.jumpTo({zoom: Math.max(c.getMinZoom(), c.getZoom() - 0.5)});
    else return;
    e.preventDefault();
  };

  private readonly menu = (e: Event) => {
    if (this.raised) e.preventDefault();
  };

  onAdd(map: Map): HTMLElement {
    this.map = map;
    const el = (this.el = document.createElement('div'));
    el.className = 'maplibregl-ctrl maplibregl-ctrl-group ctrl-orientation';
    el.setAttribute('role', 'group');
    el.setAttribute('aria-label', trn('View orientation'));
    const button = (text: string, title: string, action: () => void) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = text;
      b.title = title;
      b.setAttribute('aria-label', title);
      b.addEventListener('click', action);
      el.appendChild(b);
      return b;
    };
    button('↺', trn('Rotate left (Shift + ←, or right-click + drag)'), () => this.rotate(-STEP_ROTATION));
    button('↻', trn('Rotate right (Shift + →, or right-click + drag)'), () => this.rotate(STEP_ROTATION));
    button('⤒', trn('Tilt to a top view (Shift + ↓)'), () => this.toggle(-STEP_TOGGLE));
    button('⤓', trn('Tilt towards the horizon then under the network (Shift + ↑)'), () => this.toggle(STEP_TOGGLE));
    this.buttonBelow = button(trn('Below'), '', () => {
      this.tilt(map.getPitch() > 90 ? ABOVE : BELOW, 900);
    });
    this.buttonBelow.classList.add('ctrl-orientation-texte');
    const container = map.getContainer();
    container.addEventListener('pointerdown', this.support, true);
    container.addEventListener('pointermove', this.slides);
    container.addEventListener('pointerup', this.released);
    container.addEventListener('pointercancel', this.released);
    container.addEventListener('wheel', this.wheel, {passive: false});
    container.addEventListener('keydown', this.key);
    container.addEventListener('contextmenu', this.menu);
    map.on('pitch', this.follow);
    map.on('moveend', this.endMovement);
    this.refresh();
    return el;
  }

  onRemove(): void {
    const container = this.map?.getContainer();
    container?.removeEventListener('pointerdown', this.support, true);
    container?.removeEventListener('pointermove', this.slides);
    container?.removeEventListener('pointerup', this.released);
    container?.removeEventListener('pointercancel', this.released);
    container?.removeEventListener('wheel', this.wheel);
    container?.removeEventListener('keydown', this.key);
    container?.removeEventListener('contextmenu', this.menu);
    this.map?.off('pitch', this.follow);
    this.map?.off('moveend', this.endMovement);
    cancelAnimationFrame(this.anim);
    this.el?.remove();
    this.map = undefined;
  }

  private anim = 0;

  /**
   * Progressive tilt. No `easeTo`: with a raised centre, MapLibre animations stop at the horizon
   * (they bring the camera back « above the ground »); `jumpTo` frame by frame does not have this limit.
   */
  private tilt(target: number, duration: number) {
    const c = this.map;
    if (!c) return;
    cancelAnimationFrame(this.anim);
    this.inAscent = target >= THRESHOLD_RAISING;
    if (this.inAscent) this.raise(true);
    const departure = c.getPitch(), t0 = performance.now();
    const step = (t: number) => {
      const k = Math.min(1, (t - t0) / duration), e = k * k * (3 - 2 * k);
      c.jumpTo({pitch: departure + (target - departure) * e});
      if (k < 1) this.anim = requestAnimationFrame(step);
      else this.endMovement();
    };
    this.anim = requestAnimationFrame(step);
  }

  private rotate(of: number) {
    const c = this.map;
    if (!c) return;
    if (!this.raised) {
      c.easeTo({bearing: c.getBearing() + of, duration: 350});
      return;
    }
    cancelAnimationFrame(this.anim);
    const departure = c.getBearing(), t0 = performance.now();
    const step = (t: number) => {
      const k = Math.min(1, (t - t0) / 350), e = k * k * (3 - 2 * k);
      c.jumpTo({bearing: departure + of * e});
      if (k < 1) this.anim = requestAnimationFrame(step);
    };
    this.anim = requestAnimationFrame(step);
  }

  /** Is a below-horizon view (raised centre, custom gestures) in progress? */
  get underHorizon(): boolean {
    return this.raised;
  }

  /**
   * Smooth transition to a view (tilt, bearing, centre, zoom), above as well as below the horizon.
   * Frame by frame with `jumpTo` (see `incliner`); the bearing takes the shortest path.
   */
  goA(target: {pitch?: number; bearing?: number; center?: [number, number]; zoom?: number}, duration = 800) {
    const c = this.map;
    if (!c) return;
    cancelAnimationFrame(this.anim);
    const p0 = c.getPitch(), b0 = c.getBearing(), z0 = c.getZoom();
    const ctr = c.getCenter();
    const p1 = target.pitch ?? p0, z1 = target.zoom ?? z0;
    let db = (target.bearing ?? b0) - b0;
    db = ((((db + 180) % 360) + 360) % 360) - 180;
    const [x1, y1] = target.center ?? [ctr.lng, ctr.lat];
    this.inAscent = p1 >= THRESHOLD_RAISING;
    if (this.inAscent) this.raise(true);
    const t0 = performance.now();
    // reduced motion requested by the system: brief transition, but never a single jump (crossing the horizon
    // at once lets MapLibre clamp the tilt)
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) duration = Math.min(duration, 200);
    const step = (t: number) => {
      const k = Math.max(0, Math.min(1, (t - t0) / duration)), e = k * k * (3 - 2 * k);
      c.jumpTo({pitch: p0 + (p1 - p0) * e, bearing: b0 + db * e, zoom: z0 + (z1 - z0) * e, center: [ctr.lng + (x1 - ctr.lng) * e, ctr.lat + (y1 - ctr.lat) * e]});
      if (k < 1) this.anim = requestAnimationFrame(step);
      else this.endMovement();
    };
    this.anim = requestAnimationFrame(step);
  }

  private toggle(of: number) {
    const c = this.map;
    if (c) this.tilt(Math.max(0, Math.min(INCLINATION_MAX, c.getPitch() + of)), 350);
  }

  private refresh() {
    const b = this.buttonBelow, c = this.map;
    if (!b || !c) return;
    const below = c.getPitch() > 90;
    b.textContent = below ? trn('Above') : trn('Below');
    b.title = below ? trn('Back to the top view') : trn('Go under the network and look up');
    b.setAttribute('aria-label', b.title);
    b.setAttribute('aria-pressed', String(below));
  }
}
