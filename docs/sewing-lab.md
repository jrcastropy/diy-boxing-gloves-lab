# The Sewing Lab

Sews the current leather pieces around a foam mould in 3D, the way CLO3D sews clothes around an avatar. Change the mould, see the glove change.

From the repo root:

```sh
python3 sewing-lab/serve_viewer.py
# then open http://localhost:8000/sewing-lab/
```

It reads the cutting-machine pieces in `dxf/<size>/<hand>/cutting-machine/items/` and Mould 1, and never writes to `dxf/`. It needs internet (three.js and delaunator come from a CDN). It's separate from the Chone Fit Lab in `viewer/`.

## Using it

**Recreate**, under the 3D glove, sews it again. Nothing is sewn until you press it, so change as much as you like first: it turns red when the glove on screen is out of date.

**Sewing tab**
1. Click an edge on the flat pattern, then the edge it's sewn to. **Whole edge** selects corner to corner. **Set both ends** lets you click where it starts and stops.
2. Choose **Straight** (1:1, no folds; anything over 7 mm of difference is left unsewn and shown), **Gathered** (the longer edge is drawn evenly into the shorter one in small upright folds that touch) or **Ruffled** (in folds laid down flat, with space between them).
3. Drag the round ends of the chosen seam to move them. They snap to corners and to other seams' ends.
4. Press **Recreate**.

**Gathers** (choose a gathered seam). It works the same for **Whole edge** and **Set both ends**: edges A and B are whatever you clicked, measured at the stitches.
- The gathers are pressed together and touch, as in the picture in [`gather/`](gather/README.md). Each is 2 × the leather thickness wide, and they fill the whole shorter edge, so the edge and the leather set how many there are.
- Type the **Height** (the outside height) or the **Number**, and the **Leather thickness**. The allowed values are worked out as you type or drag the seam's ends. Anything else is refused, with the reason: on the 14 oz top seam 5 mm needs about 1,535 mm of Chone, and there's 682 mm, so the most is 2.4 mm.
- Below the highest height, some of the longer edge isn't used, and it says how much.
- The usual thumb seams don't have enough extra leather for touching gathers, so no height is allowed there. They're still sewn as before.

**Ruffles** (choose a ruffled seam): type the **Height** of a ruffle, which is how long its fold is, lying down. The number of ruffles, the space between them and the thickness at the folds are worked out as you type. The number has to be whole, so the exact height can differ a little; it's shown when it does. It starts at 5 mm. The formulas are in [`ruffle/`](ruffle/README.md).

**Gather and ruffle limits**, under the seams, sets the minimum height (2 mm), maximum height (10 mm) and leather thickness (0.8 mm) every seam starts with, for both sizes. **Save all** keeps them.

The 3D glove shows the gathers or ruffles once the seams have closed, with the number, size and space worked out here. Changing a height, or switching between Gathered and Ruffled, shows at once and doesn't need **Recreate**. A seam with no height allowed, like the usual thumb seams, is shown smooth.

**Neat folds**, above the 3D glove, turns this off and on. Off, the leather crumples by itself at the gathered and ruffled seams, as it did before. The two are sewn differently, so the glove is sewn again when you switch. **Save all** keeps the choice.

If two pieces come together twisted, use **Reverse direction**. **Usual seams** brings back the ready-made ones. Their gathers start 90 mm above the Cuff on the lace side: that's a guess, so move it to match the real glove.

**Edit pattern tab:** the Chone Fit Lab's pen tool, for every leather piece, Mould 1 and the Cuff Mould.
**Draw a line** is the quick way, like the pen tool in Illustrator:
1. Choose a piece and click its outline where the new line starts.
2. Click for a straight line, or click and drag for a curve, as many times as you need. A curve pulled nearly along the outline snaps to it, so it joins without a kink.
3. Click the outline again to finish. The edge between the two spots is replaced by your line; the green shape shows the result first. Hold ⌥ to put a point next to the outline without finishing. Esc cancels, ⌘Z takes back the last point.

The points and handles stay after you finish: click a point to see its handles, then drag them to change the curve. Handles of a line you're still drawing can be dragged too. Click a chosen point again to start a line from it.

A corner in the replaced part moves to the nearest sharp point of your line, so its seams still end at it.

