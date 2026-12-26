// Sewing Lab, the page: the 3D view, the flat pattern (where edges are picked and the mould is shaped) and the panel.
// Everything is worked out for the left hand; the right hand's DXFs are mirrored on the way in and the drawing on the way out.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import Delaunator from 'delaunator';
import { readOutline, makePiece, at, nearestU, endU, fracAt, spanOf, measureSeam, drawnIn, inside } from './pattern.js';
import { zip } from './zip.js';
import { GLOVES, ALSO, itemFile, mouldOutline, usualSeams, layout, cuffMouldPlace } from './gloves.js';
import { placeMould, shapeOutline, bendBox, toMM, toFrac, turner, glueCuff, USUAL_BENDS, FIRM } from './mould.js';
import { createSim, SEWN, isDrawn } from './sim.js';
import * as pen from './edit.js';
import { biggestMould } from './suggest.js';
import * as dye from './colours.js';
import { gathers, limitsOf, THICK, HEIGHT } from './gathers.js';
import { ruffles } from './ruffles.js';
import { foldStrip, foldShape } from './folds.js';

const $ = id => document.getElementById(id), KEY = 'sewing-lab-1', clone = x => JSON.parse(JSON.stringify(x)), hyp = Math.hypot;
const LEATHER = { palm: '#d9c3a0', thumb: '#c9925a', 'inside-thumb': '#c9925a', 'chone-body': '#8f1f2b', chone: '#8f1f2b', 'chone-thumb': '#a8433c', 'outside-thumb': '#a8433c', 'chone-cuff': '#3c4a5c', cuff: '#3c4a5c' };
const FRESH = ['#c9a227', '#f2f0ea', '#1c1c1e', '#1f8a4c', '#5b2a86', '#1f4fa3', '#c8202f', '#b9bcc0']; // what a newly drawn area gets, the first one its piece doesn't have yet
const THREAD = ['#e0662a', '#2f7fd1', '#2b9a5b', '#b545a8', '#c79a10', '#1a9aa3', '#d23c52', '#7a5ad0', '#6b8f1f', '#a0623a'];
const usualMould = () => ({ thick: 25.4, firm: FIRM, length: 100, width: 100, pulls: [], bends: clone(USUAL_BENDS), pinned: true, raw: null, shift: [0, 0], turn: 0 });
const isFoam = k => k === 'mould' || k === 'cuff-mould', GOLD = '#a67c14';
const REACH = 40, clampShift = v => Math.round(Math.max(-REACH, Math.min(REACH, +v || 0)) * 2) / 2; // how far the mould may be moved from its usual place, mm
const shiftOf = m => [clampShift(m.shift?.[0]), clampShift(m.shift?.[1])]; // older setups have none
const TILT = 45, clampTurn = v => Math.round(Math.max(-TILT, Math.min(TILT, +v || 0)) * 2) / 2, turnOf = f => clampTurn(f.turn); // degrees, anticlockwise in the sums

// ------------------------------------------------------------------ state
let S = { size: '14oz', hand: 'left', gloves: {} }, G = null, sim = null, sewn = {}, tab = 'sew', pickMode = 'edge', picked = [], start = null, chosen = -1, chosenBend = 0, item = 'palm', point = -1, stale = false, running = false, changedAt = 0, clock = 0, told = false, loadNo = 0;
const mine = () => S.gloves[S.size], save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { /* private window */ } };
const past = []; let lastKey = '', lastT = 0;
function remember(key = '') { dropFound(); const t = Date.now(); if (key && key === lastKey && t - lastT < 900) { lastT = t; return; } lastKey = key; lastT = t; past.push(JSON.stringify(S)); if (past.length > 60) past.shift(); $('undo').disabled = false; }
function valid(s) { return s && GLOVES[s.size] && ['left', 'right'].includes(s.hand) && s.gloves && Object.entries(s.gloves).every(([k, g]) => GLOVES[k] && Array.isArray(g.seams) && g.mould && Array.isArray(g.mould.bends) && Object.entries(g.colours || {}).every(([p, c]) => GLOVES[k].pieces[p] && dye.validColours(c)) && g.seams.every(q => GLOVES[k].pieces[q.a?.piece] && GLOVES[k].pieces[q.b?.piece])); }
try { const s = JSON.parse(localStorage.getItem(KEY)); if (valid(s)) S = s; } catch { /* start fresh */ }

// ------------------------------------------------------------------ loading
async function getText(path) { const r = await fetch('../' + path); if (!r.ok) throw new Error(`couldn't read ${path}`); return r.text(); }
async function openGlove() {
  dropFound(); const no = ++loadNo, { size, hand } = S, def = GLOVES[size]; say('Reading the pattern files…');
  try {
    const keys = Object.keys(def.pieces), [mouldText, cuffText, ...texts] = await Promise.all([getText(def.mould.file), getText(def.cuffMould.file), ...keys.map(k => getText(itemFile(size, hand, k)))]);
    if (no !== loadNo) return;
    const own = {}, foam = mouldOutline(readOutline(mouldText, def.mould.handle), def.mould), cuffPts = mouldOutline(readOutline(cuffText), def.cuffMould), files = { mould: { text: mouldText, handle: def.mould.handle, mir: foam.mir }, 'cuff-mould': { text: cuffText, mir: cuffPts.mir } };
    keys.forEach((k, i) => { let p = readOutline(texts[i]), mir = null; if ((hand === 'right') !== def.front.includes(k)) { // the sums want the palm's thumb side on the left and the back's on the right; a hand's files have both on the same side
      const b = makePiece(p).box; mir = b[0] + b[2]; p = p.map(q => [mir - q[0], q[1]]); } own[k] = makePiece(p); files[k] = { text: texts[i], mir }; });
    // the seams and the layout come from the DXF outlines, so editing a piece never makes it jump
    const usual = usualSeams(size, own), lay = layout(size, own), t = usual.find(s => s.id === 'thumb'), P = own[t.a.piece], ownCuffMould = makePiece(cuffPts.pts);
    if (!S.gloves[size]) S.gloves[size] = { seams: clone(usual), mould: usualMould() };
    G = { def, own, files, bases: {}, pieces: { ...own }, usual, lay, notch: lay[t.a.piece].f(at(P, P.corners[t.a.from.c])), ownMould: foam.pts, ownCuffMould, cuffMould: ownCuffMould, cuffPlace: cuffMouldPlace(ownCuffMould, own[def.cuff], lay[def.cuff].f) };
    { const c = cuffFoam(); if (!c.glued) { c.shift = [0, 0]; c.turn = 0; c.glued = true; delete c.L; } } // saved before it was glued: its place was measured from the leather Cuff, now it's from the middle of Mould 1's edge
    picked = []; start = null; chosen = -1; chosenBend = 0; point = chosenLine = -1; dropDrawn(); if (!isFoam(item) && !own[item]) item = usual.find(s => s.id === 'thumb').a.piece; arrangeBoard(); refreshPieces(); refreshMouldBase(); fitBoard(); panel(); sewNow(); save();
  } catch (e) { if (no === loadNo) say(`Can't open the ${size} ${hand} glove: ${e.message}. Start the page with "python3 sewing-lab/serve_viewer.py".`); }
}
// ---- edited outlines, by piece (and 'mould'). Kept for the left hand, so one edit serves both hands.
const ownOf = k => k === 'cuff-mould' ? G.ownCuffMould : G.own[k], pieceOf = k => k === 'mould' ? G.mouldPiece : k === 'cuff-mould' ? G.cuffMould : G.pieces[k];
function putPiece(k, P) { if (k === 'cuff-mould') G.cuffMould = P; else G.pieces[k] = P; }
let stuck = null; // how the Cuff Mould lies, glued to Mould 1's bottom edge. Worked out again when either changes, but not during a drag in Edit pattern, or the piece would slip away under the mouse
function cuffLies() {
  const [dx, dy] = shiftOf(cuffFoam()), key = [G.outline, G.turn, G.cuffMould, dx, dy]; if (stuck && (key.every((v, i) => v === stuck.key[i]) || drag && tab === 'edit' && stuck.key[1] === G.turn)) return stuck.to;
  const put = q => { const p = G.cuffPlace(q); return [p[0] + dx, p[1] + dy]; }, glue = glueCuff(G.outline.map(G.turn.to), G.cuffMould.pts.map(put), dx); stuck = { key, to: glue ? q => glue.to(put(q)) : put }; return stuck.to;
}
const usualCuff = () => ({ on: true, thick: usualMould().thick, shift: [0, 0], turn: 0, glued: true }), cuffFoam = () => (mine().cuffFoam ??= usualCuff()), cuffSpot = q => cuffLies()(q);
const cuffSpec = () => cuffFoam().on ? { outline: G.cuffMould.pts.map(cuffSpot), thick: cuffFoam().thick, firm: mine().mould.firm ?? FIRM } : null;
const edits = () => (mine().edits ??= {}), sameDXF = k => { const e = edits()[k]; return e && Math.abs(e.L - baseOf(k).L) < 1; };
function baseOf(k) { // the untouched outline, as curves
  if (G.bases[k]) return G.bases[k]; const raw = k === 'mould' && mine().mould.raw, P = k === 'mould' ? makePiece(raw || G.ownMould) : ownOf(k), f = G.files[k];
  const curves = raw ? pen.lines(P.pts) : pen.readCurves(f.text, f.handle).map(c => f.mir == null ? c : c.map(q => [f.mir - q[0], q[1]])); return G.bases[k] = { ...pen.startFrom(curves, P), L: P.L };
}
// ---- colours, by leather piece: like the edits, one set for both hands of a size
const colours = () => (mine().colours ??= {}), coloursOf = k => mine().colours?.[k] || { lines: [], areas: {} };
function recolour(k, c) { if (c) colours()[k] = c; else delete colours()[k]; dyeSkin(k); save(); } // only the look changes, so nothing needs sewing again
const pathOf = k => sameDXF(k) ? edits()[k].path : pen.freshPath(baseOf(k));
function setPath(k, path) { edits()[k] = { L: baseOf(k).L, path }; if (k === 'mould') refreshMouldBase(); else putPiece(k, pen.editedPiece(path, baseOf(k))); }
function refreshPieces() { for (const k of [...Object.keys(G.own), 'cuff-mould']) putPiece(k, sameDXF(k) ? pen.editedPiece(edits()[k].path, baseOf(k)) : ownOf(k)); const old = Object.keys(edits()).filter(k => k !== 'mould' && !sameDXF(k)); if (old.length) toast(`The DXF of ${old.map(pieceName).join(' and ')} has changed since you edited it, so the edit isn't used.`); }
function refreshMouldBase() {
  const m = mine().mould, raw = () => m.raw || G.ownMould;
  if (m.pulls?.length) { m.raw = shapeOutline(placeMould(raw(), G.notch), { pulls: m.pulls }).map(p => p.map(v => +v.toFixed(3))); m.pulls = []; } // reshaped before there was an Edit pattern
  if (G.rawWas !== m.raw) { G.rawWas = m.raw; delete G.bases.mould; }
  G.base = placeMould(raw(), G.notch, sameDXF('mould') ? pen.outlinePts(edits().mould.path) : null, shiftOf(m)); G.outline = shapeOutline(G.base, m); G.mouldPiece = makePiece(G.outline); G.bendBox = bendBox(G.base, m); G.turn = turner(G.bendBox, turnOf(m));
  if (!m.pinned) { // saved when bends still moved with the edited outline: a line you placed stays where you see it, an untouched one goes back to its usual place
    const usual = b => USUAL_BENDS.some(u => JSON.stringify([u.a, u.b]) === JSON.stringify([b.a, b.b]));
    for (const b of m.bends) if (!usual(b)) for (const w of ['a', 'b']) b[w] = toFrac(G.bendBox, toMM(G.mouldPiece.box, b[w])); m.pinned = true;
  }
}
const bendMM = p => G.turn.to(toMM(G.bendBox, p)); // a bend line's end, where it is in the glove
const mouldSpec = () => ({ outline: G.outline, thick: mine().mould.thick, bends: mine().mould.bends, box: G.bendBox, firm: mine().mould.firm ?? FIRM, turn: turnOf(mine().mould) });
const known = new Map(); // seam lengths, measured again only when the seam or one of its pieces changes
function measured(s) { const a = G.pieces[s.a.piece], b = G.pieces[s.b.piece], k = JSON.stringify(s), was = known.get(k); if (was && was.a === a && was.b === b) return was.m; if (known.size > 60) known.clear(); const m = measureSeam(G.pieces, s); known.set(k, { a, b, m }); return m; }
const pieceName = k => k === 'mould' ? 'Mould 1' : k === 'cuff-mould' ? 'Cuff Mould' : G.def.pieces[k];

