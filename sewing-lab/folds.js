// Sewing Lab: the gathers and ruffles you see on the 3D glove. The sewing's triangles are far too big for single folds, so it only
// draws the leather in at the seam (sim.js), and here a finer strip of that same leather is laid over it, with the folds on it. The
// strip's edges lie exactly on the sewn leather, so it runs on without a step.
import { at, sampler, pairing, locate, inside } from './pattern.js';

const DEEP = 60, STEP = 1.5, ROWS = 40; // how far in the strip reaches at most, and the distance between its columns (mm); rows across it
const FINE = 72, hyp = Math.hypot, ease = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const uneven = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); }; // the same every time

/* live: one of sim.live, sewn drawn in. Where the strip lies: worked out once for each sewing. */
export function foldStrip(sim, pieces, { s, m }) {
  const longB = m.lenB >= m.lenA, line = longB ? m.mainB : m.mainA, other = longB ? m.mainA : m.mainB, key = (longB ? s.b : s.a).piece, P = pieces[key], M = sim.parts.find(q => q.key === key), O = sim.parts.find(q => q.key === (longB ? s.a : s.b).piece);
  const pr = pairing(m, s), long = longB ? pr.b : pr.a, short = longB ? pr.a : pr.b, on = sampler(line), off = sampler(other), short0 = Math.min(m.lenA, m.lenB), NU = Math.max(8, Math.round(short0 / STEP)), pts = line.pts.filter((_, i) => i % 3 === 0);
  const start = [], raw = [], deep = [], near = q => { let d = Infinity; for (const p of pts) d = Math.min(d, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2); return Math.sqrt(d); };
  for (let i = 0; i <= NU; i++) { const q = on(long(i / NU)), a = at(P, q[2] - 4), c = at(P, q[2] + 4), l = hyp(c[0] - a[0], c[1] - a[1]) || 1; start.push(q); raw.push([-(c[1] - a[1]) / l, (c[0] - a[0]) / l]); }
  const dir = raw.map((_, i) => { let x = 0, y = 0; for (let e = -6; e <= 6; e++) { const n = raw[Math.max(0, Math.min(NU, i + e))], f = Math.exp(-e * e / 18); x += n[0] * f; y += n[1] * f; } const l = hyp(x, y) || 1; return [x / l, y / l]; });
  const ahead = (i, d) => { const j = Math.min(NU - 1, i), q = start[j], r = start[j + 1], x = r[0] - q[0], y = r[1] - q[1]; return 1 + ((dir[j + 1][0] - dir[j][0]) * x + (dir[j + 1][1] - dir[j][1]) * y) * d / (x * x + y * y || 1); }; // how much of the space between two columns is left, d mm in
  for (let i = 0; i <= NU; i++) { // straight in from the seam, as far as nothing else on the line is nearer: past that, columns would cross
    const q = start[i], n = dir[i]; let d = 0;
    while (d < DEEP) { const e = d + 2, z = [q[0] + n[0] * e, q[1] + n[1] * e]; if (!inside(P, z) || near(z) < e - 1.5 || ahead(i, e) < .2 || ahead(Math.max(0, i - 1), e) < .2) break; d = e; } deep.push(Math.max(4, d * .92));
  }
  const least = deep.map((_, i) => Math.min(...deep.slice(Math.max(0, i - 8), i + 9))), reach = least.map((_, i) => { let t = 0, w = 0; for (let e = -8; e <= 8; e++) { const v = least[Math.max(0, Math.min(NU, i + e))], f = Math.exp(-e * e / 32); t += v * f; w += f; } return t / w; });
  const spots = [], flat = []; for (let i = 0; i <= NU; i++) for (let k = 0; k <= ROWS; k++) { const d = reach[i] * k / ROWS, q = [start[i][0] + dir[i][0] * d, start[i][1] + dir[i][1] * d]; spots.push(locate(M, q)); flat.push(q); }
  const edge = []; for (let i = 0; i <= NU; i++) edge.push(locate(O, off(short(i / NU))));
  // the sewn leather's own triangles that the strip takes the place of: those well inside it
  const cover = M.v.map(q => { let b = 0, e = Infinity; for (let i = 0; i <= NU; i++) { const d = (start[i][0] - q[0]) ** 2 + (start[i][1] - q[1]) ** 2; if (d < e) { e = d; b = i; } } const d = Math.sqrt(e), x = (q[0] - start[b][0]) * dir[b][0] + (q[1] - start[b][1]) * dir[b][1]; if (b < 1 || b > NU - 1) return false; return x < 0 ? d < s.d + 3 : d < reach[b] - 4; }); // a little overlap, so there's no gap where they meet
  const hide = new Set(); for (let t = 0; t < M.tris.length; t += 3) if (cover[M.tris[t]] && cover[M.tris[t + 1]] && cover[M.tris[t + 2]]) hide.add(t);
  return { key, M, O, NU, reach, spots, flat, edge, hide, short: short0 };
}

