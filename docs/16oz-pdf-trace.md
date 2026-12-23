# The 16 oz pattern: traced from a scanned PDF

How the 16 oz lace-up glove pattern was turned from a PDF into a DXF: what came in, what came out, the choices made and why, how the tracing works, how it was checked, and what's still open. Done on 2026-12-05.

This is a **different glove** from the 14 oz pattern the rest of the repo is about (`Laces Boxing 14OZ ...`). Nothing about the 14 oz files changed.

## In short

| | |
| --- | --- |
| Source | [`../print/source/16oz-boxing-glove-patterns.pdf`](../print/source/16oz-boxing-glove-patterns.pdf): the only copy the user has of this pattern |
| Result | [`../archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf`](../archives/dxf/) |
| Size | The same as the PDF printed at 100% ("actual size"). Units: inches. |
| Made by | [`../scripts/pdf_scan_to_dxf.py`](../scripts/pdf_scan_to_dxf.py) |
| Images | `archives/renders/16oz-traced.png` (the DXF on its own), `archives/renders/16oz-traced-over-scan.png` (traced lines over the stitched scan: red = solid, blue = dotted, green = holes) |
| Status | The raw trace, in `archives/dxf/`. Committed and pushed to `main` on 2026-12-05 (commit `5fff93a`). The current 16 oz files, made from it by the steps below, are in [`../dxf/16oz/`](../dxf/16oz/README.md) since 2026-12-13. |

Rebuild it (refuses to overwrite, so move the old file away first):

```sh
uv run --with pymupdf --with pillow --with numpy --with scipy --with scikit-image --with shapely --with ezdxf \
  python scripts/pdf_scan_to_dxf.py print/source/16oz-boxing-glove-patterns.pdf \
  "archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf" archives/renders/16oz-traced-over-scan.png
```

## The source PDF

- 8 A4 portrait pages, made with iLovePDF. **Each page is one scanned image** (1260 × 1631 px PNG, greyscale content), with no vector lines and no text layer. So the lines can't be copied out; they have to be traced.
- The image sits at 595 × 770.19 pt on each page, so **152.47 px = 1 inch** when printed at 100% (1 px ≈ 0.167 mm). Pixels are square.
- It's a **2 × 4 tiled** pattern. Each page has a small tile label at its top-left, `(column, row)`, and cross marks at the tile's corners:

| Page | Tile | Holds |
| --- | --- | --- |
| 1 | (1, 1) | Scale bar, Palm top |
| 2 | (1, 2) | Palm bottom, Cuff |
| 3 | (2, 1) | Chone top |
| 4 | (2, 2) | Chone bottom |
| 5 | (1, 3) | Chone lining / Palm lining (left) |
| 6 | (2, 3) | Chone lining / Palm lining (right) |
| 7 | (1, 4) | Outside thumb, Thumb panel (left) |
| 8 | (2, 4) | Inside thumb, Thumb lining, Thumb panel (right) |

- Pieces, as named on the pattern: **PALM, CUFF, CHONE, CHONE LINNING, PALM LINNING, OUTSIDE THUMB, THUMB LINNING, INSIDE THUMB, THUMB PANEL**, all "16OZ". ("LINNING" is the PDF's spelling and is kept in the DXF's labels.)
- Lines: **solid** = cut lines, the lace slot, notches. **Dotted** = stitch lines (5 mm inside the cut line), plus the palm's knuckle-band lines, the arc on the palm and the two U-shaped rows round the lace slot. **Small rings** = lace holes.

## Decisions and why

### Size: the PDF's own size, not the scale bar

The scale bar on page 1 has an inch half and a cm half, and they disagree with each other:

| | Measured in the scan | Means |
| --- | --- | --- |
| Inch ticks | 168.84 px apart (very even: 168.75–168.87) | 1.107" at the PDF's size |
| cm ticks | 78.93 px apart | 0.4675 of an "inch" tick = 1.19 cm; 19% off the inch half |