const neat = () => S.neat !== false; // the clean shape with its gathers and ruffles, or the leather crumpling by itself
function sewNow() {
  $('neat').checked = neat(); hideToast(); const twisted = Object.keys(edits()).find(k => (k !== 'cuff-mould' || cuffFoam().on) && sameDXF(k) && pen.crosses(pen.outlinePts(pathOf(k), 2))); if (twisted) { toast(`The ${pieceName(twisted)}'s outline crosses itself, so it can't be sewn. Undo, or move the point back.`); return; }
  const used = new Set(mine().seams.flatMap(s => [s.a.piece, s.b.piece])), pieces = {}; for (const k in G.pieces) if (used.has(k) || !used.size) pieces[k] = G.pieces[k];
  try { sim = createSim(Delaunator, { pieces, seams: mine().seams, lay: G.lay, neat: neat(), mould: mouldSpec(), cuff: used.has(G.def.cuff) || !used.size ? cuffSpec() : null }); sewn = pieces; } catch (e) { sim = null; toast(e.message[0].toUpperCase() + e.message.slice(1) + '.'); clear3D(); return; }
  stale = false; $('sew').classList.remove('stale'); build3D(); wake();
}
// ---- the biggest mould that fits: tries sizes out of sight, a few at a time
let search = null;
function stopSearch() { if (!search) return; search.crew.forEach(w => w.terminate()); search = null; $('suggest').textContent = 'Find the biggest that fits'; }
function dropFound() { stopSearch(); $('found').hidden = true; }
async function findBiggest() {
  if (search) { dropFound(); return; }
  const m = mine().mould, note = document.createElement('p'), seams = clone(mine().seams), used = new Set(seams.flatMap(s => [s.a.piece, s.b.piece])), pick = o => Object.fromEntries(Object.entries(o).filter(([k]) => used.has(k)));
  $('found').hidden = false; $('found').replaceChildren(note); if (!seams.length) { note.textContent = 'Add some seams first. Without them any mould fits.'; return; }
  const lanes = Math.max(1, Math.min(4, Math.floor((navigator.hardwareConcurrency || 4) / 2))), crew = Array.from({ length: lanes }, () => new Worker(new URL('./tryout.js', import.meta.url), { type: 'module' })), me = search = { crew }, idle = [...crew], line = [];
  const lay = Object.fromEntries(Object.entries(pick(G.lay)).map(([k, { front, m }]) => [k, { front, m }])), glove = { pieces: pick(G.pieces), seams, lay, neat: neat(), cuff: used.has(G.def.cuff) ? cuffSpec() : null, base: G.base, mould: { pulls: clone(m.pulls), bends: clone(m.bends), firm: m.firm ?? FIRM, turn: turnOf(m) } }; crew.forEach(w => w.postMessage({ glove }));
  $('suggest').textContent = 'Stop'; note.textContent = 'Trying different sizes. This takes about a minute.';
  try {
    const best = await new Promise((done, fail) => {
      const next = () => { while (idle.length && line.length) { const w = idle.pop(), job = line.shift(); w.onmessage = e => { idle.push(w); job.done(e.data); next(); }; w.postMessage({ size: job.size }); } };
      crew.forEach(w => { w.onerror = () => fail(new Error('the search couldn\'t start. Check the internet connection')); });
      biggestMould({ thick: m.thick, length: m.length, width: m.width }, size => new Promise(done => { line.push({ size, done }); next(); }), lanes, n => { if (search === me) note.textContent = `Trying different sizes: ${n} so far. This takes about a minute.`; }).then(done, fail);
    });
    if (search !== me) return; stopSearch();
    if (!best) { note.textContent = 'Nothing fits, even at the smallest size. Check the seams.'; return; }
    const b = makePiece(shapeOutline(G.base, { ...m, ...best })).box, big = document.createElement('strong'), rest = document.createElement('p'), use = document.createElement('button');
    big.textContent = `${best.thick} mm thick, ${(b[3] - b[1]).toFixed(0)} mm long, ${(b[2] - b[0]).toFixed(0)} mm wide`; rest.className = 'note'; rest.textContent = `Length ${best.length}%, width ${best.width}%. Any bigger and the seams stay open. A guide only: how soft your foam is changes it.`;
    use.textContent = 'Use this size'; use.onclick = () => { remember(); Object.assign(mine().mould, best); $('found').hidden = true; refreshMouldBase(); save(); panel(); drawBoard(); changed(); };
    $('found').replaceChildren(big, rest, use);
  } catch (e) { if (search === me) { stopSearch(); note.textContent = `Couldn't finish: ${e.message}.`; } }
}
function wake() { running = true; told = false; changedAt = clock; hideToast(); }
// Nothing is sewn again until Recreate is pressed. A change also stops any sewing that's still going, so editing stays quick.
function changed() { stale = true; running = false; letGo(); hideToast(); $('sew').classList.add('stale'); }
function seamsChanged() { changed(); save(); panel(); drawBoard(); }

