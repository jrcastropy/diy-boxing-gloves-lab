// Sewing Lab, flat geometry: reads a piece's cut line from a DXF, finds its corners, measures edges and stitch lines,
// and cuts pieces into triangles. Everything is in mm, y up. No DOM and no three.js, so scripts/test_sewing.mjs can
// run it in Node. See docs/sewing-lab.md.

const hyp = Math.hypot;
const UNIT = { 0: 25.4, 1: 25.4, 2: 304.8, 4: 1, 5: 10, 6: 1000 }; // $INSUNITS -> mm

// ------------------------------------------------------------------ DXF
function splinePoints(deg, knots, ctrl, n) { // non-rational B-spline, de Boor
  const m = ctrl.length - 1, u0 = knots[deg], u1 = knots[m + 1], out = [];
  const us = [...new Set([...Array.from({ length: n + 1 }, (_, s) => u0 + (u1 - u0) * s / n), ...knots.slice(deg, m + 2)])].sort((a, b) => a - b); // the knots too: sharp corners sit on them
  for (const v of us) {
    const u = Math.min(v, u1 - 1e-12);
    let k = deg; while (k < m && knots[k + 1] <= u) k++;
    const d = [];
    for (let j = 0; j <= deg; j++) d.push([...ctrl[j + k - deg]]);
    for (let r = 1; r <= deg; r++) for (let j = deg; j >= r; j--) {
      const i = j + k - deg, den = knots[i + deg - r + 1] - knots[i], a = den ? (u - knots[i]) / den : 0;
      d[j] = [d[j - 1][0] * (1 - a) + d[j][0] * a, d[j - 1][1] * (1 - a) + d[j][1] * a];
    }
    out.push(d[deg]);
  }
  return out;
}
// The biggest outline in a DXF (item files hold just one), or the one with this handle, as points in mm.
export const readOutline = (text, handle) => dxfEntities(text, handle).pts;
// The same with its raw data: { type, g: [[code, value]], from, to: its lines in the file, unit: mm per DXF unit, pts }.
export function dxfEntities(text, handle) {
  const L = text.split(/\r\n|\r|\n/), G = [];
  for (let i = 0; i + 1 < L.length; i += 2) G.push([parseInt(L[i], 10), L[i + 1].trim()]);
  const ui = G.findIndex(g => g[0] === 9 && g[1] === '$INSUNITS'), unit = UNIT[ui < 0 ? 1 : parseInt(G[ui + 1][1], 10)] ?? 25.4;
  let i = G.findIndex((g, k) => g[0] === 2 && g[1] === 'ENTITIES' && G[k - 1]?.[1] === 'SECTION');
  if (i < 0) throw new Error('not a text DXF (no ENTITIES section)');
  const ents = [];
  for (i++; i < G.length && G[i][1] !== 'ENDSEC'; i++) { if (G[i][0] === 0) { if (ents.length) ents.at(-1).to = i * 2; ents.push({ type: G[i][1], g: [], from: i * 2 }); } else ents.at(-1)?.g.push(G[i]); }
  if (ents.length) ents.at(-1).to = i * 2;
  let best = null, area = 0;
  for (const { type, g, from, to } of ents) {
    if (type !== 'SPLINE' && type !== 'LWPOLYLINE') continue;
    if (handle && !g.some(x => x[0] === 5 && x[1] === handle)) continue;
    const nums = c => g.filter(x => x[0] === c).map(x => parseFloat(x[1])), xs = nums(10), ys = nums(20);
    if (nums(42).some(Boolean) && type === 'LWPOLYLINE' || nums(41).some(w => w !== 1) && type === 'SPLINE') throw new Error('this outline has arcs or weights, which the Sewing Lab can\'t read');
    let p = xs.map((x, k) => [x, ys[k]]);
    if (type === 'SPLINE') { const deg = nums(71)[0] || 3; p = splinePoints(deg, nums(40), p, p.length * 12); }
    p = p.map(q => [q[0] * unit, q[1] * unit]);
    const a = Math.abs(signedArea(p));
    if (a > area) { area = a; best = { type, g, from, to, unit, pts: p }; }
  }
  if (!best) throw new Error('no outline found');
  return best;
}
const signedArea = p => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;

