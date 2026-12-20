# Sewing leather pieces in 3D

How the 3D view of the Front Palm, Thumb and Chone thumb sewn together was made, and what it takes to turn it into a viewer where you pick the pieces yourself.

**Status, 2026-12-20: unfinished.** The shape of the thumb in the 3D view is still wrong: it doesn't look like a real glove. The lengths are right, so use the page for those, not for the look. It doesn't affect the cutting files.

| File | What it is |
| --- | --- |
| [`../viewer/thumb-stitched-3d.html`](../viewer/thumb-stitched-3d.html) | The page: palm, Thumb and Chone thumb. Generated, so don't edit it by hand. |
| [`../viewer/thumb-stitched-3d-palm-and-thumb.html`](../viewer/thumb-stitched-3d-palm-and-thumb.html) | A saved copy of the page before the Chone thumb was added (2026-12-20) |
| [`../scripts/thumb_stitched_3d.py`](../scripts/thumb_stitched_3d.py) | Reads the DXF, finds the seam, writes the page |
| [`../scripts/thumb_stitched_3d.html`](../scripts/thumb_stitched_3d.html) | The template: all the 3D code |

To rebuild it, from the repo root:

```sh
uv run --with ezdxf --with shapely --with matplotlib \
  python scripts/thumb_stitched_3d.py viewer/thumb-stitched-3d.html
```

The page loads three.js 0.128.0 and delaunator 5.0.1 from a CDN, so it needs internet. An older page, `viewer/thumb-seam-3d.html`, matches cut edges only and ignores the stitches. Don't use it to judge whether a piece fits.

## Rules

1. **The cut edges line up, corner to corner.** One tip of the Thumb is on each corner of the palm's notch.
2. **Leather does not stretch.** A piece reaches because it's big enough, never because it's pulled.
3. **Sewn 5 mm inside the cut edge.**

**Why the stitch line decides the size.** The stitches hold the pieces together, so it's the two *stitch lines* that must match in length. On the palm's notch the stitch line is longer than the cut edge, because it goes round the outside of the curve. On the Thumb it's shorter, because the seams on both sides use up its pointed tips.

| 14 oz, left hand | Cut edge | Stitch line, 5 mm in |
| --- | --- | --- |
| Palm notch | 167.7 mm | 172.6 mm |
| Thumb before 2026-12-20 | 169.6 mm | 158.0 mm: 14.6 mm short |
| Thumb now, upscaled to fit | 186.1 mm | 174.6 mm: reaches, 2 mm spare |

## How it works

The page tries to show the finished look: good sides out, filled, seen from the palm side. It isn't right yet. An earlier version showed the pieces inside out on the sewing table, with the palm flat; that isn't how the glove looks, so it was replaced.

### 1. Find the seams (Python)

1. Read each piece's outline from the DXF, in mm: the palm and Thumb from the left hand's palm-colour mat, and `items/chone-thumb.dxf`.
2. Find the sharp corners. They split each outline into its seams. The palm's notch goes to the Thumb's shorter edge. The Thumb's longer edge goes to the Chone thumb's curved edge. The Chone thumb's straight side stays open, for the Chone body.
3. Move every seam in by 5 mm. The 5 mm strips are turned inside the glove, so the page draws each piece only up to its stitch lines. Cut edges that line up give stitch lines that meet.
4. Measure the stitch lines. The script stops if the Thumb is too short for the palm, or the Chone thumb for the Thumb.

### 2. Make the leather (browser)

The Thumb and Chone thumb become meshes of small triangles, with points every 2 to 4 mm. Every triangle side remembers its flat length. Those lengths are what make it behave like leather.

### 3. Sew, turn and fill

1. The palm lies flat, good side up. The Thumb starts flat beside it, good side up. The Chone thumb starts under the Thumb, good side down.
2. The Thumb's edge eases onto the palm's, corner to corner. The Chone thumb's open side eases onto an arc round the back, as long as that side really is.
3. The Chone thumb's curved edge is tied to the Thumb's. It's longer on purpose: 348 mm against 290 mm, so 58 mm is gathered. It lies flat for the first 8 cm from the wrist corner, up to the gather mark on the Thumb card. After that the gathers are shared evenly, which is a guess.
4. Air pressure pushes both pieces towards their good sides. A light hold outwards and towards the fingers stands in for the thumb foam. Without it the thumb rolls in over the palm.
5. The palm is solid: the Thumb stays above it, and the Chone thumb goes round its edge.
6. After each of 1,500 steps, the sides are pulled back towards their flat lengths. 2,500 last passes, with the filling off, take out any stretch that's left.

The settings (`AIR`, `OUT`, `DOWN`, `UP`) are in the template. They were chosen by comparing the picture with photos of finished gloves. They change the shape, not the sizes.

### 4. Check it

The page measures how far each side ended up over its flat length and stores it on the `#view` element (`data-thumb`, `data-chone`). The average is about 0.1% and the worst spot about 0.3 mm. Check this again after changing any setting: a better-looking shape can come from stretched leather.

## What is exact and what isn't

- **Exact, from the DXF:** the outlines, the edge and stitch lengths, and whether the Thumb reaches.
- **Estimated:** the puffed shape and the folds. The palm stays flat, the filling isn't the real foam, and there's no leather thickness, Chone body or lining. Folds can pass through each other.
- **Not tested:** nothing here has been compared with a sewn glove yet.

**A trap:** sewing puts the tips on the corners *whatever size the piece is*. The picture looks right even for a piece that's too short. Only the length check in step 1 catches that, so a page that lets you choose pieces must do the check itself and show the gap.

## The dynamic version (not built yet)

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

Test files in `dxf/archives/` need a separate "choose a DXF" button. Those hold several pieces, one layer each, so the page also has to ask which piece.

### What can be reused, and what's missing

| Part | Now | Needed |
| --- | --- | --- |
| Reading a DXF | Python | `parseDXF` in `viewer/chone-fit-lab.html` already does it in the browser (it gives inches) |
| List of pieces | One fixed file | A fixed list of the item files above, loaded through `scripts/serve_viewer.py` |
| Finding the seam | Rules that only suit this palm and Thumb | You click the two ends, snapping to corners |
| Stitch line | `shapely` in Python | The same offset in the browser, from a library or our own code |
| Leather mesh and sewing | In the template | Reuse. The filling, the outward hold and the arc at the back only suit the thumb, so each new seam needs its own. |
| Too short | The script stops | Join from one corner at true length and show the gap in mm. Never stretch it to fit. |
| Too long | Shared evenly along the seam | Show the extra in mm. For gathered seams, also choose where the gathers go. |

### Build order

1. **Two pieces, one seam.** Check: the palm and the upscaled Thumb must give 172.6 and 174.6 mm, and the old Thumb (`... - thumb seam +2mm - ...` in `dxf/archives/`) must show a 14.6 mm gap.
2. **Gathered seams,** such as the Chone onto the Thumb. The Chone's edge is much longer on purpose, so that isn't an error. The page already does this for the Chone thumb.
3. **Three or more pieces, in any order.** The page already sews a third piece onto one that bends, but only this one. Any choice of pieces, and seams that close a loop (such as the Chone body), are the hard part.

Open question for step 2: where each gathered section starts and ends on the real glove. The 14 oz Thumb card marks a gather start 8 cm along the edge from the long tip, but the pattern files don't give the rest.