// ------------------------------------------------------------------ 3D
const R = new THREE.WebGLRenderer({ canvas: $('view'), antialias: true, alpha: true }), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 10, 5000), orbit = new OrbitControls(cam, R.domElement);
R.setPixelRatio(Math.min(2, devicePixelRatio)); orbit.enableDamping = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x77706a, 1.5)); const sun = new THREE.DirectionalLight(0xffffff, 2.1); cam.add(sun); sun.position.set(-160, 260, 200); scene.add(cam);
const glove = new THREE.Group(); scene.add(glove); let skins = [], foam = null, foam2 = null, thread = null, dyed = {}, folds = [], foldKey = '';
function clear3D() { redraw = true; glove.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); glove.clear(); for (const k in dyed) for (const { map } of dyed[k]) map.dispose(); dyed = {}; skins = []; folds = []; foldKey = ''; foam = foam2 = thread = null; }
function build3D() {
  clear3D(); glove.scale.x = S.hand === 'right' ? -1 : 1;
  const pos = new THREE.BufferAttribute(new Float32Array(sim.pos.length), 3), nor = new THREE.BufferAttribute(new Float32Array(sim.pos.length), 3); glove.userData = { pos, nor };
  for (const M of sim.parts) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setIndex(M.tris.map(i => i + M.start));
    const b = sewn[M.key].box, uv = new Float32Array(sim.pos.length / 3 * 2); M.v.forEach((q, i) => { uv[(M.start + i) * 2] = (q[0] - b[0] + PAD) / (b[2] - b[0] + 2 * PAD); uv[(M.start + i) * 2 + 1] = (q[1] - b[1] + PAD) / (b[3] - b[1] + 2 * PAD); }); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    const maps = [0, 1].map(() => { const t = new THREE.CanvasTexture(document.createElement('canvas')); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }), good = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: maps[0], roughness: .48, side: THREE.FrontSide })), back = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: maps[1], roughness: 1, side: THREE.BackSide }));
    dyed[M.key] = [{ map: maps[0], shade: c => c }, { map: maps[1], shade: c => '#' + new THREE.Color(c).lerp(new THREE.Color('#b9a68c'), .65).getHexString() }]; dyeSkin(M.key);
    g.userData.all = g.index; for (const m of [good, back]) { m.frustumCulled = false; m.userData.key = M.key; glove.add(m); skins.push(m); }
  }
  folds = neat() ? sim.live.filter(l => isDrawn(l.s, l.m)).map(l => ({ ...l, s: clone(l.s) })) : [];
  const n = sim.pairs.filter(c => !c.row).length; const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3)); tg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 6), 3));
  thread = new THREE.LineSegments(tg, new THREE.LineBasicMaterial({ vertexColors: true })); thread.frustumCulled = false; glove.add(thread);
  const block = () => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0xf0cd6a, roughness: 1, side: THREE.DoubleSide, map: pores(), bumpMap: pores(), bumpScale: 2.5 })); m.frustumCulled = false; glove.add(m); return m; };
  foam = block(); if (sim.cuff) { foam2 = block(); foam2.matrixAutoUpdate = false; }
  looks(); update3D();
}
// The gathers and ruffles, once the seams have closed. Only the look: a new height or number needs no sewing.
function drawFolds() {
  if (!sim || !folds.length || sim.time < SEWN - .1) return; const place = s => JSON.stringify([s.a, s.b, s.type, s.d, !!s.rev]), all = folds.map(l => { const now = mine().seams[l.id], g = foldsOf(now && drawnIn(now) && place(now) === place(l.s) ? now : l.s, l.m); return !g.ok ? null : 'exact' in g ? { ruffled: true, number: g.number, thick: g.thick } : { number: g.number, height: g.height, thick: g.thick }; });
  const key = sim.frame + JSON.stringify(all); if (key === foldKey) return; foldKey = key; const hide = {};
  folds.forEach((l, i) => {
    for (const m of l.meshes || []) { m.material.dispose(); glove.remove(m); skins.splice(skins.indexOf(m), 1); } l.meshes?.[0].geometry.dispose(); l.meshes = null; if (!all[i]) return;
    const strip = l.strip ??= foldStrip(sim, sewn, l), { pos, nor, flat, dark, index } = foldShape(sim, strip, all[i]), b = sewn[strip.key].box, uv = new Float32Array(flat.length), g = new THREE.BufferGeometry(); for (let k = 0; k < uv.length; k += 2) { uv[k] = (flat[k] - b[0] + PAD) / (b[2] - b[0] + 2 * PAD); uv[k + 1] = (flat[k + 1] - b[1] + PAD) / (b[3] - b[1] + 2 * PAD); }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); if (dark) g.setAttribute('color', new THREE.BufferAttribute(dark, 3)); g.setIndex(new THREE.BufferAttribute(index, 1));
    l.meshes = skins.filter(m => m.userData.key === strip.key).map(m => { const f = new THREE.Mesh(g, m.material.clone()); f.material.vertexColors = !!dark; f.frustumCulled = false; f.userData.fold = true; f.visible = m.visible; glove.add(f); return f; }); skins.push(...l.meshes); for (const t of strip.hide) (hide[strip.key] ??= new Set()).add(t);
  });
  for (const M of sim.parts) { const g = skins.find(m => m.userData.key === M.key).geometry, h = hide[M.key]; g.setIndex(h ? M.tris.filter((_, i) => !h.has(i - i % 3)).map(i => i + M.start) : g.userData.all); }
  redraw = true;
}
const PAD = 3; // mm of colour past the piece's box
function dyeSkin(k) { // the leather's colours as a picture laid on it, the inside duller
  if (!dyed[k]) return; const P = sewn[k], c = coloursOf(k), b = P.box, z = c.lines.length ? 4 : .1, w = b[2] - b[0] + 2 * PAD, h = b[3] - b[1] + 2 * PAD, W = Math.ceil(w * z), H = Math.ceil(h * z), put = q => [(q[0] - b[0] + PAD) * W / w, (b[3] - q[1] + PAD) * H / h];
  for (const { map, shade } of dyed[k]) { const v = map.image, x = v.getContext('2d'); if (v.width !== W || v.height !== H) { map.dispose(); v.width = W; v.height = H; } dye.paint(x, P, c, LEATHER[k], put, shade);
    x.lineWidth = .7 * z; x.strokeStyle = '#0006'; for (const l of c.lines) { x.beginPath(); dye.linePts(dye.placed(P, l)).map(put).forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.stroke(); } map.needsUpdate = true; } // where two leathers would be joined
  redraw = true;
}
function looks() { redraw = true; const glass = $('glass').checked; for (const m of skins) { m.visible = $('showLeather').checked; if (m.material.transparent !== glass) m.material.needsUpdate = true; /* or it's still drawn solid */ m.material.transparent = glass; m.material.opacity = glass ? .28 : 1; m.material.depthWrite = !glass; } if (thread) thread.visible = $('showLeather').checked; for (const f of [foam, foam2]) if (f) f.visible = $('showMould').checked; }
const v1 = [0, 0, 0], v2 = [0, 0, 0], v3 = [0, 0, 0];
function update3D() {
  const { pos, nor } = glove.userData; pos.array.set(sim.pos); nor.array.set(sim.normals); pos.needsUpdate = nor.needsUpdate = true;
  const tp = thread.geometry.attributes.position, tc = thread.geometry.attributes.color, col = new THREE.Color(); let k = 0, was = -1, prev = null, on = false; // a dash on every other step along each seam
  for (const c of sim.pairs) { if (c.row) continue; sim.spot(c.a, v1); sim.spot(c.b, v2); sim.normalAt(c.a, v3); const q = [0, 1, 2].map(j => (v1[j] + v2[j]) / 2 + v3[j] * .9);
    if (c.seam !== was) { was = c.seam; prev = q; on = false; col.set(THREAD[sim.live[c.seam].id % THREAD.length]); } on = !on; if (on || !prev) { prev = q; continue; }
    for (const p of [prev, q]) { tp.array.set(p, k); tc.array.set([col.r, col.g, col.b], k); k += 3; } prev = q; }
  thread.geometry.setDrawRange(0, k / 3); tp.needsUpdate = tc.needsUpdate = true;
  if (sim.mouldChanged) { drawFoam(foam, sim); if (foam2) { const { turn: t, spot: w, middle: o } = sim.cuff, at = j => w[j] - t[j * 3] * o[0] - t[j * 3 + 1] * o[1] - t[j * 3 + 2] * o[2]; drawFoam(foam2, sim.cuff); foam2.matrix.set(t[0], t[1], t[2], at(0), t[3], t[4], t[5], at(1), t[6], t[7], t[8], at(2), 0, 0, 0, 1); foam2.matrixWorldNeedsUpdate = true; } sim.mouldChanged = false; }
}
let poreMap = null;
function pores() { // the open cells of sofa foam, as a picture that repeats every 40 mm
  if (poreMap) return poreMap; const c = document.createElement('canvas'), n = c.width = c.height = 512, x = c.getContext('2d'); let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  x.fillStyle = '#fff'; x.fillRect(0, 0, n, n);
  for (let i = 0; i < 2600; i++) { const px = rnd() * n, py = rnd() * n, a = 1.5 + rnd() ** 3 * 7, b = a * (.6 + rnd() * .4), t = rnd() * 3; x.fillStyle = `rgba(105,75,25,${.12 + rnd() * .3})`; for (const dx of [-n, 0, n]) for (const dy of [-n, 0, n]) { if (px + dx < -9 || px + dx > n + 9 || py + dy < -9 || py + dy > n + 9) continue; x.beginPath(); x.ellipse(px + dx, py + dy, a, b, t, 0, 7); x.fill(); } }
  poreMap = new THREE.CanvasTexture(c); poreMap.wrapS = poreMap.wrapT = THREE.RepeatWrapping; poreMap.anisotropy = 8; return poreMap;
}
const RIM = 8, CELL = 40;
function foamShape(mould) { // the triangles and where the pores go: the same for as long as the mould is
  const { mesh, tris: T, ring: r, half } = mould, n = mesh.v.length, I = [], uv = [], at0 = n * 2, g = new THREE.BufferGeometry();
  for (let k = 0; k < 2; k++) for (const q of mesh.v) uv.push(q[0] / CELL + k * .37, q[1] / CELL);
  for (let t = 0; t < T.length; t += 3) I.push(T[t], T[t + 1], T[t + 2], T[t] + n, T[t + 2] + n, T[t + 1] + n);
  let along = 0; for (let i = 0; i <= r; i++) { for (let k = 0; k <= RIM; k++) uv.push(along / CELL, k / RIM * Math.PI * half / CELL); const a = mesh.v[i % r], b = mesh.v[(i + 1) % r]; along += hyp(b[0] - a[0], b[1] - a[1]); }
  for (let i = 0; i < r; i++) for (let k = 0; k < RIM; k++) { const a = at0 + i * (RIM + 1) + k, b = a + RIM + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(uv.length / 2 * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(uv.length / 2 * 3), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(I); g.userData.of = mould; return g;
}
function drawFoam(foam, { mould, soft }) { // both faces of the foam and its rounded edge, squashed and bent as the leather has it; drawn a touch thin so it doesn't show through
  if (foam.geometry.userData.of !== mould) { foam.geometry.dispose(); foam.geometry = foamShape(mould); }
  const { pos: Z, tris: T, ring: r, half } = mould, { move, faces: [front, back, rim] } = soft, h = half - 1.8, n = Z.length / 3, X = Z.map((v, i) => v + move[i]), N = new Float32Array(n * 3), pa = foam.geometry.attributes.position, na = foam.geometry.attributes.normal, P = pa.array, M = na.array;
  for (let t = 0; t < T.length; t += 3) { const a = T[t] * 3, b = T[t + 1] * 3, c = T[t + 2] * 3, ux = X[b] - X[a], uy = X[b + 1] - X[a + 1], uz = X[b + 2] - X[a + 2], vx = X[c] - X[a], vy = X[c + 1] - X[a + 1], vz = X[c + 2] - X[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const i of [a, b, c]) { N[i] += x; N[i + 1] += y; N[i + 2] += z; } }
  for (let i = 0; i < n * 3; i += 3) { const l = hyp(N[i], N[i + 1], N[i + 2]) || 1; for (let j = 0; j < 3; j++) { N[i + j] /= l; P[i + j] = X[i + j] + N[i + j] * (h - front[i / 3]); P[n * 3 + i + j] = X[i + j] - N[i + j] * (h - back[i / 3]); } }
  let o = n * 6;
  for (let q = 0; q <= r; q++) { const i = q % r, a = (i + 1) % r * 3, b = (i + r - 1) % r * 3, c = i * 3, dx = X[a] - X[b], dy = X[a + 1] - X[b + 1], dz = X[a + 2] - X[b + 2]; let x = dy * N[c + 2] - dz * N[c + 1], y = dz * N[c] - dx * N[c + 2], z = dx * N[c + 1] - dy * N[c]; const l = hyp(x, y, z) || 1; x /= l; y /= l; z /= l;
    for (let k = 0; k <= RIM; k++) { const t = Math.PI * k / RIM, s = Math.sin(t), e = Math.cos(t), d = h - rim[i] * s * s - (e > 0 ? front[i] : back[i]) * e * e; P[o++] = X[c] + d * (s * x + e * N[c]); P[o++] = X[c + 1] + d * (s * y + e * N[c + 1]); P[o++] = X[c + 2] + d * (s * z + e * N[c + 2]); } }
  foam.geometry.computeVertexNormals(); for (let k = 0; k <= RIM; k++) { const a = (n * 2 + k) * 3, b = (n * 2 + r * (RIM + 1) + k) * 3; for (let j = 0; j < 3; j++) M[a + j] = M[b + j] = M[a + j] + M[b + j]; } // no line where the rim starts and ends
  pa.needsUpdate = na.needsUpdate = true;
}
let lookNow = 'palm', redraw = true;
function look(v) { redraw = true; lookNow = v; press('look', v); const m = S.hand === 'right' ? -1 : 1, c = [55 * m, 35, 20], d = Math.max(1, .95 / cam.aspect) * 640, dir = { palm: [-.35 * m, .28, 1], back: [-.25 * m, .25, -1], thumb: [-1 * m, .2, .35], top: [-.2 * m, 1, .45] }[v], l = hyp(...dir); orbit.target.set(...c); cam.position.set(...c.map((x, i) => x + dir[i] / l * d)); orbit.update(); }
function frame() {
  requestAnimationFrame(frame); clock += 1 / 60;
  if (sim && running && !document.hidden) {
    sim.step(); update3D(); const since = clock - changedAt;
    if (!stale) say(since < SEWN ? 'Sewing…' : 'Settling…');
    if (since > SEWN && !sim.bending && !told) { told = true; const bad = sim.tooBig(); if (bad.length) { const s = mine().seams[bad[0].id]; toast(`The mould is too big for this leather. ${pieceName(s.a.piece)} and ${pieceName(s.b.piece)} can't close.`); } }
    if (told && !held() && (sim.moving < 5 || since > 9)) running = false;
    if (!running || sim.frame % 6 === 0) drawFolds();
  }
  if (!running && sim) say(stale ? 'Changed. Press Recreate when you\'re done.' : 'Drag to turn. Shift-drag to pull the leather or foam.');
  if (orbit.update() || redraw || running) { redraw = false; R.render(scene, cam); }
}
// Shift-drag pulls on the leather, or on the foam where it shows
let grabOff = [0, 0, 0]; const bodyOf = m => m === foam ? sim : m && m === foam2 ? sim.cuff : null, held = () => sim && (sim.grab || sim.soft.pull || sim.cuff?.soft.pull), letGo = () => { if (!sim) return; sim.grab = sim.soft.pull = null; if (sim.cuff) sim.cuff.soft.pull = null; };
const ray = new THREE.Raycaster(), plane = new THREE.Plane(), hit = new THREE.Vector3(), mouse = new THREE.Vector2();
const aim = e => { const b = R.domElement.getBoundingClientRect(); mouse.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2); ray.setFromCamera(mouse, cam); };
R.domElement.addEventListener('pointerdown', e => { if (!e.shiftKey || !sim || stale) return; aim(e); for (const m of skins) { m.geometry.computeBoundingSphere(); } const foams = [foam, foam2].filter(Boolean); for (const f of foams) f.geometry.computeBoundingSphere(); const h = ray.intersectObjects([...skins, ...foams].filter(m => m.visible))[0]; if (!h) return; e.stopImmediatePropagation(); R.domElement.setPointerCapture(e.pointerId); plane.setFromNormalAndCoplanarPoint(cam.getWorldDirection(new THREE.Vector3()), h.point); const p = glove.worldToLocal(h.point.clone()); 
  const body = bodyOf(h.object); if (body) { const { pos: Z } = body.mould, U = body.soft.move, c = h.object.worldToLocal(h.point.clone()).toArray(), now = i => [0, 1, 2].map(j => Z[i * 3 + j] + U[i * 3 + j]); let i = 0, d = Infinity; for (let k = 0; k < Z.length / 3; k++) { const e = hyp(...now(k).map((v, j) => v - c[j])); if (e < d) { d = e; i = k; } } grabOff = now(i).map((v, j) => v - c[j]); body.soft.pull = { i, to: now(i) }; } else { let i = h.face.a; if (h.object.userData.fold) { let d = Infinity; for (let k = 0; k < sim.count; k++) { const e = hyp(sim.pos[k * 3] - p.x, sim.pos[k * 3 + 1] - p.y, sim.pos[k * 3 + 2] - p.z); if (e < d) { d = e; i = k; } } } sim.grab = { i, to: p.toArray() }; }
  wake(); told = true; }, true);
R.domElement.addEventListener('pointermove', e => { if (!held()) return; aim(e); if (!ray.ray.intersectPlane(plane, hit)) return; const to = m => m.worldToLocal(hit.clone()).toArray(); if (sim.grab) sim.grab.to = to(glove); else for (const m of [foam, foam2]) { const s = bodyOf(m)?.soft; if (s?.pull) s.pull.to = to(m).map((v, j) => v + grabOff[j]); } });
for (const t of ['pointerup', 'pointercancel']) R.domElement.addEventListener(t, () => { if (held()) { letGo(); changedAt = clock - 6; } });

// ------------------------------------------------------------------ flat pattern
const board = $('flat'), ctx = board.getContext('2d'), view = { x: 0, y: 0, z: 1 }; let slots = {}, hover = null, drag = null;
const ink = document.createElement('span'); document.body.append(ink); ink.hidden = true;
const colour = n => { ink.style.color = `var(${n})`; ink.hidden = false; const c = getComputedStyle(ink).color; ink.hidden = true; return c; };
function arrangeBoard() { // every piece upright and facing the way its file does, all thumb sides the same: palm and Thumb, then the Chone, then its thumb and the Cuff
  slots = {}; const upright = k => { const { f } = G.lay[k], g = p => { const q = f(p); return [-q[0], q[1]]; }, B = [Infinity, Infinity, -Infinity, -Infinity]; for (const p of G.own[k].pts) { const q = g(p); B[0] = Math.min(B[0], q[0]); B[1] = Math.min(B[1], q[1]); B[2] = Math.max(B[2], q[0]); B[3] = Math.max(B[3], q[1]); } return { g, B }; };
  const ks = Object.keys(G.pieces), cols = [[ks[3], ks[4]], [ks[0]], [ks[1], ks[2]]]; let x = 0;
  for (const c of cols) { let y = 0, w = 0; for (const k of c) { const { g, B } = upright(k), ox = x - B[0], oy = y - B[3]; const o = g([0, 0]), a = g([1, 0]), b = g([0, 1]), m = [a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1]], t = [o[0] + ox, o[1] + oy]; slots[k] = { to: p => [m[0] * p[0] + m[2] * p[1] + t[0], m[1] * p[0] + m[3] * p[1] + t[1]], from: q => { const u = q[0] - t[0], v = q[1] - t[1], d = m[0] * m[3] - m[1] * m[2]; return [(m[3] * u - m[2] * v) / d, (m[0] * v - m[1] * u) / d]; }, mid: [x + (B[2] - B[0]) / 2, y - (B[3] - B[1]) / 2] }; y -= B[3] - B[1] + 45; w = Math.max(w, B[2] - B[0]); } x += w + 45; }
}
const flipX = () => (S.hand === 'right') === (tab === 'sew') ? -1 : 1; // the left hand's thumb side is on the right, as in its files. The Sewing tab's pieces are turned already
const toS = q => [board.clientWidth / 2 + (q[0] - view.x) * view.z * flipX(), board.clientHeight / 2 - (q[1] - view.y) * view.z], fromS = (x, y) => [(x - board.clientWidth / 2) / view.z * flipX() + view.x, (board.clientHeight / 2 - y) / view.z + view.y];
function fitBoard() { if (!G || !board.clientWidth) return; const B = [Infinity, Infinity, -Infinity, -Infinity], add = q => { B[0] = Math.min(B[0], q[0]); B[1] = Math.min(B[1], q[1]); B[2] = Math.max(B[2], q[0]); B[3] = Math.max(B[3], q[1]); }; if (tab === 'mould') { G.outline.forEach(q => add(G.turn.to(q))); if (cuffFoam().on) G.cuffMould.pts.forEach(q => add(cuffSpot(q))); } else if (tab === 'edit') { const m = mapOf(item); pen.outlinePts(pathOf(item), 4).forEach(q => add(m.to(q))); } else for (const k in slots) G.pieces[k].pts.forEach(p => add(slots[k].to(p)));
  view.x = (B[0] + B[2]) / 2; view.y = (B[1] + B[3]) / 2; view.z = Math.min((board.clientWidth - 70) / (B[2] - B[0]), (board.clientHeight - 130) / (B[3] - B[1])); drawBoard(); }
