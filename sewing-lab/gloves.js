// Sewing Lab, the gloves themselves: which pieces there are, how they're sewn by default, and where each one starts
// around the mould. Everything is worked out for the left hand; the right hand is its mirror image.
// The glove's frame: palm facing +z, wrist down, thumb on the left; 0,0 is the palm's lower thumb-notch corner.
import { at, measureSeam, pairing, sampler } from './pattern.js';

export const GLOVES = {
  '14oz': {
    pieces: { 'chone-body': 'Chone', 'chone-thumb': 'Chone thumb', 'chone-cuff': 'Cuff', palm: 'Palm', thumb: 'Thumb' },
    front: ['palm', 'thumb'], mould: { file: 'dxf/14oz/foam_moulds/right-foam-moulds.dxf', handle: '320' }, // thumb on the left, as the sums want it,
    cuff: 'chone-cuff', cuffMould: { file: 'dxf/14oz/foam_moulds/cuff-mould.dxf', flip: true },
  },
  '16oz': {
    pieces: { chone: 'Chone', 'outside-thumb': 'Chone thumb', cuff: 'Cuff', palm: 'Palm', 'inside-thumb': 'Thumb' },
    front: ['palm', 'inside-thumb'], mould: { file: 'dxf/16oz/cardboard_patterns/mould-1-cardboard-pattern.dxf', flip: true }, // drawn for the left hand, thumb on the right,
    cuff: 'cuff', cuffMould: { file: 'dxf/16oz/foam_moulds/cuff-mould.dxf', flip: true },
  },
};
// Mould 1's outline as the sums want it, thumb on the left: { pts, mir }, mir as for the leather pieces (app.js).
export function mouldOutline(pts, { flip }) { if (!flip) return { pts, mir: null }; const x = pts.map(q => q[0]), mir = Math.min(...x) + Math.max(...x); return { pts: pts.map(q => [mir - q[0], q[1]]), mir }; }
// Where the Cuff Mould lies: upright like its file, its top corner on the thumb side 5 mm in from the Cuff's.
export function cuffMouldPlace(mould, cuff, f) {
  let x = Infinity, y = -Infinity; for (const p of cuff.pts) { const q = f(p); x = Math.min(x, q[0]); y = Math.max(y, q[1]); } const b = mould.box, dx = x + 5 - b[0], dy = y - 5 - b[3]; return ([u, v]) => [u + dx, v + dy];
}
export const ALSO = ['thumb-strap', 'finger-pad']; // leather that isn't in the 3D glove, but is saved with the rest
export const itemFile = (size, hand, key) => `dxf/${size}/${hand}/cutting-machine/items/${key}.dxf`;

// The joins: [piece, first end, last end], anticlockwise. An end is a corner's place on the left-hand item file (mm) and
// how far past that corner to go. `side` is how much of the palm's lace side above the Cuff is sewn straight before the
// gathers start: a starting guess, meant to be changed in the page.
const SIDE = 90;
const JOINS = {
  '14oz': [
    { id: 'thumb', a: ['palm', [177, -219], [176, -128]], b: ['thumb', [112, -181], [112, -34]], stitch: 'straight' },
    { id: 'cthumb', a: ['chone-thumb', [136, -153], [159, -11]], b: ['chone-body', [191, -417, 5.15], [209, -270, -5.5]], stitch: 'straight', type: 'lap', d: 5.15 },
    { id: 'cuff', a: ['chone-cuff', [172, -10], [10, -10]], b: ['chone-body', [23, -417], [191, -417, -5.15]], stitch: 'straight', type: 'lap', d: 5.15 },
    { id: 'cuffthumb', a: ['palm', [176, -128], [171, -10]], b: ['chone-cuff', [167, -128], [172, -10]], stitch: 'straight' },
    { id: 'cufflace', a: ['palm', [17, -10], [17, -10, 113]], b: ['chone-cuff', [10, -10], [13, -128]], stitch: 'straight' },
    { id: 'lace', a: ['palm', [17, -10, 118], [17, -10, 118 + SIDE]], b: ['chone-body', [23, -417, -5.15 - SIDE], [23, -417, -5.15]], stitch: 'straight' },
    { id: 'top', a: ['palm', [17, -10, 118 + SIDE], [177, -219]], b: ['chone-body', [209, -270], [23, -417, -5.15 - SIDE]], stitch: 'gather' },
    { id: 'thumbs', a: ['thumb', [112, -34], [112, -181]], b: ['chone-thumb', [159, -11], [128, -150]], stitch: 'gather' },
  ],
  '16oz': [
    { id: 'thumb', a: ['palm', [11, -93], [10, -191]], b: ['inside-thumb', [36, -196], [101, -79]], stitch: 'straight' },
    { id: 'cthumb', a: ['outside-thumb', [29, -56], [10, -180]], b: ['chone', [190, -419], [225, -297]], stitch: 'straight' },
    { id: 'cuff', a: ['cuff', [117, -187], [116, -10]], b: ['chone', [12, -424], [190, -419]], stitch: 'straight' },
    { id: 'cuffthumb', a: ['palm', [10, -191], [16, -299]], b: ['cuff', [10, -181], [117, -187, -5]], stitch: 'straight' },
    { id: 'cufflace', a: ['palm', [183, -298], [183, -298, 101]], b: ['cuff', [116, -10, 5], [10, -10]], stitch: 'straight' },
    { id: 'lace', a: ['palm', [183, -298, 101], [183, -298, 101 + SIDE]], b: ['chone', [12, -424, -5 - SIDE], [12, -424, -5]], stitch: 'straight' },
    { id: 'top', a: ['palm', [183, -298, 101 + SIDE], [11, -93]], b: ['chone', [225, -297], [12, -424, -5 - SIDE]], stitch: 'gather' },
    { id: 'thumbs', a: ['inside-thumb', [101, -79], [36, -196]], b: ['outside-thumb', [10, -180, 5], [29, -56]], stitch: 'gather' },
  ],
};
export function usualSeams(size, pieces) {
  const end = (key, [x, y, off]) => {
    let c = -1, d = 4;
    pieces[key].corners.forEach((u, i) => { const k = at(pieces[key], u), e = Math.hypot(k[0] - x, k[1] - y); if (e < d) { d = e; c = i; } });
    if (c < 0) throw new Error(`the ${GLOVES[size].pieces[key]}'s corner near ${x}, ${y} mm has moved, so its usual seam can't be placed`);
    return off ? { c, off } : { c };
  };
  return JOINS[size].map(j => ({ id: j.id, a: { piece: j.a[0], from: end(j.a[0], j.a[1]), to: end(j.a[0], j.a[2]) }, b: { piece: j.b[0], from: end(j.b[0], j.b[1]), to: end(j.b[0], j.b[2]) }, type: j.type || 'edge', d: j.d || 5, stitch: j.stitch }));
}

