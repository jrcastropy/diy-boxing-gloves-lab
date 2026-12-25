// Sewing Lab: sews one glove out of sight and says whether the mould fits, by the same rule as the page's "too big" message.
import Delaunator from 'https://cdn.jsdelivr.net/npm/delaunator@5.0.1/+esm'; // workers don't see the page's import map
import { fromNumbers } from './gloves.js';
import { shapeOutline, bendBox } from './mould.js';
import { createSim, SEWN } from './sim.js';
let glove = null;
onmessage = ({ data }) => {
  if (data.glove) { glove = data.glove; for (const k in glove.lay) glove.lay[k] = fromNumbers(glove.lay[k]); return; }
  let ok = false;
  try {
    const { base, mould, ...rest } = glove, sim = createSim(Delaunator, { ...rest, mould: { outline: shapeOutline(base, { ...mould, ...data.size }), thick: data.size.thick, bends: mould.bends, box: bendBox(base, data.size), firm: mould.firm, turn: mould.turn } });
    for (let i = 0; i < SEWN * 60; i++) sim.step(); ok = !sim.tooBig().length;
  } catch { /* too narrow for this thickness: it doesn't fit */ }
  postMessage(ok);
};
