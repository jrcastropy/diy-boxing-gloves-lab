// Sewing Lab, Edit pattern: a pen tool for an outline, brought over from the Chone Fit Lab and worked in mm.
// The outline is a closed chain of cubic curves taken exactly from the DXF, so what isn't touched stays exact and can be
// saved back as curves. No DOM here, so scripts/test_sewing.mjs can run it.
//   curve  { p: [start, handle, handle, end], f: [from, to] }: f says which part of the DXF outline it was (0..1 round it)
//   path   { on, segs: [{ bz: [curves], corner, moved, drawn }] }: segs[k] runs from point k to the next; on = points were added
// f doesn't change when a curve is moved (only redraw() shares it out again), so corners and seam ends stay attached to the same spots of the leather.
import { dxfEntities, makePiece, at } from './pattern.js';

export const FIT = .5, MOVE_REACH = 50, HANDLE_REACH = 75; // mm
const hyp = Math.hypot, lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], add = (a, b) => [a[0] + b[0], a[1] + b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
const len = a => hyp(a[0], a[1]), unit = a => mul(a, 1 / (len(a) || 1)), copy = bz => bz.map(b => ({ p: b.p.map(q => [...q]), f: [...b.f] }));
const bezier = (p, t) => { const u = 1 - t, A = u * u * u, B = 3 * u * u * t, C = 3 * u * t * t, D = t * t * t; return [A * p[0][0] + B * p[1][0] + C * p[2][0] + D * p[3][0], A * p[0][1] + B * p[1][1] + C * p[2][1] + D * p[3][1]]; };
const size = p => (len(sub(p[1], p[0])) + len(sub(p[2], p[1])) + len(sub(p[3], p[2])) + len(sub(p[3], p[0]))) / 2;
function split(b, t) { const p = b.p, a = lerp(p[0], p[1], t), c = lerp(p[1], p[2], t), d = lerp(p[2], p[3], t), e = lerp(a, c, t), g = lerp(c, d, t), m = lerp(e, g, t), f = b.f[0] + (b.f[1] - b.f[0]) * t; return [{ p: [p[0], a, e, m], f: [b.f[0], f] }, { p: [[...m], g, d, p[3]], f: [f, b.f[1]] }]; }
const straight = (a, b) => [a, lerp(a, b, 1 / 3), lerp(a, b, 2 / 3), b];
const area = ps => { let s = 0; for (const p of ps) for (let i = 0; i < 6; i++) { const a = bezier(p, i / 6), b = bezier(p, (i + 1) / 6); s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };

// ------------------------------------------------------------------ from a DXF
function splineCurves(deg, U, P) { // a B-spline as Bézier curves (Boehm: repeat every inner knot)
  const m = U.length - 1; if (deg > 3 || U.length !== P.length + deg + 1 || U.slice(0, deg + 1).some(x => x !== U[0]) || U.slice(m - deg).some(x => x !== U[m])) return null;
  for (const u of new Set(U.slice(deg + 1, m - deg))) for (let r = U.filter(x => x === u).length; r < deg; r++) {
    let k = deg; while (k < U.length - deg - 2 && U[k + 1] <= u) k++; const Q = [];
    for (let i = 0; i <= P.length; i++) Q.push(i <= k - deg ? P[i] : i <= k ? lerp(P[i - 1], P[i], (u - U[i]) / (U[i + deg] - U[i] || 1)) : P[i - 1]);
    P = Q; U = [...U.slice(0, k + 1), u, ...U.slice(k + 1)];
  }
  const out = []; for (let j = 0; j + deg < P.length; j += deg) { const s = P.slice(j, j + deg + 1); out.push(deg === 3 ? s : deg === 2 ? [s[0], lerp(s[0], s[1], 2 / 3), lerp(s[2], s[1], 2 / 3), s[2]] : straight(s[0], s[1])); }
  return out;
}
// The curves (just their four points each) of the outline readOutline() picks, in mm.
export function readCurves(text, handle) {
  const e = dxfEntities(text, handle), nums = c => e.g.filter(x => x[0] === c).map(x => parseFloat(x[1])), xs = nums(10), ys = nums(20), P = xs.map((x, i) => [x * e.unit, ys[i] * e.unit]);
  return e.type === 'SPLINE' && splineCurves(nums(71)[0] || 3, nums(40), P) || lines(e.pts);
}
export const lines = pts => pts.map((q, i) => straight(q, pts[(i + 1) % pts.length]));
/* The untouched outline, ready for editing: anticlockwise, starting where the piece P does, cut at each of its corners.
   Returns { bz, corners: [f], table: [[f, how far round 0..1]] }. */
export function startFrom(curves, P) {
  let ps = curves.filter(p => size(p) > 1e-6).map(p => p.map(q => [...q])); if (area(ps) < 0) ps = ps.reverse().map(p => [...p].reverse());
  ps.at(-1)[3] = [...ps[0][0]]; // closed
  const L = ps.reduce((s, p) => s + size(p), 0); let c = 0; let bz = ps.map(p => { const f0 = c / L; c += size(p); return { p, f: [f0, c / L] }; }); bz.at(-1).f[1] = 1;
  const cut = q => { const l = nearest([{ bz }], q), [A, B] = cutAt(bz, l.b, l.t); return [A, B]; };
  { const [A, B] = cut(at(P, 0)); bz = [...B, ...A]; }
  let s = 0; const T = bz.reduce((x, b) => x + size(b.p), 0); for (const b of bz) { b.f[0] = s / T; s += size(b.p); b.f[1] = s / T; } bz.at(-1).f[1] = 1;
  const corners = P.corners.map(u => { if (u < 1e-6) return 0; const [A, B] = cut(at(P, u)); bz = [...A, ...B]; return B.length ? B[0].f[0] : 0; });
  const { table, L: whole } = trace(bz); return { bz, corners, table: table.map(([f, u]) => [f, u / whole]) };
}
function cutAt(bz, i, t) { if (t < 1e-6) return [bz.slice(0, i), bz.slice(i)]; if (t > 1 - 1e-6) return [bz.slice(0, i + 1), bz.slice(i + 1)]; const [A, B] = split(bz[i], t); return [[...bz.slice(0, i), A], [B, ...bz.slice(i + 1)]]; }
function trace(bz, step = 1) { // points along the curves, and how far along (mm) each f is
  const pts = [], table = []; let L = 0, was = null;
  for (const b of bz) { const n = Math.max(1, Math.ceil(size(b.p) / step)); for (let i = 0; i < n; i++) { const q = bezier(b.p, i / n); if (was) L += hyp(q[0] - was[0], q[1] - was[1]); pts.push(q); table.push([b.f[0] + (b.f[1] - b.f[0]) * i / n, L]); was = q; } }
  const e = bz.at(-1).p[3]; L += hyp(e[0] - was[0], e[1] - was[1]); table.push([1, L]); return { pts, table, L };
}

// ------------------------------------------------------------------ the path and its points
export const freshPath = base => ({ on: false, segs: [{ bz: copy(base.bz), corner: false, moved: false }] });
export const clonePath = p => ({ on: p.on, segs: p.segs.map(s => ({ ...s, bz: copy(s.bz) })) });
export const chainOf = path => { const all = path.segs.flatMap(s => s.bz), i = all.findIndex(b => b.f[0] === 0); return i > 0 ? [...all.slice(i), ...all.slice(0, i)] : all; };
export const outlinePts = (path, step = 1) => trace(chainOf(path), step).pts;
export const pointAt = (path, k) => path.segs[k].bz[0].p[0];
const look = (T, x, a, b) => { let lo = 0, hi = T.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; T[m][a] <= x ? lo = m : hi = m; } const d = T[hi][a] - T[lo][a]; return T[lo][b] + (d ? (x - T[lo][a]) / d : 0) * (T[hi][b] - T[lo][b]); };
/* The edited outline as a piece. Its corners are the DXF's own, wherever they are now, and `marks` pairs how far round
   the DXF outline (0..1) with how far round this one (mm), so seam ends keep their place on the leather. */
export function editedPiece(path, base) {
  const { pts, table, L } = trace(chainOf(path)), P = makePiece(pts), k = P.L / L;
  P.corners = base.corners.map(f => look(table, f, 0, 1) * k);
  P.marks = table.map(([f, u]) => [look(base.table, f, 0, 1), u * k]); return P;
}
export function nearest(segs, q) { // the closest spot: { s: segment, b: curve in it, t, pt, d }
  let best = { d: Infinity };
  segs.forEach((s, si) => s.bz.forEach((b, bi) => { for (let k = 0; k <= 12; k++) { const r = bezier(b.p, k / 12), d = hyp(r[0] - q[0], r[1] - q[1]); if (d < best.d) best = { s: si, b: bi, t: k / 12, d }; } }));
  const p = segs[best.s].bz[best.b].p, far = t => { const r = bezier(p, t); return hyp(r[0] - q[0], r[1] - q[1]); }; let lo = Math.max(0, best.t - 1 / 12), hi = Math.min(1, best.t + 1 / 12);
  for (let i = 0; i < 40; i++) { const a = lo + (hi - lo) / 3, b = hi - (hi - lo) / 3; far(a) < far(b) ? hi = b : lo = a; }
  best.t = (lo + hi) / 2; if (far(0) <= far(best.t)) best.t = 0; if (far(1) < far(best.t)) best.t = 1; best.pt = bezier(p, best.t); best.d = far(best.t); return best;
}
const out0 = bz => { const p = bz[0].p; return unit(len(sub(p[1], p[0])) > 1e-6 ? sub(p[1], p[0]) : sub(p[2], p[0])); }, in1 = bz => { const p = bz.at(-1).p; return unit(len(sub(p[2], p[3])) > 1e-6 ? sub(p[2], p[3]) : sub(p[1], p[3])); };
export function addPoint(path, l) { // adds a point at a spot from nearest(); returns its number. The shape doesn't change.
  const seg = path.segs[l.s], [A, B] = cutAt(seg.bz, l.b, l.t); let k;
  if (!path.on) { path.segs = [{ ...seg, bz: [...B, ...A] }]; path.on = true; k = 0; }
  else if (!A.length) return l.s; else if (!B.length) return (l.s + 1) % path.segs.length;
  else { path.segs.splice(l.s, 1, { ...seg, bz: A }, { ...seg, bz: B, corner: false }); k = l.s + 1; }
  const n = path.segs.length, a = out0(path.segs[k].bz), b = in1(path.segs[(k - 1 + n) % n].bz); path.segs[k].corner = a[0] * b[0] + a[1] * b[1] > -.97; return k; // on a sharp corner the handles move apart
}
// Removing a point puts the DXF outline back between the points either side of it, blended in if those have moved.
export function removePoint(path, k, base) {
  const n = path.segs.length; if (n === 1) { Object.assign(path, freshPath(base)); return; }
  const pi = (k - 1 + n) % n, prev = path.segs[pi], next = path.segs[(k + 1) % n], S = prev.bz[0].p[0], E = next.bz[0].p[0], fa = prev.bz[0].f[0], fb = next.bz[0].f[0];
  const from = f => { const bz = copy(base.bz); let i = bz.findIndex(b => f < b.f[1] - 1e-12); if (i < 0) i = 0; return cutAt(bz, i, (f - bz[i].f[0]) / (bz[i].f[1] - bz[i].f[0])); };
  const [A, B] = from(fa); let run = [...B, ...A];
  if (n > 2) { const i = run.findIndex(b => fb > b.f[0] + 1e-12 && fb <= b.f[1] + 1e-12 || fb === 0 && b.f[1] === 1), b = run[i], t = fb === 0 ? 1 : (fb - b.f[0]) / (b.f[1] - b.f[0]); run = cutAt(run, i, t)[0]; }
  const dS = sub(S, run[0].p[0]), dE = sub(E, run.at(-1).p[3]), moved = len(dS) > 1e-6 || len(dE) > 1e-6, seg = { bz: run, corner: prev.corner, moved };
  if (moved) { run = seg.bz = fine(run); const L = total(run), R = Math.min(MOVE_REACH, L / 2), a = weights(run, x => fade(x, R)), b = weights(run, x => fade(L - x, R)); nudge(seg, a, ...dS); nudge(seg, b, ...dE); }
  run = seg.bz; run[0].p[0] = [...S]; run.at(-1).p[3] = [...E]; path.segs[pi] = seg; path.segs.splice(k, 1);
}

// ------------------------------------------------------------------ drawing a new line from edge to edge
/* anchors: [{ q, h }], the first and last on the outline. h is the handle pulled out of the point (the one before it mirrors
   it), or null for a plain click. */
export const drawnCurves = as => as.slice(1).map((b, i) => { const a = as[i], A = a.h && add(a.q, a.h), B = b.h && sub(b.q, b.h); return [a.q, A || lerp(a.q, B || b.q, 1 / 3), B || lerp(b.q, A || a.q, 1 / 3), b.q].map(q => [...q]); });
// h turned to run along the outline at a spot on it, if it's nearly doing so already, so the new line joins without a kink
export function alongEdge(path, q, h) {
  const l = nearest(path.segs, q), all = path.segs.flatMap(s => s.bz), i = all.indexOf(path.segs[l.s].bz[l.b]), near = [split(all[i], Math.max(.001, Math.min(.999, l.t)))].flatMap(([a, b]) => [in1([a]), out0([b])]);
  if (l.t < 1e-6) near.push(in1([all[(i - 1 + all.length) % all.length]])); if (l.t > 1 - 1e-6) near.push(out0([all[(i + 1) % all.length]]));
  let best = h, c = .97; for (const n of near) for (const d of [n, mul(n, -1)]) { const k = (d[0] * h[0] + d[1] * h[1]) / (len(h) || 1); if (k > c) { c = k; best = mul(d, len(h)); } } return best;
}
/* The path with the drawn line in place of the stretch of outline it's closest to (the least area between the two), or null.
   The piece's corners and seam ends inside that stretch move to the new line: a corner to the nearest sharp point, if
   there's one within 60 mm, otherwise straight across to the line. */
export function redraw(path, base, anchors) {
  const from = anchors[0].q, to = anchors.at(-1).q; path = clonePath(path); for (const q of [from, to]) addPoint(path, nearest(path.segs, q));
  const n = path.segs.length, which = q => path.segs.reduce((b, _, k) => len(sub(pointAt(path, k), q)) < len(sub(pointAt(path, b), q)) ? k : b, 0), i = which(from), j = which(to); if (i === j) return null;
  const run = (a, b) => { const o = []; for (let k = a; k !== b; k = (k + 1) % n) o.push(path.segs[k]); return o; }, rev = ps => [...ps].reverse().map(p => [...p].reverse()), flat = R => R.flatMap(s => s.bz);
  let D = drawnCurves(anchors); const one = run(i, j), two = run(j, i), gap = (R, d) => Math.abs(area([...d, ...rev(flat(R).map(b => b.p))])), back = gap(two, rev(D)) < gap(one, D), [gone, kept] = back ? [two, one] : [one, two]; if (back) D = rev(D);
  D = D.map(p => p.map(q => [...q])); D[0][0] = [...gone[0].bz[0].p[0]]; D.at(-1)[3] = [...kept[0].bz[0].p[0]];
  // f without the jump from 1 back to 0
  const unroll = (bz, first) => { let o = first == null ? 0 : Math.round(first - bz[0].f[0]), was = null; return bz.map(b => { if (was != null && b.f[0] < was - .5) o++; was = b.f[1]; return [b.f[0] + o, b.f[1] + o]; }); };
  const G = flat(gone), K = flat(kept), gf = unroll(G), a = gf[0][0], b = gf.at(-1)[1], kf = unroll(K, b), z = kf.at(-1)[1], m = D.length, inside = (lo, hi) => [...new Set(base.corners)].flatMap(f => [f, f + 1, f + 2]).filter(f => f > lo + 1e-9 && f < hi - 1e-9).sort((x, y) => x - y), isCorner = f => base.corners.some(c => Math.abs(((f - c) % 1 + 1.5) % 1 - .5) < 1e-9);
  const sharp = (p, q) => { const x = in1([{ p }]), y = out0([{ p: q }]); return x[0] * y[0] + x[1] * y[1] > -.97; }, kinks = Array.from({ length: m + 1 }, (_, v) => sharp(v ? D[v - 1] : K.at(-1).p, v < m ? D[v] : K[0].p)), spot = v => v < m ? D[v][0] : D[m - 1][3];
  const cs = inside(a, b).map(f => { const k = gf.findIndex(g => f <= g[1] + 1e-9); return { f, q: bezier(G[k].p, (f - gf[k][0]) / (gf[k][1] - gf[k][0] || 1)), g: null }; }), free = kinks.map((s, v) => s && !(v === 0 && isCorner(a)) && !(v === m && isCorner(b)));
  const pairs = cs.flatMap((c, k) => free.map((ok, v) => ({ c, k, v, d: len(sub(spot(v), c.q)) })).filter(x => free[x.v] && x.d < 60)).sort((x, y) => x.d - y.d);
  for (const { c, k, v } of pairs) if (c.g == null && free[v] && !(v === 0 && k) && !(v === m && k < cs.length - 1) && cs.every((o, l) => o.g == null || (l < k ? o.g < v : o.g > v))) { c.g = v; free[v] = false; }
  cs.forEach((c, k) => { if (c.g != null) return; const lo = k ? cs[k - 1].g : 0, next = cs.slice(k + 1), hi = next.find(o => o.g != null)?.g ?? m, room = (hi - lo) / (next.length + 2), A = lo + room * .2, B = hi - room * .2 * (next.length + 1); let d = Infinity; for (let s = 0; s <= 200; s++) { const g = A + (B - A) * s / 200, v = Math.min(m - 1, Math.floor(g)), e = len(sub(bezier(D[v], g - v), c.q)); if (e < d) { d = e; c.g = g; } } });
  // share f out along the new line, and along the kept edge either side when its end has become the piece's corner
  const a1 = cs[0]?.g === 0 ? cs[0].f : a, b1 = cs.length && cs.at(-1).g === m ? cs.at(-1).f : b, map = pts => x => { for (const [p, q] of pts) if (Math.abs(x - p) < 1e-10) return q; const k = Math.max(1, pts.findIndex(p => p[0] > x)), [p, q] = pts[k - 1], [r, s] = pts[k]; return q + (x - p) / (r - p) * (s - q); };
  const sizes = D.map(size), start = sizes.map((_, v) => sizes.slice(0, v).reduce((x, y) => x + y, 0)), far = g => { const v = Math.min(m - 1, Math.floor(g)); return start[v] + (g - v) * sizes[v]; };
  const onNew = map([[0, a1], ...cs.filter(c => c.g > 0 && c.g < m).map(c => [far(c.g), c.f]), [far(m), b1]]), onKept = map([[b, b1], ...inside(b, z).map(f => [f, f]), [z, a1 + 1]]);
  const fold = ({ p, f: [x, y] }) => { const o = Math.floor(x + 1e-9); if (y > o + 1 + 1e-9) return split({ p, f: [x, y] }, (o + 1 - x) / (y - x)).flatMap((c, k) => { c.f[k ? 0 : 1] = o + 1; return fold(c); }); x -= o; y -= o; return [{ p, f: [Math.abs(x) < 1e-9 ? 0 : x, Math.abs(y - 1) < 1e-9 ? 1 : y] }]; };
  const fresh = D.map((p, v) => { const cuts = [v, ...cs.map(c => c.g).filter(g => g > v + 1e-9 && g < v + 1 - 1e-9), v + 1], bz = []; let rest = { p, f: [0, 0] }; for (let k = 1; k < cuts.length; k++) { let c = rest; if (k < cuts.length - 1) [c, rest] = split(rest, (cuts[k] - cuts[k - 1]) / (v + 1 - cuts[k - 1])); bz.push(...fold({ p: c.p, f: [onNew(far(cuts[k - 1])), onNew(far(cuts[k]))] })); } return { bz, corner: kinks[v], moved: true, drawn: true }; });
  let c = 0; const rest = kept.map((s, k) => ({ ...s, corner: k ? s.corner : kinks[m], bz: s.bz.flatMap(q => { const [x, y] = kf[c++]; return fold({ p: q.p, f: [onKept(x), onKept(y)] }); }) }));
  return { on: true, segs: [...fresh, ...rest] };
}

// ------------------------------------------------------------------ reshaping: every curve point moves by its own weight
const fade = (x, R) => x >= R ? 0 : .5 + .5 * Math.cos(Math.PI * x / R), total = bz => bz.reduce((s, b) => s + size(b.p), 0);
// Handles are weighed by where they really are, not at thirds: otherwise neighbouring curves stop lining up and the edge ripples.
function weights(bz, fn) { let c = 0; return bz.map(b => { const l = size(b.p), w = [c, c + len(sub(b.p[1], b.p[0])), c + l - len(sub(b.p[3], b.p[2])), c + l].map(fn); c += l; return w; }); }
// Long curves are cut into short ones first (the shape stays the same), so a straight edge bends smoothly instead of kinking.
const fine = bz => bz.flatMap(b => { const out = []; let n = Math.ceil(size(b.p) / 5); for (; n > 1; n--) { const [a, c] = split(b, 1 / n); out.push(a); b = c; } return [...out, b]; });
const refined = path => ({ on: path.on, segs: path.segs.map(s => ({ ...s, bz: fine(s.bz) })) });
function nudge(seg, W, dx, dy) { seg.bz = seg.bz.map((b, i) => ({ f: b.f, p: b.p.map((q, j) => [q[0] + dx * W[i][j], q[1] + dy * W[i][j]]) })); seg.moved = true; }
function fitOne(bz) { // the single curve closest to a run of curves, keeping its ends and directions (Schneider)
  const pts = []; for (const b of bz) { const n = Math.max(2, Math.ceil(size(b.p) / 2)); for (let i = 0; i < n; i++) pts.push(bezier(b.p, i / n)); } pts.push(bz.at(-1).p[3]);
  const A = pts[0], D = pts.at(-1), t0 = out0(bz), t1 = in1(bz), chord = len(sub(D, A)); let u = [0], p = null; for (let i = 1; i < pts.length; i++) u.push(u[i - 1] + len(sub(pts[i], pts[i - 1]))); const L = u.at(-1) || 1; u = u.map(v => v / L);
  for (let it = 0; it < 4; it++) {
    let a = 0, b = 0, c = 0, x = 0, y = 0; pts.forEach((q, i) => { const t = u[i], v = 1 - t, b1 = 3 * v * v * t, b2 = 3 * v * t * t, m = mul(t0, b1), n = mul(t1, b2), r = sub(q, add(mul(A, v * v * v + b1), mul(D, b2 + t * t * t))); a += b1 * b1; b += m[0] * n[0] + m[1] * n[1]; c += b2 * b2; x += m[0] * r[0] + m[1] * r[1]; y += n[0] * r[0] + n[1] * r[1]; });
    const det = a * c - b * b; let h = det ? (x * c - y * b) / det : 0, k = det ? (a * y - b * x) / det : 0; if (!(h > chord * 1e-3) || !(k > chord * 1e-3)) h = k = chord / 3; p = [A, add(A, mul(t0, h)), add(D, mul(t1, k)), D];
    u = u.map((t, i) => { const v = 1 - t, r = sub(bezier(p, t), pts[i]), d = add(add(mul(sub(p[1], p[0]), 3 * v * v), mul(sub(p[2], p[1]), 6 * v * t)), mul(sub(p[3], p[2]), 3 * t * t)), e = d[0] * d[0] + d[1] * d[1]; return i === 0 ? 0 : i === pts.length - 1 ? 1 : Math.max(0, Math.min(1, e ? t - (r[0] * d[0] + r[1] * d[1]) / e : t)); });
  }
  return { p, err: Math.max(...pts.map((q, i) => len(sub(bezier(p, u[i]), q)))) };
}
// One side of a point: where its handle is, and how dragging that bends the outline up to the next point (75 mm at most).
function sideOf(path, si, start) {
  const bz = path.segs[si].bz, L = total(bz), a = start ? bz[0].p[0] : bz.at(-1).p[3], dir = start ? out0(bz) : in1(bz), along = x => start ? x : L - x;
  if (path.segs.length === 1) { const R = Math.min(L, MOVE_REACH), r = R / 3; return { si, a, pt: add(a, mul(dir, r)), W: weights(bz, x => { const s = along(x); return s < R ? s / r * (1 - s / R) ** 2 : 0; }) }; }
  const f = fitOne(bz), q = start ? f.p[1] : f.p[2], R = path.segs[si].drawn ? L : Math.min(L, HANDLE_REACH); // a drawn line bends as a whole, as in Illustrator
  return { si, a, pt: f.err <= FIT ? q : add(a, mul(dir, Math.min(len(sub(q, a)), L / 3, 25))), W: weights(bz, x => { const v = along(x) / R; return v < 1 ? 3 * (1 - v) ** 2 * v : 0; }) };
}
export const handles = (path, k) => { const n = path.segs.length; return [sideOf(path, k, true), sideOf(path, (k - 1 + n) % n, false)]; }; // [after the point, before it]

// Each of these starts a drag and returns move(q): the path with the spot dragged to q.
export function dragPoint(path, k) {
  path = refined(path);
  const n = path.segs.length, p0 = pointAt(path, k), prev = (k - 1 + n) % n, W = new Map(), side = (si, start) => { const bz = path.segs[si].bz, L = total(bz), R = path.segs[si].drawn ? L : Math.min(L, MOVE_REACH); return weights(bz, x => fade(start ? x : L - x, R)); };
  W.set(k, side(k, true)); const w = side(prev, false); W.set(prev, prev === k ? W.get(k).map((r, i) => r.map((x, j) => Math.max(x, w[i][j]))) : w);
  return q => { const o = clonePath(path); for (const [si, w] of W) nudge(o.segs[si], w, q[0] - p0[0], q[1] - p0[1]); return o; };
}
export function dragHandle(path, k, which) { // smooth points turn both handles together; corners move one
  path = refined(path);
  const H = handles(path, k), own = H[which], other = H[1 - which], l = len(sub(other.pt, other.a));
  return (q, apart) => { const o = clonePath(path); if (apart) o.segs[k].corner = true; nudge(o.segs[own.si], own.W, ...sub(q, own.pt)); if (!o.segs[k].corner) nudge(o.segs[other.si], other.W, ...sub(add(other.a, mul(unit(sub(own.a, q)), l)), other.pt)); return o; };
}
export function dragLine(path, l) { // the spot grabbed follows the pointer; the points at either end stay
  const was = path.segs[l.s].bz; let g = l.t * size(was[l.b].p); for (let i = 0; i < l.b; i++) g += size(was[i].p);
  path = refined(path); const bz = path.segs[l.s].bz, L = total(bz);
  const a = Math.max(0, g - HANDLE_REACH), b = Math.min(L, g + HANDLE_REACH), t = Math.max(.1, Math.min(.9, (g - a) / (b - a))), k = 1 / (3 * t * (1 - t) * ((1 - t) ** 2 + t * t));
  const W = weights(bz, x => { if (x <= a || x >= b) return 0; const v = (x - a) / (b - a); return k * ((1 - t) * 3 * (1 - v) ** 2 * v + t * 3 * (1 - v) * v * v); });
  return q => { const o = clonePath(path); nudge(o.segs[l.s], W, q[0] - l.pt[0], q[1] - l.pt[1]); return o; };
}
export function crosses(pts) { // does the outline cut across itself?
  const n = pts.length, side = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue; const c = pts[j], d = pts[(j + 1) % n]; if (Math.max(c[0], d[0]) < Math.min(a[0], b[0]) || Math.min(c[0], d[0]) > Math.max(a[0], b[0])) continue; if (side(a, b, c) * side(a, b, d) < 0 && side(c, d, a) * side(c, d, b) < 0) return true; } }
  return false;
}