const line = (pts, close) => { ctx.beginPath(); pts.forEach((p, i) => { const [x, y] = toS(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); if (close) ctx.closePath(); }, dot = (p, r, fill, edge) => { const [x, y] = toS(p); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = fill; ctx.fill(); if (edge) { ctx.strokeStyle = edge; ctx.lineWidth = 2; ctx.stroke(); } };
const stretch = (P, a, b) => { const o = [], n = Math.max(2, Math.ceil((b - a) / 2)); for (let i = 0; i <= n; i++) o.push(at(P, a + (b - a) * i / n)); return o; };
function foamBehind(not) { ctx.lineWidth = 1.2; ctx.setLineDash([5, 5]); ctx.strokeStyle = GOLD; for (const k of ['mould', 'cuff-mould']) if (k !== not) { line(k === 'mould' ? G.outline.map(G.turn.to) : G.cuffMould.pts.map(cuffSpot), true); ctx.stroke(); } ctx.setLineDash([]); }
function leatherBehind(c, not) { ctx.lineWidth = 1.2; ctx.setLineDash([5, 5]); ctx.strokeStyle = c; for (const k in G.pieces) if (k !== not) { line(G.pieces[k].pts.map(G.lay[k].f), true); ctx.stroke(); } ctx.setLineDash([]); } // every piece where it lies on the mould
function drawBoard() {
  const d = Math.min(2, devicePixelRatio), w = board.clientWidth, h = board.clientHeight; if (!G || !w) return; if (board.width !== Math.round(w * d) || board.height !== Math.round(h * d)) { board.width = Math.round(w * d); board.height = Math.round(h * d); }
  ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, w, h); ctx.lineJoin = ctx.lineCap = 'round'; const cInk = colour('--ink'), cSoft = colour('--soft'), cRed = colour('--red'), cPanel = colour('--panel');
  if (tab === 'mould') {
    leatherBehind(cSoft);
    line(G.outline.map(G.turn.to), true); ctx.fillStyle = '#d8b04a55'; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = GOLD; ctx.stroke(); if (cuffFoam().on) { line(G.cuffMould.pts.map(cuffSpot), true); ctx.fillStyle = '#d8b04a55'; ctx.fill(); ctx.stroke(); }
    mine().mould.bends.forEach((b, i) => { const e = [b.a, b.b].map(bendMM), on = i === chosenBend; line(e); ctx.lineWidth = on ? 3 : 2; ctx.strokeStyle = on ? cRed : cInk; ctx.stroke(); e.forEach(p => dot(p, on ? 7 : 5, on ? cRed : cInk, cPanel)); });
    for (const f of foamsOn()) { const { end, edge } = turnGrip(f); line([edge, end]); ctx.lineWidth = 1.5; ctx.strokeStyle = GOLD; ctx.stroke(); dot(end, 7, cPanel, GOLD); }
    return;
  }
  if (tab === 'edit') { drawEdit(cInk, cSoft, cRed, cPanel); return; }
  ctx.font = '600 15px Barlow, sans-serif'; ctx.textAlign = 'center';
  for (const k in slots) { fillLeather(k, G.pieces[k], slots[k].to, .3); ctx.strokeStyle = cSoft; ctx.lineWidth = 1.5; ctx.stroke(); const [x, y] = toS(slots[k].mid); ctx.fillStyle = cInk; ctx.fillText(pieceName(k), x, y + (k === Object.keys(G.pieces)[3] ? 70 : 0)); }
  mine().seams.forEach((s, i) => { const on = i === chosen; for (const e of [s.a, s.b]) { const P = G.pieces[e.piece], [a, b] = spanOf(P, e); line(stretch(P, a, b).map(slots[e.piece].to)); ctx.strokeStyle = THREAD[i % THREAD.length]; ctx.lineWidth = on ? 7 : 3.5; ctx.setLineDash(drawnIn(s) ? [2, 8] : []); ctx.stroke(); ctx.setLineDash([]); }
    if (on) { const m = [s.a, s.b].map(e => { const P = G.pieces[e.piece], [a, b] = spanOf(P, e); return slots[e.piece].to(at(P, (a + b) / 2)); }); line(m); ctx.lineWidth = 1.5; ctx.setLineDash([4, 6]); ctx.stroke(); ctx.setLineDash([]); for (const e of [s.a, s.b]) for (const w of ['from', 'to']) { const P = G.pieces[e.piece]; dot(slots[e.piece].to(at(P, endU(P, e[w]))), 7, cPanel, THREAD[i % THREAD.length]); } } });
  for (const e of [...picked, ...(hover?.edge ? [hover.edge] : [])]) { const P = G.pieces[e.piece], [a, b] = spanOf(P, e); line(stretch(P, a, b).map(slots[e.piece].to)); ctx.strokeStyle = cRed; ctx.lineWidth = picked.includes(e) ? 7 : 5; ctx.globalAlpha = picked.includes(e) ? 1 : .55; ctx.stroke(); ctx.globalAlpha = 1; }
  if (start) dot(slots[start.piece].to(at(G.pieces[start.piece], endU(G.pieces[start.piece], start.end))), 7, cRed, cPanel); if (hover?.spot) dot(slots[hover.spot.piece].to(at(G.pieces[hover.spot.piece], endU(G.pieces[hover.spot.piece], hover.spot.end))), 6, cPanel, cRed);
}
function fillLeather(k, P, to, strength) { // in its own colours; leaves the outline as the current path
  const c = coloursOf(k), whole = () => line(P.pts.map(to), true); ctx.save(); whole(); ctx.clip(); ctx.globalAlpha = strength; dye.paint(ctx, P, c, LEATHER[k], q => toS(to(q))); ctx.restore();
  ctx.lineWidth = 1; ctx.strokeStyle = '#0006'; for (const l of c.lines) { line(dye.linePts(dye.placed(P, l)).map(to)); ctx.stroke(); } whole();
}
// ---- Edit pattern: one outline at a time, on the same board
function mapOf(k) { // the outline's own mm <-> the board, where every piece lies in its place on the glove, as in the Mould tab
  if (k !== 'mould') { const f = k === 'cuff-mould' ? cuffSpot : G.lay[k].f, t = f([0, 0]), a = f([1, 0]), b = f([0, 1]), m = [a[0] - t[0], a[1] - t[1], b[0] - t[0], b[1] - t[1]], d = m[0] * m[3] - m[1] * m[2]; return { to: f, from: q => { const u = q[0] - t[0], v = q[1] - t[1]; return [(m[3] * u - m[2] * v) / d, (m[0] * v - m[1] * u) / d]; } }; }
  const m = mine().mould, o = G.base.pivot, d = G.base.move, w = m.width / 100, l = m.length / 100;
  return { to: q => G.turn.to([o[0] + (q[0] + d[0] - o[0]) * w, o[1] + (q[1] + d[1] - o[1]) * l]), from: p => { const q = G.turn.from(p); return [(q[0] - o[0]) / w + o[0] - d[0], (q[1] - o[1]) / l + o[1] - d[1]]; } };
}
function drawEdit(cInk, cSoft, cRed, cPanel) {
  const m = mapOf(item), path = pathOf(item), edge = isFoam(item) ? GOLD : cInk; foamBehind(item); leatherBehind(cSoft, item);
  if (isFoam(item)) { line(pen.outlinePts(path).map(m.to), true); ctx.fillStyle = '#d8b04a55'; ctx.fill(); } else { fillLeather(item, G.pieces[item], m.to, tool === 'colour' ? 1 : .3); line(pen.outlinePts(path).map(m.to), true); }
  ctx.lineWidth = 2; ctx.strokeStyle = edge; ctx.stroke();
  if (tool === 'colour') { drawColours(m, cInk, cRed, cPanel); return; }
  if ($('showOwn').checked && sameDXF(item)) { line(pen.outlinePts(pen.freshPath(baseOf(item))).map(m.to), true); ctx.setLineDash([5, 5]); ctx.lineWidth = 1.3; ctx.strokeStyle = isFoam(item) ? edge : cRed; ctx.stroke(); ctx.setLineDash([]); }
  if (drawn.length) { drawPen(m, cRed, cPanel); return; }
  if (point >= 0 && point < path.segs.length && path.on) pen.handles(path, point).forEach((h, i) => { const p = m.to(drag?.kind === 'handle' && drag.which === i && drag.at ? drag.at : h.pt); line([m.to(h.a), p]); ctx.lineWidth = 1.5; ctx.strokeStyle = cRed; ctx.stroke(); dot(p, 5, cPanel, cRed); });
  if (path.on) path.segs.forEach((s, i) => { const on = i === point, p = m.to(pen.pointAt(path, i)); if (s.corner) { const [x, y] = toS(p), r = on ? 7 : 5.5; ctx.beginPath(); ctx.rect(x - r, y - r, 2 * r, 2 * r); ctx.fillStyle = on ? cRed : cPanel; ctx.fill(); ctx.strokeStyle = on ? cPanel : cRed; ctx.lineWidth = 2; ctx.stroke(); } else dot(p, on ? 8 : 6, on ? cRed : cPanel, on ? cPanel : cRed); });
  if (hover?.add) dot(m.to(hover.add), 5, cRed); if (drawing()) drawPen(m, cRed, cPanel);
}
function editHit(x, y) {
  const m = mapOf(item), path = pathOf(item);
  if (path.on) { if (point >= 0) { const i = pen.handles(path, point).findIndex(h => close(m.to(h.pt), x, y, 9)); if (i >= 0) return { kind: 'handle', which: i }; } const k = path.segs.findIndex((_, i) => close(m.to(pen.pointAt(path, i)), x, y, 10)); if (k >= 0) return { kind: 'point', k }; }
  const l = lineHit(x, y); return l && { kind: 'line', l };
}
function lineHit(x, y) { // the spot on the outline under the pointer
  const m = mapOf(item), path = pathOf(item), l = pen.nearest(path.segs, m.from(fromS(x, y))); if (!close(m.to(l.pt), x, y, 9)) return null;
  if (l.d >= 0) for (const f of baseOf(item).corners) path.segs.forEach((s, si) => s.bz.forEach((b, bi) => { if (Math.abs(b.f[0] - f) < 1e-9 && close(m.to(b.p[0]), x, y, 9)) Object.assign(l, { s: si, b: bi, t: 0, pt: b.p[0] }); })); // a click by a corner lands on it
  return l;
}
// ---- the pen: a new line drawn from edge to edge
let tool = 'draw', drawn = []; // drawn: [{ q, h, end }], what's been clicked so far
const colouring = () => tab === 'edit' && tool === 'colour', drawing = () => tab === 'edit' && tool !== 'points', dropDrawn = () => { drawn = []; hover = null; };
function onEdge(x, y) { if (colouring()) return lineHit(x, y)?.pt || null; const h = editHit(x, y); return !h || h.kind === 'handle' ? null : h.kind === 'point' ? pen.pointAt(pathOf(item), h.k) : h.l.pt; }
function penDown(x, y, free) { // free: Option held, to put a point by the edge without finishing there
  point = -1; const m = mapOf(item), e = free && drawn.length ? null : onEdge(x, y); if (!drawn.length && !e) return false;
  const end = !!e && drawn.length > 0 && hyp(e[0] - drawn[0].q[0], e[1] - drawn[0].q[1]) > 3; drawn.push({ q: e || m.from(fromS(x, y)), h: null, edge: !!e, end }); hover = null; return true;
}
function penGrab(x, y) { // a handle of the line being drawn, or one of its points to pull a new handle out of
  const m = mapOf(item); for (const a of [...drawn].reverse()) { if (a.h) for (const k of [1, -1]) if (close(m.to([a.q[0] + k * a.h[0], a.q[1] + k * a.h[1]]), x, y, 9)) return { a, k }; if (close(m.to(a.q), x, y, 9)) return { a, k: 1 }; } return null;
}
function penPull(x, y) { const { a, k } = drag.pull || { a: drawn.at(-1), k: 1 }, q = mapOf(item).from(fromS(x, y)), h = [k * (q[0] - a.q[0]), k * (q[1] - a.q[1])]; a.h = a.edge && !colouring() ? pen.alongEdge(pathOf(item), a.q, h) : h; }
function penUp() {
  if (!drawn.at(-1)?.end) { editPanel(); drawBoard(); return; }
  if (colouring()) { addColour(); return; }
  const p = pen.redraw(pathOf(item), baseOf(item), drawn), at = drawn[Math.floor(drawn.length / 2)].q; dropDrawn(); if (!p) { panel(); drawBoard(); return; } remember(); setPath(item, p);
  point = p.segs.reduce((b, _, k) => hyp(...pen.pointAt(p, k).map((v, i) => v - at[i])) < hyp(...pen.pointAt(p, b).map((v, i) => v - at[i])) ? k : b, 0); editDone(); // its handles are there straight away
}
function drawPen(m, cRed, cPanel) {
  const last = drawn.at(-1), all = !drawn.length ? [] : hover?.aim && !last.end ? [...drawn, { q: hover.end || hover.aim, h: null, end: !!hover.end }] : drawn;
  if (all.length > 1 && all.at(-1).end && !colouring()) { const p = pen.redraw(pathOf(item), baseOf(item), all); if (p) { line(pen.outlinePts(p, 2).map(m.to), true); ctx.fillStyle = '#7fd08a40'; ctx.fill(); } } // what you'd get
  if (all.length > 1) { const pts = pen.drawnCurves(all).flatMap(c => Array.from({ length: 25 }, (_, i) => { const t = i / 24, u = 1 - t; return [0, 1].map(j => u * u * u * c[0][j] + 3 * u * u * t * c[1][j] + 3 * u * t * t * c[2][j] + t * t * t * c[3][j]); })); line(pts.map(m.to)); ctx.lineWidth = 2.5; ctx.strokeStyle = cRed; ctx.stroke(); }
  for (const a of drawn) if (a.h) { const e = [1, -1].map(k => m.to([a.q[0] + k * a.h[0], a.q[1] + k * a.h[1]])); line(e); ctx.lineWidth = 1.5; ctx.strokeStyle = cRed; ctx.stroke(); for (const p of e) dot(p, 4.5, cPanel, cRed); }
  for (const a of drawn) dot(m.to(a.q), 6, cRed, cPanel); if (hover?.end) dot(m.to(hover.end), 7, cPanel, cRed);
}
// ---- Draw color: the same pen, but its lines only split the leather into areas of different colours
let chosenLine = -1; const linesOn = () => coloursOf(item).lines, ends = a => a.h ? [1, -1].map(k => [a.q[0] + k * a.h[0], a.q[1] + k * a.h[1]]) : [];
function addColour() {
  const c = coloursOf(item), used = dye.split(G.pieces[item], c.lines).areas.map(a => dye.colourOf(c, a.key, LEATHER[item])), n = dye.addLine(G.pieces[item], c, dye.makeLine(G.pieces[item], drawn), FRESH.find(f => !used.includes(f)) || FRESH[0], LEATHER[item]); dropDrawn();
  if (n) { remember(); chosenLine = n.lines.length - 1; recolour(item, n); } else toast('That line doesn\'t split the leather. Draw it across, from one edge to another.'); panel(); drawBoard();
}
function removeColour() { if (!linesOn()[chosenLine]) return; remember(); recolour(item, dye.dropLine(G.pieces[item], coloursOf(item), chosenLine, LEATHER[item])); chosenLine = -1; panel(); drawBoard(); }
function setColour(key, v) { remember('colour' + item + key); const c = clone(coloursOf(item)); c.areas[key] = v; recolour(item, c); drawBoard(); }
function colourHit(x, y) { // a point or handle of the chosen line, or any line
  const m = mapOf(item), P = G.pieces[item], l = linesOn()[chosenLine];
  if (l) { const A = dye.placed(P, l); for (const [i, a] of A.entries()) { const w = ends(a).findIndex(p => close(m.to(p), x, y, 9)); if (w >= 0) return { i, k: w ? -1 : 1 }; } const i = A.findIndex(a => close(m.to(a.q), x, y, 10)); if (i >= 0) return { i, k: 0 }; }
  const q = [x, y], on = linesOn().findIndex(l => { const s = dye.linePts(dye.placed(P, l)).map(p => toS(m.to(p))); return s.some((b, i) => { if (!i) return false; const a = s[i - 1], d = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2 || 1))); return hyp(a[0] + t * d[0] - x, a[1] + t * d[1] - y) < 7; }); }); return on < 0 ? null : { line: on };
}
function pullColour(x, y) { // the ends slide along the outline; the points and handles between them go anywhere
  const P = G.pieces[item], c = clone(coloursOf(item)), l = c.lines[chosenLine], { i, k } = drag.hit, last = l.a.length - 1, q = mapOf(item).from(fromS(x, y)); l.a = clone(dye.placed(P, l)); const a = l.a[i];
  if (k) a.h = [k * (q[0] - a.q[0]), k * (q[1] - a.q[1])]; else if (i && i < last) a.q = q; else { const u = nearestU(P, q).u, p = at(P, u), o = l.a[i ? 0 : last].q; if (hyp(p[0] - o[0], p[1] - o[1]) < 3) return; a.q = p; l[i ? 'to' : 'from'] = fracAt(P, u); }
  colours()[item] = c; if (performance.now() - lastDrawn > 60) { dyeSkin(item); lastDrawn = performance.now(); }
}
function drawColours(m, cInk, cRed, cPanel) {
  const P = G.pieces[item], c = coloursOf(item), { areas } = dye.split(P, c.lines);
  if (areas.length > 1) { ctx.font = '600 13px Barlow, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; areas.forEach((a, i) => { dot(m.to(a.mid), 10, cPanel, cInk); ctx.fillStyle = cInk; ctx.fillText(i + 1, ...toS(m.to(a.mid))); }); ctx.textBaseline = 'alphabetic'; } // numbered as in the panel
  const l = drawn.length ? null : c.lines[chosenLine]; if (l) { const A = dye.placed(P, l); line(dye.linePts(A).map(m.to)); ctx.lineWidth = 2.5; ctx.strokeStyle = cRed; ctx.stroke(); for (const a of A) if (a.h) { const e = ends(a).map(m.to); line(e); ctx.lineWidth = 1.5; ctx.stroke(); for (const p of e) dot(p, 4.5, cPanel, cRed); } for (const a of A) dot(m.to(a.q), 6, cRed, cPanel); }
  drawPen(m, cRed, cPanel);
}
function colourPanel() {
  const box = $('colours'), leather = !isFoam(item); box.hidden = !leather; $('tool').querySelector('[data-v=colour]').hidden = !leather; $('outlineTools').hidden = tool === 'colour'; $('colourTools').hidden = tool !== 'colour'; if (!leather) return;
  const c = coloursOf(item), { areas } = dye.split(G.pieces[item], c.lines), id = [S.size, item, ...areas.map(a => a.key)].join(); // the same buttons are kept while one of them has its colour picker open
  if (box.dataset.id !== id) { box.dataset.id = id; box.replaceChildren(...areas.map((a, i) => { const l = document.createElement('label'), n = document.createElement('input'), t = document.createElement('span'); n.type = 'color'; n.dataset.key = a.key; n.setAttribute('list', 'leathers'); n.oninput = () => setColour(a.key, n.value); t.textContent = areas.length > 1 ? `Color ${i + 1}` : `${pieceName(item)} color`; l.append(n, t); return l; })); }
  for (const n of box.querySelectorAll('input')) { const v = dye.colourOf(c, n.dataset.key, LEATHER[item]); if (n.value !== v) n.value = v; }
  $('delLine').disabled = !c.lines[chosenLine]; $('resetColours').disabled = !mine().colours?.[item];
}
function pickArea(x, y) { const q = mapOf(item).from(fromS(x, y)), P = G.pieces[item]; if (!inside(P, q)) return; const key = dye.keyAt(dye.split(P, linesOn()).sides, q), n = [...$('colours').querySelectorAll('input')].find(n => n.dataset.key === key); n?.focus(); try { n?.showPicker(); } catch { n?.click(); } }
let lastDrawn = 0;
function editMove(q, apart) { // the outline follows the pointer; the leather's lengths follow a few times a second
  drag.at = q; const path = drag.move(q, apart); if (item === 'mould' || performance.now() - lastDrawn > 150) { setPath(item, path); lastDrawn = performance.now(); editPanel(); } else edits()[item].path = path;
}
function editDone() { // after a change: check it, measure it, sew again
  setPath(item, pathOf(item)); const pts = pen.outlinePts(pathOf(item), 2); save(); panel(); drawBoard();
  changed(); if (pen.crosses(pts)) { toast('This outline crosses itself, so it can\'t be used. Undo, or move the point back.'); }
}
function dropPoint() { if (point < 0) return; remember(); const path = pen.clonePath(pathOf(item)); pen.removePoint(path, point, baseOf(item)); point = -1; if (path.on || path.segs.some(s => s.moved)) setPath(item, path); else { delete edits()[item]; if (item === 'mould') refreshMouldBase(); else putPiece(item, ownOf(item)); } save(); panel(); drawBoard(); changed(); }
function flipCorner() { const path = pen.clonePath(pathOf(item)), s = path.segs[point]; if (point < 0 || !s) return; remember(); s.corner = !s.corner; setPath(item, path); save(); panel(); drawBoard(); }
// The end nearest to u: a corner or another seam's end if it's close, otherwise just there.
function snapEnd(piece, u, skip) { const P = G.pieces[piece], near = 10 / view.z, off = v => Math.abs(((v - u) % P.L + 1.5 * P.L) % P.L - P.L / 2); let best = { f: fracAt(P, u) }, d = near; P.corners.forEach((c, i) => { if (off(c) < d) { d = off(c); best = { c: i }; } }); mine().seams.forEach(s => { for (const e of [s.a, s.b]) if (e.piece === piece) for (const w of ['from', 'to']) if (e[w] !== skip && off(endU(P, e[w])) < d - .5) { d = off(endU(P, e[w])); best = clone(e[w]); } }); return best; }
function nearPiece(x, y, reach = 14) { let best = null; const q = fromS(x, y); for (const k in slots) { const r = nearestU(G.pieces[k], slots[k].from(q)); if (r.d * view.z < reach && (!best || r.d < best.d)) best = { piece: k, ...r }; } return best; }
function edgeAt(n) { const P = G.pieces[n.piece], c = P.corners; if (c.length < 2) return { piece: n.piece, from: { f: 0 }, to: { f: 0 } }; let i = c.findIndex(v => v > n.u); if (i < 0) i = 0; return { piece: n.piece, from: { c: (i + c.length - 1) % c.length }, to: { c: i } }; }
function between(piece, a, b) { const e = { piece, from: a, to: b }, P = G.pieces[piece], [x, y] = spanOf(P, e); return y - x <= P.L / 2 ? e : { piece, from: b, to: a }; } // the shorter way round
function choosePicked(e) { if (picked.length && picked[0].piece === e.piece) { picked = [e]; } else picked.push(e); hover = null; if (picked.length === 2) { remember(); const [a, b] = picked, s = { a, b, type: 'edge', d: 5, stitch: 'straight' }; mine().seams.push(s); picked = []; chosen = mine().seams.length - 1; seamsChanged(); } else { panel(); drawBoard(); } }
const foamUnder = (x, y) => cuffFoam().on && inside(G.cuffMould, mapOf('cuff-mould').from(fromS(x, y))) ? cuffFoam() : inside(G.mouldPiece, G.turn.from(fromS(x, y))) ? mine().mould : null; // the foam a press would move
// Mould 1's round handle for turning it, past the fingertips. The Cuff Mould is glued to it, so it turns along.
const foamsOn = () => [mine().mould];
function turnGrip(f) {
  const b = G.bendBox, mid = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], [x, y] = G.outline.reduce((t, q) => q[1] > t[1] ? q : t), { to } = turner(b, turnOf(f));
  return { mid, edge: to([x, y]), end: to([x, y + 26 / view.z]) };
}
const gripUnder = (x, y) => foamsOn().find(f => close(turnGrip(f).end, x, y)), angleFrom = (f, q) => { const { mid } = turnGrip(f); return Math.atan2(q[1] - mid[1], q[0] - mid[0]) * 180 / Math.PI; };
const mouseAt = e => { const b = board.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; }, close = (p, x, y, r = 12) => { const [a, b] = toS(p); return hyp(a - x, b - y) < r; };
board.addEventListener('pointerdown', e => { if (!G) return; const [x, y] = mouseAt(e); board.setPointerCapture(e.pointerId); drag = { x, y, vx: view.x, vy: view.y, moved: false, kind: 'pan' };
  if (colouring() && !drawn.length) { const h = colourHit(x, y); if (h?.line != null) { chosenLine = h.line; drag.kind = 'none'; panel(); drawBoard(); return; } if (h) { drag.kind = 'colour'; drag.hit = !h.k && e.altKey ? { ...h, k: 1 } : h; return; } }
  if (drawing()) { const g = drawn.length ? penGrab(x, y) : null, h = drawn.length || colouring() ? null : editHit(x, y);
    if (g) { drag.kind = 'pen'; drag.pull = g; return; }
    if (h && h.kind !== 'line') drag.again = h.kind === 'point' && h.k === point; // points and handles move as in Move points; a second click on a point starts a line there
    else { if (penDown(x, y, e.altKey)) { drag.kind = 'pen'; chosenLine = -1; if (colouring()) hideToast(); panel(); drawBoard(); } return; } }
  if (tab === 'edit') { const h = editHit(x, y); if (!h) return; Object.assign(drag, h, { q0: mapOf(item).from(fromS(x, y)), apart: e.altKey || e.metaKey }); if (h.kind === 'point') { point = h.k; hover = null; panel(); drawBoard(); } return; }
  if (tab === 'mould') { const m = mine().mould; for (const [i, b] of m.bends.entries()) for (const w of ['a', 'b']) if (close(bendMM(b[w]), x, y)) { chosenBend = i; drag.kind = 'bend'; drag.end = w; panel(); drawBoard(); return; } const g = gripUnder(x, y); if (g) { drag.kind = 'turn'; drag.foam = g; drag.off = angleFrom(g, fromS(x, y)) - turnOf(g); return; } const f = foamUnder(x, y); if (f) { drag.kind = 'mould'; drag.foam = f; drag.q0 = fromS(x, y); drag.from = shiftOf(f); } return; }
  const s = mine().seams[chosen]; if (s && !picked.length && !start) for (const n of [s.a, s.b]) for (const w of ['from', 'to']) { const P = G.pieces[n.piece]; if (close(slots[n.piece].to(at(P, endU(P, n[w]))), x, y)) { drag.kind = 'end'; drag.edge = n; drag.end = w; return; } } });
