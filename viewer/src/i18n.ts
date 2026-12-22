// Interface language: French by default, English on request (panel toggle, or ?lang=en in the address).
// The choice is kept in localStorage. Texts are written in English in the code; FR / FR_T give the French.
import {FR, FR_T} from './i18n_fr';

export type Lang = 'fr' | 'en';
const KEY = 'underparis.lang';

function initial(): Lang {
  const q = new URLSearchParams(location.search).get('lang');
  if (q === 'en' || q === 'fr') return q;
  try {
    return localStorage.getItem(KEY) === 'en' ? 'en' : 'fr';
  } catch {
    return 'fr';
  }
}

export const lang: Lang = initial();
document.documentElement.lang = lang;

/** Switches the language: remembered, then the page reloads (texts are built once). */
export function setLang(l: Lang): void {
  try {
    localStorage.setItem(KEY, l);
  } catch { /* private mode: the address parameter still works */ }
  const u = new URL(location.href);
  if (l === 'fr') u.searchParams.delete('lang'); else u.searchParams.set('lang', l);
  location.href = u.toString();
}

/** Text of the interface in the current language (the English text is the key). */
export function trn(s: string): string {
  return lang === 'fr' ? (FR[s] ?? s) : s;
}

let dataFr: Record<string, string> = {};
/** French of the texts written in English in the data (texts_fr.json, pipeline.export.french_texts), given at loading. */
export function setDataTexts(texts: Record<string, string>): void {
  dataFr = texts;
}
/** Text of the data (name, documented text, caption…) in the current language. */
export function dataText(s: string): string {
  return lang === 'fr' ? (dataFr[s] ?? s) : s;
}

/** Tagged template: trl`… ${x} …`, translated as a whole with the same slots. */
export function trl(strings: TemplateStringsArray, ...values: unknown[]): string {
  const f = lang === 'fr' ? FR_T[strings.join('\u0001')] : undefined;
  const parts = !f ? strings : Array.isArray(f) ? f : f.p;
  const vals = !f || Array.isArray(f) ? values : f.o.map(i => values[i]);   // French slots may come in another order
  let out = '';
  parts.forEach((p, i) => {
    out += p;
    if (i < vals.length) out += String(vals[i]);
  });
  return out;
}