// ------------------------------------------------------------------ outline: measured anticlockwise, u in mm along it
export function makePiece(raw) {
  let p = raw.filter((q, i) => i === 0 || hyp(q[0] - raw[i - 1][0], q[1] - raw[i - 1][1]) > 1e-4);
  if (hyp(p[0][0] - p.at(-1)[0], p[0][1] - p.at(-1)[1]) < 1e-3) p.pop();
  if (signedArea(p) < 0) p.reverse();
  const n = p.length, cum = [0];
  for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; cum.push(cum[i] + hyp(b[0] - a[0], b[1] - a[1])); }
  const P = { pts: p, cum, L: cum[n] };
  const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
  P.box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  P.area = signedArea(p);
  P.corners = findCorners(P);
  return P;
}
export function at(P, u) {
  u = ((u % P.L) + P.L) % P.L;
  let lo = 0, hi = P.pts.length;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; P.cum[m] <= u ? lo = m : hi = m; }
  const a = P.pts[lo], b = P.pts[(lo + 1) % P.pts.length], f = (u - P.cum[lo]) / (P.cum[lo + 1] - P.cum[lo]);
  return [a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])];
}
export function nearestU(P, q) { // closest spot on the cut line: { u, d }
  let best = { d: Infinity, u: 0 };
  for (let i = 0, n = P.pts.length; i < n; i++) {
    const a = P.pts[i], b = P.pts[(i + 1) % n], l = P.cum[i + 1] - P.cum[i], r = best.d;
    if (a[0] - q[0] > r && b[0] - q[0] > r || q[0] - a[0] > r && q[0] - b[0] > r || a[1] - q[1] > r && b[1] - q[1] > r || q[1] - a[1] > r && q[1] - b[1] > r) continue; // too far to matter
    const t = Math.max(0, Math.min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / (l * l)));
    const d = hyp(q[0] - a[0] - t * (b[0] - a[0]), q[1] - a[1] - t * (b[1] - a[1]));
    if (d < best.d) best = { d, u: P.cum[i] + t * l };
  }
  return best;
}
export function inside(P, [x, y]) {
  let h = false;
  for (let i = 0, p = P.pts, j = p.length - 1; i < p.length; j = i++) {
    const b = p[i][1], e = p[j][1]; if ((b > y) === (e > y)) continue; const a = p[i][0], c = p[j][0];
    if ((b > y) !== (e > y) && x < a + (y - b) * (c - a) / (e - b)) h = !h;
  }
  return h;
}
function turnAt(P, u, w) {
  const a = at(P, u - w), b = at(P, u), c = at(P, u + w), t = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]);
  return Math.atan2(Math.sin(t), Math.cos(t));
}
function findCorners(P) { // spots where the cut line turns more than 26 degrees within 8 mm, at most one every 6 mm
  const n = Math.round(P.L * 2), T = Array.from({ length: n }, (_, i) => Math.abs(turnAt(P, i * P.L / n, 4))), out = [];
  for (let i = 0; i < n; i++) {
    if (T[i] < 26 * Math.PI / 180) continue;
    let top = true;
    for (let k = -12; k <= 12 && top; k++) { const v = T[(i + k + n) % n]; if (v > T[i] || v === T[i] && k < 0) top = false; }
    if (!top) continue;
    let u = i * P.L / n, best = .35; // move onto the exact vertex, if there's a sharp one here
    const u0 = u;
    P.cum.slice(0, -1).forEach(c => { const e = Math.abs(((c - u0 + 1.5 * P.L) % P.L) - P.L / 2); if (e < 2.5) { const t = Math.abs(turnAt(P, c, .4)); if (t > best) { best = t; u = c; } } });
    out.push(u);
  }
  return out.sort((a, b) => a - b);
}
// An end of a sewn edge: { c: corner number, off: mm past it } or { f: fraction of the way round }.
// On an edited piece (edit.js) f is still the fraction of the DXF's own outline; `marks` says where that is now.
export const endU = (P, e) => e.c != null && P.corners[e.c] != null ? P.corners[e.c] + (e.off || 0) : P.marks ? across(P.marks, e.f || 0, 0, 1) : (e.f || 0) * P.L;
export const fracAt = (P, u) => { u = ((u % P.L) + P.L) % P.L; return P.marks ? across(P.marks, u, 1, 0) : u / P.L; };
function across(M, x, a, b) { let lo = 0, hi = M.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; M[m][a] <= x ? lo = m : hi = m; } const d = M[hi][a] - M[lo][a]; return M[lo][b] + (d ? (x - M[lo][a]) / d : 0) * (M[hi][b] - M[lo][b]); }
// A sewn edge runs anticlockwise from end 0 to end 1.
export function spanOf(P, edge) { const a = endU(P, edge.from); let b = endU(P, edge.to); while (b <= a + 1e-6) b += P.L; while (b - a > P.L + 1e-6) b -= P.L; return [a, b]; }

