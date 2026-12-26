# Sewing the Thumb to the palm in 3D

How the 3D view of the palm and Thumb sewn together works, and what it takes to turn it into a viewer where you pick the pieces yourself. It shows only these two pieces.

| File | What it is |
| --- | --- |
| [`../viewer/thumb-stitched-3d-palm-and-thumb.html`](../viewer/thumb-stitched-3d-palm-and-thumb.html) | The 14 oz page: palm and Thumb, left hand. Saved 2026-12-20. It is also the source of the 16 oz page, so keep it. |
| [`../viewer/thumb-stitched-3d-16oz-palm-and-thumb.html`](../viewer/thumb-stitched-3d-16oz-palm-and-thumb.html) | The 16 oz page. Switches between the new Thumb and the old, shorter one. Generated, so don't edit it by hand. |
| [`../scripts/thumb_on_palm_3d_16oz.py`](../scripts/thumb_on_palm_3d_16oz.py) | Puts the 16 oz pieces into the 14 oz page and writes the 16 oz one |

To rebuild the 16 oz page, from the repo root:

```sh
uv run --with ezdxf --with shapely --with matplotlib --with scipy \
  python scripts/thumb_on_palm_3d_16oz.py viewer/thumb-stitched-3d-16oz-palm-and-thumb.html
```

The pages load three.js 0.128.0 and delaunator 5.0.1 from a CDN, so they need internet. An older page, `viewer/thumb-seam-3d.html`, matches cut edges only and ignores the stitches. Don't use it to judge whether a piece fits.

**On the page:** drag to turn, and use the slider to open or close the Thumb (it never changes its size). **Look from** has Side, Above, Finger corner and Wrist corner. Blue is the stitch line; red is the part of it the Thumb can't reach.

## Rules

1. **The cut edges line up, corner to corner.** One tip of the Thumb is on each corner of the palm's notch.
2. **Leather does not stretch.** A piece reaches because it's big enough, never because it's pulled.
3. **Sewn 5 mm inside the cut edge.**

**Why the stitch line decides the size.** The stitches hold the pieces together, so it's the two *stitch lines* that must match in length. On the palm's notch the stitch line is longer than the cut edge, because it goes round the outside of the curve. On the Thumb it's shorter, because the seams on both sides use up its pointed tips.

| 14 oz, left hand | Cut edge | Stitch line, 5 mm in |
| --- | --- | --- |
| Palm notch | 157.6 mm | 162.5 mm |
| Thumb | 174.9 mm | 163.3 mm: reaches, 0.8 mm spare |

| 16 oz | Cut edge | Stitch line, 5 mm in |
| --- | --- | --- |
| Palm notch | 164.0 mm | 167.8 mm |
| Inside Thumb | 169.7 mm | 161.4 mm: 6.4 mm less than the notch, on purpose |

The 16 oz Thumb's size comes from sewing it, not from this sum: on the glove the user sewed, a Thumb with its stitch line 9 mm longer was 12 mm too long, so this one has 3 mm spare. The 16 oz 3D page still shows the bigger Thumb from before.

## How it works

### 1. Find the seam (Python)

1. Read the palm's and the Thumb's outlines from the DXF, in mm.
2. Find the sharp corners. The palm's notch, corner to corner, goes to the Thumb's shorter edge, tip to tip.
3. Draw the stitch line 5 mm inside each of the two edges and measure both.
4. If the Thumb's is shorter, the difference is the gap.

### 2. Make the leather (browser)

The Thumb becomes a mesh of small triangles, with points about every 3 mm. Every triangle side remembers its flat length. Those lengths are what make it behave like leather. The palm is a flat plate.

### 3. Sew it

1. The Thumb starts flat on the palm, good side down.
2. Its 5 mm seam strip eases onto the palm's, cut edge on cut edge, corner to corner. Any spare length is shared evenly along the seam. A Thumb that is too short is never stretched: it starts at the wrist corner, and the gap at the finger corner is drawn in red.
3. The rest of the Thumb is pulled the way the slider says, while its sides are held at their flat lengths. It can't go through the palm.
4. 900 last passes take out any stretch that's left.

### 4. Check it

The page stores how far the sides ended up over their flat lengths on the `#view` element (`data-mm`, `data-strain`). On the 16 oz the average along the seam is 0.3% and the worst spot is 0.9 mm. Check this again after changing anything.

## What is exact and what isn't

- **Exact, from the DXF:** the outlines, the edge and stitch lengths, and whether the Thumb reaches.
- **Estimated:** the folds. The palm stays flat, and there's no foam, lining or leather thickness. Folds can pass through each other.
- **Not tested:** nothing here has been compared with a sewn glove yet.

**A trap:** sewing puts the tips on the corners *whatever size the piece is*. The picture looks right even for a piece that's too short. Only the length check in step 1 catches that, so a page that lets you choose pieces must do the check itself and show the gap.

## The dynamic version

**Built 2026-12-24 as the [Sewing Lab](sewing-lab.md)**, around the foam mould. What follows is the plan from before that.

The goal: in `viewer/`, pick DXF pieces (leather only), sew them together and see the result in 3D.

### What you would do

1. Pick a size and hand, then two leather pieces.
2. On each flat outline, click the start and end of the edge to sew. Swap the direction if it runs the wrong way.
3. Set the stitch distance (5 mm to start with).
4. Press **Sew** and see it in 3D, with both stitch lengths.

### Which pieces count as leather

The files in `dxf/<size>/<hand>/cutting-machine/items/` are leather only, one piece per file. Moulds, linings and cardboard patterns aren't in there.

- **14 oz:** `palm`, `thumb`, `thumb-strap`, `chone-body`, `chone-thumb`, `chone-cuff`
- **16 oz:** `palm`, `inside-thumb`, `outside-thumb`, `chone`, `cuff`, `thumb-panel`

Test files in `archives/dxf/` need a separate "choose a DXF" button. Those hold several pieces, one layer each, so the page also has to ask which piece.

### What can be reused, and what's missing

| Part | Now | Needed |
| --- | --- | --- |
| Reading a DXF | Python | `parseDXF` in `viewer/chone-fit-lab.html` already does it in the browser (it gives inches) |
| List of pieces | One fixed file | A fixed list of the item files above, loaded through `sewing-lab/serve_viewer.py` |
| Finding the seam | Rules that only suit this palm and Thumb | You click the two ends, snapping to corners |
| Stitch line | `shapely` in Python | The same offset in the browser, from a library or our own code |
| Leather mesh and sewing | In the page | Reuse. The palm is a flat plate here, so a second piece that bends is new work. |
| Too short | The 16 oz page shows the gap in red | The same for any two pieces. Never stretch it to fit. |
| Too long | Shared evenly along the seam | Show the extra in mm. For gathered seams, also choose where the gathers go. |

### Build order

1. **Two pieces, one seam.** Check: the palm and the upscaled Thumb must give 162.5 and 163.3 mm, and the old Thumb (`... - thumb seam +2mm - ...` in `archives/dxf/`) must show a 14.6 mm gap.
2. **Gathered seams,** where one edge is much longer on purpose, so that isn't an error.
3. **Three or more pieces, in any order.** Seams that close a loop are the hard part.

Open question for step 2: where each gathered section starts and ends on the real glove. The 14 oz Thumb card marks a gather start 8 cm along the edge from the long tip, but the pattern files don't give the rest.
