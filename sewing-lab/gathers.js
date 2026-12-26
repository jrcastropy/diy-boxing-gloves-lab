// Sewing Lab: how many gathers a gathered seam takes, and how high they can stand. The sums are in docs/gather/README.md.
// The gathers are pressed together and touch: each is two layers of leather wide, and they fill the whole shorter edge.
// So the shorter edge and the leather set their number, and the longer edge sets how high they can be.
export const USUAL_LIMITS = { min: 2, max: 10, thick: .8 }; // mm
const BEND = Math.PI / 4 - .5, num = (v, usual, lo, hi) => typeof v === 'number' && v >= lo && v <= hi ? v : usual;
export const THICK = [.1, 5], HEIGHT = [.1, 100]; // what the settings themselves may be, mm
export function limitsOf(saved) { // a file without them, or with nonsense in them, gets the usual ones
  const u = USUAL_LIMITS, l = { min: num(saved?.min, u.min, ...HEIGHT), max: num(saved?.max, u.max, ...HEIGHT), thick: num(saved?.thick, u.thick, ...THICK) };
  return l.min < l.max ? l : { ...l, min: u.min, max: u.max };
}
const f1 = v => v.toFixed(1);

/* a, b: the two edges at the stitches, { name, len } in mm, either way round. limits: as above. gather: what's kept with the seam,
   { by: 'height' | 'number', height }, all of it optional; leather: this seam's own thickness, if it has one: with no height the gathers are as high as they can be. */
export function gathers(a, b, limits, gather, leather) {
  const [short, long] = a.len <= b.len ? [a, b] : [b, a], t = num(leather, limits.thick, ...THICK), w = 2 * t, fill = short.len / w, number = Math.max(1, Math.round(fill));
  const needs = h => fill * 2 * (h - t + BEND * w); // how much of the longer edge gathers this high take
  const top = long.len / fill / 2 - BEND * w + t;   // the height that uses all of it
  const lo = Math.max(limits.min, w), hi = Math.min(limits.max, top), ok = short.len > w && hi >= lo; // under two layers high there's no fold
  const none = ok ? '' : limits.max < lo ? `Leather ${t} mm thick can't fold lower than ${f1(w)} mm, which is over your maximum height.`
    : `No height is allowed on this seam. Touching gathers ${f1(lo)} mm high need ${f1(needs(lo))} mm of ${long.name}, and there's ${f1(long.len)} mm.`;
  const why = h => { // '' when the height is allowed
    if (none) return none; if (!Number.isFinite(h) || h <= 0) return 'Type a height above 0 mm.';
    if (h < lo - 1e-9) return `${h} mm is too low. The minimum is ${f1(lo)} mm.`;
    if (h <= hi + .05) return ''; // the most it can be is shown rounded, so typing that has to work
    return h > top + .05 && top <= limits.max ? `${h} mm needs ${f1(needs(h))} mm of ${long.name}, and there's ${f1(long.len)} mm. The maximum for these edges is ${f1(hi)} mm.` : `${h} mm is too high. The maximum is ${f1(hi)} mm.`;
  };
  const whyNumber = n => {
    if (none) return none; if (!Number.isInteger(n) || n < 1) return 'Type a whole number above 0.'; if (n === number) return '';
    return n < number ? `${n} gathers cover only ${f1(n * w)} mm of the ${short.name}'s ${f1(short.len)} mm. It takes ${number} to fill it.` : `${n} gathers need ${f1(n * w)} mm of ${short.name}, and there's ${f1(short.len)} mm. It takes ${number} to fill it.`;
  };
  const by = gather?.by === 'number' ? 'number' : 'height', asked = by === 'height' && gather?.height != null ? gather.height : null, bad = asked == null ? none : why(asked);
  const height = !ok ? null : asked == null || bad || Math.abs(asked - hi) <= .05 ? hi : asked;
  return { short, long, thick: t, width: w, number, lo, hi, ok, by, asked, bad, height, inside: height && height - t, left: height && Math.max(0, long.len - needs(height)), needs, why, whyNumber };
}
