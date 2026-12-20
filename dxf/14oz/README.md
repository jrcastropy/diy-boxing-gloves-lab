# DXF patterns: 14 oz

Pattern files for the 14 oz lace-up boxing glove, in plain-text DXF with units in inches. The current files are in one folder per hand, then one folder per machine. Everything older is in [`../archives/`](../archives/), with its own [README](../archives/README.md).

```
dxf/14oz/
  left/
    regular-printer/
      left-regular-printer.dxf
    cutting-machine/
      left-cutting-machine-chone-body-colour.dxf
      left-cutting-machine-chone-thumb-and-cuff-colour.dxf
      left-cutting-machine-palm-colour.dxf
      items/
        palm.dxf  thumb.dxf  thumb-strap.dxf  chone-body.dxf  chone-thumb.dxf  chone-cuff.dxf
  right/          (the same, for the right hand)
  latest/         copies of the eight files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Front Palm, both hands
    thumb-cardboard-pattern.dxf   cardboard marking template for the Thumb, both hands
```

The 16 oz glove has the same layout in [`../16oz/`](../16oz/README.md). Older and working DXFs of both are in `../archives/`.

## Sizes: printer and cutting machine

The two sets are different sizes since 2026-12-19. **Don't mix pieces from one with pieces from the other.**

| Machine | Thumb | Thumb seam edge (tip to tip) | Palm's thumb notch | Everything else |
| --- | --- | --- | --- | --- |
| Regular printer (A4, cut by hand) | 100% | 159.6 mm | 154.8 mm | 100% (Front Palm at 96% of the original drawing) |
| Cutting machine (Silhouette Cameo 4 Plus) | 106.3% | 169.6 mm | 167.7 mm | Front Palm **108.3%** of the printer's; Chone body, Chone thumb and Chone Cuff **109.6%** (108.3%, then 1.2% more) |

How the machine sizes came about (all 2026-12-19): the machine's Thumb was first made 105% because a 100% one seemed 8 mm short of the palm's notch. Cut again on the machine, the 105% Thumb was much too big for the notch, as the file lengths say (167.6 against 154.8 mm). So everything else was scaled up to 108.3%, which made the notch match. Then the Thumb was made 1.2% bigger, to have 2 mm spare on that seam for cutting and sewing errors, and the Chone and Cuff followed by the same 1.2%. These sizes have not been cut or sewn yet.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full pattern sheet for one hand: every piece (Front Palm, linings, Chone, Chone Cuff, Thumb, Thumb Panel, the foam Moulds, the Cuff Mould) with inner lines, holes, dash marks, lettering and the scale bar. Thumb at 100%.

| File | Copy of (in `../archives/`) |
| --- | --- |
| `left/regular-printer/left-regular-printer.dxf` | `Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm - left hand.dxf` |
| `right/regular-printer/right-regular-printer.dxf` | `Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm - right hand.dxf` |

- **Since:** 2026-12-01, replacing `../archives/latest.dxf` (the `+2cm` sheet, which had a right-hand Chone set and a left-hand palm set on one sheet).
- **What's new:** one sheet per hand. On the right-hand sheet the Front Palm and Thumb are mirrored so every piece is for the right hand; the left-hand sheet is the right one mirrored whole, with the lettering flipped back so it reads normally.
- **What was edited:** only the mirroring, and on the right sheet the Thumb is slid 0.98" left to clear the Chone. Sizes are unchanged from the `+2cm` sheet.
- **What was deleted:** nothing.
- **A4 print:** `../../print/mould1-smoothed-thumb+0.75in+2cm-A4-tiled-butt.pdf` (made from the `+2cm` sheet, so its Front Palm and Thumb are drawn for the left hand; flip them for the right).

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour, **three colours**. Only the leather pieces, **outer cut line only (no holes)**, 10 mm from the mat's edges and between pieces. Moved for Silhouette Studio: y runs negative, so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces | Copy of (in `../archives/`) |
| --- | --- | --- |
| `<hand>-cutting-machine-chone-body-colour.dxf` | Chone body (upright) | `Laces Boxing 14OZ - leather cut - <hand> hand - chone body colour 12x24 - 109.6% - studio top 10mm edge 10mm gap - outer edge only.dxf` |
| `<hand>-cutting-machine-chone-thumb-and-cuff-colour.dxf` | Chone thumb, Chone Cuff | `Laces Boxing 14OZ - leather cut - <hand> hand - chone thumb and cuff colour 12x24 - 109.6% - studio top 10mm edge 10mm gap - outer edge only.dxf` |
| `<hand>-cutting-machine-palm-colour.dxf` | Front Palm (upright), Thumb (beside the palm), thumb strap (above the Thumb) | `Laces Boxing 14OZ - leather cut - <hand> hand - palm colour 12x24 - all 108.3% - thumb seam +2mm - 1x4cm thumb strap - studio top 10mm edge 10mm gap - outer edge only.dxf` |