/* Where each piece lies before sewing: laid out as the finished glove, front pieces (palm, Thumb) in front of the mould
   and the back ones behind it, good sides out. Returns { key: { front, f([x, y]) -> [x, y] } } in the glove's frame. */
export function layout(size, pieces) {
  const J = Object.fromEntries(usualSeams(size, pieces).map(s => [s.id, s])), out = {};
  const corner = (e, w) => { const P = pieces[e.piece]; return at(P, P.corners[e[w].c]); };
  const rigid = (from, to, mir) => { // the turn and move that best lay points `from` on `to` (after mirroring, for the back)
    const M = from.map(([x, y]) => [mir ? -x : x, y]), mean = p => [0, 1].map(j => p.reduce((s, q) => s + q[j], 0) / p.length), m = mean(M), t = mean(to);
    let c = 0, s = 0; M.forEach((q, i) => { const x = q[0] - m[0], y = q[1] - m[1], u = to[i][0] - t[0], v = to[i][1] - t[1]; c += x * u + y * v; s += x * v - y * u; });
    const l = Math.hypot(c, s) || 1; c /= l; s /= l;
    return ([x, y]) => { const X = (mir ? -x : x) - m[0], Y = y - m[1]; return [t[0] + c * X - s * Y, t[1] + s * X + c * Y]; };
  };
  const put = (key, f, front) => { out[key] = { f, front }; };
  // palm: wrist edge level, lower notch corner on 0,0
  const n = corner(J.cuffthumb.a, 'from'), w0 = corner(J.cuffthumb.a, 'to'), w1 = corner(J.cufflace.a, 'from'), ang = -Math.atan2(w1[1] - w0[1], w1[0] - w0[0]);
  const c = Math.cos(ang), s = Math.sin(ang), palm = J.thumb.a.piece;
  put(palm, ([x, y]) => [c * (x - n[0]) - s * (y - n[1]), s * (x - n[0]) + c * (y - n[1])], true);
  // Cuff: behind the palm, its thumb-side corners level with the palm's
  const cuff = J.cuff.a.piece, top = corner(J.cuffthumb.b, 'to'), top2 = corner(J.cufflace.b, 'from');
  put(cuff, rigid([top, top2], [[0, 0], [Math.hypot(top2[0] - top[0], top2[1] - top[1]), 0]], true), false);
  const hang = (seam, parentIsA, front) => {
    const m = measureSeam(pieces, seam), p = pairing(m, seam), ga = sampler(m.mainA), gb = sampler(m.mainB), par = [], kid = [];
    for (let k = 0; k <= 40; k++) { const A = ga(p.a(k / 40)), B = gb(p.b(k / 40)); par.push(out[(parentIsA ? seam.a : seam.b).piece].f(parentIsA ? A : B)); kid.push(parentIsA ? B : A); }
    put((parentIsA ? seam.b : seam.a).piece, rigid(kid, par, !front), front);
  };
  hang(J.cuff, true, false); hang(J.cthumb, false, false);
  hang(J.thumbs, false, true); // the Thumb lies over the Chone thumb, with the mould's thumb between them
  for (const k in out) { const { f } = out[k], o = f([0, 0]), a = f([1, 0]), b = f([0, 1]); out[k].m = [a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1], ...o]; } // the same as plain numbers, for tryout.js
  return out;
}
export const fromNumbers = ({ front, m }) => ({ front, f: ([x, y]) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]] });
