// Sewing Lab, the biggest mould that fits: the largest thickness, length and width at which every seam still closes.
// It keeps the proportions of the mould you have: all three are scaled together as far as they go, then each is raised a
// step at a time until raising any of them makes the mould too big. (Going for the most foam instead gives 40 mm foam at
// 80% width.) Only the search is here; `fits` does the sewing.
export const LIMITS = { thick: [4, 50], length: [70, 130], width: [70, 130] }; // the same as the sliders
export const STEP = { thick: .5, length: 1, width: 1 };
const KEYS = ['thick', 'length', 'width'];

/* from: { thick, length, width } to start at. fits(size) -> Promise<boolean>. lanes: how many run at once.
   tried(count) reports progress. Returns the size, or null if nothing fits. */
export async function biggestMould(from, fits, lanes = 4, tried = () => {}) {
  const seen = new Map(); let count = 0;
  const test = s => { const k = KEYS.map(x => s[x]).join(' '); if (!seen.has(k)) seen.set(k, fits(s).then(ok => { tried(++count); return ok; })); return seen.get(k); };
  const inside = s => KEYS.every(k => s[k] >= LIMITS[k][0] && s[k] <= LIMITS[k][1]);
  const scaled = pc => Object.fromEntries(KEYS.map(k => [k, Math.floor(from[k] * pc / 100 / STEP[k] + 1e-6) * STEP[k]]));
  // all three together, in whole percents: split the range among the lanes, keep the part where it stops fitting
  const range = []; for (let pc = 20; pc <= 300; pc++) if (inside(scaled(pc))) range.push(pc);
  if (!range.length) return null;
  let lo = -1, hi = range.length; // range[lo] fits, range[hi] doesn't
  while (hi - lo > 1) {
    const n = Math.min(lanes, hi - lo - 1), at = [...new Set(Array.from({ length: n }, (_, i) => lo + Math.max(1, Math.round((hi - lo) * (i + 1) / (n + 1)))))].filter(i => i > lo && i < hi), ok = await Promise.all(at.map(i => test(scaled(range[i]))));
    const bad = ok.indexOf(false); if (bad >= 0) hi = at[bad]; const last = bad < 0 ? at.length - 1 : bad - 1; if (last >= 0) lo = at[last];
  }
  if (lo < 0) return null;
  let best = scaled(range[lo]);
  for (let open = [...KEYS]; open.length;) { // then one at a time, in turn
    const up = open.map(k => ({ ...best, [k]: best[k] + STEP[k] })), ok = await Promise.all(up.map(s => inside(s) ? test(s) : false));
    open = open.filter((_, i) => ok[i]); if (!open.length) break;
    const all = open.reduce((s, k) => ({ ...s, [k]: s[k] + STEP[k] }), best);
    if (open.length > 1 && await test(all)) best = all; else { best = { ...best, [open[0]]: best[open[0]] + STEP[open[0]] }; open.push(open.shift()); }
  }
  return best;
}