The 14 oz pattern from the same designer has the same faulty bar (see "Scale bar warning" in [`../PATTERN-NOTES.md`](../PATTERN-NOTES.md)): its cm/inch tick ratio is 0.532/1.137 = 0.468, the same as here. So the bar was ignored, and the pieces were compared with the 14 oz pattern, which the user has already built real gloves from:

| | This PDF at the PDF's size | At the inch bar's size | 14 oz pattern |
| --- | --- | --- | --- |
| Palm width | 6.72" | 6.07" | 6.74" |
| Chone height | about 15.7" | about 14.2" | 15.37" |
| Thumb panel | 6.97" × 0.45" | 6.30" × 0.40" | 7.32" × 0.45" |
| Seam allowance | 0.19" (4.83 mm) | 0.17" | 0.2" (5 mm) |

At the bar's size, a 16 oz glove would be smaller than the 14 oz one, which can't be right. At the PDF's size everything matches. The user had also asked for "the same size as the PDF". **So the DXF is at the PDF's size, and the scale bar is left out of the DXF** (it would only mislead). Still worth confirming with a test print measured against a real ruler.

### Format: like the 14 oz files

- Inches (`$INSUNITS` = 1), R2018, every line a `SPLINE` on `Layer 1`, the same as the 14 oz DXFs, so the existing scripts can read it.
- Lace holes as `CIRCLE`s on `Layer 1`.
- Piece names as `MTEXT` on their own layer `Labels`, so a cutting machine can leave them out.
- The sheet is laid out exactly as the PDF (pieces where they are on the paper), 15.84" × 40.83", origin at the bottom-left of the stitched scan.

### Where it was saved

As [`../CLAUDE.md`](../CLAUDE.md) says for any new DXF: in `archives/dxf/` under a descriptive name, with a row in `archives/dxf/README.md`. Then the user was asked, word for word, "Do you want to make this the latest regular-printer file now? If yes, I will start creating copies." **No answer yet.**

## How the tracing works

All in `scripts/pdf_scan_to_dxf.py`. The settings for this PDF are at the top of the file.

1. **Read the pages** (`page_images`). Takes the embedded image from each page and works out px per inch from where it sits on the page (152.47). Checks that the pixels are square and all pages match.
2. **Stitch the tiles** (`assemble`). Each tile is cropped exactly at its corner marks and the tiles are **butted**, with no overlap:
   - Column 1 marks at x = 20 and 1228, column 2 at x = 31 and 1238 (page pixels).
   - Row 1 marks at y = 20 and 1599, rows 2–3 at y = 30 and 1599, row 4 at y = 30 and 1538.
   - The stitched image is 2415 × 6225 px.
   - The row or column of pixels right at a join is faint, so it borrows the darker of its neighbours; otherwise lines would break at every join.
3. **Sort the ink** (`classify`). Grey below 170 counts as ink. Each connected blob is sorted by size:
   - longer than 60 px → **solid line**
   - up to 11 px long and up to 34 px of ink → **dash**. (It was 9 px at first, but some dashes are 10 px, and losing one left a gap.)
   - a thin, round, hollow ring 18–32 px across → **lace hole**. A circle is fitted to it, and every hole is written with the median radius.
   - anything else 12 px or bigger and fairly solid → **lettering** (used only to place the labels)
   - everything above row 145 → the **scale bar**, ignored
4. **Solid lines → centre lines.** The lines are thinned to 1 px (skeletonize), then followed into paths between junctions (`trace`). Next `clean` tidies them:
   - removes the 2–3 px stubs the thinning leaves between neighbouring junction pixels
   - snaps line ends within 3 px of each other to one exact point (`snap_ends`), so junctions really connect
   - removes dangling spurs shorter than 10 px
   - joins paths that meet end to end
5. **Dotted lines → centre lines.** Each dash is grown by **7 px** so the dashes in a line merge into one band, then the band is thinned and traced the same way (spurs under 14 px).
   - 7 px because the palm's dashes are up to 12 px apart, while the closest two parallel dotted lines (the palm's knuckle band, the U rows) are about 21 px apart.
   - Bands smaller than 60 px are the little tile labels "(1, 1)" etc. and are dropped.
   - `bridge_gaps` then joins two open ends up to 30 px apart when they point at each other (within 30°).
   - Short pieces are kept only if they link two other stitch lines at both ends.