const noise = (x, y) => { const i = Math.floor(x), k = Math.floor(y), u = ease(x - i), v = ease(y - k), g = (a, b) => uneven(a * 7.3 + b * 31.7 + 5); return (g(i, k) * (1 - u) + g(i + 1, k) * u) * (1 - v) + (g(i, k + 1) * (1 - u) + g(i + 1, k + 1) * u) * v - .5; };
/* A ruffle as on a real glove: a soft round ridge between two deep grooves. It's flat and tight at the stitches, swells just past them
   and opens out into the Chone, each groove as far as it likes. x: along the seam, in ruffles. d: mm in from it. Returns [height, how dark].
   Drawn to look like the glove in docs/ruffle/real-glove-ruffles.png: the number is worked out, the rest is by eye. */
function ruffleAt(x, d, number, each, thick, far) {
  const drift = c => c <= 0 || c >= number ? 0 : (uneven(c + .5) - .5) * .5 * ease(d / 30), long = c => 30 * (1 + 1.1 * uneven(c * 1.7 + 2)) * far; let c = Math.min(number - 1, Math.floor(x)); if (x < c + drift(c)) c = Math.max(0, c - 1); else if (x > c + 1 + drift(c + 1)) c = Math.min(number - 1, c + 1);
  const a = c + drift(c), b = c + 1 + drift(c + 1), p = Math.max(0, Math.min(1, (x - a) / (b - a))), wide = each * (b - a) * (1 + d / 40), l = p * wide, r = (1 - p) * wide, on = c => Math.exp(-((d / long(c)) ** 2.4));
  const swell = Math.exp(-((d - 17 * far) ** 2) / (2 * (14 * far) ** 2)), tall = thick * 2 * (.55 + .45 * ease(d / 7)) * Math.exp(-((d / (38 * far)) ** 2)) + 1.1 * swell * Math.min(1.5, Math.sqrt(each / 6.3)), w = .4 + .028 * d, gl = Math.exp(-((l / (w * .9)) ** 1.1)) * on(c), gr = Math.exp(-((r / (w * 1.9)) ** 1.1)) * on(c + 1), g = Math.max(gl, gr);
  const round = Math.sqrt(Math.max(0, 1 - (2 * p - 1) ** 2)), fold = (1 - g) * (.62 + .38 * (on(c) + on(c + 1)) / 2 * round), fine = (noise(x * each * .9 + d * .05, d / 9) + .6 * noise(x * each * 1.8 + 40, d / 6)) * .5 * ease((d - 5) / 10) * Math.exp(-((d / (45 * far)) ** 4));
  return [tall * fold + fine, g * Math.min(1, .6 + d / 12) * .85 + Math.max(0, -fine) * .5];
}
const at3 = (A, r, s0, o, z) => { const [i, j, k] = r.i, w = r.w; for (let q = 0; q < 3; q++) o[z + q] = w[0] * A[(i + s0) * 3 + q] + w[1] * A[(j + s0) * 3 + q] + w[2] * A[(k + s0) * 3 + q]; };
function blur(A, N, K, wide, alongside) { // a Gaussian along the seam, or across it, that does nothing at the strip's edges
  const out = new Float64Array(A.length), W = K + 1;
  for (let i = 0; i <= N; i++) for (let k = 0; k <= K; k++) { const z = (i * W + k) * 3, x = alongside ? i : k, n = alongside ? N : K, g = Math.min(wide(k), Math.min(x, n - x) / 2.5); if (g < .05) { out[z] = A[z]; out[z + 1] = A[z + 1]; out[z + 2] = A[z + 2]; continue; }
    let w = 0, a = 0, b = 0, c = 0; for (let e = -Math.floor(g * 2.5); e <= g * 2.5; e++) { const f = Math.exp(-e * e / 2 / g / g), y = z + e * (alongside ? W : 1) * 3; w += f; a += A[y] * f; b += A[y + 1] * f; c += A[y + 2] * f; } out[z] = a / w; out[z + 1] = b / w; out[z + 2] = c / w; }
  return out;
}
/* The strip's shape now. f: { ruffled, number, height (mm, how far a gather stands up), thick }.
   Returns { pos, nor, flat, dark, index }, with flat the spot on the piece each point comes from and dark how much light the ruffles' grooves let in. */