**Move points** is for small changes:
1. Click the outline to add points. Adding points doesn't change the shape. With a point either side, the rest of the outline stays still. Each piece lies in its place on the glove, as in the Mould tab, with the other pieces dashed behind it (the foam moulds in gold).
2. Drag a point, one of its handles, or the line between two points. **Make corner** (or ⌥/⌘-click the point) lets its two handles move separately.
3. The panel shows the size in mm and what the edit does to that piece's seams.

**Delete point** puts the DXF's outline back between the points either side. **Reset this piece** undoes the whole edit. An edit applies to both hands of that size. Pattern files are never changed: **Save all as DXF** downloads one zip with every piece of that size, edited or not, in a `left` and a `right` folder: the leather, the thumb strap, the finger pad, Mould 1 and the Cuff Mould. The parts you didn't touch stay exactly as they were. Seams stay on the same spots of the leather. If a piece's DXF changes later, its edit is no longer used, and a message says so.

**Cuff Mould** (Edit pattern) is `dxf/<size>/foam_moulds/cuff-mould.dxf`, drawn 5 mm in from the Cuff's top and thumb side. **Save all as DXF** includes its flat outline, in inches, for both hands.

**Colors** (Edit pattern) work on every leather, not on the foam moulds. They only change how the glove looks, straight away and without **Recreate**: the pattern, the seams and the saved DXFs stay the same.
1. Choose a piece and click its color button, such as **Chone color**, to change the whole piece.
2. For two or more colors in one piece, choose **Draw color** and draw a line from edge to edge with the same pen as **Draw a line**. The smaller side gets a new color. Draw another line for a third color.
3. Click an area, or its numbered button, to change its color.
4. Click a line to choose it, then drag its points and handles. Its ends slide along the outline. ⌥-drag a point to pull a curve out of it. **Remove line** (or Delete) joins the two sides again, and **Reset colors** puts the piece's usual color back.

Colors apply to both hands of that size and are kept with the setup. If you edit the outline, the lines move with the leather.

**Mould tab:** thickness, foam firmness (0 very soft, 20 usual, 100 hardly gives), length and width (with the size in mm beside each %), and bend lines (drag the ends, set angle and radius). Bend lines stay where they are when you edit any outline in Edit pattern; they only scale with the Length and Width sliders. **Edit outline** opens the mould in Edit pattern. **Save all as DXF** is the same button as in Edit pattern: every piece, both hands. **Use another DXF** takes a mould with its thumb on either side.

**Position in the glove** (Mould tab) moves the mould up or down and sideways, up to 40 mm each way, with the sliders or by dragging it on the flat pattern. 0 is the usual place: the bottom of its thumb crotch on the palm's upper notch corner. The bend lines move with it; the leather, the seams and the saved DXF don't. Press **Recreate** to sew the glove round it there. This only sets where sewing starts. Nothing holds the foam in place, so the leather slides back round it as the seams close, and most of the move is lost: 20 mm up or down ends up as 0 to 5 mm, and 20 mm sideways as 2 mm or less. **Find the biggest that fits** uses the position you set, and **Reset mould** puts it back.

**Turning the mould** (Mould tab): drag the round handle on the flat pattern, past Mould 1's fingertips, or use **Turn**, up to 45° each way. It turns about its middle, and its bend lines and the Cuff Mould turn with it. The saved DXF stays straight. Press **Recreate** after.

**Cuff Mould** (bottom of the Mould tab) is a second piece of foam inside the cuff. Its top edge is always glued to Mould 1's bottom edge, on the flat pattern and in 3D, so it moves up, down and round with Mould 1. **In the glove** takes it in or out, **Thickness** sets how thick it is (25.4 mm to start with, like Mould 1), **Sideways** or dragging it on the flat pattern moves it up to 40 mm along Mould 1's edge (0 is centered on it), and **Edit outline** opens it in Edit pattern. **Reset Cuff Mould** puts its place, thickness and outline back. It's as firm as Mould 1. Press **Recreate** after a change.

**Find the biggest that fits** (Mould tab) suggests the largest thickness, length and width together, in about a minute. It keeps your mould's proportions, firmness, bends and outline, scales it as far as the seams still close, then raises each size until none can go further. **Use this size** applies it. It uses the same rule as the "too big" message, so it's no more exact than that.

