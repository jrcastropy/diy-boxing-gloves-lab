// Sewing Lab, the sewing itself. Leather is a net of triangles whose sides keep their flat length, so it bends and
// ruffles but doesn't stretch. Seams pull matching spots together. The foam is soft: leather squashes and bends it, but can't go through it.
// Order of work: lay the leather round the flat mould, fold both to the mould's bends in one go, close the seams, then
// draw up the gathers. Changing a bend later moves the sewn glove along with the foam.
import { makePiece, measureSeam, drawnIn, pairing, sampler, meshPiece, locate, at, nearestU, inside } from './pattern.js';
import { createMould, createGrid, createSoft, createLoose, glueCuff, turner, SQUASH } from './mould.js';

const hyp = Math.hypot;
export const SEWN = 5; // seconds of sewing before judging whether the mould fits
export const LEATHER = 1; // mm thick
// How far a seam may be open on average, in mm, before the mould counts as too big for the leather. Even
// with thin foam some seams stay 3 to 4 mm open here, mostly at the thumb crotch, so less than 5 says nothing. Without neat folds the
// leather crumples more coarsely than in real life, so a gathered seam is allowed more, the tighter it's gathered.
export const allowed = (m, neat = true) => 5 + (!neat && m.even && m.ratio > 1.05 ? 2 * (m.ratio - 1) : 0);
export const isDrawn = (s, m) => drawnIn(s) && m.ratio > 1.05; // enough extra leather for folds
const CURVE = { round: 45, spans: [15, 30, 60], near: 130, clear: 30, hold: .4 }; // the Palm by the finger seam curves, it doesn't crease: the tightest curve (mm radius), how far apart the spots held to it are, how near the seam and how clear of the other seams they lie, how firmly. Set by eye to a photo of a real glove
const FOLDS = 60; // how far the folds of a drawn-in seam run into the piece, mm: what looks right, not measured
const GRIP = .1; // how much foam holds back leather sliding over it
const STIFF = .2; // how much leather resists being bent
const TURN = 2.5; // degrees a bend may move at a time

/* setup: { pieces: { key: piece }, seams, lay: from layout(), mould: { outline, thick, bends, box, firm, turn },
   cuff: the Cuff Mould { outline, thick, firm } or null, h: mesh size in mm,
   neat: false to let the extra leather of a gathered or ruffled seam crumple by itself } */