export function foldShape(sim, S, f) {
  const { NU, reach, M, O } = S, W = ROWS + 1, n = (NU + 1) * W, A0 = new Float64Array(n * 3), N0 = new Float64Array(n * 3), E = new Float64Array((NU + 1) * 3);
  for (let i = 0; i < n; i++) { at3(sim.pos, S.spots[i], M.start, A0, i * 3); at3(sim.normals, S.spots[i], M.start, N0, i * 3); } for (let i = 0; i <= NU; i++) at3(sim.pos, S.edge[i], O.start, E, i * 3);
  const side = k => 4.5 * (1 - (k / ROWS) ** 3), twice = A => { const a = blur(A, NU, ROWS, side, true), b = blur(a, NU, ROWS, side, true); return a.map((v, i) => 2 * v - b[i]); }; // evened out without flattening the round parts
  const A = blur(twice(A0), NU, ROWS, () => 1.3, false), N = blur(blur(N0, NU, ROWS, k => side(k) + 2 * (1 - k / ROWS), true), NU, ROWS, () => 2, false), calm = blur(E, NU, 0, () => 4, true);
  for (let i = 0; i < n * 3; i += 3) { const l = hyp(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
  for (let i = 0; i <= NU; i++) { const z = i * W * 3, o = [0, 1, 2].map(j => calm[i * 3 + j] - A[z + j]); for (let k = 0; k < W; k++) { const g = Math.exp(-((reach[i] * k / ROWS / 14) ** 2)) * (1 - ease((k / ROWS - .6) / .4)); for (let j = 0; j < 3; j++) A[z + k * 3 + j] += o[j] * g; } } // the seam itself is where the other edge is
  { // never further in than the sewn leather, or the foam shows
    const push = new Float64Array(n * 3), most = new Float64Array(n * 3); for (let i = 0; i < n; i++) { const z = i * 3; push[z] = Math.max(0, N[z] * (A0[z] - A[z]) + N[z + 1] * (A0[z + 1] - A[z + 1]) + N[z + 2] * (A0[z + 2] - A[z + 2])); }
    for (let i = 0; i <= NU; i++) for (let k = 5; k < W; k++) { let m = 0; for (let e = -4; e <= 4; e++) for (let g = -2; g <= 2; g++) { const a = i + e, b = k + g; if (a >= 0 && a <= NU && b >= 5 && b < W) m = Math.max(m, push[(a * W + b) * 3]); } most[(i * W + k) * 3] = Math.min(4, m) * ease((k - 5) / 8) * ease((ROWS - k) / 8) * ease(Math.min(i, NU - i) / 6); }
    const soft = blur(blur(most, NU, ROWS, () => 4, true), NU, ROWS, () => 2, false); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) A[i * 3 + j] += N[i * 3 + j] * soft[i * 3]; }
  const { number, thick, ruffled } = f, per = Math.max(6, Math.min(48, Math.ceil((ruffled ? 2000 : 1320) / number))), nu = Math.max(NU, number * per), H = FINE + 1, pos = new Float32Array((nu + 1) * H * 3), base = new Float32Array(pos.length), nor = new Float32Array(pos.length), flat = new Float32Array((nu + 1) * H * 2), dark = ruffled && new Float32Array(pos.length).fill(1), index = new Uint32Array(nu * FINE * 6);
  for (let a = 0; a <= nu; a++) { const x = a / nu, i = Math.min(NU - 1, Math.floor(x * NU)), u = x * NU - i, c = Math.min(number - 1, Math.floor(x * number)), p = x * number - c, wide = reach[i] * (1 - u) + reach[i + 1] * u, ends = ease(Math.min(x, 1 - x) * number / (ruffled ? 1.5 : 6)); // the last folds run out, so the seam's end has no step
    for (let b = 0; b <= FINE; b++) { const y = (b / FINE) ** 1.25 * ROWS, k = Math.min(ROWS - 1, Math.floor(y)), v = y - k, d = wide * y / ROWS, z = (i * W + k), w = [(1 - u) * (1 - v), (1 - u) * v, u * (1 - v), u * v], q = [z, z + 1, z + W, z + W + 1], o = (a * H + b), out = ease((1 - y / ROWS) / (ruffled ? .22 : .35)) * ends;
      const far = Math.min(1, wide / 45), look = ruffled ? ruffleAt(x * number, d, number, S.short / number, thick, far) : null, h = ruffled ? look[0]
        : Math.max(0, Math.sin(Math.PI * p)) ** .7 * Math.max(0, f.height - thick / 2) * Math.exp(-((d / ((9 + 9 * uneven(c)) * far)) ** 2));
      const up = h * out + .35 * ease(d / 4) * out; // and just clear of the leather
      for (let j = 0; j < 3; j++) { let t = 0, m = 0; for (let e = 0; e < 4; e++) { t += A[q[e] * 3 + j] * w[e]; m += N[q[e] * 3 + j] * w[e]; } base[o * 3 + j] = m; pos[o * 3 + j] = t + m * up; }
      if (dark) dark.fill(1 - look[1] * out, o * 3, o * 3 + 3);
      for (let j = 0; j < 2; j++) { let t = 0; for (let e = 0; e < 4; e++) t += S.flat[q[e]][j] * w[e]; flat[o * 2 + j] = t; } } }
  let z = 0; for (let a = 0; a < nu; a++) for (let b = 0; b < FINE; b++) { const o = a * H + b, e = o + H; index[z++] = o; index[z++] = o + 1; index[z++] = e; index[z++] = e; index[z++] = o + 1; index[z++] = e + 1; }
  let same = 0; for (let t = 0; t < index.length; t += 3) { const a = index[t] * 3, b = index[t + 1] * 3, c = index[t + 2] * 3, ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, w = ux * vy - uy * vx; same += Math.sign(x * base[a] + y * base[a + 1] + w * base[a + 2]); for (const i of [a, b, c]) { nor[i] += x; nor[i + 1] += y; nor[i + 2] += w; } }
  const turn = same < 0 ? -1 : 1; if (turn < 0) for (let t = 0; t < index.length; t += 3) { const v = index[t + 1]; index[t + 1] = index[t + 2]; index[t + 2] = v; } // the good side out
  for (let a = 0; a <= nu; a++) for (let b = 0; b <= FINE; b++) { const o = (a * H + b) * 3, l = (hyp(nor[o], nor[o + 1], nor[o + 2]) || 1) * turn, k = ease((1 - (b / FINE) ** 1.25) / .15) * ease(Math.min(a, nu - a) / nu * NU / 4); for (let j = 0; j < 3; j++) nor[o + j] = nor[o + j] / l * k + base[o + j] * (1 - k); } // and shaded like the leather round it at the edges
  return { pos, nor, flat, dark, index };
}
