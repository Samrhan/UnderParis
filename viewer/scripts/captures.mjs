// Playwright captures of the three map modes and loading check.
//
//   npm run captures          (builds the map, then runs this script)
//   node scripts/captures.mjs (reuses viewer/dist if it exists, otherwise builds)
//
// Serves viewer/dist on 127.0.0.1 (free port), opens each mode in a driven browser, waits for
// window.__underparis.pret, records console, page and network errors, saves
// reports/captures/<mode>.png and writes reports/viewer_check.json.
// This file only contains what the browser actually rendered: no figure is fixed here.
import {createServer} from 'node:http';
import {spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, statSync, writeFileSync} from 'node:fs';
import {dirname, extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright-core';

const VIEWER = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = resolve(VIEWER, '..');
const DIST = join(VIEWER, 'dist');
const CAPTURES = join(ROOT, 'reports', 'captures');
const CHECK = join(ROOT, 'reports', 'viewer_check.json');
const MODES = ['overview', 'station', 'tracks'];
const LAYERS = ['metro', 'rer', 'pedestrian', 'quarries', 'sewers', 'catacombs'];
const DELAY_PRET_MS = 120_000;

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.geojson': 'application/geo+json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.bin': 'application/octet-stream', '.map': 'application/json'
};

function buildIfNeed() {
  if (existsSync(join(DIST, 'index.html'))) return;
  console.log('viewer/dist missing: building (npm run build)…');
  const r = spawnSync('npm', ['run', 'build'], {cwd: VIEWER, stdio: 'inherit'});
  if (r.status !== 0) throw new Error('building the map failed');
}