6. **Rebuild a cut line that ran off the page** (`rebuild_clipped`). See below.
7. **Smooth and write.**
   - Each path is split at sharp corners (more than 40° of turn over ±6 px), so corners stay sharp.
   - Each stretch gets a light smoothing spline (about 0.35 px RMS), is resampled every 3 px, and is written as an interpolated cubic `SPLINE`.
   - Labels go at the middle of each lettering cluster, at about the size of the original lettering.

### The Chone's missing right edge

On page 4 (and the bottom of page 3), the Chone's cut line runs past the edge of the printable area, so **the PDF itself doesn't have it**: only the stitch line next to it was printed. (This isn't a stitching error: there's no ink past the corner marks there.) The traced cut line came out as one open path whose two ends sit on the scan's right border, at (2405, 699) and (2405, 2547) px.

`rebuild_clipped` closes any such path:

1. Find the closed stitch line nearest to it.
2. Measure the allowance as the median distance from the existing cut line to that stitch line: **29.0 px = 4.83 mm**, the same on the left, top and bottom (28.8–29.2 px).
3. Move the stitch line outward by that much.
4. Use the stretch of that outline between the two ends.
5. Where it misses an end by more than 3 px (here the bottom-right, by 7 px, because the traced stitch corner has a small bevel), carry the side and the bottom edge on straight until they meet, giving a **square corner**.

How good it is: on the parts of the Chone where the cut line *is* in the scan, the moved stitch line lies on it to a median **1 px (0.17 mm)**, and 95% of points are within 2.2 px. It meets the top end within 2 px. The rebuilt stretch is **12.2"** long, the whole right side of the Chone.

## Checks done

| Check | Result |
| --- | --- |
| Lines crossing tile joins (lines fitted on each side, compared at the join, including lines at 50–56°) | Meet within 0.9 px (0.15 mm), so the tiles butt with no overlap or gap |
| Solid ink within 2.5 px (0.4 mm) of a DXF line | 99.97% (33 of 98,385 px off, at most 4.1 px) |
| Dash ink within 4 px (0.7 mm) of a DXF line | 99.8% (see "not perfect" below) |
| DXF lines inside the scan, distance to ink | Median 0 px. At most 7 px: these are the gaps between dashes. |
| Cut lines | All 9 closed (8 pieces whose cut lines are complete in the scan, plus the Chone with its rebuilt edge) |
| Holes | 20 of 3.95 mm: 18 on the palm (2 rows of 9), 2 on the inside thumb |
| DXF on its own | Rendered (`archives/renders/16oz-traced.png`) and looked over piece by piece |

The scratch check scripts (coverage, join offsets, overlays) were in the session's temporary folder and weren't kept. The numbers above are what they gave.

## Piece sizes (cut line, from the DXF)

| Piece | Size |
| --- | --- |
| Palm | 6.71" × 11.09" (170 × 282 mm) |
| Cuff | 6.32" × 4.36" (160 × 111 mm) |
| Chone | 8.97" × 15.74" (228 × 400 mm), with the rebuilt right edge |
| Chone lining | 15.08" × 8.19" (383 × 208 mm) |
| Palm lining | 15.08" × 8.17" (383 × 208 mm) |
| Outside thumb | 6.75" × 6.07" (171 × 154 mm) |
| Thumb lining | 3.91" × 7.06" (99 × 179 mm) |
| Inside thumb | 3.53" × 7.04" (90 × 179 mm) |
| Thumb panel | 6.96" × 0.43" (177 × 11 mm) |

## What's not perfect