// ------------------------------------------------------------------ back to a DXF
// The DXF's text with this outline swapped in as one spline; everything else in the file is kept. put: mm -> the file's mm.
export function writeOutline(text, handle, path, put = q => q) {
  const { from, to, unit: u } = dxfEntities(text, handle), nl = text.includes('\r\n') ? '\r\n' : '\n', L = text.split(/\r\n|\r|\n/), keep = [], bz = chainOf(path), N = bz.length, n = v => String(+v.toFixed(8));
  for (let i = from + 2; i < to; i += 2) { if (L[i].trim() === '100' && L[i + 1].trim() !== 'AcDbEntity') break; keep.push(L[i], L[i + 1]); }
  const knots = [0, 0, 0, 0]; for (let j = 1; j < N; j++) knots.push(j, j, j); knots.push(N, N, N, N); const ctrl = [bz[0].p[0], ...bz.flatMap(b => b.p.slice(1))].map(q => put(q).map(v => v / u));
  const out = ['  0', 'SPLINE', ...keep, '100', 'AcDbSpline', '210', '0.0', '220', '0.0', '230', '1.0', ' 70', '8', ' 71', '3', ' 72', String(knots.length), ' 73', String(ctrl.length), ' 74', '0', ' 42', '0.0000000001', ' 43', '0.0000000001', ...knots.flatMap(k => [' 40', String(k)]), ...ctrl.flatMap(([x, y]) => [' 10', n(x), ' 20', n(y), ' 30', '0.0'])];
  return [...L.slice(0, from), ...out, ...L.slice(to)].join(nl);
}
