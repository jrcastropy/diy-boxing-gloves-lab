// Sewing Lab, the foam mould: the "dummy" the leather is sewn around. A flat outline with a thickness, bent along lines
// the way the Chone Fit Lab bends one (bendPoint and computeFree there), plus a distance grid so leather can rest on it.
// The foam is its middle sheet with half the thickness all round it, so its edges are rounded.
import { makePiece, insetLine, meshPiece, at } from './pattern.js';

const hyp = Math.hypot, RAD = Math.PI / 180;

// Mould 1 in the glove's frame: moved, never turned, so the bottom of its thumb crotch is on the palm's upper notch corner,
// or `shift` mm away from there ([towards the lace side, towards the fingertips]).
// edited: its outline after Edit pattern. It's placed by the untouched one, so editing never makes the mould jump.
export function placeMould(raw, notch, edited = null, shift = [0, 0]) {
  const P = makePiece(raw), [x0, y0] = P.box; let c = [-Infinity, 0];
  for (let u = 0; u < P.L; u += .2) { const q = at(P, u); if (q[0] > x0 + 80 && q[0] < x0 + 180 && q[1] > y0 + 60 && q[1] < y0 + 150 && q[0] > c[0]) c = q; }
  if (!Number.isFinite(c[0])) c = [(P.box[0] + P.box[2]) / 2, (P.box[1] + P.box[3]) / 2];
  const pivot = [notch[0] + shift[0], notch[1] + shift[1]], move = [pivot[0] - c[0], pivot[1] - c[1]]; return { pts: (edited || P.pts).map(q => [q[0] + move[0], q[1] + move[1]]), pivot, move, box: P.box.map((v, i) => v + move[i % 2]) };
}
/* The mould's outline with your changes. spec: { length, width: %, pulls: [{ f, dx, dy }] }
   Pulls are how the mould was reshaped before Edit pattern; saved setups may still have them.
   A pull moves the outline at f (0..1 of the way round the original) and fades out towards the next pull, or over 70 mm. */
export function shapeOutline(base, spec) {
  const P = makePiece(base.pts), pulls = [...(spec.pulls || [])].sort((a, b) => a.f - b.f), n = Math.round(P.L / 1.5), out = [], fade = 70 / P.L;
  const ease = t => t * t * (3 - 2 * t);
  const us = [...Array.from({ length: n }, (_, i) => i * P.L / n), ...P.corners].sort((a, b) => a - b);
  for (const u of us) {
    const f = u / P.L; let dx = 0, dy = 0;
    pulls.forEach((p, i) => {
      const nx = pulls[(i + 1) % pulls.length], pv = pulls[(i - 1 + pulls.length) % pulls.length], one = pulls.length === 1;
      let d = ((f - p.f) % 1 + 1.5) % 1 - .5; // -0.5..0.5 round the loop from this pull
      const span = d >= 0 ? one ? fade : Math.min(fade, ((nx.f - p.f) % 1 + 1) % 1) : one ? fade : Math.min(fade, ((p.f - pv.f) % 1 + 1) % 1);
      const w = Math.abs(d) >= span ? 0 : 1 - ease(Math.abs(d) / span); dx += p.dx * w; dy += p.dy * w;
    });
    const q = at(P, u), sx = (spec.width ?? 100) / 100, sy = (spec.length ?? 100) / 100;
    out.push([base.pivot[0] + (q[0] + dx - base.pivot[0]) * sx, base.pivot[1] + (q[1] + dy - base.pivot[1]) * sy]);
  }
  return out;
}
// Bend lines are kept as fractions of this box: the untouched outline's, at the mould's length and width. So Edit pattern
// never moves them, and they only scale along with the Length and Width sliders.
export const bendBox = (base, spec) => base.box.map((v, i) => base.pivot[i % 2] + (v - base.pivot[i % 2]) * ((i % 2 ? spec.length : spec.width) ?? 100) / 100);
export const toMM = (box, [fx, fy]) => [box[0] + fx * (box[2] - box[0]), box[1] + fy * (box[3] - box[1])];
export const toFrac = (box, [x, y]) => [(x - box[0]) / (box[2] - box[0]), (y - box[1]) / (box[3] - box[1])];
// Turning a foam in the glove, about the middle of its box, anticlockwise in degrees. Only its place changes, not its pattern.
export function turner(box, deg = 0) {
  const x = (box[0] + box[2]) / 2, y = (box[1] + box[3]) / 2, c = Math.cos(deg * RAD), s = Math.sin(deg * RAD), by = s => q => [x + c * (q[0] - x) - s * (q[1] - y), y + s * (q[0] - x) + c * (q[1] - y)];
  return deg ? { to: by(s), from: by(-s) } : { to: q => q, from: q => q };
}
export const USUAL_BENDS = [ // Mould 1 as bent in the Chone Fit Lab; positive curls towards the palm
  { name: 'Thumb', a: [.349, .406], b: [.51, -.101], angle: 117, radius: 5 },
  { name: 'Fingers', a: [.32, .458], b: [1.122, .413], angle: 148, radius: 38 },
];
const STILL = [.68, .22]; // the spot that never moves: the middle of the back of the hand