board.addEventListener('pointermove', e => { if (!G) return; const [x, y] = mouseAt(e);
  if (drag) { if (!drag.moved && hyp(x - drag.x, y - drag.y) < 4) return; if (drag.kind === 'pen') { drag.moved = true; if (drawn.length) penPull(x, y); drawBoard(); return; } if (drag.kind === 'colour') { if (!drag.moved) remember(); drag.moved = true; pullColour(x, y); drawBoard(); return; } if (drag.kind === 'none') return; if (tab === 'edit' && drag.kind !== 'pan' && !drag.moved) {
      const path = pathOf(item); if (drag.kind === 'line' && !path.on) { drag.kind = 'none'; $('editMsg').textContent = 'Click the outline to add a point first.'; } else { remember(); const p = pen.clonePath(path); drag.from = drag.kind === 'point' ? pen.pointAt(p, drag.k) : drag.kind === 'line' ? drag.l.pt : pen.handles(p, point)[drag.which].pt; drag.move = drag.kind === 'point' ? pen.dragPoint(p, drag.k) : drag.kind === 'line' ? pen.dragLine(p, drag.l) : pen.dragHandle(p, point, drag.which); if (drag.kind === 'line') point = -1; setPath(item, p); hover = null; }
    } else if (!drag.moved && drag.kind !== 'pan') remember(); drag.moved = true; const q = fromS(x, y), m = mine().mould;
    if (drag.kind === 'pan') { view.x = drag.vx - (x - drag.x) / view.z * flipX(); view.y = drag.vy + (y - drag.y) / view.z; }
    else if (drag.kind === 'end') { const r = nearestU(G.pieces[drag.edge.piece], slots[drag.edge.piece].from(q)); drag.edge[drag.end] = snapEnd(drag.edge.piece, r.u, drag.edge[drag.end]); detail(); changed(); }
    else if (drag.kind === 'bend') { m.bends[chosenBend][drag.end] = toFrac(G.bendBox, G.turn.from(q)); }
    else if (drag.kind === 'turn') { const a = ((angleFrom(drag.foam, q) - drag.off + 540) % 360 + 360) % 360 - 180; drag.foam.turn = Math.abs(a) < 1 ? 0 : clampTurn(a); refreshMouldBase(); mouldPanel(); }
    else if (drag.kind === 'mould') { drag.foam.shift = [0, 1].map(j => drag.foam !== mine().mould && j ? drag.from[j] : clampShift(drag.from[j] + q[j] - drag.q0[j])); refreshMouldBase(); mouldPanel(); }
    else if (drag.move) { const p = mapOf(item).from(q); editMove([drag.from[0] + p[0] - drag.q0[0], drag.from[1] + p[1] - drag.q0[1]], drag.apart ||= drag.kind === 'handle' && (e.altKey || e.metaKey)); }
    drawBoard(); return; }
  if (tab === 'mould') { board.style.cursor = mine().mould.bends.some(b => [b.a, b.b].some(p => close(bendMM(p), x, y))) || gripUnder(x, y) ? 'pointer' : foamUnder(x, y) ? 'move' : 'grab'; return; }
  if (colouring() && !drawn.length) { const h = colourHit(x, y); if (h) { board.style.cursor = h.line != null ? 'pointer' : 'move'; hover = null; drawBoard(); return; } }
  if (drawing() && !colouring() && !drawn.length) { const h = editHit(x, y); if (h && h.kind !== 'line') { board.style.cursor = 'move'; hover = null; drawBoard(); return; } }
  if (drawing()) { const q = onEdge(x, y), far = q && (!drawn.length || hyp(q[0] - drawn[0].q[0], q[1] - drawn[0].q[1]) > 3); board.style.cursor = drawn.length || q ? 'crosshair' : 'grab'; hover = { aim: mapOf(item).from(fromS(x, y)), end: far && !(e.altKey && drawn.length) ? q : null }; drawBoard(); return; }
  if (tab === 'edit') { const h = editHit(x, y); board.style.cursor = !h ? 'grab' : h.kind === 'line' ? 'copy' : 'move'; hover = h?.kind === 'line' ? { add: h.l.pt } : null; drawBoard(); return; }
  const n = nearPiece(x, y); board.style.cursor = n ? 'pointer' : 'grab'; hover = !n ? null : pickMode === 'edge' ? { edge: edgeAt(n) } : { spot: { piece: n.piece, end: snapEnd(n.piece, n.u) }, edge: start && start.piece === n.piece ? between(n.piece, start.end, snapEnd(n.piece, n.u)) : null }; drawBoard(); });