function servir() {
  const server = createServer((req, res) => {
    const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    let file = normalize(join(DIST, path));
    if (file !== DIST && !file.startsWith(DIST + sep)) {
      res.writeHead(403).end();
      return;
    }
    if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
    if (!existsSync(file)) {
      res.writeHead(404, {'content-type': 'text/plain; charset=utf-8'}).end('not_found');
      return;
    }
    res.writeHead(200, {'content-type': TYPES[extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store'});
    res.end(readFileSync(file));
  });
  return new Promise(ok => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function launchBrowser() {
  const args = ['--ignore-gpu-blocklist', '--enable-webgl', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'];
  const trials = [
    {display_name: 'Chrome installed', options: {channel: 'chrome', headless: true, args}},
    {display_name: 'Playwright Chromium', options: {headless: true, args}}
  ];
  const failures = [];
  for (const e of trials) {
    try {
      const browser = await chromium.launch(e.options);
      console.log(`driven browser: ${e.display_name} ${browser.version()}`);
      return browser;
    } catch (err) {
      failures.push(`${e.display_name} : ${String(err.message).split('\n')[0]}`);
    }
  }
  throw new Error(`no drivable browser.\n  ${failures.join('\n  ')}\n  Install Google Chrome, or « npx playwright-core install chromium ».`);
}

// Additional captures in a narrow window (panel collapsed by default, track plan under the 3D view):
// saved under a separate name, outside reports/viewer_check.json (whose format does not change).
const NARROW = [
  {mode: 'station', display_name: 'narrow_station', width: 800, height: 1000},
  {mode: 'tracks', display_name: 'narrow_tracks', width: 800, height: 1000}
];

// Phone (touch screen, no hover): the card opens on tap and stays short, the bottom bar opens one sheet at a time.
const PHONE = {width: 390, height: 720, touch: true};
const PHONES = [
  {
    ...PHONE, mode: 'overview', display_name: 'phone_card',
    action: async page => {
      await page.evaluate(() => window.__map.jumpTo({center: [2.3958, 48.8484], zoom: 15, pitch: 58}));
      await page.waitForTimeout(1500);
      // a tap on the first object met while going down the middle of the map
      for (let y = 330; y < 560; y += 12) {
        await page.touchscreen.tap(182, y);
        await page.waitForTimeout(400);
        if (await page.locator('#infobulle.ancree').isVisible()) break;
      }
      if (!(await page.locator('#infobulle.ancree').isVisible())) throw new Error('no card after a tap on an object');
      if (await page.locator('#infobulle dl').isVisible()) throw new Error('card details not folded');
    }
  },
  {
    ...PHONE, mode: 'overview', display_name: 'phone_legend', query: 'color=depth',
    action: async page => {
      await page.locator('.barre-mobile button').nth(1).tap();
      await page.locator('.barre-mobile button').nth(0).tap();
      if (await page.locator('.vues').isVisible()) throw new Error('two sheets open at the same time');
    }
  },
  {...PHONE, mode: 'overview', display_name: 'phone_profile', query: 'profile=M14'},
  {...PHONE, mode: 'tracks', display_name: 'phone_tracks', query: 'station=nation'}
];

// Large hubs in station mode (deep link `&hub=<id>`): additional captures, outside viewer_check.json.
const HUBS = ['gare_de_lyon', 'gare_du_nord', 'saint_lazare_auber_opera'].map(id => ({mode: 'station', display_name: `hub_${id}`, query: `hub=${id}`}));
// Stations whose interior is modelled outside the large hubs (deep link `&station=<id>`): one « complet », one
// « fragments »; additional captures, outside viewer_check.json.
const STATIONS = ['porte_maillot', 'gambetta'].map(id => ({mode: 'station', display_name: `station_${id}`, query: `station=${id}`}));

// Depth reading (additional captures, outside viewer_check.json): colour by depth, long
// profile of a line with the cursor on a station, view from below a hub.
const READING = [
  {mode: 'overview', display_name: 'depth_color', query: 'color=depth'},
  // interface in English (?lang=en): same map, panel and tooltips in English
  {mode: 'station', display_name: 'english_interface', query: 'lang=en&hub=gare_de_lyon'},
  {
    mode: 'overview', display_name: 'section_line', query: 'color=depth&profile=M14',
    action: async page => {
      const r = await page.locator('.profil-cadre').boundingBox();
      if (r) await page.mouse.move(r.x + r.width * 0.36, r.y + r.height * 0.7);
      await page.waitForTimeout(1500);
    }
  },
  {
    mode: 'station', display_name: 'station_below_depth', query: 'color=depth',
    action: async page => {
      await page.keyboard.press('4');
      await page.waitForFunction(() => window.__map.getPitch() > 120, null, {timeout: 60_000});
      await page.waitForTimeout(3000);
    }
  }
];

// Catacombs (public route): oblique view from the south-south-west, from the exit (avenue René-Coty) towards place
// Denfert-Rochereau, in station mode (Denfert-Rochereau station). Without hover: the highlight would whiten the
// gallery. Outside viewer_check.json.
const CATACOMBS = {
  mode: 'station', display_name: 'catacombs', query: 'station=denfert_rochereau',
  action: async page => {
    await page.evaluate(() => window.__map.jumpTo({center: [2.3335, 48.8317], zoom: 16.55, pitch: 58, bearing: 15}));
    await page.waitForTimeout(2500);
  }
};

async function capture(browser, base, mode, {display_name = mode, width = 1600, height = 1000, query = '', action = null, touch = false} = {}) {
  const context = await browser.newContext({viewport: {width: width, height: height}, deviceScaleFactor: 1, locale: 'fr-FR', hasTouch: touch, isMobile: touch});
  // the first-use tip (gestures) would hide part of the map: marked as already seen
  await context.addInitScript(() => {
    try {
      localStorage.setItem('underparis.astuce.vue', '1');
    } catch {
      /* rien */
    }
  });
  const page = await context.newPage();
  const errors = [];
  const note = t => {
    if (!errors.includes(t)) errors.push(t);
  };
  page.on('console', msg => {
    if (msg.type() === 'error') note(`console : ${msg.text()}`);
  });
  page.on('pageerror', err => note(`page : ${err.message}`));
  page.on('requestfailed', req => note(`network: ${req.url().replace(base, '')} — ${req.failure()?.errorText ?? 'failed'}`));
  page.on('response', rep => {
    if (rep.status() >= 400) note(`network: ${rep.url().replace(base, '')} — HTTP ${rep.status()}`);
  });
  // the map is offline by default: any request to the outside is an error
  page.on('request', req => {
    if (!req.url().startsWith(base) && !req.url().startsWith('data:') && !req.url().startsWith('blob:')) note(`external request: ${req.url()}`);
  });

  let state = null;
  try {
    await page.goto(`${base}/?mode=${mode}${query ? '&' + query : ''}`, {waitUntil: 'load'});
    await page.waitForFunction(() => window.__underparis && window.__underparis.pret === true, null, {timeout: DELAY_PRET_MS});
    if (mode === 'tracks') {
      // shows the mode's own feature: the routes of a switch, if there is one in the diagram
      const clicked = await page.evaluate(() => {
        const frame = document.querySelector('.schema-cadre');
        const ronds = [...document.querySelectorAll('.schema-cadre .aiguillage')];
        if (!frame || !ronds.length) return false;
        const r = frame.getBoundingClientRect();
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        const of = e => {
          const b = e.getBoundingClientRect();
          return Math.hypot(b.left + b.width / 2 - cx, b.top + b.height / 2 - cy);
        };
        ronds.sort((a, b) => of(a) - of(b));
        ronds[0].dispatchEvent(new MouseEvent('click', {bubbles: true}));
        return true;
      });
      if (clicked) await page.waitForTimeout(400);
    }
    if (action) await action(page);
    await page.waitForTimeout(1200); // lets the last frames settle
    state = await page.evaluate(() => JSON.parse(JSON.stringify(window.__underparis)));
    // what an error-free console does not say: drawings without geometry, page wider than the screen
    const faults = await page.evaluate(() => {
      const out = [];
      const empty = document.querySelectorAll('svg path:not([d])').length;
      if (empty) out.push(`${empty} svg path(s) without « d »`);
      if (document.documentElement.scrollWidth > window.innerWidth) out.push(`page wider than the window (${document.documentElement.scrollWidth} px)`);
      const profile = document.getElementById('profile');
      if (profile && !profile.hidden && getComputedStyle(profile).position !== 'absolute') out.push('long profile without its style');
      return out;
    });
    faults.forEach(note);
  } catch (err) {
    note(`chargement : ${String(err.message).split('\n')[0]}`);
    state = await page.evaluate(() => (window.__underparis ? JSON.parse(JSON.stringify(window.__underparis)) : null)).catch(() => null);
  }
  for (const e of state?.errors ?? []) note(`application: ${e}`);
  if (state && state.mode !== mode) note(`mode shown « ${state.mode} » instead of « ${mode} »`);
  const image = join(CAPTURES, `${display_name}.png`);
  await page.screenshot({path: image}).catch(err => note(`capture : ${err.message}`));
  await context.close();
  return {errors, layers: state?.stats?.layers ?? {}, image};
}

async function main() {
  buildIfNeed();
  if (!existsSync(join(DIST, 'data', 'manifest.json'))) {
    console.warn('! viewer/dist/data/manifeste.json missing: run « uv run python -m pipeline.export.tiles » then « npm run build ».');
  }
  mkdirSync(CAPTURES, {recursive: true});
  const server = await servir();
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await launchBrowser();
  const result = {modes: {}, layers: Object.fromEntries(LAYERS.map(c => [c, 0]))};
  try {
    for (const mode of MODES) {
      const r = await capture(browser, base, mode);
      result.modes[mode] = {errors: r.errors};
      for (const c of LAYERS) result.layers[c] = Math.max(result.layers[c], Number(r.layers[c]) || 0);
      const size = existsSync(r.image) ? statSync(r.image).size : 0;
      console.log(`${mode.padEnd(9)} errors: ${r.errors.length}  rendered: ${LAYERS.map(c => `${c}=${Number(r.layers[c]) || 0}`).join(' ')}  capture: ${(size / 1024).toFixed(0)} kB`);
      for (const e of r.errors) console.log(`    - ${e}`);
    }
    for (const e of [...NARROW, ...PHONES]) {
      const r = await capture(browser, base, e.mode, e);
      const size = existsSync(r.image) ? statSync(r.image).size : 0;
      console.log(`${e.display_name} (${e.width} x ${e.height}) errors: ${r.errors.length}  capture: ${(size / 1024).toFixed(0)} kB`);
      for (const x of r.errors) console.log(`    - ${x}`);
    }
    for (const e of [...HUBS, ...STATIONS, ...READING, CATACOMBS]) {
      const r = await capture(browser, base, e.mode, e);
      const size = existsSync(r.image) ? statSync(r.image).size : 0;
      console.log(`${e.display_name} errors: ${r.errors.length}  rendered: ${LAYERS.map(c => `${c}=${Number(r.layers[c]) || 0}`).join(' ')}  capture: ${(size / 1024).toFixed(0)} kB`);
      for (const x of r.errors) console.log(`    - ${x}`);
    }
  } finally {
    await browser.close();
    server.close();
  }
  writeFileSync(CHECK, JSON.stringify(result, null, 2) + '\n');
  console.log(`written: ${CHECK}`);
  const empty = LAYERS.filter(c => result.layers[c] < 1);
  if (empty.length) console.log(`layers with no rendered object: ${empty.join(', ')} (missing from the exported data or hidden)`);
  const nErrors = MODES.reduce((s, mo) => s + result.modes[mo].errors.length, 0);
  process.exitCode = nErrors ? 1 : 0;
}

main().catch(err => {
  console.error(`captures : ${err.message}`);
  process.exitCode = 2;
});