If the leather can't close, a message says the mould is too big. **Save all** keeps the whole setup, always 14 oz and 16 oz together, in one file, `sewing-lab-all.json`: seams, gathers, ruffles and their limits, moulds, bends, positions, edits and colors. **Open** loads it; the last one is also remembered in the browser. Setups kept in the project are in `sewing-lab/setups/`: load one with **Open**, or add its name to the address, as in `http://localhost:8000/sewing-lab/?setup=16oz-left` or `?setup=14oz-left`. ⌘Z undoes. Shift-drag in the 3D view pulls the leather, or the foam where it shows (untick **Leather** to get at it).

## How it works

| File | What it does |
| --- | --- |
| `pattern.js` | Reads the DXFs, finds corners, measures edges and stitch lines, cuts pieces into 6 mm triangles |
| `zip.js` | Puts the saved DXFs in one zip |
| `edit.js` | Edit pattern: the pen tool, and writing an edited outline back to a DXF |
| `colours.js` | Draw color: the lines that split a leather into areas, and painting them |
| `gathers.js` | How many gathers fill a seam, how high they can be, and why a value is refused |
| `ruffles.js` | How many ruffles a seam takes and the space between them |
| `folds.js` | Draws the gathers and ruffles on the 3D glove |
| `gloves.js` | The pieces, the usual seams, and where each piece starts around the mould |
| `mould.js` | The mould's outline and bends, how the foam squashes and springs back, and the distance to it |
| `sim.js` | The sewing |
| `suggest.js`, `tryout.js` | The search for the biggest mould that fits, and the background sewing it uses |
| `app.js` | The page |

1. **Laying out.** The palm and Thumb go in front of the mould, the Chone, Chone thumb and Cuff behind it, good sides out. Mould 1 is placed as in `images/<size>/mould-1-palm-over-chone.png`. Leather past the foam's edge is wrapped round it, then leather and foam are bent together.
2. **Sewing.** Straight seams close first, gathers after. Triangle sides keep their flat length and seams pull matching spots together. The foam is soft, like sofa foam: leather squashes it, more easily at first and hardly at all past 70% of its thickness, and pushes it out of shape. It springs back to the mould's own bends when the push is gone. Seams go round the foam's edge, not through it.
3. **Neat folds.** At a gathered or ruffled seam the leather is made to take up less length, as if the extra were already in small folds: as short as the other edge at the stitches, back to its full length 60 mm in. The folds are then drawn on it. Ruffles are drawn as soft ridges with deep grooves that fan out unevenly, to look like a real glove: how many there are is worked out, how far they run and how puffy they are is by eye. The 60 mm is what looked right, not measured on a real glove. The Palm near the finger seam can't bend tighter than a 45 mm radius, so it spans the curl in one smooth hollow and the seam runs in an even arch, as on a real glove. Those numbers were set by eye to a photo.
4. **Too big.** A seam still more than 5 mm open on average counts as not closing (a bit more for tight gathers with **Neat folds** off).

Each hand uses its own DXFs. On the flat pattern every piece faces the way its file does, good side up, so the palm's notch is on the other side from the Chone's thumb. For the sums, the right hand's pieces are mirrored so the glove is always a left one.

## What is exact and what isn't

- **Exact, from the DXFs:** outlines, edge and stitch lengths, gather ratios.
- **Estimated:** the 3D shape and the folds. Nothing has been compared with a sewn glove yet.
- **"Too big" is a rough guide.** Even thin foam leaves seams 3 to 4 mm open here, mostly where four pieces meet at the thumb crotch, so close calls can go either way. It also depends on how soft the foam is, which is a guess here.
- **The foam's softness** is the **Foam firmness** slider. It's a scale of its own, not kg/m³ and not matched to real foam yet.
- **Leather** ends up 1 to 2% over its length on average, from the triangles. It isn't meant to stretch.
- **The Cuff Mould** is glued along the line where the two foams meet: each point of its top edge stays on the same spot of Mould 1, and the rest goes on straight from there and gives like Mould 1. If an edited outline has no straight edge there, it can't be glued and lies loose.
- **Left out:** Mould 2, linings, the thumb strap and the hand. The wrist is held open instead.
- The foam's edges are rounded, not cut square.

Test: `scripts/test_sewing.mjs`, see [`../scripts/README.md`](../scripts/README.md).