board.addEventListener('pointerup', e => { if (!drag) return; const was = drag, [x, y] = mouseAt(e); drag = null; if (was.kind === 'pen') { if (was.pull) drawBoard(); else penUp(); return; } if (was.again && !was.moved && !was.apart) { penDown(x, y, false); panel(); drawBoard(); return; }
  if (was.kind === 'colour') { if (was.moved) { dyeSkin(item); save(); panel(); drawBoard(); } return; }
  if (colouring()) { if (!was.moved && was.kind === 'pan') { chosenLine = -1; panel(); drawBoard(); pickArea(x, y); } return; }
  if (was.moved) { if (was.kind === 'end') seamsChanged(); else if (was.kind === 'bend' || was.kind === 'mould' || was.kind === 'turn') { save(); changed(); } else if (was.move) editDone(); return; }
  if (tab === 'mould') return;
  if (tab === 'edit') { // a click: add a point, or switch a point between smooth and corner with Option or Command
    if (was.kind === 'line') { remember(); const p = pen.clonePath(pathOf(item)); point = pen.addPoint(p, was.l); setPath(item, p); save(); } else if (was.apart && was.kind === 'point') flipCorner(); else if (was.kind === 'pan') point = -1; hover = null; panel(); drawBoard(); return; }
  const n = nearPiece(x, y); if (!n) { return; }
  if (pickMode === 'edge') { choosePicked(edgeAt(n)); return; }
  const end = snapEnd(n.piece, n.u); if (start && start.piece === n.piece) { const s = between(n.piece, start.end, end); start = null; choosePicked(s); } else { start = { piece: n.piece, end }; panel(); drawBoard(); } });
board.addEventListener('pointerleave', () => { hover = null; drawBoard(); });
board.addEventListener('wheel', e => { e.preventDefault(); const [x, y] = mouseAt(e), q = fromS(x, y), k = Math.exp(-e.deltaY * .0015); view.z = Math.max(.15, Math.min(12, view.z * k)); const r = fromS(x, y); view.x += q[0] - r[0]; view.y += q[1] - r[1]; drawBoard(); }, { passive: false });

