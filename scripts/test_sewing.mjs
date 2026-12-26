/* Checks the Sewing Lab (sewing-lab/): the thumb seam against the lengths in docs/stitched-seam-3d.md, the usual seams,
   and that the whole glove closes around the bent mould.
   Usage, from the repo root (Node 18+, needs the delaunator package):
     node scripts/test_sewing.mjs <path to node_modules/delaunator/index.js> [out.json] [seconds] [14oz|16oz] [foam mm] [firmness 0-100]
   Run the two sizes at the same time, in two terminals, to finish sooner.
   NEAT=off in front tests the glove with Neat folds off.
   out.json gets the finished 3D shapes, for drawing. */
import { readFileSync, writeFileSync, mkdtempSync, copyFileSync } from 'node:fs';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { resolve, join } from 'node:path';
import { tmpdir } from 'node:os';
const root = fileURLToPath(new URL('..', import.meta.url)), tmp = mkdtempSync(join(tmpdir(), 'sewing-'));
writeFileSync(join(tmp, 'package.json'), '{"type":"module"}'); // the repo has no package.json, so Node needs telling these are modules
for (const f of ['pattern', 'gloves', 'mould', 'sim', 'edit', 'colours', 'gathers', 'ruffles', 'folds']) copyFileSync(join(process.env.SEWING_DIR || join(root, 'sewing-lab'), f + '.js'), join(tmp, f + '.js'));
const load = f => import(pathToFileURL(join(tmp, f + '.js')));
const { readOutline, makePiece, measureSeam, at, nearestU, endU, EASE } = await load('pattern'), { GLOVES, itemFile, mouldOutline, usualSeams, layout, cuffMouldPlace } = await load('gloves'), { placeMould, shapeOutline, USUAL_BENDS, createMould, turner } = await load('mould'), { createSim, isDrawn } = await load('sim'), { foldStrip, foldShape } = await load('folds'), pen = await load('edit'), dye = await load('colours'), { gathers, limitsOf } = await load('gathers'), { ruffles } = await load('ruffles');
const Delaunator = (await import(pathToFileURL(resolve(process.argv[2])))).default, secs = +(process.argv[4] || 6), thick = +(process.argv[6] || 10), firm = +(process.argv[7] || 20);
let bad = 0; const shapes = {};
const check = (good, text) => { if (!good) bad++; console.log(`${good ? 'ok  ' : 'FAIL'} ${text}`); };
// mm; cut lengths may be 1 mm off, as the 16 oz palm's lower corner is rounded and so has no exact spot; stitch lines .8
const KNOWN = { '14oz': [157.6, 162.5, 174.9, 163.3], '16oz': [164, 167.8, 170.7, 162.4] };
for (const size of process.argv[5] ? [process.argv[5]] : ['14oz', '16oz']) for (const hand of ['left', 'right']) {
  const G = GLOVES[size], pieces = {}, mir = {};
  for (const k of Object.keys(G.pieces)) { let p = readOutline(readFileSync(join(root, itemFile(size, hand, k)), 'utf8')); if ((hand === 'right') !== G.front.includes(k)) { const b = makePiece(p).box, m = mir[k] = b[0] + b[2]; p = p.map(q => [m - q[0], q[1]]); } pieces[k] = makePiece(p); }
  const seams = usualSeams(size, pieces);
  for (const s of seams) {
    const m = measureSeam(pieces, s);
    if (s.id === 'thumb') [m.cutA.len, m.lenA, m.cutB.len, m.lenB].forEach((v, i) => check(Math.abs(v - KNOWN[size][i]) < (i % 2 ? .8 : 1), `${size} ${hand} ${['palm cut', 'palm stitch', 'thumb cut', 'thumb stitch'][i]} ${v.toFixed(1)}, docs say ${KNOWN[size][i]}`));
    check(!m.bad && (s.stitch === 'gather' || Math.abs(m.diff) <= Math.max(EASE, 5)), `${size} ${hand} ${s.id}: ${G.pieces[s.a.piece]} ${m.lenA.toFixed(1)} on ${G.pieces[s.b.piece]} ${m.lenB.toFixed(1)} mm, ${s.stitch}${s.stitch === 'gather' ? ' ' + m.ratio.toFixed(2) : ''}`);
  }
  if (hand === 'right') continue; // the same glove, mirrored
  { // ruffles, against docs/ruffle/README.md: [number, space] at 3, 5 and 10 mm; all of both edges is used
    const want = { '14oz': { top: [[70, .8], [42, 1.3], [21, 2.6]], thumbs: [[9, 27], [5, 48.7], [3, 81.1]] }, '16oz': { top: [[76, .7], [45, 1.2], [23, 2.4]], thumbs: [[18, 12.1], [11, 19.8], [6, 36.3]] } }[size];
    for (const id in want) { const s = seams.find(q => q.id === id), m = measureSeam(pieces, { ...s, stitch: 'ruffle' }), of = (h, l, t) => ruffles({ name: 'A', len: m.lenA }, { name: 'B', len: m.lenB }, limitsOf(l), h, t), all = [3, 5, 10].map(h => of(h)), usual = of();
      check(m.even && all.every((r, i) => r.number === want[id][i][0] && Math.abs(r.space - want[id][i][1]) < .1 && Math.abs(r.number * (3 * r.exact + r.space) - r.long.len) < 1e-6 && Math.abs(r.number * r.each - r.short.len) < 1e-6) && usual.asked === 5 && [0, -1, NaN, 1.9, 10.1, 1000].every(usual.why) && ![2, 5, 10].some(usual.why) && of(20).asked === 5 && of(5, null, 1).layers === 3, `${size} ruffles, ${id}: ${all.map(r => `${r.number} with ${r.space.toFixed(1)} mm`).join(', ')}`); }
    const r = (a, b) => ruffles({ name: 'A', len: a }, { name: 'B', len: b }, limitsOf(), 5); check(!r(100, 100).ok && !r(100, 301).ok && r(100, 104).number === 1 && r(300, 100).ok === true && r(300, 100).short.len === 100, `${size} ruffles: refused with too little or too much leather`);
  }
  { // the gathers touch and fill the edge: on the top seam 2.4 mm is the most there's leather for, on the thumb seam nothing is allowed
    const of = (id, gather, saved, leather) => { const s = seams.find(q => q.id === id), m = measureSeam(pieces, s); return gathers({ name: 'A', len: m.lenA }, { name: 'B', len: m.lenB }, limitsOf(saved), gather, leather); }, g = of('top'), used = g.needs(g.height), thumbs = of('thumbs');
    check(g.number === { '14oz': 165, '16oz': 177 }[size] && Math.abs(g.height - 2.42) < .02 && Math.abs(used - g.long.len) < .01 && !g.why(2) && !g.why(2.4) && [0, -1, NaN, 1.9, 2.5, 5, 1000].every(g.why) && !g.whyNumber(g.number) && [0, 1.5, 73, g.number + 1, 1e6].every(g.whyNumber), `${size} gathers, top seam: ${g.number}, ${g.lo} to ${g.hi.toFixed(2)} mm high`);
    check(!thumbs.ok && thumbs.why(2) && of('top', {}, null, 1).width === 2 && of('top', { height: 5 }).bad && of('top', { height: 5 }).height === g.hi && of('top', {}, { min: 1, max: 2.2, thick: .8 }).hi === 2.2 && limitsOf({ min: 5, max: 3 }).min === 2, `${size} gathers: none on the thumb seam, limits and leather thickness are used`);
  }
  // Edit pattern: untouched outlines come out as they are in the DXF, corners follow the leather, removing points undoes it
  for (const k in pieces) {
    const text = readFileSync(join(root, itemFile(size, hand, k)), 'utf8'), P = pieces[k], turn = q => k in mir ? [mir[k] - q[0], q[1]] : q, base = pen.startFrom(pen.readCurves(text).map(c => c.map(turn)), P), off = (A, B) => { let d = 0; for (let u = 0; u < A.L; u += 3) d = Math.max(d, nearestU(B, at(A, u)).d); return d; };
    let path = pen.freshPath(base); const same = off(P, pen.editedPiece(path, base)); for (const f of [.13, .3, .38, .62]) pen.addPoint(path, pen.nearest(path.segs, at(P, f * P.L))); const still = off(P, pen.editedPiece(path, base)), n = path.segs.length;
    const q = pen.pointAt(path, 1), moved = pen.dragPoint(path, 1)([q[0] + 6, q[1] + 4]), E = pen.editedPiece(moved, base), hit = Math.hypot(...pen.pointAt(moved, 1).map((v, i) => v - q[i] - [6, 4][i])), corners = Math.max(...P.corners.map((u, i) => Math.hypot(...at(E, E.corners[i]).map((v, j) => v - at(P, u)[j])))), end = at(E, endU(E, { f: .3 })), stays = Math.hypot(end[0] - q[0] - 6, end[1] - q[1] - 4);
    const back = readOutline(pen.writeOutline(text, null, moved, turn)).map(turn), file = off(E, makePiece(back)); while (moved.on) pen.removePoint(moved, moved.segs.length - 1, base);
    check(n === 4 && same < .05 && still < .05 && hit < 1e-6 && corners < 7.3 && stays < .5 && file < .1 && off(P, pen.editedPiece(moved, base)) < .05, `${size} edit ${G.pieces[k]}: unedited off by ${same.toFixed(3)}, seam end off by ${stays.toFixed(2)}, saved DXF off by ${file.toFixed(3)} mm`);
  }
  // the pen: cut 12 mm off the side of every piece with one line, there and back; corners, seams and the saved DXF still work
  for (const k in pieces) {
    const text = readFileSync(join(root, itemFile(size, hand, k)), 'utf8'), P = pieces[k], turn = q => k in mir ? [mir[k] - q[0], q[1]] : q, base = pen.startFrom(pen.readCurves(text).map(c => c.map(turn)), P); let worst = 0, ok = true, n = 0;
    for (const s of [.03, .2, .45, .7, .9]) for (const gone of [.12, .3]) { const A = at(P, s * P.L), B = at(P, (s + gone) * P.L), mid = at(P, (s + gone / 2) * P.L), c = [(P.box[0] + P.box[2]) / 2, (P.box[1] + P.box[3]) / 2], l = Math.hypot(c[0] - mid[0], c[1] - mid[1]) || 1, M = mid.map((v, i) => v + (c[i] - v) / l * 6);
      for (const as of [[A, M, B], [B, M, A]]) { const p = pen.redraw(pen.freshPath(base), base, as.map(q => ({ q, h: null }))); if (!p) { ok = false; continue; } n++; const E = pen.editedPiece(p, base), fs = pen.chainOf(p).map(b => b.f), chain = fs[0][0] === 0 && fs.at(-1)[1] === 1 && fs.every((f, i) => f[1] >= f[0] && (!i || Math.abs(f[0] - fs[i - 1][1]) < 1e-9)), order = E.corners.every((u, i) => !i || u > E.corners[i - 1]), on = nearestU(E, M).d, back = makePiece(readOutline(pen.writeOutline(text, null, p, turn)).map(turn)); let d = 0; for (let u = 0; u < E.L; u += 5) d = Math.max(d, nearestU(back, at(E, u)).d); worst = Math.max(worst, on, d); ok &&= chain && order; } }
    check(ok && worst < .1, `${size} pen ${G.pieces[k]}: ${n} drawn lines, off by ${worst.toFixed(3)} mm at most`);
  }
  // Draw color: two lines across every leather make three areas, taking one away puts its colour back, and a line follows an edited outline
  for (const k in pieces) {
    const P = pieces[k], A = f => ({ q: at(P, f * P.L), h: null }), one = dye.addLine(P, { lines: [], areas: {} }, dye.makeLine(P, [A(.05), A(.45)]), '#111111', '#999999'), two = one && dye.addLine(P, one, dye.makeLine(P, [A(.55), A(.95)]), '#222222', '#999999'), cols = c => dye.split(P, c.lines).areas.map(a => dye.colourOf(c, a.key, '#999999')).sort().join(' ');
    const base = pen.startFrom(pen.readCurves(readFileSync(join(root, itemFile(size, hand, k)), 'utf8')).map(c => c.map(q => k in mir ? [mir[k] - q[0], q[1]] : q)), P), path = pen.freshPath(base); for (const f of [.02, .05, .08]) pen.addPoint(path, pen.nearest(path.segs, at(P, f * P.L)));
    const i = path.segs.reduce((b, _, j) => Math.hypot(...pen.pointAt(path, j).map((v, n) => v - A(.05).q[n])) < Math.hypot(...pen.pointAt(path, b).map((v, n) => v - A(.05).q[n])) ? j : b, 0), q = pen.pointAt(path, i), E = pen.editedPiece(pen.dragPoint(path, i)([q[0] + 5, q[1] + 3]), base), off = one ? nearestU(E, dye.placed(E, one.lines[0])[0].q).d : 9, moved = one ? Math.hypot(...dye.placed(E, one.lines[0])[0].q.map((v, n) => v - q[n] - [5, 3][n])) : 9;
    const both = two && cols(two), undone = two && cols(dye.dropLine(P, two, 1, '#999999')), none = dye.addLine(P, { lines: [], areas: {} }, dye.makeLine(P, [A(.2), A(.2001)]), '#111111', '#999999');
    check(both === '#111111 #222222 #999999' && undone === cols(one) && !none && dye.validColours(two) && off < .01 && moved < 1, `${size} colours ${G.pieces[k]}: ${both}; after an edit its line's end is ${moved.toFixed(2)} mm from its spot`);
  }
  const lay = layout(size, pieces), t = seams.find(s => s.id === 'thumb'), notch = lay[t.a.piece].f(at(pieces[t.a.piece], pieces[t.a.piece].corners[t.a.from.c]));
  { // the Cuff Mould lies inside the Cuff, 5 mm in from its top and thumb side, and can be edited
    const M = makePiece(mouldOutline(readOutline(readFileSync(join(root, G.cuffMould.file), 'utf8')), G.cuffMould).pts), put = cuffMouldPlace(M, pieces[G.cuff], lay[G.cuff].f), C = makePiece(pieces[G.cuff].pts.map(lay[G.cuff].f)), gaps = []; for (let u = 0; u < M.L; u += 3) gaps.push(nearestU(C, put(at(M, u))).d);
    const b = pen.startFrom(pen.lines(M.pts), M), path = pen.freshPath(b); let off = 0; for (let u = 0; u < M.L; u += 3) off = Math.max(off, nearestU(pen.editedPiece(path, b), at(M, u)).d);
    check(Math.min(...gaps) > 4.5 && (size === '16oz' ? [136.8, 87] : [130.4, 101.8]).every((v, i) => Math.abs(M.box[i + 2] - M.box[i] - v) < .1) && M.corners.length === 4 && off < .05, `${size} Cuff Mould: ${Math.min(...gaps).toFixed(1)} to ${Math.max(...gaps).toFixed(1)} mm inside the Cuff, ${M.corners.length} corners`);
  }
  const base = placeMould(mouldOutline(readOutline(readFileSync(join(root, G.mould.file), 'utf8'), G.mould.handle), G.mould).pts, notch), outline = shapeOutline(base, {});
  { // turning Mould 1 turns its outline and its bend lines together
    const A = createMould(Delaunator, outline, thick, USUAL_BENDS), T = createMould(Delaunator, outline, thick, USUAL_BENDS, null, 20), { to, from } = turner(A.P.box, 20); let off = 0;
    for (let u = 0; u < A.P.L; u += 5) off = Math.max(off, nearestU(T.P, to(at(A.P, u))).d); A.lines.forEach((l, i) => { off = Math.max(off, Math.hypot(...to(l.a).map((v, j) => v - T.lines[i].a[j]))); }); off = Math.max(off, Math.hypot(...from(to([50, 60])).map((v, j) => v - [50, 60][j])));
    check(off < .05, `${size} Mould 1 turned 20 degrees: outline and bends off by ${off.toFixed(3)} mm`);
  }
  const loose = makePiece(mouldOutline(readOutline(readFileSync(join(root, G.cuffMould.file), 'utf8')), G.cuffMould).pts), cuff = process.env.NO_CUFF_MOULD ? null : { outline: loose.pts.map(cuffMouldPlace(loose, pieces[G.cuff], lay[G.cuff].f)), thick, firm };
  const sim = createSim(Delaunator, { pieces, seams, lay, cuff, neat: process.env.NEAT !== 'off', mould: { outline, thick, bends: USUAL_BENDS, firm } }), t0 = Date.now(), N = secs * 60;
  const keep = tag => { shapes[`${size} ${tag}`] = { parts: sim.parts.map(p => ({ key: p.key, start: p.start, n: p.v.length, tris: p.tris })), pos: Array.from(sim.pos, x => +x.toFixed(2)), mould: { pos: Array.from(sim.mould.pos, x => +x.toFixed(2)), tris: sim.mould.tris } }; };
  keep('0 laid out');
  for (let i = 0; i < N; i++) { sim.step(); if (i === 80) keep('1 half sewn'); if (i % 120 === 119) { const s = sim.stats(); console.log(`     ${sim.time.toFixed(0)} s: gaps ${s.gaps.map(g => g.toFixed(1)).join(' ')}, average ${s.open.map(g => g.toFixed(1)).join(' ')}, stretch ${s.stretch.toFixed(2)}% p95 ${s.p95.toFixed(1)}%, into foam ${s.deep.toFixed(1)}, foam squashed ${s.squash.toFixed(0)}% and pushed ${s.bent.toFixed(1)} mm, moving ${s.moving.toFixed(0)} mm/s, bends ${sim.mould.angles.map(a => a.toFixed(0))}`); } }
  keep('2 sewn');
  console.log(`     ${sim.count} points, ${((Date.now() - t0) / N).toFixed(1)} ms a frame`);
  const st = sim.stats(), over = sim.tooBig(), says = over.length ? 'too big, ' + over.map(o => `${seams[o.id].id} ${o.open.toFixed(1)} mm open`).join(', ') : 'fits';
  if (sim.cuff) { // the Cuff Mould stays in the cuff, whole, clear of the leather
    const { spot, middle, turn } = sim.cuff, by = [spot[0] - middle[0], spot[1] - middle[1]], tilt = Math.acos(Math.min(1, turn[8])) * 180 / Math.PI;
    if (sim.joint) { const j = sim.joint.apart(); check(j.points > 5 && j.most < .1, `${size} Cuff Mould glued to Mould 1: ${j.points} points along the edge, at most ${j.most.toFixed(2)} mm apart`); }
    check((sim.joint || Math.hypot(...by) < 25) && tilt < 35 && st.cuffSunk <= sim.count * .003, `${size} Cuff Mould in the glove: moved ${by.map(v => v.toFixed(1))} mm, ${spot[2].toFixed(1)} mm behind the middle, tilted ${tilt.toFixed(0)} degrees, ${st.cuffSunk} points too deep`);
  }
  if (process.env.NEAT !== 'off') check(st.held > 1000 && st.creased < 5, `${size} Palm by the finger seam: ${st.creased.toFixed(1)}% of ${st.held} spots bent too sharply`);
  if (process.env.NEAT !== 'off') { // the drawn folds: they start on the other edge, end on the sewn leather, and stand up as high as they should
    const l = sim.live.find(q => q.s.id === 'top'), S = foldStrip(sim, pieces, l), at3 = (r, M) => [0, 1, 2].map(j => r.i.reduce((t, i, k) => t + r.w[k] * sim.pos[(i + M.start) * 3 + j], 0)); let ok = isDrawn(l.s, l.m), rim = 0, seam = 0, over = 0;
    { let left = 0, right = 0; const W = S.spots.length / (S.NU + 1); for (let i = 0; i < S.NU; i++) for (let k = 0; k < W - 1; k++) { const [a, b, c] = [i * W + k, i * W + k + 1, (i + 1) * W + k].map(n => S.flat[n]), [d, e] = [(i + 1) * W + k + 1, i * W + k + 1].map(n => S.flat[n]), side = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); for (const v of [side(a, b, c), side(c, e, d)]) v > 0 ? left++ : right++; } over = Math.min(left, right); } // the strip doesn't fold over itself
    const g = gathers({ name: 'A', len: l.m.lenA }, { name: 'B', len: l.m.lenB }, limitsOf()), rs = [5, 10].map(h => ruffles({ name: 'A', len: l.m.lenA }, { name: 'B', len: l.m.lenB }, limitsOf(), h)), kinds = [{ number: g.number, height: g.height, thick: .8 }, ...rs.map(q => ({ ruffled: true, number: q.number, thick: .8 }))], shapes = kinds.map(f => foldShape(sim, S, f)), plain = foldShape(sim, S, { number: g.number, height: 0, thick: .8 }), high = [];
    shapes.forEach((f, n) => { ok &&= (n ? f.dark.every(v => v > 0 && v <= 1) && f.dark.some(v => v < .5) : !f.dark) && f.pos.every(Number.isFinite) && f.nor.every(Number.isFinite) && f.index.every(i => i < f.pos.length / 3); const H = 73, nu = f.pos.length / 3 / H - 1, W = S.spots.length / (S.NU + 1); if (nu % S.NU === 0 || n === 0) { let m = 0; if (n === 0) for (let i = 0; i < f.pos.length; i += 3) m = Math.max(m, Math.hypot(f.pos[i] - plain.pos[i], f.pos[i + 1] - plain.pos[i + 1], f.pos[i + 2] - plain.pos[i + 2])); if (n === 0) high.push(m); }
      for (let i = 0; i <= S.NU; i += 5) { const a = Math.round(i / S.NU * nu), x = a / nu * S.NU, i0 = Math.min(S.NU - 1, Math.floor(x)), u = x - i0, p = k => [0, 1, 2].map(j => f.pos[(a * H + k) * 3 + j]), mix = (A, B) => A.map((v, j) => v * (1 - u) + B[j] * u), far = mix(at3(S.spots[i0 * W + W - 1], S.M), at3(S.spots[(i0 + 1) * W + W - 1], S.M)), near = mix(at3(S.edge[i0], S.O), at3(S.edge[i0 + 1], S.O)); rim = Math.max(rim, Math.hypot(...p(H - 1).map((v, j) => v - far[j]))); seam = Math.max(seam, Math.hypot(...p(0).map((v, j) => v - near[j]))); } });
    check(ok && !over && rim < .1 && seam < 4 && Math.abs(high[0] - (g.height - .4)) < .1, `${size} folds on the glove: end ${rim.toFixed(2)} mm from the sewn leather, start ${seam.toFixed(1)} mm from the other edge's stitches at most, ${over} spots folded over, gathers stand ${high[0].toFixed(1)} mm up`);
  }
  if (thick <= 10 || thick >= 50) check(thick <= 10 ? !over.length : over.length > 0, `${size} with ${thick} mm foam: ${says}`); else console.log(`     ${size} with ${thick} mm foam: ${says}`);
  if (thick <= 10) check(st.stretch < 2, `${size} with ${thick} mm foam: leather sides ${st.stretch.toFixed(2)}% over their length on average`); check(st.sunk < sim.count * .002, `${size} with ${thick} mm foam: ${st.sunk} of ${sim.count} points pressed further than the foam can squash, the deepest ${st.deep.toFixed(1)} mm`);
}
if (process.argv[3]) writeFileSync(process.argv[3], JSON.stringify(shapes));
console.log(bad ? `${bad} failed` : 'all good'); process.exit(bad ? 1 : 0);