// ---- the Cuff Mould's top edge is glued to Mould 1's bottom edge
// A piece's lowest (side -1) or highest (side 1) straight edge between two corners, or null: { u0, u1, a, b }, anticlockwise.
function flatEdge(P, side) {
  let best = null; P.corners.forEach((u0, i) => { const u1 = P.corners[(i + 1) % P.corners.length], a = at(P, u0), b = at(P, u1), l = hyp(b[0] - a[0], b[1] - a[1]), arc = ((u1 - u0) % P.L + P.L) % P.L, y = (a[1] + b[1]) / 2 * side;
    if (l > 30 && arc < l * 1.05 && Math.abs(b[0] - a[0]) > Math.abs(b[1] - a[1]) && (b[0] - a[0]) * side < 0 && (!best || y > best.y)) best = { u0, u1, a, b, y }; });
  return best;
}
/* Where the Cuff Mould goes so the two edges are one line. Only its sideways place is its own; it turns and moves up or down
   with Mould 1. mould, cuff: outlines in the glove's frame. side: mm from the middle of Mould 1's edge; without it, where the cuff is now. Returns { to: where a spot of the cuff goes, a, b: the ends of
   the glued line, dir: along it, up: from the cuff into Mould 1 }, or null if either has no straight edge there. */
export function glueCuff(mould, cuff, side = null) {
  const M = flatEdge(makePiece(mould), -1), C = flatEdge(makePiece(cuff), 1); if (!M || !C) return null;
  const mid = e => [(e.a[0] + e.b[0]) / 2, (e.a[1] + e.b[1]) / 2], len = e => hyp(e.b[0] - e.a[0], e.b[1] - e.a[1]), lm = len(M), lc = len(C), m = mid(M), c = mid(C), dir = [(M.b[0] - M.a[0]) / lm, (M.b[1] - M.a[1]) / lm], up = [-dir[1], dir[0]], e = [(C.a[0] - C.b[0]) / lc, (C.a[1] - C.b[1]) / lc];
  const most = (lm + lc) / 2 - 20, t = Math.max(-most, Math.min(most, side ?? (c[0] - m[0]) / dir[0])), co = e[0] * dir[0] + e[1] * dir[1], si = e[0] * dir[1] - e[1] * dir[0], on = s => [m[0] + dir[0] * s, m[1] + dir[1] * s], o = on(t);
  return { to: ([x, y]) => [o[0] + co * (x - c[0]) - si * (y - c[1]), o[1] + si * (x - c[0]) + co * (y - c[1])], a: on(Math.max(-lm / 2, t - lc / 2)), b: on(Math.min(lm / 2, t + lc / 2)), dir, up };
}
// The outline with its glued stretch moved out by half the thickness. The middle sheet is drawn in by as much, so it then ends right on the glued line.
function glued(P, { a, b }, side, half) {
  const E = flatEdge(P, side); if (!E) return P; const l = hyp(E.b[0] - E.a[0], E.b[1] - E.a[1]), d = [(E.b[0] - E.a[0]) / l, (E.b[1] - E.a[1]) / l], out = [d[1] * half, -d[0] * half], along = q => (q[0] - E.a[0]) * d[0] + (q[1] - E.a[1]) * d[1];
  let [s, e] = [along(a), along(b)].sort((x, y) => x - y); if (s < half) s = 0; if (e > l - half) e = l; const on = s => [E.a[0] + d[0] * s, E.a[1] + d[1] * s], off = q => [q[0] + out[0], q[1] + out[1]], rest = [], n = P.pts.length, arc = ((E.u1 - E.u0) % P.L + P.L) % P.L;
  let k0 = 0; while (k0 < n && P.cum[k0] <= E.u1 + 1e-6) k0++; for (let k = 0; k < n; k++) { const i = (k0 + k) % n, w = ((P.cum[i] - E.u0) % P.L + P.L) % P.L; if (w > arc + .01 && w < P.L - .01) rest.push(P.pts[i]); }
  return makePiece([E.b, ...rest, E.a, ...(s ? [on(s)] : []), off(on(s)), off(on(e)), ...(e < l ? [on(e)] : [])]);
}

