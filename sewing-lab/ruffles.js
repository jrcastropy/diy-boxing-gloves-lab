// Sewing Lab: how many ruffles a ruffled seam takes and the space between them. The sums are in docs/ruffle/README.md.
// A ruffle is a fold laid down flat on the leather, so it's three layers thick. Its height is how long the fold is, lying down.
// They're spread evenly over the shorter edge, with one layer of leather in the space between.
import { limitsOf, THICK } from './gathers.js';
export const USUAL_RUFFLE = 5; // mm
const f1 = v => v.toFixed(1), num = v => typeof v === 'number' && Number.isFinite(v);

/* a, b: the two edges at the stitches, { name, len } in mm, either way round. limits: as for gathers. leather: this seam's own thickness.
   height: what was typed; without it, or if it isn't allowed, the usual 5 mm or the nearest that is. */
export function ruffles(a, b, limits, height, leather) {
  const l = limitsOf(limits), [short, long] = a.len <= b.len ? [a, b] : [b, a], t = num(leather) && leather >= THICK[0] && leather <= THICK[1] ? leather : l.thick, extra = long.len - short.len;
  const lo = Math.max(l.min, 2 * t), hi = l.max, few = Math.max(1, Math.ceil(extra / 2 / hi - 1e-9)), many = Math.floor(extra / 2 / lo + 1e-9); // the number is whole, and the folds have to come out within the limits
  const none = hi < lo ? `Leather ${t} mm thick can't fold shorter than ${f1(lo)} mm, which is over your maximum height.`
    : many < few ? `There's only ${f1(extra)} mm more ${long.name} than ${short.name}, too little for ruffles from ${f1(lo)} to ${f1(hi)} mm.`
    : long.len > 3 * short.len ? `There's too much ${long.name}: the folds would lie on top of each other. The most for ${f1(short.len)} mm of ${short.name} is ${f1(3 * short.len)} mm.` : '';
  const why = h => none || (!Number.isFinite(h) || h <= 0 ? 'Type a height above 0 mm.' : h < lo - 1e-9 ? `${h} mm is too low. The minimum is ${f1(lo)} mm.` : h > hi + 1e-9 ? `${h} mm is too high. The maximum is ${f1(hi)} mm.` : '');
  const bad = height == null ? none : why(height), asked = height == null || bad ? Math.min(hi, Math.max(lo, USUAL_RUFFLE)) : height; if (none) return { short, long, thick: t, lo, hi, ok: false, bad, why };
  const number = Math.min(many, Math.max(few, Math.round(extra / 2 / asked))), exact = extra / 2 / number, each = short.len / number, space = each - exact;
  return { short, long, thick: t, lo, hi, ok: true, bad, why, asked, number, exact, each, space, layers: 3 * t, tight: space < t - .05 };
}