### The two Chone mats

- **Since:** 2026-12-20, replacing the single Chone-colour mat, `<hand>-cutting-machine-chone-colour.dxf` (a copy of `../archives/Laces Boxing 14OZ - leather cut - <hand> hand - chone colour 12x24 - all 108.3% then chone and cuff +1.2% - studio top 3mm edge 3mm gap - outer edge only.dxf`).
- **What's new:** the Chone body has its own leather colour; the Chone thumb and Chone Cuff share another.
- **What was edited:** only the layout (`scripts/pack_mat.py`), back to 10 mm spacing from 3 mm. The Cuff is turned 90° and the Chone thumb 180° from how they sat on the replaced mat, or the mirror of that on the right hand. Sizes and shapes are unchanged. The right hand is the left mirrored whole (`scripts/mirror_hand.py mat`).
- **What was deleted:** the Thumb Panel (not needed). It's still on the regular-printer sheets.
- **Good to know:** the Cuff's bottom is about 1.5 mm lower than the Front Palm's; trim it after sewing. The join strips are 5.5 mm.
- **Images:** `../../renders/leather-cut-<hand>-hand-chone-body-colour-12x24-109.6-10mm-edge-10mm-gap.png`, `../../renders/leather-cut-<hand>-hand-chone-thumb-and-cuff-colour-12x24-109.6-10mm-edge-10mm-gap.png`, and `../../renders/14oz-palm-over-chone-chone+1.2.png` (palm over Chone)

### The palm mat

- **Since:** 2026-12-19, replacing that day's first 108.3% mat (`... - all 108.3% except thumb - studio top ...` in `../archives/`), which replaced the 2026-12-01 mats, kept in `../archives/cut files - thumb 105% - outer edge only/`.
- **What's new:** a **1 × 4 cm thumb strap** (layer `thumb-strap`) that ties the Thumb to the Chone; the Thumb's seam edge is 2 mm longer than the palm's notch, as spare.
- **What was edited:** Thumb scaled 101.19% as a whole (`scripts/scale_thumb.py mat`), moved about 1 mm to keep the gap; strap added (`scripts/add_strap.py`). The Front Palm is unchanged.
- **What was deleted:** nothing.
- **Image:** `../../renders/leather-cut-<hand>-hand-palm-colour-12x24-all-108.3-thumb-seam+2mm-1x4cm-thumb-strap-10mm-edge-10mm-gap.png`

### Foam moulds

- **Foam moulds to go with this leather** (the ones on the regular-printer sheets are too small for this leather): at 108.3%, `../archives/Laces Boxing 14OZ - foam moulds 108.3% - <hand> hand.dxf`, A4 prints `../../print/mould1-108.3-left-hand-A4-tiled-butt.pdf`, `mould2-108.3-...` and `cuff-mould-108.3-left-hand-A4.pdf`. The linings are not scaled (not needed).

### `items/`: one piece per file