// box: from bendBox; without it, the outline's own. turn: degrees, the outline and its bends together
// glue: { a, b, side }: the ends of the line where it's glued to other foam, and whether that's its top (1) or bottom (-1)
export function createMould(Delaunator, outline, thick, bends, box = null, turn = 0, glue = null) {
  const B = box || makePiece(outline).box, face = turner(B, turn).to, P = makePiece(outline.map(face)), half = thick / 2, full = glue ? glued(P, glue, glue.side, half) : P, ring = insetLine(full, [0, full.L], half, true).pts;
  if (ring.length < 20) throw new Error('the mould is too narrow for this thickness');
  const M = makePiece(ring), mesh = meshPiece(Delaunator, M, 7, [], []), n = mesh.v.length, T = mesh.tris;
  const still = face(toMM(B, STILL)), adj = Array.from({ length: n }, () => new Set());
  for (let i = 0; i < T.length; i += 3) for (let j = 0; j < 3; j++) { const a = T[i + j], b = T[i + (j + 1) % 3]; adj[a].add(b); adj[b].add(a); }
  let home = 0; mesh.v.forEach((q, i) => { if (hyp(q[0] - still[0], q[1] - still[1]) < hyp(mesh.v[home][0] - still[0], mesh.v[home][1] - still[1])) home = i; });
  // which points each line moves: everything past it, within the cut it makes across the mould
  const lines = bends.map(b => {
    const a = face(toMM(B, b.a)), e = face(toMM(B, b.b)), L = hyp(e[0] - a[0], e[1] - a[1]) || 1, ux = (e[0] - a[0]) / L, uy = (e[1] - a[1]) / L;
    let nx = -uy, ny = ux; if ((still[0] - a[0]) * nx + (still[1] - a[1]) * ny > 0) { nx = -nx; ny = -ny; }
    const D = mesh.v.map(q => (q[0] - a[0]) * nx + (q[1] - a[1]) * ny), t = mesh.v.map(q => (q[0] - a[0]) * ux + (q[1] - a[1]) * uy), ts = [];
    for (let k = 0; k < mesh.ring; k++) { const j = (k + 1) % mesh.ring; if ((D[k] > 0) !== (D[j] > 0)) ts.push(t[k] + (t[j] - t[k]) * D[k] / (D[k] - D[j])); }
    ts.sort((x, y) => x - y); let lo = Infinity, hi = -Infinity;
    for (let k = 0; k + 1 < ts.length; k += 2) if (ts[k + 1] >= -1 && ts[k] <= L + 1) { lo = Math.min(lo, ts[k]); hi = Math.max(hi, ts[k + 1]); }
    const free = new Uint8Array(n);
    if (lo > hi) return { a, nx, ny, D, free, far: 0 }; // it misses the mould
    lo -= 1.5; hi += 1.5;
    const fill = own => { free.fill(0); const q = []; D.forEach((d, i) => { if (d > 0 && d < 14 && t[i] >= lo && t[i] <= hi) { free[i] = 1; q.push(i); } });
      while (q.length) { const i = q.pop(); for (const j of adj[i]) { if (free[j] || own && D[j] <= 0) continue; if ((D[i] > 0) !== (D[j] > 0)) { const c = t[i] + (t[j] - t[i]) * D[i] / (D[i] - D[j]); if (c >= lo && c <= hi) continue; } free[j] = 1; q.push(j); } } };
    fill(false); if (free[home]) fill(true);
    const m = Math.max(0, Math.min(L, (still[0] - a[0]) * ux + (still[1] - a[1]) * uy));
    return { a, nx, ny, D, free, far: hyp(a[0] + ux * m - still[0], a[1] + uy * m - still[1]) };
  });
  const order = lines.map((_, i) => i).sort((x, y) => lines[y].far - lines[x].far); // farthest first
  const X = new Float64Array(n * 3), self = { P, sheet: M, mesh, tris: T, ring: mesh.ring, pos: X, half, lines, angles: bends.map(() => 0) };
  self.bend = angles => {
    self.angles = [...angles];
    for (let i = 0; i < n; i++) {
      let x = mesh.v[i][0], y = mesh.v[i][1], z = 0;
      for (const k of order) {
        const l = lines[k], d = l.D[i], th = angles[k] * RAD; if (!th || !l.free[i] || d <= 0) continue;
        const rn = half + bends[k].radius, zc = Math.sign(th) * rn, s = Math.min(d, Math.abs(th) * rn), ph = Math.sign(th) * s / rn;
        const across = (x - l.a[0]) * l.nx + (y - l.a[1]) * l.ny, e = across - s, zr = z - zc, c = Math.cos(ph), sn = Math.sin(ph), to = e * c - zr * sn;
        x += (to - across) * l.nx; y += (to - across) * l.ny; z = zc + e * sn + zr * c;
      }
      X[i * 3] = x; X[i * 3 + 1] = y; X[i * 3 + 2] = z;
    }
  };
  self.bend(self.angles);
  // the way round: for each point of the sheet, the nearest point of its rim, and which way is out there
  const rim = Int32Array.from(mesh.v, (q, i) => { if (i < mesh.ring) return i; let b = 0, d = 1e9; for (let k = 0; k < mesh.ring; k++) { const e = hyp(mesh.v[k][0] - q[0], mesh.v[k][1] - q[1]); if (e < d) { d = e; b = k; } } return b; });
  const inn = Array.from({ length: mesh.ring }, (_, k) => [...adj[k]].filter(j => j >= mesh.ring));
  self.around = (tri, o) => { // a spot just outside the foam's edge nearest to this triangle, or false
    const r = rim[T[tri]], js = inn[r]; if (!js.length) return false; let x = 0, y = 0, z = 0;
    for (const j of js) { x += X[r * 3] - X[j * 3]; y += X[r * 3 + 1] - X[j * 3 + 1]; z += X[r * 3 + 2] - X[j * 3 + 2]; }
    const l = hyp(x, y, z) || 1, k = (half + 2) / l; o[0] = X[r * 3] + x * k; o[1] = X[r * 3 + 1] + y * k; o[2] = X[r * 3 + 2] + z * k; return true;
  };
  return self;
}