// ------------------------------------------------------------------ lines along an edge
function finish(pts) { // pts: [x, y, u] -> a line with its own length s
  const s = [0];
  for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + hyp(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, s, len: s.at(-1) ?? 0 };
}
// The line d mm inside the edge a..b. trim: stop where the piece's other edges come within d too (their seams use up
// the tips). Without it the line runs the edge's full width, as on a lapped join.
export function insetLine(P, [a, b], d, trim) {
  const us = [], step = .1, n = Math.max(2, Math.ceil((b - a) / step));
  for (let i = 0; i <= n; i++) us.push(a + (b - a) * i / n);
  if (d <= 0) return finish(us.map(u => [...at(P, u), u]));
  const N = P.pts.length, cells = new Map(), cell = Math.max(d, 4), key = (i, j) => i * 100003 + j; // the cut line, filed by where it could be within d
  for (let i = 0; i < N; i++) {
    const p = P.pts[i], q = P.pts[(i + 1) % N], e = [p, q, P.cum[i], P.cum[i + 1] - P.cum[i]], lo = j => Math.floor((Math.min(p[j], q[j]) - d) / cell), hi = j => Math.floor((Math.max(p[j], q[j]) + d) / cell);
    for (let x = lo(0); x <= hi(0); x++) for (let y = lo(1); y <= hi(1); y++) { const k = key(x, y); cells.has(k) ? cells.get(k).push(e) : cells.set(k, [e]); }
  }
  const clear = (x, y) => {
    for (const [p, q, c, l] of cells.get(key(Math.floor(x / cell), Math.floor(y / cell))) || []) {
      if (!trim) { const m = c + l / 2, k = m < a ? m + P.L : m; if (k > b) continue; }
      const dx = q[0] - p[0], dy = q[1] - p[1], t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (l * l)));
      if (hyp(x - p[0] - t * dx, y - p[1] - t * dy) < d - .01) return false;
    }
    return true;
  };
  const out = [];
  let last = null;
  const add = (q, nx, ny, u) => { const x = q[0] + nx * d, y = q[1] + ny * d; if (clear(x, y)) out.push([x, y, u]); };
  for (let i = 0; i < n; i++) {
    const p = at(P, us[i]), q = at(P, us[i + 1]), l = hyp(q[0] - p[0], q[1] - p[1]) || 1e-9, nx = -(q[1] - p[1]) / l, ny = (q[0] - p[0]) / l;
    if (last) { // round an inward corner, so the line stays d mm away
      const t = Math.atan2(last[0] * ny - last[1] * nx, last[0] * nx + last[1] * ny);
      if (t < -.1) for (let k = 1, m = Math.ceil(-t / .05); k < m; k++) { const c = Math.cos(t * k / m), s = Math.sin(t * k / m); add(p, last[0] * c - last[1] * s, last[0] * s + last[1] * c, us[i]); }
    }
    add(p, nx, ny, us[i]);
    if (i === n - 1) add(q, nx, ny, us[i + 1]);
    last = [nx, ny];
  }
  const thin = out.filter((q, i) => { if (!i) { last = q; return true; } const keep = i === out.length - 1 || hyp(q[0] - last[0], q[1] - last[1]) >= .6; if (keep) last = q; return keep; });
  return finish(thin);
}
const interp = (xs, ys, x) => { // piecewise linear, xs increasing, clamped
  const n = xs.length;
  if (x <= xs[0]) return ys[0]; if (x >= xs[n - 1]) return ys[n - 1];
  let lo = 0, hi = n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; xs[m] <= x ? lo = m : hi = m; }
  return ys[lo] + (ys[hi] - ys[lo]) * (x - xs[lo]) / ((xs[hi] - xs[lo]) || 1e-9);
};
export function sampler(l) { const c = [0, 1, 2].map(k => l.pts.map(p => p[k])); return s => c.map(y => interp(l.s, y, s)); }

/* Measure a seam. seam: { a, b: { piece, from, to }, type: 'edge' | 'lap', d: mm, stitch: 'straight' | 'gather' | 'ruffle', rev, far }
   - edge: good sides together, cut edges flush, sewn d mm in. The two stitch lines are what meets.
   - lap:  a's cut edge lies on b's line d mm in.
   straight: 1:1, starting at a's first end (or its other end, if far). What's left of the longer edge stays unsewn (open).
             Up to EASE mm is just eased in, as anyone sewing would.
   gather, ruffle: the longer edge is drawn evenly into the shorter one.
   b runs the other way from a (both outlines are anticlockwise), unless rev. */