// ------------------------------------------------------------------ panel
const mm = v => `${v.toFixed(1)} mm`, press = (id, v) => { for (const b of $(id).children) b.setAttribute('aria-pressed', b.dataset.v === v); }, say = t => { if ($('status').textContent !== t) $('status').textContent = t; };
function toast(t) { $('toast').textContent = t; $('toast').hidden = false; } function hideToast() { $('toast').hidden = true; }
const about = (s, m) => drawnIn(s) ? `${s.stitch === 'ruffle' ? 'Ruffled' : 'Gathered'}, ${m.ratio.toFixed(2)} to 1` : m.open ? `Straight, ${m.open.toFixed(1)} mm left over` : 'Straight';
function panel() {
  if (!G) return; drawFolds(); press('size', S.size); press('hand', S.hand); press('pick', pickMode); for (const [t, id] of [['sew', 'tabSew'], ['edit', 'tabEdit'], ['mould', 'tabMould']]) { $(t + 'Pane').hidden = tab !== t; $(id).setAttribute('aria-selected', tab === t); }
  $('help').textContent = tab === 'sew' ? 'Click an edge to sew it. Drag to move around, scroll to zoom.' : tab === 'edit' ? tool === 'colour' ? 'Draw from edge to edge to split the color. Click an area to change its color.' : tool === 'draw' ? 'Draw from edge to edge. Click for straight, drag for a curve.' : 'Click the outline to add a point. Drag points, handles or the line.' : 'Drag a mould to move it, its round handle to turn it, or a bend line by its ends. Dashed lines are the leather.';
  $('step').textContent = start ? 'Now click where this edge ends.' : picked.length ? `${pieceName(picked[0].piece)} chosen. Now ${pickMode === 'edge' ? 'click the edge' : 'click the start of the edge'} it gets sewn to. Esc cancels.` : pickMode === 'edge' ? 'Click an edge on the flat pattern. It selects from corner to corner.' : 'Click where the edge starts, then where it ends.';
  const ul = $('seams'); ul.replaceChildren(...mine().seams.map((s, i) => { const li = document.createElement('li'), b = document.createElement('button'), dotEl = document.createElement('i'), t = document.createElement('span'), l = document.createElement('small'), m = measured(s); dotEl.style.background = THREAD[i % THREAD.length]; t.textContent = `${pieceName(s.a.piece)} to ${pieceName(s.b.piece)}`; l.textContent = m.bad ? 'Too short to sew' : about(s, m); b.append(dotEl, t, document.createElement('span'), l); b.setAttribute('aria-pressed', i === chosen); b.onclick = () => { chosen = i === chosen ? -1 : i; panel(); drawBoard(); }; li.append(b); return li; }));
  detail(); limitsPanel(); editPanel(); mouldPanel();
}
function editPanel() {
  const ks = [...Object.keys(G.pieces), 'mould', 'cuff-mould'], box = $('items'); if (box.children.length !== ks.length || box.dataset.size !== S.size) { box.dataset.size = S.size; box.replaceChildren(...ks.map(k => { const b = document.createElement('button'); b.dataset.v = k; b.onclick = () => { item = k; point = chosenLine = -1; dropDrawn(); panel(); fitBoard(); }; return b; })); }
  for (const b of box.children) { b.textContent = pieceName(b.dataset.v) + (sameDXF(b.dataset.v) ? ' *' : ''); } press('items', item); if (isFoam(item) && tool === 'colour') tool = 'draw'; colourPanel();
  const path = pathOf(item), on = point >= 0 && path.on, now = pieceOf(item), was = item === 'mould' ? makePiece(shapeOutline(placeMould(mine().mould.raw || G.ownMould, G.notch), mine().mould)) : ownOf(item), wh = P => `${(P.box[2] - P.box[0]).toFixed(1)} × ${(P.box[3] - P.box[1]).toFixed(1)} mm`;
  press('tool', tool); $('pointTools').hidden = tool === 'draw' && !on;
  $('editMsg').textContent = tool === 'colour' ? drawn.length ? 'Click for a straight line, or click and drag for a curve. Finish on the outline. Esc cancels, ⌘Z takes back the last point.' : linesOn()[chosenLine] ? 'Drag the line\'s points and handles to change it. ⌥-drag a point to pull a curve out of it.' : 'Click the outline where the color should split, and draw to another spot on the outline. The pattern stays the same.' : tool === 'draw' ? drawn.length ? 'Click for a straight line, or click and drag for a curve. Drag a handle to change the curve. Finish on the outline. Esc cancels, ⌘Z takes back the last point.' : on ? 'Drag the round handles to change the curve, or drag the point. Click another point for its handles. Click the outline to draw another line.' : 'Click the outline where the new line starts. Draw to another spot on the outline, and the edge between them follows your line.' : !path.on ? 'Click the outline to add a point, then drag it. Add one either side first to keep the rest still.' : on ? path.segs[point].corner ? 'Corner point: its two handles move separately.' : 'Smooth point: its two handles move together.' : 'Choose a point to see its handles, or drag the line between two points.';
  $('delPoint').disabled = $('corner').disabled = !on; $('corner').textContent = on && path.segs[point].corner ? 'Make smooth' : 'Make corner'; $('resetItem').disabled = !sameDXF(item);
  const dl = $('editSize'), rows = [['Size now', wh(now)]]; if (sameDXF(item)) rows.push(['In the DXF', wh(was)]); dl.replaceChildren(...rows.flatMap(([a, b]) => { const t = document.createElement('dt'), d = document.createElement('dd'); t.textContent = a; d.textContent = b; return [t, d]; }));
  const ss = mine().seams.map((s, i) => [s, i]).filter(([s]) => s.a.piece === item || s.b.piece === item); $('editSeams').hidden = !ss.length;
  $('editSeamList').replaceChildren(...ss.map(([s, i]) => { const li = document.createElement('li'), m = measured(s), c = document.createElement('i'), t = document.createElement('span'), l = document.createElement('small'), A = pieceName(s.a.piece), B = pieceName(s.b.piece); c.style.background = THREAD[i % THREAD.length]; t.textContent = `${A} to ${B}`; l.textContent = m.bad ? 'Too short to sew' : `${mm(m.lenA)} to ${mm(m.lenB)}. ${drawnIn(s) ? about(s, m) : `Straight, ${mm(Math.abs(m.diff))} difference`}`; li.append(c, t, l); return li; }));
}
function detail() {
  const s = mine().seams[chosen], box = $('detail'); box.hidden = !s; if (!s) return; const m = measured(s), A = pieceName(s.a.piece), B = pieceName(s.b.piece);
  box.innerHTML = `<h3></h3><div class="seg wide" id="stitch"><button data-v="straight">Straight</button><button data-v="gather">Gathered</button><button data-v="ruffle">Ruffled</button></div><dl></dl><label>How they meet<select id="type"><option value="edge">Edge to edge</option><option value="lap">Overlapped</option></select></label><div class="slide" style="margin-top:8px"><label for="dist">Stitched this far from the edge, mm</label><input type="number" id="dist" min="1" max="20" step="0.5" style="grid-column:1/-1"></div><div class="row2"><button id="swap">Reverse direction</button><button id="far">Start from other end</button><button id="del">Remove seam</button></div>`;
  box.querySelector('h3').textContent = `${A} to ${B}`; const row = (a, b) => { const t = document.createElement('dt'), d = document.createElement('dd'); t.textContent = a; d.textContent = b; box.querySelector('dl').append(t, d); };
  const g = drawnIn(s); row(g ? `Edge A, ${A}` : `${A} at the stitches`, mm(m.lenA)); row(g ? `Edge B, ${B}` : B + (A === B ? ' (other edge)' : ' at the stitches'), mm(m.lenB)); if (g) { row(s.stitch === 'ruffle' ? 'Ruffled' : 'Gathered', `${m.ratio.toFixed(2)} to 1`); if (!m.bad) foldPanel(s, m, box.querySelector('dl')); } else { row('Difference', mm(Math.abs(m.diff))); if (m.open) row(`${m.diff > 0 ? A : B} left unsewn`, mm(m.open)); }
  press('stitch', s.stitch); $('type').value = s.type; $('dist').value = s.d; $('far').hidden = !m.open;
  const set = f => { remember(); f(); seamsChanged(); }; for (const b of $('stitch').children) b.onclick = () => { if (b.dataset.v === s.stitch) return; const look = drawnIn(s) && b.dataset.v !== 'straight'; if (!look) { set(() => { s.stitch = b.dataset.v; }); return; } remember(); s.stitch = b.dataset.v; save(); panel(); drawBoard(); }; // gathered and ruffled are sewn the same
  $('type').onchange = e => set(() => { s.type = e.target.value; }); $('dist').onchange = e => { const v = +e.target.value; if (v >= 1 && v <= 20) set(() => { s.d = v; }); else e.target.value = s.d; }; $('swap').onclick = () => set(() => { s.rev = !s.rev; }); $('far').onclick = () => set(() => { s.far = !s.far; }); $('del').onclick = () => set(() => { mine().seams.splice(chosen, 1); chosen = -1; });
}
// A gathered or ruffled seam: its height, or number of gathers, and its leather. Only the look changes, so the glove isn't sewn again.
// What's typed is checked and worked out at every key; only an allowed value is kept, anything else goes back to what it was.
const limits = () => limitsOf(S.gathers), foldsOf = (s, m) => { const a = { name: pieceName(s.a.piece), len: m.lenA }, b = { name: pieceName(s.b.piece), len: m.lenB }; return s.stitch === 'ruffle' ? ruffles(a, b, limits(), s.ruffle?.height, s.leather) : gathers(a, b, limits(), s.gather, s.leather); };
function checked(input, msg, why, keep, back, live) { // why(v): '' or what's wrong with it
  const look = () => { const w = input.value.trim() === '' ? 'Type a number.' : why(+input.value); input.setAttribute('aria-invalid', !!w); msg.textContent = w; msg.hidden = !w; live?.(w ? null : +input.value); return !w; };
  input.oninput = look; input.onchange = () => { if (look()) keep(+input.value); else { input.value = back(); input.setAttribute('aria-invalid', false); } };
}
const rowsIn = (dl, rows) => dl.replaceChildren(...rows.flatMap(([a, b]) => { const t = document.createElement('dt'), d = document.createElement('dd'); t.textContent = a; d.textContent = b; return [t, d]; }));
function foldRows(s, g) {
  if (!g.ok) return []; if (s.stitch === 'ruffle') return [['Number of ruffles', g.number], ['Space between them', mm(g.space)], [`${g.short.name} for each ruffle`, mm(g.each)], ['Thickness at the folds', mm(g.layers)], ...(Math.abs(g.exact - g.asked) >= .05 ? [['Exact height', mm(g.exact)]] : [])];
  return [g.by === 'height' ? ['Number of gathers', g.number] : ['Height, outside', mm(g.height)], ['Height, inside', mm(g.inside)], ['Width of a gather', mm(g.width)], ...(g.left >= .05 ? [[`${g.long.name} not used`, mm(g.left)]] : [])];
}
function foldPanel(s, m, after) {
  const ruffled = s.stitch === 'ruffle', g = foldsOf(s, m), box = document.createElement('div'); box.id = 'folds';
  box.innerHTML = `<div class="seg wide" id="gatherBy" role="group" aria-label="What to type"><button data-v="height">Height</button><button data-v="number">Number</button></div><label for="foldIn"></label><input type="number" id="foldIn"><label for="foldThick">Leather thickness, mm</label><input type="number" id="foldThick" step="0.1"><p class="wrong" id="foldMsg" role="alert"></p><dl></dl><p class="note" id="foldNote" hidden>The folds are close together. The leather has little room to come back down between them.</p>`; after.after(box);
  const label = box.querySelector('label'), input = $('foldIn'), thick = $('foldThick'), msg = $('foldMsg'), keep = v => { remember(); Object.assign(s, v); save(); panel(); };
  $('gatherBy').hidden = ruffled; press('gatherBy', g.by); for (const b of $('gatherBy').children) b.onclick = () => { if (b.dataset.v !== g.by) keep({ gather: { ...s.gather, by: b.dataset.v } }); };
  const high = ruffled || g.by === 'height', back = () => !g.ok ? '' : ruffled ? g.asked : !high ? g.number : +g.height.toFixed(2) === +g.hi.toFixed(2) ? g.hi.toFixed(1) : g.height;
  label.textContent = high ? `Height of a ${ruffled ? 'ruffle' : 'gather'}, mm${g.ok ? ` (${g.lo.toFixed(1)} to ${g.hi.toFixed(1)})` : ''}` : `Number of gathers${g.ok ? ` (${g.number} fills the edge)` : ''}`; input.step = high ? .1 : 1; input.value = back(); input.disabled = !g.ok; thick.value = g.thick;
  const kept = v => ruffled ? { ruffle: { height: v } } : { gather: { ...s.gather, height: v } }, show = f => { rowsIn(box.querySelector('dl'), foldRows(s, f)); $('foldNote').hidden = !f.tight; };
  checked(input, msg, high ? g.why : g.whyNumber, v => high && keep(kept(v)), back, v => { if (high) show(v == null ? g : foldsOf({ ...s, ...kept(v) }, m)); });
  checked(thick, msg, v => v >= THICK[0] && v <= THICK[1] ? '' : `Leather thickness has to be ${THICK[0]} to ${THICK[1]} mm.`, v => keep({ leather: v === limits().thick ? undefined : v }), () => g.thick);
  msg.textContent = g.bad; msg.hidden = !g.bad; show(g);
}
function limitsPanel() { // the same for every seam and both sizes
  const l = limits(), msg = $('limitMsg'); msg.hidden = true;
  const wrong = { min: v => v < HEIGHT[0] ? `The minimum has to be ${HEIGHT[0]} mm or more.` : v >= l.max ? `The minimum has to be under the maximum, ${l.max} mm.` : '', max: v => v > HEIGHT[1] ? `The maximum can't be over ${HEIGHT[1]} mm.` : v <= l.min ? `The maximum has to be over the minimum, ${l.min} mm.` : '', thick: v => v >= THICK[0] && v <= THICK[1] ? '' : `Leather thickness has to be ${THICK[0]} to ${THICK[1]} mm.` };
  for (const [k, id] of [['min', 'gatherMin'], ['max', 'gatherMax'], ['thick', 'gatherLeather']]) { const e = $(id); e.value = l[k]; e.setAttribute('aria-invalid', false); checked(e, msg, wrong[k], v => { remember(); S.gathers = { ...l, [k]: v }; save(); panel(); }, () => l[k]); }
}
function slider(label, value, lo, hi, step, on) { const d = document.createElement('div'), l = document.createElement('label'), r = document.createElement('input'), n = document.createElement('input'), id = 'i' + Math.random().toString(36).slice(2); d.className = 'slide'; l.textContent = label; l.htmlFor = id; r.id = id; r.type = 'range'; n.type = 'number'; n.setAttribute('aria-label', label); for (const e of [r, n]) { e.min = lo; e.max = hi; e.step = step; e.value = value; } r.oninput = () => { n.value = r.value; on(+r.value); }; n.onchange = () => { const v = Math.max(lo, Math.min(hi, +n.value || 0)); n.value = r.value = v; on(v); }; d.append(l, r, n); return d; }
function mouldPanel() {
  const m = mine().mould, B = G.mouldPiece.box, reshape = k => v => { remember(k); m[k] = v; refreshMouldBase(); showMM(); drawBoard(); save(); changed(); }, foamNow = () => { save(); changed(); };
  const length = slider('Length, %', m.length, 70, 130, .5, reshape('length')), width = slider('Width, %', m.width, 70, 130, .5, reshape('width'));
  const firm = slider('Foam firmness', m.firm ?? FIRM, 0, 100, 1, v => { remember('firm'); m.firm = v; feel(v); foamNow(); }), firmWord = firm.querySelector('label').appendChild(document.createElement('output')), feel = v => { firmWord.textContent = v < 15 ? 'very soft' : v < 40 ? 'soft, like a sofa' : v < 70 ? 'medium' : 'firm'; }; feel(m.firm ?? FIRM);
  const inMM = d => d.querySelector('label').appendChild(document.createElement('output')), lengthMM = inMM(length), widthMM = inMM(width); // the real size, beside the %
  function showMM() { const b = G.mouldPiece.box; lengthMM.textContent = `${(b[3] - b[1]).toFixed(1)} mm`; widthMM.textContent = `${(b[2] - b[0]).toFixed(1)} mm`; } showMM();
  $('dims').replaceChildren(slider('Thickness, mm', m.thick, 4, 50, .1, v => { remember('thick'); m.thick = v; foamNow(); }), firm, length, width);
  const away = (m, j, k, plus, minus) => { // k: which way is plus on the slider, so it goes the way the mould goes on the flat pattern
    const say = v => { word.textContent = v ? `${Math.abs(v)} mm ${v > 0 ? plus : minus}` : 'usual place'; }, v0 = shiftOf(m)[j] * k || 0;
    const d = slider(j ? 'Up or down, mm' : 'Sideways, mm', v0, -REACH, REACH, .5, v => { remember((m === mine().mould ? 'shift' : 'cuffShift') + j); const s = shiftOf(m); s[j] = clampShift(v * k); m.shift = s; refreshMouldBase(); say(v); drawBoard(); save(); changed(); }), word = inMM(d); say(v0); return d; };
  const lace = 'to the lace side', thumb = 'to the thumb side', k = S.hand === 'left' ? -1 : 1; // the sums have the thumb on the left, the left hand's flat pattern on the right
  const turning = m => { // clockwise as it looks on the flat pattern, which is mirrored for the left hand
    const c = S.hand === 'left' ? 1 : -1, say = v => { word.textContent = v ? `${Math.abs(v)}° ${v > 0 ? 'clockwise' : 'anticlockwise'}` : 'straight'; }, v0 = turnOf(m) * c || 0;
    const d = slider('Turn, degrees', v0, -TILT, TILT, .5, v => { remember(m === mine().mould ? 'turn' : 'cuffTurn'); m.turn = clampTurn(v * c); refreshMouldBase(); say(v); drawBoard(); save(); changed(); }), word = inMM(d); say(v0); return d; };
  const places = f => [away(f, 1, 1, 'to the fingertips', 'to the wrist'), away(f, 0, k, k > 0 ? lace : thumb, k > 0 ? thumb : lace), turning(f)];
  $('place').replaceChildren(...places(m));
  $('cuffOn').checked = cuffFoam().on; $('cuffDims').replaceChildren(...(cuffFoam().on ? [slider('Thickness, mm', cuffFoam().thick, 4, 50, .1, v => { remember('cuffThick'); cuffFoam().thick = v; foamNow(); }), places(cuffFoam())[1]] : []));
  $('bends').replaceChildren(...m.bends.map((b, i) => { const d = document.createElement('div'), h = document.createElement('header'), t = document.createElement('span'), x = document.createElement('button'); d.className = 'bend' + (i === chosenBend ? ' on' : ''); t.textContent = b.name; x.textContent = 'Remove'; x.onclick = () => { remember(); m.bends.splice(i, 1); chosenBend = 0; save(); panel(); drawBoard(); changed(); }; h.append(t, x); d.onpointerdown = () => { if (chosenBend !== i) { chosenBend = i; [...$('bends').children].forEach((c, j) => c.classList.toggle('on', j === i)); drawBoard(); } };
    d.append(h, slider('Angle, degrees', b.angle, -170, 170, 1, v => { remember('angle' + i); b.angle = v; save(); drawBoard(); changed(); }), slider('Radius, mm', b.radius, 0, 120, 1, v => { remember('radius' + i); b.radius = v; foamNow(); })); return d; }));
}
// ------------------------------------------------------------------ buttons
for (const b of $('size').children) b.onclick = () => { if (S.size !== b.dataset.v) { S.size = b.dataset.v; openGlove(); } };
for (const b of $('hand').children) b.onclick = () => { if (S.hand !== b.dataset.v) { S.hand = b.dataset.v; openGlove().then(() => look(lookNow)); } };
for (const b of $('look').children) b.onclick = () => look(b.dataset.v);
for (const b of $('pick').children) b.onclick = () => { pickMode = b.dataset.v; picked = []; start = null; panel(); drawBoard(); };
for (const b of document.querySelectorAll('[data-tab]')) b.onclick = () => { tab = b.dataset.tab; point = chosenLine = -1; drawn = []; picked = []; start = hover = null; panel(); fitBoard(); };
for (const id of ['showLeather', 'showMould', 'glass']) $(id).onchange = looks;
$('neat').onchange = e => { S.neat = e.target.checked; dropFound(); save(); if (sim && !stale) sewNow(); }; // the two are sewn differently; with other changes waiting, Recreate does both
$('fit').onclick = fitBoard; $('sew').onclick = () => { if (!G) return; say('Sewing…'); $('sew').disabled = true; setTimeout(() => { sewNow(); $('sew').disabled = false; }, 30); }; // shows the press before the work starts
$('usual').onclick = () => { remember(); mine().seams = clone(G.usual); chosen = -1; seamsChanged(); };
$('clear').onclick = () => { remember(); mine().seams = []; chosen = -1; seamsChanged(); };
$('suggest').onclick = () => { if (G) findBiggest(); };
$('addBend').onclick = () => { remember(); const m = mine().mould; m.bends.push({ name: `Bend ${m.bends.length + 1}`, a: [.3, .7], b: [1.05, .7], angle: 0, radius: 25 }); chosenBend = m.bends.length - 1; save(); panel(); drawBoard(); changed(); };
$('resetMould').onclick = () => { remember(); mine().mould = usualMould(); delete edits().mould; point = -1; chosenBend = 0; refreshMouldBase(); save(); panel(); fitBoard(); changed(); };
$('openMould').onclick = () => $('mouldFile').click();
$('mouldFile').onchange = async e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; try { const raw = thumbLeft(readOutline(await f.text())).map(p => p.map(v => +v.toFixed(3))); remember(); Object.assign(mine().mould, { raw, pulls: [], length: 100, width: 100 }); delete edits().mould; point = -1; refreshMouldBase(); save(); panel(); fitBoard(); changed(); } catch (x) { toast(`Couldn't use ${f.name}: ${x.message}.`); } };
const give = (name, text, type) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
// A mould DXF may have its thumb on either side: turned to match the usual mould, whichever way fits it better.
function thumbLeft(pts) {
  const P = makePiece(pts), O = makePiece(G.ownMould), way = m => { let d = 0; for (let i = 0; i < 200; i++) { const q = at(P, i / 200 * P.L), x = (q[0] - P.box[0]) / (P.box[2] - P.box[0]), y = (q[1] - P.box[1]) / (P.box[3] - P.box[1]), t = toMM(O.box, [m ? 1 - x : x, y]); d += nearestU(O, t).d; } return d; };
  return way(true) < way(false) ? pts.map(q => [P.box[0] + P.box[2] - q[0], q[1]]) : pts;
}
const foamDXF = (hand, name, { box: b, pts }) => { const p = pts.map(q => [(hand === 'left' ? b[2] - q[0] : q[0] - b[0]) / 25.4, (q[1] - b[1]) / 25.4]); return ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1015', '9', '$INSUNITS', '70', '1', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES', '0', 'LWPOLYLINE', '5', '30', '100', 'AcDbEntity', '8', name, '100', 'AcDbPolyline', '90', p.length, '70', '1', ...p.flatMap(q => ['10', q[0].toFixed(5), '20', q[1].toFixed(5)]), '0', 'ENDSEC', '0', 'EOF', ''].join('\n'); };
// Every piece of this size, for both hands, edited or not, in one zip. All of it is taken as it is at the click, before waiting for the files.
async function saveAll() {
  if (!G) return; const { size } = S, def = G.def, keys = Object.keys(def.pieces), paths = Object.fromEntries(keys.filter(sameDXF).map(k => [k, pen.clonePath(pathOf(k))])), name = `${size}-all-pieces`;
  const foams = { 'mould-1': { box: G.mouldPiece.box, pts: G.outline }, 'cuff-mould': { box: G.cuffMould.box, pts: pen.outlinePts(pathOf('cuff-mould')) } };
  try {
    const files = await Promise.all(['left', 'right'].flatMap(hand => [
      ...[...keys, ...ALSO].map(async k => {
        const text = await getText(itemFile(size, hand, k)); let put; if (!paths[k]) return [`${name}/${hand}/${k}.dxf`, text];
        if ((hand === 'right') !== def.front.includes(k)) { const b = makePiece(readOutline(text)).box; put = q => [b[0] + b[2] - q[0], q[1]]; } // mirrored back, as openGlove mirrored it on the way in
        return [`${name}/${hand}/${k}.dxf`, pen.writeOutline(text, null, paths[k], put)]; }),
      ...Object.entries(foams).map(([k, f]) => [`${name}/${hand}/${k}.dxf`, foamDXF(hand, k, f)])]));
    give(`${name}.zip`, zip(files), 'application/zip'); toast(`Saved all ${files.length} DXFs, left and right, in ${name}.zip.`);
  } catch (x) { toast(`Couldn't save the DXFs: ${x.message}.`); }
}
$('dxf').onclick = $('itemDXF').onclick = saveAll; $('cuffOn').onchange = () => { remember(); cuffFoam().on = $('cuffOn').checked; save(); panel(); changed(); }; $('resetCuffMould').onclick = () => { remember(); mine().cuffFoam = usualCuff(); delete edits()['cuff-mould']; G.cuffMould = G.ownCuffMould; point = -1; save(); panel(); fitBoard(); changed(); };
$('editCuffMould').onclick = () => { item = 'cuff-mould'; $('tabEdit').click(); };
$('editMould').onclick = () => { item = 'mould'; $('tabEdit').click(); };
for (const b of $('tool').children) b.onclick = () => { tool = b.dataset.v; point = chosenLine = -1; dropDrawn(); panel(); drawBoard(); };
$('delLine').onclick = removeColour; $('resetColours').onclick = () => { remember(); chosenLine = -1; dropDrawn(); recolour(item, null); panel(); drawBoard(); };
$('delPoint').onclick = dropPoint; $('corner').onclick = flipCorner; $('showOwn').onchange = drawBoard;
$('resetItem').onclick = () => { remember(); dropDrawn(); delete edits()[item]; point = -1; if (item === 'mould') refreshMouldBase(); else putPiece(item, ownOf(item)); save(); panel(); fitBoard(); changed(); };
// Save: the whole setup, always both sizes. A size you haven't opened yet goes in as it would open, with its usual seams and mould.
async function usualGlove(size) {
  const def = GLOVES[size], own = {}; await Promise.all(Object.keys(def.pieces).map(async k => { let p = readOutline(await getText(itemFile(size, 'left', k))); if (def.front.includes(k)) { const b = makePiece(p).box; p = p.map(q => [b[0] + b[2] - q[0], q[1]]); } own[k] = makePiece(p); })); // the left hand's, turned as in openGlove
  return { seams: clone(usualSeams(size, own)), mould: usualMould() };
}
$('saveFile').onclick = async () => {
  const all = { ...clone(S), gathers: limits() };
  try { for (const size of Object.keys(GLOVES)) all.gloves[size] ??= await usualGlove(size); give('sewing-lab-all.json', JSON.stringify({ app: 'sewing-lab', ...all }, null, 1), 'application/json'); toast('Saved everything, 14 oz and 16 oz, in sewing-lab-all.json.'); } catch (x) { toast(`Couldn't save: ${x.message}.`); }
};
$('loadFile').onclick = () => $('file').click();
$('file').onchange = async e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; try { const s = JSON.parse(await f.text()); if (s.app !== 'sewing-lab' || !valid(s)) throw new Error('it isn\'t a Sewing Lab file'); remember(); delete s.app; S = s; await openGlove(); look(lookNow); } catch (x) { toast(`Couldn't open ${f.name}: ${x.message}.`); } };
async function undo() { if (drawn.length) { drawn.pop(); hover = null; panel(); drawBoard(); return; } if (!past.length) return; dropFound(); const s = JSON.parse(past.pop()), same = s.size === S.size && s.hand === S.hand, plain = x => JSON.stringify(x, (k, v) => ['colours', 'gather', 'ruffle', 'leather', 'gathers'].includes(k) ? undefined : k === 'stitch' && v === 'ruffle' ? 'gather' : v), looksOnly = plain(s) === plain(S); lastKey = ''; $('undo').disabled = !past.length; s.neat = S.neat; S = s; if (!same || !G) { await openGlove(); return; } picked = []; start = null; chosen = Math.min(chosen, mine().seams.length - 1); point = chosenLine = -1; Object.keys(dyed).forEach(dyeSkin); if (looksOnly) { save(); panel(); drawBoard(); return; } chosenBend = 0; refreshPieces(); refreshMouldBase(); save(); panel(); drawBoard(); changed(); }
$('undo').onclick = undo;
addEventListener('keydown', e => { const typing = e.target.matches?.('input[type=number], input[type=text], select'); if ((e.metaKey || e.ctrlKey) && e.key === 'z' && !typing) { e.preventDefault(); undo(); } else if (e.key === 'Escape') { drawn = []; picked = []; start = null; point = chosenLine = -1; hideToast(); if (G) { panel(); drawBoard(); } } else if ((e.key === 'Delete' || e.key === 'Backspace') && !typing && G) { if (tab === 'edit') { e.preventDefault(); if (drawn.length) undo(); else if (colouring()) removeColour(); else dropPoint(); } else if (tab === 'sew' && chosen >= 0) { remember(); mine().seams.splice(chosen, 1); chosen = -1; seamsChanged(); } } });
new ResizeObserver(() => { const b = $('view').parentElement; cam.aspect = b.clientWidth / Math.max(1, b.clientHeight); cam.updateProjectionMatrix(); R.setSize(b.clientWidth, b.clientHeight, false); redraw = true; }).observe($('view').parentElement); new ResizeObserver(() => fitBoard()).observe(board.parentElement);
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', drawBoard);
window.lab = { get sim() { return sim; }, get state() { return S; }, get glove() { return G; }, get running() { return running; }, slots: () => slots, toS, mapOf, pathOf, pen };
// ?setup=name in the address opens sewing-lab/setups/name.json, once: Undo goes back to what was there, and a reload keeps what you do next
const wanted = new URLSearchParams(location.search).get('setup');
if (wanted) {
  try { if (!/^[\w-]+$/.test(wanted)) throw new Error('that isn\'t a setup\'s name'); const { app, ...s } = JSON.parse(await getText(`sewing-lab/setups/${wanted}.json`)); if (app !== 'sewing-lab' || !valid(s)) throw new Error('it isn\'t a Sewing Lab file'); remember(); S = s; save(); history.replaceState(null, '', location.pathname); }
  catch (x) { setTimeout(() => toast(`Couldn't open the setup ${wanted}: ${x.message}.`), 1500); }
}
look('palm'); openGlove(); frame();