- **Thumb tips:** the stitch lines of the Inside thumb and the Thumb lining stop about **3.3 mm and 2.1 mm** short of their pointed tips. There, the two sides of the stitch line are so close that their grown bands merge, and the tip gets trimmed as a spur.
- **Line ends:** a few stitch lines end up to about 1 mm (≤ 6.4 px) short of their last dash.
- **Stitch-line corners** are very slightly rounded (under 1 mm) by the thinning. Cut-line corners are sharp.
- **Rebuilt edge:** the Chone's right cut line is a reconstruction, not traced (see above).
- **Labels** are plain MTEXT in the default font, smaller and lighter than the bold lettering on the PDF.
- **Notches** are only 3–5 px wide in the scan (under 1 mm), so in the DXF they're traced as narrow U shapes, not clean slits.
- **One hand:** the pattern is drawn for one hand only; which one hasn't been worked out. The 14 oz sheets have separate left and right versions (`scripts/mirror_hand.py`).
- **No cutting files** have been made from it (no mats, no `items/`, no 105% Thumb). The 14 oz rule that the Thumb is 105% on the cutting machine was found on the 14 oz glove. Don't assume it carries over to this pattern's thumb pieces without asking.

## Palm and Inside Thumb mirrored (2026-12-13)

Laying the Palm over the Chone and Cuff (like `archives/renders/palm-over-chone-with-cuff.png` for 14 oz) showed the Palm's thumb notch on the right while the Chone's thumb is on the left; the user confirmed the Palm and the Inside Thumb were in reverse. So both were mirrored left-to-right, each about the middle of its own bounding box (it stays in the same place on the sheet), labels kept readable, into a new file. Every piece is now drawn for one direction.

| | |
| --- | --- |
| Result | `../archives/dxf/Laces Boxing 16OZ - palm and inside thumb mirrored.dxf` (the traced file is unchanged) |
| Made by | [`../scripts/mirror_pieces_16oz.py`](../scripts/mirror_pieces_16oz.py) |
| Images | `archives/renders/16oz-mirrored.png` (the sheet), `archives/renders/16oz-palm-over-chone-with-cuff.png` (by `scripts/overlay_palm_16oz.py`) |

On the overlay: the Palm's bottom ends 0.25" above the Cuff's bottom; the Palm sticks out 0.34" past the Chone's right edge (that edge is the rebuilt one, so treat it loosely); the Cuff's top outer line (6.31") is 0.55" longer than the Chone's bottom inner line (5.76").

**The Cuff was reversed too** (spotted by the user the same day). It is mirrored the same way in `../archives/dxf/Laces Boxing 16OZ - palm, inside thumb and cuff mirrored.dxf`, which replaces the file above for all 16 oz work. All three images were redone from it. The overlay numbers above are unchanged, since the Cuff is mirrored about its own middle and the join centres it.

That file was then superseded the same day by `Laces Boxing 16OZ - cuff follows chone.dxf` (see "Cuff follows the Chone" below), itself superseded by the 108.5% file below.

The Chone is much narrower than the 14 oz one (8.97" vs 12.20" wide): the 14 oz Chone includes the back of the thumb, while the 16 oz thumb is its own pieces. The user noted (2026-12-13) that the Chone is smaller, and lining the Palm up differently doesn't change that.

## Cuff follows the Chone (2026-12-13)

On the overlay the Cuff's top (6.309") was wider than the Chone's bottom, and its right side slanted in while the Chone's right edge runs straight down. The user wanted the Cuff to follow the Chone's line on the right, as on the 14 oz (`archives/renders/palm-over-chone-with-cuff-105.png`). Options tried as previews and turned down: scaling the whole Cuff to 97%; both Cuff sides following the Chone's sides; the left side following the Chone's lower-left edge or the line from its thumb bulge.

Result: `../archives/dxf/Laces Boxing 16OZ - cuff follows chone.dxf`, made by [`../scripts/reshape_cuff_16oz.py`](../scripts/reshape_cuff_16oz.py). Later scaled up (next section).

| | Before | After |
| --- | --- | --- |
| Chone bottom-right corner (outer) | rebuilt edge bulged out to 15.865" and hooked back to 15.767" over its last 0.5" | straight down at 15.852" below 24.6", bottom line extended to meet it |
| Chone bottom outer edge | 6.034" (line stopped short of the hook) | 6.119" corner to corner |
| Cuff top outer edge | 6.309" | 6.119", meeting both Chone corners |
| Cuff right side | 0.053" inward per inch down | straight down, carrying on from the Chone's right edge |
| Cuff left side | 0.059" inward per inch down | the same |
| Cuff bottom / height / allowance | 5.824" / 4.355" / about 0.19" | 5.862" / 4.355" / 0.188" |