`palm.dxf`, `thumb.dxf`, `thumb-strap.dxf` (palm colour), `chone-body.dxf` (its own colour) and `chone-thumb.dxf`, `chone-cuff.dxf` (the third colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left (x = 10 mm, y = −10 mm). Made by `scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `palm.dxf` | 7.010 × 12.085 in |
| `thumb.dxf` | 4.029 × 6.543 in |
| `thumb-strap.dxf` | 0.394 × 1.575 in |
| `chone-body.dxf` | 9.385 × 17.063 in |
| `chone-thumb.dxf` | 6.237 × 6.674 in |
| `chone-cuff.dxf` | 6.723 × 5.228 in |

## Cardboard patterns: `cardboard_patterns/`

Cardboard marking templates, cut on the Cameo 4 Plus. The leather is cut with its outer line only; lay the card on the cut piece, edges matching, and trace through the slots and holes with a ballpoint pen.

### `palm-cardboard-pattern.dxf`

- **Copy of:** `../archives/Laces Boxing 14OZ - palm cardboard template 108.3% - strap, grip, straight and centre lines - both hands, no lettering - studio top 10mm.dxf`
- **Since:** 2026-12-20, replacing `../archives/Laces Boxing 14OZ - palm cardboard template 108.3% - both hands, no lettering - studio top 10mm.dxf`.
- **What it is:** the Front Palm's outer cut line, exactly as in `left/cutting-machine/items/palm.dxf` (7.010 × 12.085 in, top-left 10 mm in from the mat's top-left). Inside it, on layer `template-marks`: slots 2.17 mm wide along the marking lines, and the palm's holes (0.122").
- **What's new** (fingertips up, left hand):
  - thumb strap line: 10 mm long, 3 cm up the left edge from the top grip line;
  - a second row for each of the two grip lines, above the top one and below the bottom one, with 5 mm of card between the rows;
  - one straight line through the three circles on the right, from edge to edge, left out between the U's two sides;
  - centre line: 2 cm long, through the top hole.
- **What was edited:** the outer row of the double U is 2.6 mm further out, for 5 mm of card between the rows. The top hole and the three circles are now part of the new slots.
- **What was deleted:** nothing else.
- **Good to know:** only 1.3 mm of card is left between the bottom grip row and the three holes below it.
- **One card for both hands:** use it as it is for the left palm, turned over for the right. The outline only lines up with the cut leather one way, so it has no lettering.
- **Left out:** the inner seam line and all lettering.
- **Image:** `../../renders/14oz-palm-cardboard-template-108.3-marks.png`
- **Made by:** `../../scripts/palm_card_lines.py`, from the replaced card.

### `thumb-cardboard-pattern.dxf`

- **Copy of:** `../archives/Laces Boxing 14OZ - thumb cardboard template 106.3% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf`
- **Since:** 2026-12-20; it replaces nothing.
- **What it is:** the Thumb's outer cut line, exactly as in `left/cutting-machine/items/thumb.dxf` (4.029 × 6.543 in, top-left 10 mm in from the mat's top-left). Inside it, on layer `template-marks`: the Thumb's 3 holes (0.124"), and three slots, 2 × 10 mm, starting 3 mm in from the edge:
  - gather stitch start: 8 cm along the edge from the long tip;
  - centre of the thumb: beside the lower-left hole;
  - thumb strap: 1 cm further along the edge from the centre line.
- **One card for both hands:** use it as it is for the left Thumb, turned over for the right.
- **Left out:** the inner seam line and all lettering.
- **Image:** `../../renders/14oz-thumb-cardboard-template-106.3-marks.png`
- **Made by:** `../../scripts/thumb_template.py ... --marks`

## `latest/`

Byte-for-byte copies of the eight files above, so they're all in one place: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-body-colour.dxf`, `left-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-body-colour.dxf`, `right-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `right-cutting-machine-palm-colour.dxf`. When a current file is replaced, its copy here is replaced too.