export const EASE = 6, drawnIn = seam => seam.stitch === 'gather' || seam.stitch === 'ruffle';
export function measureSeam(pieces, seam) {
  const A = pieces[seam.a.piece], B = pieces[seam.b.piece], lap = seam.type === 'lap', d = seam.d;
  const sa = spanOf(A, seam.a), sb = spanOf(B, seam.b);
  const cutA = insetLine(A, sa, 0), cutB = insetLine(B, sb, 0);
  const inA = insetLine(A, sa, d, !lap), inB = insetLine(B, sb, d, !lap);
  const mainA = lap ? cutA : inA, mainB = inB, lenA = mainA.len, lenB = mainB.len, diff = lenA - lenB;
  const bad = mainA.pts.length < 3 || mainB.pts.length < 3 || Math.min(lenA, lenB) < 2;
  const even = drawnIn(seam) || Math.abs(diff) <= EASE;
  return { bad, cutA, cutB, inA, inB, mainA, mainB, lenA, lenB, diff, sa, sb, lap, even, sewn: Math.min(lenA, lenB), open: even ? 0 : Math.abs(diff), ratio: Math.max(lenA, lenB) / (Math.min(lenA, lenB) || 1) };
}
// Matching spots on the two lines: t in 0..1 along the sewn part -> length along each line.
export function pairing(m, seam) {
  const { lenA, lenB, even } = m, k = Math.min(lenA, lenB), run = len => t => even ? t * len : seam.far ? len - k + t * k : t * k;
  const a = run(lenA), b = run(lenB); // b: measured from its end that meets a's first end
  return { a, b: t => seam.rev ? b(t) : lenB - b(t) };
}

// ------------------------------------------------------------------ mesh
export function meshPiece(Delaunator, P, h, lines, breaks) {
  const v = [], marks = [];
  const bs = [...new Set([...P.corners, ...breaks.map(u => ((u % P.L) + P.L) % P.L)].map(u => +u.toFixed(3)))].sort((a, b) => a - b).filter((u, i, x) => !i || u - x[i - 1] > .5);
  if (!bs.length) bs.push(0);
  bs.forEach((u, i) => { const e = i + 1 < bs.length ? bs[i + 1] : bs[0] + P.L, n = Math.max(1, Math.round((e - u) / h)); for (let k = 0; k < n; k++) v.push(at(P, u + (e - u) * k / n)); });
  const ring = v.length;
  const far = (q, r) => { for (const w of v) if (Math.abs(w[0] - q[0]) < r && hyp(w[0] - q[0], w[1] - q[1]) < r) return false; return true; };
  for (let i = 0; i < ring; i++) marks.push(0);
  lines.forEach(({ line, d }, li) => {
    const n = Math.max(1, Math.round(line.len / h)), get = sampler(line);
    for (let k = 0; k <= n; k++) { const q = get(line.len * k / n); if (far(q, Math.min(.45 * h, .75 * d))) { v.push([q[0], q[1]]); marks.push(li + 1); } }
  });
  const [x0, y0, x1, y1] = P.box; let odd = 0;
  for (let y = y0 + h / 3; y < y1; y += h * .866, odd ^= 1) for (let x = x0 + (odd ? h / 2 : 0); x < x1; x += h) { const q = [x, y]; if (inside(P, q) && far(q, .68 * h)) { v.push(q); marks.push(0); } }
  const t = Delaunator.from(v).triangles, tris = [];
  for (let i = 0; i < t.length; i += 3) {
    let [a, b, c] = [t[i], t[i + 1], t[i + 2]];
    const ar = (v[b][0] - v[a][0]) * (v[c][1] - v[a][1]) - (v[c][0] - v[a][0]) * (v[b][1] - v[a][1]);
    if (Math.abs(ar) < .02 || !inside(P, [(v[a][0] + v[b][0] + v[c][0]) / 3, (v[a][1] + v[b][1] + v[c][1]) / 3])) continue;
    if (ar < 0) [b, c] = [c, b];
    tris.push(a, b, c);
  }
  return { v, tris, marks, ring };
}
export function locate(M, q) { // triangle and weights for a flat spot (the nearest triangle, if it's just outside)
  let best = null, e = Infinity;
  for (let i = 0; i < M.tris.length; i += 3) {
    const a = M.v[M.tris[i]], b = M.v[M.tris[i + 1]], c = M.v[M.tris[i + 2]], x = q[0], y = q[1];
    if (a[0] - x > e && b[0] - x > e && c[0] - x > e || x - a[0] > e && x - b[0] > e && x - c[0] > e || a[1] - y > e && b[1] - y > e && c[1] - y > e || y - a[1] > e && y - b[1] > e && y - c[1] > e) continue; // too far to matter
    const D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
    const w1 = ((q[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (q[1] - a[1])) / D, w2 = ((b[0] - a[0]) * (q[1] - a[1]) - (q[0] - a[0]) * (b[1] - a[1])) / D;
    let w = [1 - w1 - w2, w1, w2].map(x => Math.max(0, x)); const s = w[0] + w[1] + w[2]; w = w.map(x => x / s);
    const d = hyp(w[0] * a[0] + w[1] * b[0] + w[2] * c[0] - q[0], w[0] * a[1] + w[1] * b[1] + w[2] * c[1] - q[1]);
    if (d < e) { e = d; best = { i: [M.tris[i], M.tris[i + 1], M.tris[i + 2]], w }; if (d < 1e-6) break; }
  }
  return best;
}

