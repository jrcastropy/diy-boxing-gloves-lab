// Sewing Lab, Draw color: lines that split a leather into areas of different colours. Nothing here changes the pattern.
//   colours { lines: [line], areas: { side string: '#rrggbb' } }
//   line    { from, to, a: [{ q, h }] }: the pen's points in mm (as in edit.js), from and to say where its ends are on the DXF's
//           outline (0..1 round it), so the line follows the leather when the outline is edited
// Every line has two sides, 1 and 0. An area is named by its side of each line in turn, such as '01'; an undivided piece is ''.
// No DOM here, so scripts/test_sewing.mjs can run it.
import { at, endU, spanOf, inside, nearestU, fracAt } from './pattern.js';
import { drawnCurves } from './edit.js';

const OUT = 1.5; // mm the areas reach past the cut line, so the colour runs right to the edge
const HEX = /^#[0-9a-f]{6}$/i, num = v => Number.isFinite(v), pt = q => Array.isArray(q) && q.length === 2 && q.every(num);
export const validColours = c => !!c && Array.isArray(c.lines) && !!c.areas && typeof c.areas === 'object' && Object.entries(c.areas).every(([k, v]) => /^[01]*$/.test(k) && HEX.test(v)) && c.lines.every(l => num(l?.from) && num(l.to) && Array.isArray(l.a) && l.a.length > 1 && l.a.every(p => pt(p?.q) && (p.h == null || pt(p.h))));

export const makeLine = (P, anchors) => ({ from: fracAt(P, nearestU(P, anchors[0].q).u), to: fracAt(P, nearestU(P, anchors.at(-1).q).u), a: anchors.map(({ q, h }) => ({ q: [...q], h: h ? [...h] : null })) });
// The line's points where they are on this outline: turned and scaled as a whole if its ends have moved.
export function placed(P, l) {
  const a = l.a[0].q, b = l.a.at(-1).q, A = at(P, endU(P, { f: l.from })), B = at(P, endU(P, { f: l.to })), u = [b[0] - a[0], b[1] - a[1]], v = [B[0] - A[0], B[1] - A[1]], d = u[0] ** 2 + u[1] ** 2 || 1;
  const c = (u[0] * v[0] + u[1] * v[1]) / d, s = (u[0] * v[1] - u[1] * v[0]) / d, turn = ([x, y]) => [c * x - s * y, s * x + c * y];
  return l.a.map(({ q, h }) => { const t = turn([q[0] - a[0], q[1] - a[1]]); return { q: [A[0] + t[0], A[1] + t[1]], h: h && turn(h) }; });
}
export const linePts = anchors => drawnCurves(anchors).flatMap((c, k, all) => Array.from({ length: k === all.length - 1 ? 25 : 24 }, (_, i) => { const t = i / 24, u = 1 - t; return [0, 1].map(j => u * u * u * c[0][j] + 3 * u * u * t * c[1][j] + 3 * u * t * t * c[2][j] + t * t * t * c[3][j]); }));
// Side 1 of a line, as a closed shape: along the line, then back round the outline, a little outside it.
function sideOne(P, l) {
  const [a, b] = spanOf(P, { from: { f: l.to }, to: { f: l.from } }), n = Math.max(2, Math.ceil((b - a) / 2)), out = linePts(placed(P, l));
  for (let i = 0; i <= n; i++) { const u = a + (b - a) * i / n, p = at(P, u), q = at(P, u - .5), r = at(P, u + .5), d = Math.hypot(r[0] - q[0], r[1] - q[1]) || 1; out.push([p[0] + (r[1] - q[1]) / d * OUT, p[1] - (r[0] - q[0]) / d * OUT]); }
  return out;
}
const known = new WeakMap(); // the last answer for each outline: asked for on every redraw
/* The areas a piece is split into: { sides: [closed shapes], areas: [{ key, n, mid }] }, n: how big (in samples), mid: a spot inside */
export function split(P, lines) {
  const id = JSON.stringify(lines), was = known.get(P); if (was?.id === id) return was;
  const sides = lines.map(l => sideOne(P, l)), step = Math.max(1, (P.box[2] - P.box[0]) / 90, (P.box[3] - P.box[1]) / 90), found = new Map();
  for (let y = P.box[1] + step / 2; y < P.box[3]; y += step) for (let x = P.box[0] + step / 2; x < P.box[2]; x += step) { const q = [x, y]; if (!inside(P, q)) continue; const k = keyAt(sides, q); found.has(k) ? found.get(k).push(q) : found.set(k, [q]); }
  const areas = [...found].map(([key, qs]) => { const c = [0, 1].map(j => qs.reduce((s, q) => s + q[j], 0) / qs.length), off = q => Math.hypot(q[0] - c[0], q[1] - c[1]); return { key, n: qs.length, mid: qs.reduce((b, q) => off(q) < off(b) ? q : b) }; }).sort((a, b) => a.key < b.key ? -1 : 1);
  const now = { id, sides, areas }; known.set(P, now); return now;
}
export const keyAt = (sides, q) => sides.map(pts => inside({ pts }, q) ? 1 : 0).join('');
// An area's colour. One that has only just appeared (a line was moved across another) takes after the most similar one.
export function colourOf(c, key, usual) {
  if (c.areas[key]) return c.areas[key]; let best = usual, d = Infinity;
  for (const k in c.areas) { if (k.length !== key.length) continue; let n = 0; for (let i = 0; i < k.length; i++) if (k[i] !== key[i]) n++; if (n < d) { d = n; best = c.areas[k]; } } return best;
}
// A new line: the smaller part of every area it cuts gets the new colour. Areas it doesn't cut keep theirs. null if it cuts nothing.
export function addLine(P, c, line, colour, usual) {
  const lines = [...c.lines, line], { areas } = split(P, lines), size = Object.fromEntries(areas.map(a => [a.key, a.n])), out = {}; let cut = false;
  for (const { key } of areas) { const old = key.slice(0, -1), n = [size[old + '0'] || 0, size[old + '1'] || 0], small = n[0] <= n[1] ? '0' : '1', both = n[0] && n[1]; if (both) cut = true; out[key] = both && key.at(-1) === small ? colour : colourOf(c, old, usual); }
  return cut ? { lines, areas: out } : null;
}
// Without line i: where two areas become one, the bigger one's colour wins.
export function dropLine(P, c, i, usual) {
  const out = {}, big = {}; for (const { key, n } of split(P, c.lines).areas) { const k = key.slice(0, i) + key.slice(i + 1); if (n > (big[k] || 0)) { big[k] = n; out[k] = colourOf(c, key, usual); } }
  return { lines: c.lines.filter((_, k) => k !== i), areas: out };
}
/* Fills the areas on a canvas. put: mm -> canvas. shade(colour) can change the colours. The outline itself isn't cut out here. */
export function paint(ctx, P, c, usual, put, shade = x => x) {
  const { sides, areas } = split(P, c.lines), b = P.box, m = 20, frame = [[b[0] - m, b[1] - m], [b[2] + m, b[1] - m], [b[2] + m, b[3] + m], [b[0] - m, b[3] + m]].map(put), shapes = sides.map(s => s.map(put));
  const trace = pts => { pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); };
  for (const { key } of areas.length ? areas : [{ key: '' }]) { ctx.save(); [...key].forEach((s, i) => { ctx.beginPath(); trace(shapes[i]); if (s === '0') trace(frame); ctx.clip('evenodd'); }); ctx.beginPath(); trace(frame); ctx.fillStyle = shade(colourOf(c, key, usual)); ctx.fill(); ctx.restore(); }
}