// ------------------------------------------------------------------ softness
// The foam gives like sofa foam, in two ways. Its thickness squashes where leather presses, softly at first and hard once
// it's nearly flat. And its middle sheet is pushed out of shape by whatever presses harder on one side, and springs back.
// The bent mould stays the resting shape: `move` is how far each point of the sheet is from it, spread smoothly over the foam.
export const SQUASH = .7; // foam can lose this much of its thickness and no more
export const FIRM = 20; // the usual firmness, 0 (very soft) to 100 (hardly gives). A scale of its own, not matched to real foam.
const GIVE = .35, SPREAD = 6; // how easily the sheet moves, and how widely
export function createSoft(mould, firm = FIRM) {
  const SOFT = .025 * 40 ** (firm / 100), SPRING = .0016 * 100 ** (firm / 100); // how hard it pushes back at first, how strongly the sheet returns
  const T = mould.tris, X = mould.pos, half = mould.half, n = X.length / 3, move = new Float64Array(n * 3), next = new Float64Array(n * 3), N = new Float64Array(n * 3), sets = Array.from({ length: n }, () => new Set());
  for (let i = 0; i < T.length; i += 3) for (let j = 0; j < 3; j++) { const a = T[i + j], b = T[i + (j + 1) % 3]; sets[a].add(b); sets[b].add(a); }
  const from = new Int32Array(n + 1), nb = []; sets.forEach((s, i) => { nb.push(...s); from[i + 1] = nb.length; });
  const faces = [0, 1, 2].map(() => new Float64Array(n)), hit = faces.map(() => new Float64Array(n)); // mm squashed: front, back, rim
  const soft = {
    move, faces, pull: null,
    rest() { // after the mould is bent: which way its front faces
      N.fill(0); for (let t = 0; t < T.length; t += 3) { const a = T[t] * 3, b = T[t + 1] * 3, c = T[t + 2] * 3, ux = X[b] - X[a], uy = X[b + 1] - X[a + 1], uz = X[b + 2] - X[a + 2], vx = X[c] - X[a], vy = X[c + 1] - X[a + 1], vz = X[c + 2] - X[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const i of [a, b, c]) { N[i] += x; N[i + 1] += y; N[i + 2] += z; } }
      for (let i = 0; i < n * 3; i += 3) { const l = hyp(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
    },
    clear() { move.fill(0); for (const f of faces) f.fill(0); },
    shift(t, o) { if (t < 0) { o[0] = o[1] = o[2] = 0; return o; } const a = T[t] * 3, b = T[t + 1] * 3, c = T[t + 2] * 3; for (let j = 0; j < 3; j++) o[j] = (move[a + j] + move[b + j] + move[c + j]) / 3; return o; },
    // Leather `deep` mm into the foam at triangle t, with g the way out: how far it's pushed back now. The sheet takes the same push.
    press(t, deep, g) {
      const e = Math.min(1, deep / (half * SQUASH)), k = Math.min(1.5, deep * (SOFT + (1 - SOFT) * e * e * e * e)), s = k * GIVE / 3;
      for (let j = 0; j < 3; j++) { const i = T[t + j] * 3; move[i] -= g[0] * s; move[i + 1] -= g[1] * s; move[i + 2] -= g[2] * s; } return k;
    },
    mark(t, deep, g) { const i = T[t] * 3, d = g[0] * N[i] + g[1] * N[i + 1] + g[2] * N[i + 2], h = hit[d > .6 ? 0 : d < -.6 ? 1 : 2]; for (let j = 0; j < 3; j++) h[T[t + j]] = Math.max(h[T[t + j]], deep); }, // for the picture and the numbers
    relax() {
      if (soft.pull) { const { i, to } = soft.pull; for (let j = 0; j < 3; j++) move[i * 3 + j] += (to[j] - X[i * 3 + j] - move[i * 3 + j]) * .5; }
      for (let i = 0; i < n; i++) { const a = from[i], b = from[i + 1], w = SPREAD / (b - a); let x = 0, y = 0, z = 0; for (let k = a; k < b; k++) { const q = nb[k] * 3; x += move[q]; y += move[q + 1]; z += move[q + 2]; }
        const s = (1 - SPRING) / (1 + SPREAD); next[i * 3] = (move[i * 3] + x * w) * s; next[i * 3 + 1] = (move[i * 3 + 1] + y * w) * s; next[i * 3 + 2] = (move[i * 3 + 2] + z * w) * s; }
      move.set(next);
    },
    settle() { // once a picture frame: the squashed depth, smoothed over the foam
      faces.forEach((f, s) => { const h = hit[s]; for (let i = 0; i < n; i++) { let m = 0; for (let k = from[i]; k < from[i + 1]; k++) m += h[nb[k]]; m /= from[i + 1] - from[i]; f[i] += (Math.min(half * SQUASH, Math.max(h[i], m)) - f[i]) * .3; } h.fill(0); });
    },
  };
  return soft;
}

// ------------------------------------------------------------------ a second piece of foam: the Cuff Mould
/* Flat. Glued to Mould 1 (hold), or, if they can't be glued, free to move and turn as a whole (carry). Its own shape stays put in its
   own frame; turn (3 x 3, by rows) and spot place that frame in the glove, turned about its middle o. */
export function createLoose(Delaunator, { outline, thick, firm, glue }) {
  const mould = createMould(Delaunator, outline, thick, [], null, 0, glue), soft = createSoft(mould, firm), grid = createGrid(3, thick / 2 + 12), Z = mould.pos, n = Z.length / 3, o = [0, 0, 0], sh = [0, 0, 0], I = [0, 0, 0];
  for (let i = 0; i < n * 3; i++) o[i % 3] += Z[i] / n;
  for (let i = 0; i < n * 3; i += 3) { const x = Z[i] - o[0], y = Z[i + 1] - o[1]; I[0] += y * y; I[1] += x * x; I[2] += x * x + y * y; }
  grid.build(Z, mould.tris); soft.rest(); let R = [1, 0, 0, 0, 1, 0, 0, 0, 1], W = [...o];
  const self = {
    mould, soft, tri: -1, get turn() { return R; }, get spot() { return W; }, middle: o,
    start(z) { R = [1, 0, 0, 0, 1, 0, 0, 0, 1]; W = [o[0], o[1], z]; soft.clear(); },
    out(x, y, z, a) { x -= o[0]; y -= o[1]; z -= o[2]; for (let j = 0; j < 3; j++) a[j] = R[j * 3] * x + R[j * 3 + 1] * y + R[j * 3 + 2] * z + W[j]; return a; }, // its own frame -> the glove's
    turnOut(g, a) { const [x, y, z] = g; for (let j = 0; j < 3; j++) a[j] = R[j * 3] * x + R[j * 3 + 1] * y + R[j * 3 + 2] * z; return a; },
    turnIn(g, a) { const [x, y, z] = g; for (let j = 0; j < 3; j++) a[j] = R[j] * x + R[3 + j] * y + R[6 + j] * z; return a; },
    at(x, y, z, g) { // distance to its middle sheet from a spot in the glove, and the way out in its own frame
      x -= W[0]; y -= W[1]; z -= W[2]; const a = R[0] * x + R[3] * y + R[6] * z + o[0], b = R[1] * x + R[4] * y + R[7] * z + o[1], c = R[2] * x + R[5] * y + R[8] * z + o[2];
      self.tri = grid.nearest(a, b, c); if (self.tri < 0) return Infinity; soft.shift(self.tri, sh); return grid.sample(a - sh[0], b - sh[1], c - sh[2], g);
    },
    place(r, w) { R = r; W = w; }, // turn and spot, when it's glued
    carry() { // once a picture frame: the part of the push that moves or turns the whole piece does so, the rest stays as bending
      const m = soft.move, d = [0, 0, 0], w = [0, 0, 0]; for (let i = 0; i < n * 3; i++) d[i % 3] += m[i] / n;
      for (let i = 0; i < n * 3; i += 3) { const x = Z[i] - o[0], y = Z[i + 1] - o[1]; w[0] += y * m[i + 2]; w[1] -= x * m[i + 2]; w[2] += x * m[i + 1] - y * m[i]; }
      for (let j = 0; j < 3; j++) { d[j] *= .5; w[j] *= .5 / I[j]; }
      for (let i = 0; i < n * 3; i += 3) { const x = Z[i] - o[0], y = Z[i + 1] - o[1]; m[i] -= d[0] - w[2] * y; m[i + 1] -= d[1] + w[2] * x; m[i + 2] -= d[2] + w[0] * y - w[1] * x; }
      const t = self.turnOut(d, [0, 0, 0]); W = W.map((v, j) => v + t[j]);
      const S = [1, -w[2], w[1], w[2], 1, -w[0], -w[1], w[0], 1], M = R.map((_, i) => { const r = Math.floor(i / 3) * 3, c = i % 3; return R[r] * S[c] + R[r + 1] * S[3 + c] + R[r + 2] * S[6 + c]; });
      let u = [M[0], M[3], M[6]], v = [M[1], M[4], M[7]]; const a = hyp(...u); u = u.map(x => x / a); const k = u[0] * v[0] + u[1] * v[1] + u[2] * v[2]; v = v.map((x, j) => x - k * u[j]); const b = hyp(...v); v = v.map(x => x / b);
      R = [u[0], v[0], u[1] * v[2] - u[2] * v[1], u[1], v[1], u[2] * v[0] - u[0] * v[2], u[2], v[2], u[0] * v[1] - u[1] * v[0]];
    },
  };
  return self;
}

// ------------------------------------------------------------------ distance to the middle sheet
const cp = [0, 0, 0];
function closest(X, a, b, c, px, py, pz) { // closest point of a triangle (Ericson), into cp; returns the distance
  const ax = X[a], ay = X[a + 1], az = X[a + 2], ux = X[b] - ax, uy = X[b + 1] - ay, uz = X[b + 2] - az, vx = X[c] - ax, vy = X[c + 1] - ay, vz = X[c + 2] - az;
  const d1 = ux * (px - ax) + uy * (py - ay) + uz * (pz - az), d2 = vx * (px - ax) + vy * (py - ay) + vz * (pz - az), uu = ux * ux + uy * uy + uz * uz, uv = ux * vx + uy * vy + uz * vz, vv = vx * vx + vy * vy + vz * vz;
  const d3 = d1 - uu, d4 = d2 - uv, d5 = d1 - uv, d6 = d2 - vv, vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4; let s = 0, t = 0;
  if (d1 <= 0 && d2 <= 0) { /* corner a */ } else if (d3 >= 0 && d4 <= d3) s = 1; else if (vc <= 0 && d1 >= 0 && d3 <= 0) s = d1 / (d1 - d3); else if (d6 >= 0 && d5 <= d6) t = 1;
  else if (vb <= 0 && d2 >= 0 && d6 <= 0) t = d2 / (d2 - d6); else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { t = (d4 - d3) / (d4 - d3 + d5 - d6); s = 1 - t; } else { const k = 1 / (va + vb + vc); s = vb * k; t = vc * k; }
  cp[0] = ax + s * ux + t * vx; cp[1] = ay + s * uy + t * vy; cp[2] = az + s * uz + t * vz;
  return hyp(px - cp[0], py - cp[1], pz - cp[2]);
}
export function createGrid(cell = 3, band = 44) {
  let nx = 0, ny = 0, nz = 0, ox = 0, oy = 0, oz = 0, dist = new Float32Array(0), tri = new Int32Array(0);
  const g = {
    build(X, T) {
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < X.length; i++) { const j = i % 3; if (X[i] < lo[j]) lo[j] = X[i]; if (X[i] > hi[j]) hi[j] = X[i]; }
      [ox, oy, oz] = lo.map(v => v - band - cell); [nx, ny, nz] = hi.map((v, j) => Math.ceil((v - lo[j] + 2 * band) / cell) + 3);
      const N = nx * ny * nz; if (dist.length < N) { dist = new Float32Array(N); tri = new Int32Array(N); } dist.fill(1e6, 0, N); tri.fill(-1, 0, N);
      const q = [], test = (i, j, k, t) => { const c = i + nx * (j + ny * k), d = closest(X, T[t] * 3, T[t + 1] * 3, T[t + 2] * 3, ox + i * cell, oy + j * cell, oz + k * cell); if (d < dist[c] - 1e-4 && d < band) { dist[c] = d; tri[c] = t; q.push(i, j, k); } };
      for (let t = 0; t < T.length; t += 3) for (const [a, b, c] of [[1 / 3, 1 / 3, 1 / 3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]) {
        const p = [0, 1, 2].map(j => a * X[T[t] * 3 + j] + b * X[T[t + 1] * 3 + j] + c * X[T[t + 2] * 3 + j]); test(Math.round((p[0] - ox) / cell), Math.round((p[1] - oy) / cell), Math.round((p[2] - oz) / cell), t);
      }
      for (let h = 0; h < q.length; h += 3) { const i = q[h], j = q[h + 1], k = q[h + 2], t = tri[i + nx * (j + ny * k)];
        if (i > 0) test(i - 1, j, k, t); if (i < nx - 1) test(i + 1, j, k, t); if (j > 0) test(i, j - 1, k, t); if (j < ny - 1) test(i, j + 1, k, t); if (k > 0) test(i, j, k - 1, t); if (k < nz - 1) test(i, j, k + 1, t); }
    },
    // distance to the middle sheet at x, y, z and the way out, into o[0..2]; Infinity when far away
    sample(x, y, z, o) {
      const fx = (x - ox) / cell, fy = (y - oy) / cell, fz = (z - oz) / cell, i = Math.floor(fx), j = Math.floor(fy), k = Math.floor(fz);
      if (i < 0 || j < 0 || k < 0 || i > nx - 2 || j > ny - 2 || k > nz - 2) return Infinity;
      const c = i + nx * (j + ny * k), yy = nx, zz = nx * ny, a = dist[c], b = dist[c + 1], d = dist[c + yy], e = dist[c + yy + 1], f = dist[c + zz], g1 = dist[c + zz + 1], h = dist[c + zz + yy], l = dist[c + zz + yy + 1];
      if (a + b + d + e + f + g1 + h + l > 1e5) return Infinity;
      const u = fx - i, v = fy - j, w = fz - k, u1 = 1 - u, v1 = 1 - v, w1 = 1 - w;
      let X = v1 * w1 * (b - a) + v * w1 * (e - d) + v1 * w * (g1 - f) + v * w * (l - h), Y = u1 * w1 * (d - a) + u * w1 * (e - b) + u1 * w * (h - f) + u * w * (l - g1), Z = u1 * v1 * (f - a) + u * v1 * (g1 - b) + u1 * v * (h - d) + u * v * (l - e);
      const m = Math.sqrt(X * X + Y * Y + Z * Z) || 1; o[0] = X / m; o[1] = Y / m; o[2] = Z / m;
      return u1 * v1 * w1 * a + u * v1 * w1 * b + u1 * v * w1 * d + u * v * w1 * e + u1 * v1 * w * f + u * v1 * w * g1 + u1 * v * w * h + u * v * w * l;
    },
    nearest(x, y, z) { const i = Math.round((x - ox) / cell), j = Math.round((y - oy) / cell), k = Math.round((z - oz) / cell); return i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || k >= nz ? -1 : tri[i + nx * (j + ny * k)]; },
  };
  return g;
}