The Outside Thumb's straight edge (4.899") matches the Chone's lower-left straight edge (4.900"), so that is where it is sewn: `archives/renders/16oz-palm-over-chone-with-cuff-and-thumb.png` shows it there, tip on the Chone's bottom-left corner. It fits without mirroring. In the DXF it stays where it is on the sheet.

## Chone, Outside Thumb and Cuff at 108.5% (2026-12-13)

Laid over the Palm, the Chone looked too small for the two to work when sewn. Compared with the 14 oz Chone (one piece with its thumb), the 16 oz Chone with its Outside Thumb sewn on was 136.3 sq in against 128.8 (106%), and Chone ÷ Palm area was 2.17 against 2.13. The user then asked to scale the Chone, its thumb and the Cuff up until the Chone's bottom-right outer corner and the Cuff's top-right outer corner touch the Palm's right outer edge on the overlay (Palm pinned at the join's left end).

That is **108.5%** (108.47% for the Chone corner, 108.51% for the Cuff corner; 0.003" apart). Result: `../archives/dxf/Laces Boxing 16OZ - chone, outside thumb and cuff 108.5%.dxf`, made by [`../scripts/scale_chone_16oz.py`](../scripts/scale_chone_16oz.py). The user found it too big; replaced by the widened file in the next section.

| | Before | At 108.5% |
| --- | --- | --- |
| Chone | 8.97" x 15.74" | 9.74" x 17.08" |
| Cuff (top outer edge) | 6.119" x 4.355" | 6.640" x 4.725" |
| Outside Thumb | 6.75" x 6.07" | 7.32" x 6.59" |
| Chone + Outside Thumb, area | 136.3 sq in (106% of the 14 oz Chone) | 160.5 sq in (125%) |
| Chone (with thumb) ÷ Palm, area | 2.17 (14 oz: 2.13) | 2.56 |

The Palm, Inside Thumb, linings and Thumb Panel are not scaled. The Outside Thumb's straight edge still matches the Chone's lower-left edge (both scaled). The pieces stay clear of each other on the sheet (closest: the Cuff, 0.03" from the Chone lining), but the Chone now reaches past the traced sheet's right and top edges.

Images: `archives/renders/16oz-palm-over-chone-with-cuff.png`, `archives/renders/16oz-palm-over-chone-with-cuff-and-thumb.png`, `archives/renders/chone-14oz-vs-16oz.png`, `archives/renders/palm-14oz-vs-16oz.png` (by `scripts/compare_14oz_16oz.py`), `archives/renders/16oz-sheet.png`.

## Chone and Cuff widened on the right instead (2026-12-13): the latest 16 oz file

The 108.5% version was too big. Instead, starting again from `Laces Boxing 16OZ - cuff follows chone.dxf`, the Chone and Cuff are widened on their right side only, so everything on the left (the thumb side, the Outside Thumb), the Palm and all heights stay the same.

- 0.52" brings the Chone's bottom-right and the Cuff's top-right outer corners onto the Palm's right outer edge on the overlay (0.5184" / 0.5210"). Previews were made at that, at +1 cm (too much) and at +0.5 cm; the user chose **+0.5 cm: 0.7166" (18.2 mm) in all**.
- Chone: left of x = 11.0" stays put, right of 13.4" moves the full amount, and across the middle of the rounded top the move eases in smoothly, so there is no step (a first try with two straight cuts beside the notch left a flat shoulder). The centre notch moves about half.
- Cuff: everything right of its middle moves the full amount.

Result: `../archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf`, made by [`../scripts/widen_right_16oz.py`](../scripts/widen_right_16oz.py). **This is the latest 16 oz file.**

| | Not widened | Widened 0.72" |
| --- | --- | --- |
| Chone | 8.97" x 15.74", 112.8 sq in | 9.69" x 15.74", 124.0 sq in |
| Cuff | 6.12" x 4.36", 26.1 sq in | 6.84" x 4.36", 29.2 sq in |
| Join's right corners vs Palm's right edge | 0.52" inside | 0.24" outside |
| Chone + Outside Thumb vs the 14 oz Chone | 106% | 115% |
| Chone (with thumb) / Palm, area | 2.17 | 2.35 (14 oz: 2.13) |

Images: `archives/renders/16oz-widened-vs-not.png` (by `scripts/compare_16oz_versions.py`), `archives/renders/16oz-palm-over-chone-with-cuff-and-thumb.png`, `archives/renders/16oz-palm-over-chone-with-cuff.png`, `archives/renders/chone-14oz-vs-16oz.png`, `archives/renders/palm-14oz-vs-16oz.png`, `archives/renders/16oz-sheet.png`.

## Leather cut and palm cardboard template (2026-12-13)

The 14 oz cutting-file changes, made on the widened file:

- **Leather cut**: `../archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf` ([`../scripts/leather_cut_16oz.py`](../scripts/leather_cut_16oz.py)). Outer cut lines only.
  - 5 mm strips at both joins: below the Chone's bottom and above the Cuff's top, and along the Chone's lower-left edge and the Outside Thumb's straight edge (the thumb seam). Each strip has straight sides at its own piece's corners; a first try let the Chone's bottom strip run past the Cuff's left side.
  - The Cuff is joined **outer line to outer line** (the user's rule): its top outer line butts the Chone's bottom outer line and the strips make the seam. The pattern's own rule (Cuff on the Chone's inner line) puts it 4.8 mm higher.
  - The Cuff's bottom is cut 11.2 mm so it ends level with the Palm's bottom (6.3 mm with the pattern's rule).
  - Images: `archives/renders/16oz-leather-cut.png`, `archives/renders/16oz-leather-cut-palm-over-chone.png` (`overlay_palm_16oz.py --cut` draws the Cuff as cut, so nothing shows below the Palm).
- **Palm cardboard template**: `../archives/dxf/Laces Boxing 16OZ - palm cardboard template - no lettering - 2mm x 60mm slots - studio top 10mm.dxf` ([`../scripts/palm_template_16oz.py`](../scripts/palm_template_16oz.py)), the 14 oz card's rules. The 16 oz palm draws its marks as solid double lines (the 14 oz as dashes), and has one more line, a curve from the thumb crotch to the right side, which gets slots too. The palm's holes were mirrored with the piece, so their stored centres are in a flipped coordinate system: the script takes each hole's centre from its drawn points. Image: `archives/renders/16oz-palm-cardboard-template-2mm-60mm.png`.
- **Mats** (12" x 24", 10 mm from the edges and between pieces, moved for Studio, by `scripts/leather_cut.py layout`): `../archives/dxf/Laces Boxing 16OZ - leather cut - right hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf` (Chone, Outside Thumb, Cuff, Thumb Panel) and `../archives/dxf/Laces Boxing 16OZ - leather cut - left hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf` (Palm, Inside Thumb). Images: `archives/renders/16oz-leather-cut-right-hand-chone-colour-12x24-10mm-edge-10mm-gap.png`, `archives/renders/16oz-leather-cut-left-hand-palm-colour-12x24-10mm-edge-10mm-gap.png`. They were then given hands; see the next section.

## Left and right hands, `dxf/16oz/` (2026-12-13)

The user asked for the 16 oz to be laid out like the 14 oz: `dxf/` now has `14oz/` and `16oz/`, each with `left/`, `right/`, `latest/` and `cardboard_patterns/` (the 14 oz files moved unchanged from `dxf/left|right|latest|cardboard_patterns`). [`../dxf/16oz/README.md`](../dxf/16oz/README.md) says what each 16 oz file is a copy of.

- **Hands, as on the 14 oz** (the user chose this): on every 14 oz hand sheet the Palm's thumb notch is on the opposite side to the Chone's thumb. The 16 oz sheet had the Palm and Inside Thumb mirrored to face the Chone (for the palm-over-Chone pictures), which is the mix the old 14 oz `+2cm` sheet had. The 16 oz Chone's thumb is on the left, as on the 14 oz right hand, so:
  - right-hand sheet: the widened file with the Palm and Inside Thumb mirrored back (each about its own centre), `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - right hand.dxf`;
  - left-hand sheet: that mirrored whole, lettering kept readable, `... - left hand.dxf` (`scripts/mirror_pieces_16oz.py ... sheet`).
- **Mats:** the Chone-colour mat laid out earlier is the right hand's and the palm-colour mat the left hand's; both were renamed with their hand. The other two are those mirrored whole (`scripts/mirror_hand.py mat`; the gaps and the design box are unchanged).
- **Items:** `scripts/split_items.py`, one piece per file.
- **Card:** one card for both hands, as for the 14 oz: as it is for the left palm, turned over for the right.
- The pictures that lay the Palm over the Chone (`16oz-palm-over-chone-*`, `16oz-leather-cut-palm-over-chone.png`) still use the widened file, with the Palm facing the Chone.

## Thumb seam, outer to outer (2026-12-13)

Like the 14 oz check (`archives/renders/thumb-seam-compare.png`), but outer line to outer line as the user asked, measured along the curve. The Inside Thumb's hooked edge has the notch's shape, so it is the edge compared.

| | Length |
| --- | --- |
| 16 oz Palm notch, outer line, corner to corner | 6.317" (160.4 mm) |
| 16 oz Inside Thumb hooked edge, outer line, tip to tip | 6.443" (163.7 mm) |
| **Difference** | **Inside Thumb 0.126" (3.2 mm) longer** |
| For comparison, 14 oz printer files, same way: Palm notch at 96% vs Thumb at 100% | 6.096" vs 6.282": Thumb 0.186" (4.7 mm) longer |

**Superseded 2026-12-21:** this compares cut edges. At the stitch line, 5 mm in, the Inside Thumb was 9.3 mm short, so it is now 106.5% (see [`../dxf/16oz/README.md`](../dxf/16oz/README.md)).

Image: `archives/renders/16oz-thumb-seam-compare.png`, made by `scripts/compare_thumb_seam_16oz.py`.

## Open questions

- **Make it the latest?** The user was asked the CLAUDE.md question and hasn't answered. A yes would replace the 14 oz pattern in `dxf/14oz/left/`, `dxf/14oz/right/` and `dxf/14oz/latest/` with a different glove, and would need a left and right version (mirroring). Confirm that's really what they want first.
- **Test print:** print a piece at 100% and measure it, to confirm the PDF-size decision.

## Files touched

| File | Change |
| --- | --- |
| `print/source/16oz-boxing-glove-patterns.pdf` | Added by the user (the source) |
| `archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf` | New: the traced pattern |
| `archives/dxf/README.md` | New row for it in "All files" |
| `scripts/pdf_scan_to_dxf.py` | New: the tracing script |
| `scripts/README.md` | New section "Importing a scanned pattern", and its command under "Commands" |
| `archives/renders/16oz-traced.png`, `archives/renders/16oz-traced-over-scan.png` | New images |
| `docs/16oz-pdf-trace.md` | This doc |
| `docs/README.md`, `print/README.md` | A row each pointing here |

## Using the script on another scanned PDF

The method is general, but the settings at the top of `pdf_scan_to_dxf.py` are for this PDF. Change them for a new one:

- `TILES`: which page is which `(column, row)`. Read the tile labels on each page.
- `MARK_X`, `MARK_Y`: corner-mark positions in page pixels for each column and row. Find them by looking for small cross-shaped blobs near each page corner.
- `RULER_BOTTOM`: the stitched-image row the scale bar ends above (0 if there's none).
- `LABELS`: each label's text, rough centre in stitched px, and rotation.
- `THRESH`, `DASH_BRIDGE`, and the size limits in `classify`, if the scan's resolution or line weights differ. Check them by measuring a few dashes, holes and gaps first.

Then check it as above: lines crossing the joins should meet, nearly all ink should be within a few px of a DXF line, and every cut line should be closed.