export function createSim(Delaunator, setup) {
  const { pieces, lay, h = 6, neat = true } = setup, keys = Object.keys(pieces), parts = [], by = {};
  const live = setup.seams.map((s, id) => ({ s, id, m: measureSeam(pieces, s) })).filter(x => !x.m.bad);
  const glue = setup.cuff && glueCuff(setup.mould.outline.map(turner(setup.mould.box || makePiece(setup.mould.outline).box, setup.mould.turn).to), setup.cuff.outline);
  const mould = createMould(Delaunator, setup.mould.outline, setup.mould.thick, setup.mould.bends, setup.mould.box, setup.mould.turn, glue && { ...glue, side: -1 });
  let goal = setup.mould.bends.map(b => b.angle);
  const grid = createGrid(), soft = createSoft(mould, setup.mould.firm), sh = [0, 0, 0];
  const cuff = setup.cuff ? createLoose(Delaunator, glue ? { ...setup.cuff, outline: setup.cuff.outline.map(glue.to), glue: { ...glue, side: 1 } } : setup.cuff) : null, cuffAt = !cuff || glue ? 0 : (() => { // how far behind Mould 1's middle it starts: against the Cuff, or behind Mould 1 if they overlap
    const hc = cuff.mould.half, over = cuff.mould.P.pts.some(q => inside(mould.P, q)) || mould.P.pts.some(q => inside(cuff.mould.P, q)); return over ? -(mould.half + hc + .5) : Math.min(0, -(mould.half + 3.5 - hc)); })();
  /* The glue: the Cuff Mould is held by the glued line and by the foam just above it, so it goes on straight from Mould 1.
     Each point of its top edge is kept on the very spot of Mould 1 it's glued to, also where that edge is bent or squashed. */
  const joint = glue && (() => {
    const { a, b, up, dir } = glue, l = hyp(b[0] - a[0], b[1] - a[1]), spot = (s, h) => { const r = locate(mould.mesh, [a[0] + dir[0] * s + up[0] * h, a[1] + dir[1] * s + up[1] * h]); return { i: r.i, w: r.w }; }, C = cuff.mould, rows = [], ends = [];
    const now = (r, o) => { o[0] = o[1] = o[2] = 0; for (let k = 0; k < 3; k++) for (let j = 0; j < 3; j++) o[j] += r.w[k] * (mould.pos[r.i[k] * 3 + j] + soft.move[r.i[k] * 3 + j]); return o; };
    for (let k = 0; k <= 8; k++) { const s = mould.half + (l - 2 * mould.half) * k / 8; rows.push({ s: s - l / 2, on: spot(s, 0), above: spot(s, 14) }); }
    for (let k = 0; k < C.ring; k++) { const [x, y] = C.mesh.v[k], s = (x - a[0]) * dir[0] + (y - a[1]) * dir[1]; if (Math.abs((x - a[0]) * up[0] + (y - a[1]) * up[1]) < .5) ends.push({ k: k * 3, at: spot(s, 0) }); }
    const p = [0, 0, 0], q = [0, 0, 0], unit = v => { const m = hyp(...v) || 1; return v.map(x => x / m); }, F = [[dir[0], dir[1], 0], [up[0], up[1], 0], [0, 0, 1]], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0];
    return {
      hold() { // the whole piece: along the glued line, and straight on from the foam above it
        const c = [0, 0, 0], x = [0, 0, 0], y = [0, 0, 0]; let ss = 0; for (const r of rows) { now(r.on, p); now(r.above, q); ss += r.s * r.s; for (let j = 0; j < 3; j++) { c[j] += p[j] / rows.length; x[j] += p[j] * r.s; y[j] += q[j] - p[j]; } }
        const X = unit(x), d = X[0] * y[0] + X[1] * y[1] + X[2] * y[2], Y = unit(y.map((v, j) => v - d * X[j])), G = [X, Y, [X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0]]], R = [];
        for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) R.push(G[0][i] * F[0][j] + G[1][i] * F[1][j] + G[2][i] * F[2][j]);
        const o = cuff.middle.map((v, j) => v - m[j]); cuff.place(R, c.map((v, i) => v + R[i * 3] * o[0] + R[i * 3 + 1] * o[1] + R[i * 3 + 2] * o[2]));
      },
      stick() { const { spot: W, middle: o } = cuff, U = cuff.soft.move, Z = C.pos; for (const e of ends) { now(e.at, p); for (let j = 0; j < 3; j++) p[j] -= W[j]; cuff.turnIn(p, q); for (let j = 0; j < 3; j++) U[e.k + j] = q[j] + o[j] - Z[e.k + j]; } },
      apart() { let d = 0; for (const e of ends) { const i = e.k, Z = C.pos, U = cuff.soft.move; now(e.at, p); cuff.out(Z[i] + U[i], Z[i + 1] + U[i + 1], Z[i + 2] + U[i + 2], q); d = Math.max(d, hyp(p[0] - q[0], p[1] - q[1], p[2] - q[2])); } return { points: ends.length, most: d }; },
    };
  })();
  // distance to the foam's middle sheet where the leather has pushed it to; `tri` is the nearest bit of foam
  let tri = -1; const foamAt = (x, y, z, o) => { tri = grid.nearest(x, y, z); soft.shift(tri, sh); return grid.sample(x - sh[0], y - sh[1], z - sh[2], o); };
  let n = 0;
  for (const key of keys) {
    const lines = [], breaks = [];
    for (const { s, m } of live) for (const [e, line, sp] of [[s.a, m.inA, m.sa], [s.b, m.inB, m.sb]]) if (e.piece === key) { lines.push({ line, d: s.d, crease: !m.lap }); breaks.push(...sp); }
    const M = meshPiece(Delaunator, pieces[key], h, lines, breaks);
    M.key = key; M.lines = lines; M.start = n; M.front = lay[key].front; n += M.v.length; parts.push(M); by[key] = M;
  }
  const X = new Float64Array(n * 3), Q = new Float64Array(n * 3), V = new Float64Array(n * 3), N = new Float64Array(n * 3), F = new Float64Array(n * 2), part = new Int32Array(n), zone = new Uint8Array(n), strip = new Uint8Array(n), hem = [], T = [], E = [], B = [];
  parts.forEach((M, pi) => {
    M.v.forEach((q, i) => { const k = M.start + i; part[k] = pi; F[k * 2] = q[0]; F[k * 2 + 1] = q[1]; });
    const seen = new Map(), dist = (a, b) => hyp(M.v[a][0] - M.v[b][0], M.v[a][1] - M.v[b][1]);
    for (let i = 0; i < M.tris.length; i += 3) {
      T.push(M.start + M.tris[i], M.start + M.tris[i + 1], M.start + M.tris[i + 2]);
      for (let j = 0; j < 3; j++) { const a = M.tris[i + j], b = M.tris[i + (j + 1) % 3], o = M.tris[i + (j + 2) % 3], k = Math.min(a, b) * 1e6 + Math.max(a, b); seen.has(k) ? seen.get(k).push(o) : seen.set(k, [a, b, o]); }
    }
    seen.forEach(e => {
      E.push([M.start + e[0], M.start + e[1], dist(e[0], e[1])]);
      const mk = M.marks[e[0]], crease = mk && mk === M.marks[e[1]] && M.lines[mk - 1].crease; // leather folds freely along a stitch line
      if (e.length === 4 && !crease) B.push([M.start + e[2], M.start + e[3], dist(e[2], e[3])]);
    });
  });
  /* Leather drawn in at a seam: along the seam it takes up less room than when flat, the rest is in folds too small for these triangles.
     Right at the stitches it's as short as the edge it's sewn to; the folds run out FOLDS mm into the piece. */
  const drawn = [];
  if (neat) for (const { s, m } of live) if (isDrawn(s, m)) { const long = m.lenB >= m.lenA, line = long ? m.mainB : m.mainA, e = long ? s.b : s.a; drawn.push({ part: by[e.piece], line: line.pts, len: line.len, s: line.s, r: 1 / m.ratio }); }
  const room = (i, j) => { // how long the way from flat spot i to j may be once the seam is drawn in
    const M = parts[part[i]]; let dx = F[j * 2] - F[i * 2], dy = F[j * 2 + 1] - F[i * 2 + 1];
    for (const g of drawn) { if (g.part !== M) continue; const x = (F[i * 2] + F[j * 2]) / 2, y = (F[i * 2 + 1] + F[j * 2 + 1]) / 2; let b = 0, d = Infinity; g.line.forEach((q, k) => { const l = (q[0] - x) ** 2 + (q[1] - y) ** 2; if (l < d) { d = l; b = k; } });
      const n = g.line.length, a = g.line[Math.max(0, b - 2)], c = g.line[Math.min(n - 1, b + 2)], l = hyp(c[0] - a[0], c[1] - a[1]) || 1, tx = (c[0] - a[0]) / l, ty = (c[1] - a[1]) / l, end = Math.min(1, Math.min(g.s[b], g.len - g.s[b]) / 12), u = Math.min(1, Math.sqrt(d) / FOLDS), f = 1 - (1 - g.r) * (1 - u * u * (3 - 2 * u)) * end;
      const t = (dx * tx + dy * ty) * (f - 1); dx += tx * t; dy += ty * t; }
    return hyp(dx, dy); };
  const eI = Int32Array.from(E.flatMap(e => [e[0], e[1]])), eR = Float64Array.from(E, e => e[2]), bI = Int32Array.from(B.flatMap(e => [e[0], e[1]])), bR = Float64Array.from(B, e => e[2]), eFlat = eR.slice(), bFlat = bR.slice(), eIn = Float64Array.from(E, e => room(e[0], e[1])), bIn = Float64Array.from(B, e => room(e[0], e[1]));
  const drawUp = t => { const k = Math.max(0, Math.min(1, (t - .5) / 2)); for (let z = 0; z < eR.length; z++) eR[z] = eFlat[z] + (eIn[z] - eFlat[z]) * k; for (let z = 0; z < bR.length; z++) bR[z] = bFlat[z] + (bIn[z] - bFlat[z]) * k; };
  // Where a much longer edge is drawn in, the shorter piece spans the curl in one smooth hollow. Without this it sags and creases, and the seam dips.
  const stay = [];
  if (neat) for (const { s, m } of live) if (isDrawn(s, m) && m.ratio > 1.5) {
    const longB = m.lenB >= m.lenA, key = (longB ? s.a : s.b).piece, M = by[key], P = pieces[key], v = M.v, own = (longB ? m.mainA : m.mainB).pts, others = live.flatMap(l => l.s === s ? [] : [[l.s.a, l.m.mainA], [l.s.b, l.m.mainB]].filter(([e]) => e.piece === key).flatMap(([, line]) => line.pts));
    const off = (pts, q) => { let d = Infinity; for (const p of pts) d = Math.min(d, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2); return Math.sqrt(d); }, on = v.map((_, i) => i).filter(i => off(own, v[i]) < CURVE.near && off(others, v[i]) > CURVE.clear);
    for (const span of CURVE.spans) { const bow = span / 2 / CURVE.round, short = Math.sin(bow) / bow; for (const i of on) for (let k = 0; k < 4; k++) {
      const x = v[i][0] + Math.cos(k * Math.PI / 4) * span, y = v[i][1] + Math.sin(k * Math.PI / 4) * span; let b = -1, d = 16; for (const j of on) { const e = (v[j][0] - x) ** 2 + (v[j][1] - y) ** 2; if (e < d) { d = e; b = j; } } if (b < 0) continue;
      let whole = true; for (let t = 1; t < 8 && whole; t++) whole = inside(P, [v[i][0] + (v[b][0] - v[i][0]) * t / 8, v[i][1] + (v[b][1] - v[i][1]) * t / 8]); if (whole) stay.push([M.start + i, M.start + b, hyp(v[b][0] - v[i][0], v[b][1] - v[i][1]) * short]); } } // not across the slit
  }
  const sI = Int32Array.from(stay.flatMap(e => [e[0], e[1]])), sR = Float64Array.from(stay, e => e[2]);
  // ---- seams: pairs of weighted spots that have to meet
  const pairs = [];
  live.forEach(({ s, m }, si) => {
    const A = pieces[s.a.piece], Bp = pieces[s.b.piece], MA = by[s.a.piece], MB = by[s.b.piece], pr = pairing(m, s), ga = sampler(m.mainA), gb = sampler(m.mainB), cnt = Math.max(3, Math.round(Math.max(m.sewn, m.even ? Math.max(m.lenA, m.lenB) : 0) / (h * .7)));
    const loc = (M, q) => { const r = locate(M, q); return { i: r.i.map(k => k + M.start), w: r.w }; };
    const put = (qa, qb, row, more) => pairs.push({ a: loc(MA, qa), b: loc(MB, qb), row, seam: si, ...more });
    const inner = (P, u) => { const a = at(P, u - 2), b = at(P, u + 2), c = at(P, u), l = hyp(b[0] - a[0], b[1] - a[1]) || 1, r = s.d + 1.6 * h; return [c[0] - (b[1] - a[1]) / l * r, c[1] + (b[0] - a[0]) / l * r]; };
    const byU = (line, u) => { let b = line.pts[0]; for (const p of line.pts) if (Math.abs(p[2] - u) < Math.abs(b[2] - u)) b = p; return b; };
    for (let k = 0; k <= cnt; k++) {
      const qa = ga(pr.a(k / cnt)), qb = gb(pr.b(k / cnt)); put(qa, qb, 0);
      if (m.lap) put(byU(m.inA, qa[2]), byU(m.cutB, qb[2]), 1); else put(at(A, qa[2]), at(Bp, qb[2]), 2, { sa: loc(MA, qa), sb: loc(MB, qb), ia: loc(MA, inner(A, qa[2])), ib: loc(MB, inner(Bp, qb[2])), depth: s.d * .9 });
    }
    for (const [M, P, sp] of [[MA, A, m.sa], [MB, Bp, m.sb]]) M.v.forEach((q, i) => {
      const e = (M.edge ??= M.v.map(v => nearestU(P, v)))[i], on = (((e.u - sp[0]) % P.L) + P.L) % P.L <= sp[1] - sp[0] + 1e-6;
      if (on && e.d < s.d + 1.5 * h) zone[M.start + i] = 1;
      if (on && !m.lap && e.d < s.d - .3) strip[M.start + i] = 1;
    });
  });

  const P3 = (r, o) => { const [i, j, k] = r.i, w = r.w; for (let q = 0; q < 3; q++) o[q] = w[0] * X[i * 3 + q] + w[1] * X[j * 3 + q] + w[2] * X[k * 3 + q]; return o; };
  const N3 = (r, o) => { const [i, j, k] = r.i, w = r.w; for (let q = 0; q < 3; q++) o[q] = w[0] * N[i * 3 + q] + w[1] * N[j * 3 + q] + w[2] * N[k * 3 + q]; const l = hyp(o[0], o[1], o[2]) || 1; o[0] /= l; o[1] /= l; o[2] /= l; return o; };
  const push = (r, x, y, z) => { for (let q = 0; q < 3; q++) { const i = r.i[q] * 3, w = r.w[q]; X[i] += x * w; X[i + 1] += y * w; X[i + 2] += z * w; } };
  pairs.forEach(c => { c.d = [...c.a.w, ...c.b.w].reduce((s, w) => s + w * w, 0); });
  function normals() {
    N.fill(0);
    for (let t = 0; t < T.length; t += 3) {
      const a = T[t] * 3, b = T[t + 1] * 3, c = T[t + 2] * 3, ux = X[b] - X[a], uy = X[b + 1] - X[a + 1], uz = X[b + 2] - X[a + 2], vx = X[c] - X[a], vy = X[c + 1] - X[a + 1], vz = X[c + 2] - X[a + 2];
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
      N[a] += x; N[a + 1] += y; N[a + 2] += z; N[b] += x; N[b + 1] += y; N[b + 2] += z; N[c] += x; N[c + 1] += y; N[c + 2] += z;
    }
    for (let i = 0; i < n * 3; i += 3) { const l = hyp(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
  }
  // leather against leather: spots from different places that come too close push apart (coarse, but stops big pass-throughs)
  let close = [];
  function findClose() {
    close = []; const r = h * .5, cell = r * 1.5, map = new Map(), K = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + z + 512, C = i => Math.floor(X[i] / cell);
    for (let i = 0; i < n; i++) { const k = K(C(i * 3), C(i * 3 + 1), C(i * 3 + 2)), c = map.get(k); c ? c.push(i) : map.set(k, [i]); }
    for (let i = 0; i < n; i++) { const x = C(i * 3), y = C(i * 3 + 1), z = C(i * 3 + 2);
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) { const m = map.get(K(x + a, y + b, z + c)); if (m) for (const j of m) {
        if (j <= i || zone[i] || zone[j]) continue;
        if (part[i] === part[j] && hyp(F[i * 2] - F[j * 2], F[i * 2 + 1] - F[j * 2 + 1]) < 2.6 * h) continue;
        if (hyp(X[i * 3] - X[j * 3], X[i * 3 + 1] - X[j * 3 + 1], X[i * 3 + 2] - X[j * 3 + 2]) < cell) close.push(i, j);
      } } }
  }
  function lengths(I, R, soft, onlyShort, fwd) {
    for (let z = 0, m = R.length; z < m; z++) {
      const e = fwd ? z : m - 1 - z, a = I[e * 2] * 3, b = I[e * 2 + 1] * 3, dx = X[b] - X[a], dy = X[b + 1] - X[a + 1], dz = X[b + 2] - X[a + 2], l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9;
      if (onlyShort && l >= R[e]) continue;
      const k = (l - R[e]) / l * soft * .5;
      X[a] += dx * k; X[a + 1] += dy * k; X[a + 2] += dz * k; X[b] -= dx * k; X[b + 1] -= dy * k; X[b + 2] -= dz * k;
    }
  }
  // Move the mould on towards its bend angles, taking the leather nearest to each bit of foam along with it.
  function bendOn(all = false) {
    const now = mould.angles, next = all ? goal : now.map((a, i) => a + Math.max(-TURN, Math.min(TURN, goal[i] - a)));
    if (next.every((a, i) => a === now[i])) return false;
    const Y = mould.pos.slice(), S = mould.tris, near = new Int32Array(n); for (let i = 0; i < n; i++) near[i] = grid.nearest(X[i * 3], X[i * 3 + 1], X[i * 3 + 2]);
    const g0 = [0, 0, 0]; mould.bend(next); const Z = mould.pos;
    const frame = (P, t, o) => { const a = S[t] * 3, b = S[t + 1] * 3, c = S[t + 2] * 3; let ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2]; const l = hyp(ux, uy, uz); ux /= l; uy /= l; uz /= l;
      const vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2]; let wx = uy * vz - uz * vy, wy = uz * vx - ux * vz, wz = ux * vy - uy * vx; const m = hyp(wx, wy, wz); wx /= m; wy /= m; wz /= m;
      o[0] = P[a]; o[1] = P[a + 1]; o[2] = P[a + 2]; o[3] = ux; o[4] = uy; o[5] = uz; o[6] = wx; o[7] = wy; o[8] = wz; o[9] = wy * uz - wz * uy; o[10] = wz * ux - wx * uz; o[11] = wx * uy - wy * ux; return o; };
    const f = new Float64Array(12), g = new Float64Array(12);
    for (let i = 0; i < n; i++) { const t = near[i]; if (t < 0) continue; const d = foamAt(X[i * 3], X[i * 3 + 1], X[i * 3 + 2], g0), hold = all ? 1 : Math.max(0, Math.min(1, (mould.half + 26 - d) / 18)); if (!hold) continue;
      frame(Y, t, f); frame(Z, t, g); const x = X[i * 3] - f[0], y = X[i * 3 + 1] - f[1], z = X[i * 3 + 2] - f[2], a = x * f[3] + y * f[4] + z * f[5], b = x * f[6] + y * f[7] + z * f[8], c = x * f[9] + y * f[10] + z * f[11];
      for (let j = 0; j < 3; j++) X[i * 3 + j] += (g[j] + a * g[3 + j] + b * g[6 + j] + c * g[9 + j] - X[i * 3 + j]) * hold; }
    grid.build(Z, S); soft.rest(); sim.mouldChanged = true; return true;
  }
  // Before sewing, leather that reaches past the foam's edge is wrapped round it, as you would by hand. The wrist stays open.
  function wrap([x, y], z) {
    const S = mould.sheet, foot = S.box[1] + 4, g = Math.abs(z);
    if (y < foot + 30 || inside(S, [x, y])) return [x, y, z];
    const e = nearestU(S, [x, y]), c = at(S, e.u); if (e.d < 1e-3) return [x, y, z];
    const ox = (x - c[0]) / e.d, oy = (y - c[1]) / e.d, a = Math.min(e.d / g, Math.PI), r = Math.max(0, e.d - Math.PI * g), k = g * Math.sin(a) - r;
    return [c[0] + ox * k, c[1] + oy * k, z * Math.cos(a) * (a >= Math.PI ? 1.12 : 1)];
  }
  const p = [0, 0, 0], q = [0, 0, 0], u = [0, 0, 0], g = [0, 0, 0], ia = [0, 0, 0], ib = [0, 0, 0], mid = [0, 0, 0], out = [0, 0, 0];
  const sim = {
    parts, pos: X, normals: N, tris: T, strip, pairs, live, count: n, time: 0, frame: 0, moving: 1e9, bending: true, mouldChanged: true, grab: null,
    mould, soft, cuff, joint,
    start() { // lay everything out flat, front pieces in front of the mould and back ones behind it
      mould.bend(mould.angles.map(() => 0)); grid.build(mould.pos, mould.tris); soft.clear(); soft.rest();
      const gap = mould.half + 5;
      for (const M of parts) { const { f, front } = lay[M.key]; M.v.forEach((v, i) => { const [x, y, z] = wrap(f(v), front ? gap : -gap), k = (M.start + i) * 3; X[k] = x; X[k + 1] = y; X[k + 2] = !cuff || !inside(cuff.mould.P, [x, y]) ? z : front ? Math.max(z, cuffAt + cuff.mould.half + 1.5) : Math.min(z, cuffAt - cuff.mould.half - 1.5); }); } cuff?.start(cuffAt);
      hem.length = 0; let low = Infinity; for (let i = 0; i < n; i++) low = Math.min(low, X[i * 3 + 1]); if (low < mould.P.box[1] - 40) for (let i = 0; i < n; i++) if (X[i * 3 + 1] < low + 14) hem.push([i * 3, X[i * 3 + 2]]);
      V.fill(0); bendOn(true); if (joint) { joint.hold(); joint.stick(); } sim.time = 0; sim.frame = 0; sim.bending = true; sim.mouldChanged = true; normals();
    },
    setAngles(a) { goal = [...a]; sim.bending = true; },
    step(sub = 12) { // one picture frame, in `sub` small steps
      if (sim.bending && sim.frame % 2 === 0) { sim.bending = bendOn(); }
      if (sim.frame % 2 === 0) findClose();
      if (drawn.length && sim.time < 3) drawUp(sim.time);
      normals();
      const keep = Math.pow(.90, 14 / sub), since = sim.time - .3, need = mould.half + LEATHER / 2, r = h * .5; let mv = 0;
      const pull = live.map(({ s }) => (since < 0 ? 0 : drawnIn(s) ? Math.max(0, Math.min(.6, (since - 1) * .3)) : Math.min(.8, .05 + since * .4)) * 14 / sub);
      for (let it = 0; it < sub; it++) {
        for (let k = 0; k < n * 3; k++) { Q[k] = X[k]; X[k] += V[k] * keep; }
        for (const [k, z] of hem) { X[k + 1] -= .012; X[k + 2] += (z - X[k + 2]) * .002; } // no wrist inside: hold the open end down and apart
        for (const c of pairs) {
          const reach = pull[c.seam]; if (!reach) continue;
          if (c.row === 2) { // the two seam strips fold to the inside: away from the way both pieces face, and in from the edge
            P3(c.ia, ia); P3(c.ib, ib); P3(c.sa, p); P3(c.sb, q); if (hyp(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 8) continue;
            N3(c.ia, u); N3(c.ib, g); for (let j = 0; j < 3; j++) { mid[j] = (p[j] + q[j]) / 2; out[j] = u[j] + g[j] + (2 * mid[j] - ia[j] - ib[j]) / (2 * h); }
            const l = hyp(out[0], out[1], out[2]) || 1; for (let j = 0; j < 3; j++) mid[j] -= out[j] / l * c.depth;
            P3(c.a, p); P3(c.b, q); push(c.a, (mid[0] - p[0]) * .03, (mid[1] - p[1]) * .03, (mid[2] - p[2]) * .03); push(c.b, (mid[0] - q[0]) * .03, (mid[1] - q[1]) * .03, (mid[2] - q[2]) * .03); continue;
          }
          P3(c.a, p); P3(c.b, q); const lap = live[c.seam].m.lap;
          if (lap) { N3(c.b, u); const off = LEATHER; q[0] += u[0] * off; q[1] += u[1] * off; q[2] += u[2] * off; }
          const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], l = Math.sqrt(dx * dx + dy * dy + dz * dz); if (l < 1e-9) continue;
          if (l > mould.half) { // foam in between: the thread goes round its edge, not through it
            mid[0] = (p[0] + q[0]) / 2; mid[1] = (p[1] + q[1]) / 2; mid[2] = (p[2] + q[2]) / 2;
            if (foamAt(mid[0], mid[1], mid[2], g) < mould.half * (1 - SQUASH)) { const t = tri; if (t >= 0 && mould.around(t, out)) { for (let j = 0; j < 3; j++) out[j] += sh[j];
              for (const [r, x] of [[c.a, p], [c.b, q]]) { const ax = out[0] - x[0], ay = out[1] - x[1], az = out[2] - x[2], m = Math.sqrt(ax * ax + ay * ay + az * az) || 1, k = Math.min(m * .5, reach) / m; push(r, ax * k, ay * k, az * k); } continue; } }
          }
          const k = Math.min(l * (c.row ? .15 : .4), reach * (c.row ? .5 : 1)) / l / c.d; push(c.a, dx * k, dy * k, dz * k); push(c.b, -dx * k, -dy * k, -dz * k);
        }
        lengths(bI, bR, STIFF, true, it & 1); lengths(sI, sR, CURVE.hold, true, it & 1);
        for (let c = 0; c < close.length; c += 2) { const a = close[c] * 3, b = close[c + 1] * 3, dx = X[b] - X[a], dy = X[b + 1] - X[a + 1], dz = X[b + 2] - X[a + 2], l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6; if (l >= r) continue; const k = (r - l) / l * .15; X[a] -= dx * k; X[a + 1] -= dy * k; X[a + 2] -= dz * k; X[b] += dx * k; X[b + 1] += dy * k; X[b + 2] += dz * k; }
        if (sim.grab) { const G = sim.grab; for (let j = 0; j < 3; j++) X[G.i * 3 + j] += (G.to[j] - X[G.i * 3 + j]) * .1; }
        for (let r = 0; r < 2; r++) { lengths(eI, eR, .7, false, true); lengths(eI, eR, .7, false, false); } // full strength with alternating order builds up shaking
        for (let i = 0; i < n * 3; i += 3) { const d = foamAt(X[i], X[i + 1], X[i + 2], g), w = strip[i / 3] ? need - 8 : need; if (d < w) { const k = soft.press(tri, w - d, g); if (it === sub - 1) soft.mark(tri, w - d, g); X[i] += g[0] * k; X[i + 1] += g[1] * k; X[i + 2] += g[2] * k;
          const mx = X[i] - Q[i], my = X[i + 1] - Q[i + 1], mz = X[i + 2] - Q[i + 2], o = mx * g[0] + my * g[1] + mz * g[2]; X[i] -= (mx - o * g[0]) * GRIP; X[i + 1] -= (my - o * g[1]) * GRIP; X[i + 2] -= (mz - o * g[2]) * GRIP; } }
        if (cuff) { const need = cuff.mould.half + LEATHER / 2; for (let i = 0; i < n * 3; i += 3) { const d = cuff.at(X[i], X[i + 1], X[i + 2], g), w = strip[i / 3] ? need - 8 : need; if (d >= w) continue; const k = cuff.soft.press(cuff.tri, w - d, g); if (it === sub - 1) cuff.soft.mark(cuff.tri, w - d, g); cuff.turnOut(g, u); X[i] += u[0] * k; X[i + 1] += u[1] * k; X[i + 2] += u[2] * k; } cuff.soft.relax(); joint?.stick(); }
        soft.relax();
        for (let k = 0; k < n * 3; k++) { let d = X[k] - Q[k]; V[k] = d > 1 ? 1 : d < -1 ? -1 : d; if (it === sub - 1) mv += V[k] * V[k]; }
      }
      if (joint) { joint.hold(); joint.stick(); cuff.soft.settle(); }
      else if (cuff) { // the two foams can't be in the same place: Mould 1 pushes the Cuff Mould away
        const Z = cuff.mould.pos, m = cuff.soft.move, room = mould.half + cuff.mould.half; for (let i = 0; i < Z.length; i += 3) { cuff.out(Z[i] + m[i], Z[i + 1] + m[i + 1], Z[i + 2] + m[i + 2], p); const d = foamAt(p[0], p[1], p[2], g); if (d >= room) continue; const k = Math.min(1, (room - d) * .3); cuff.turnIn(g, u); for (let j = 0; j < 3; j++) m[i + j] += u[j] * k; }
        cuff.carry(); cuff.soft.settle(); }
      soft.settle(); sim.mouldChanged = true;
      sim.moving = Math.sqrt(mv / n) * sub * 60; sim.time += 1 / 60; sim.frame++;
    },
    // Seams the leather can't close round this mould: [{ id, open }], worst first.
    tooBig() { const { open } = sim.stats(); return live.map((x, i) => ({ id: x.id, open: open[i], over: open[i] - allowed(x.m, neat) })).filter(x => x.over > 0).sort((a, b) => b.over - a.over); },
    // The widest gap in each seam (mm) and how far the leather's sides are over the length they may be (%).
    stats() {
      const gaps = [], all = live.map(() => []);
      for (const c of pairs) if (!c.row) { P3(c.a, p); P3(c.b, q); all[c.seam].push(Math.max(0, hyp(p[0] - q[0], p[1] - q[1], p[2] - q[2]) - (live[c.seam].m.lap ? LEATHER : 0))); }
      all.forEach((a, i) => { gaps[i] = Math.max(...a); }); const mean = all.map(a => a.reduce((x, y) => x + y, 0) / a.length); // mm
      const pc = E.map(([i, j], z) => Math.max(0, hyp(X[i * 3] - X[j * 3], X[i * 3 + 1] - X[j * 3 + 1], X[i * 3 + 2] - X[j * 3 + 2]) / eR[z] - 1) * 100).sort((a, b) => a - b);
      let deep = 0, sunk = 0, bent = 0, sq = 0; for (let i = 0; i < n; i++) if (!strip[i]) { const d = mould.half - foamAt(X[i * 3], X[i * 3 + 1], X[i * 3 + 2], g); deep = Math.max(deep, d); if (d > mould.half * SQUASH + 2) sunk++; }
      for (let i = 0; i < soft.move.length; i += 3) bent = Math.max(bent, hyp(soft.move[i], soft.move[i + 1], soft.move[i + 2])); for (let i = 0; i < soft.faces[0].length; i++) sq += (soft.faces[0][i] + soft.faces[1][i]) / (2 * mould.half) / soft.faces[0].length * 100; // the sheet's biggest move (mm), the average squash (%)
      let tight = 0; stay.forEach(([i, j, l]) => { if (hyp(X[i * 3] - X[j * 3], X[i * 3 + 1] - X[j * 3 + 1], X[i * 3 + 2] - X[j * 3 + 2]) < l * .93) tight++; }); // creased: bent much tighter than it should
      let cuffSunk = 0; if (cuff) for (let i = 0; i < n; i++) if (!strip[i] && cuff.mould.half * (1 - SQUASH) - 2 > cuff.at(X[i * 3], X[i * 3 + 1], X[i * 3 + 2], g)) cuffSunk++;
      return { cuffSunk, creased: stay.length ? tight / stay.length * 100 : 0, held: stay.length, gaps, open: mean, stretch: pc.reduce((a, b) => a + b, 0) / pc.length, p95: pc[Math.floor(pc.length * .95)], deep, sunk, bent, squash: sq, moving: sim.moving };
    },
    spot: P3, normalAt: N3,
  };
  sim.start();
  return sim;
}
