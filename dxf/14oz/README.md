# DXF patterns: 14 oz

Pattern files for the 14 oz lace-up boxing glove, in plain-text DXF with units in inches. The current files are in one folder per hand, then one folder per machine. Everything older is in [`../archives/`](../archives/), with its own [README](../archives/README.md).

```
dxf/14oz/
  left/
    regular-printer/
      left-regular-printer.dxf
    cutting-machine/
      left-cutting-machine-chone-colour.dxf
      left-cutting-machine-palm-colour.dxf
      items/
        palm.dxf  thumb.dxf  chone-body.dxf  chone-thumb.dxf  chone-cuff.dxf  thumb-panel.dxf
  right/          (the same, for the right hand)
  latest/         copies of the six files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Front Palm, both hands
```

The 16 oz glove has the same layout in [`../16oz/`](../16oz/README.md). Older and working DXFs of both are in `../archives/`.

## Two Thumb sizes, both correct

| Machine | Thumb | Seam edge (tip to tip) |
| --- | --- | --- |
| Regular printer (A4, cut by hand) | **100%**, 6.216" × 3.686" | 159.6 mm |
| Cutting machine (Silhouette Cameo 4 Plus) | **105.01%**, 6.53" × 3.87" | 167.6 mm |

Printed at 100%, the Thumb is the right size. Cut at 100% on the machine, it came out 8 mm short of the Front Palm's thumb notch when sewn edge to edge, so the machine files use 105%. Both are intended; don't change one to match the other. Everything else is the same size in both: the Front Palm is at 96%.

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

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Only the leather pieces, **outer cut line only (no holes)**. Every piece is at least 10 mm from the mat's edges and 10 mm from the next piece. Moved for Silhouette Studio: y runs negative, so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces | Copy of (in `../archives/cut files - thumb 105% - outer edge only/`) |
| --- | --- | --- |
| `<hand>-cutting-machine-chone-colour.dxf` | Chone body (upright), Chone thumb (upright), Chone Cuff (turned 90°), Thumb Panel (lying flat) | left: `Laces Boxing 14OZ - leather cut - left hand - chone colour 12x24 - studio top 10mm edge 10mm gap - outer edge only.dxf`; right: `... - right hand - chone colour 12x24 - studio top 10mm edge 10mm gap - outer edge only.dxf` |
| `<hand>-cutting-machine-palm-colour.dxf` | Front Palm (90°), Thumb at 105% (below the palm) | `Laces Boxing 14OZ - leather cut - <hand> hand - palm colour 12x24 - thumb 105% - studio top 10mm edge 10mm gap - outer edge only.dxf` |

- **Since:** 2026-12-01, replacing `../archives/latest-cutting-machine-chone-colour-12x24.dxf` and the two `latest-cutting-machine-palm-colour-*` files.
- **What's new:** one folder per hand (both hands were already there as separate mats). The Thumb is at 105%. Only the 12"×24" mat is used: with the 105% Thumb and 10 mm spacing, the palm colour doesn't fit the 14"×15" mat. The bigger Thumb sits below the palm, so the palm-colour design starts 4.41" down the mat.
- **What was edited** (from the printer sheet, by `scripts/leather_cut.py`, `scale_thumb.py` and `mirror_hand.py`):
  - The Chone is split from the thumb notch to the bottom corner, with 5 mm added on both sides of the cut.
  - 5 mm is added below the Chone's bottom edge and above the Cuff's top edge.
  - 0.32" (8.1 mm) is cut off the Cuff's bottom so it lines up with the Front Palm's bottom edge.
  - The Thumb is scaled 105.01% about its centre.
- **What was deleted:** every hole (30 on the palm mat, 1 on the Chone mat), inner lines, the palm's dash marks, the lettering, the moulds, the linings and the scale bar.
- **Images:** `../../renders/outer-edge-only/` (same names as the archive files, `.png`)

### `items/`: one piece per file

`palm.dxf`, `thumb.dxf` (palm colour) and `chone-body.dxf`, `chone-thumb.dxf`, `chone-cuff.dxf`, `thumb-panel.dxf` (Chone colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left (x = 10 mm, y = −10 mm). Made by `scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `palm.dxf` | 11.159 × 6.472 in |
| `thumb.dxf` | 6.466 × 3.981 in |
| `chone-body.dxf` | 8.563 × 15.569 in |
| `chone-thumb.dxf` | 5.691 × 6.090 in |
| `chone-cuff.dxf` | 4.771 × 6.134 in |
| `thumb-panel.dxf` | 7.315 × 0.451 in |

## Cardboard patterns: `cardboard_patterns/`

Cardboard marking templates, cut on the Cameo 4 Plus. The leather is cut with its outer line only; lay the card on the cut piece, edges matching, and trace through the slots and holes with a ballpoint pen.

### `palm-cardboard-pattern.dxf`

- **Copy of:** `../archives/Laces Boxing 14OZ - palm cardboard template - both hands, no lettering - 2mm x 60mm slots - studio top 10mm.dxf`
- **Since:** 2026-12-05 (the first cardboard pattern; replaces nothing).
- **What it is:** the Front Palm's outer cut line, exactly as in `left/cutting-machine/items/palm.dxf` (11.159 × 6.472 in, top-left 10 mm in from the mat's top-left, so it opens on the mat in Studio like the leather palm). Inside it, on layer `template-marks`: **slots 2 mm wide and about 60 mm long** (30–65 mm, equal along each line, with 4 mm of card between them) along the palm's two straight lines across the top (2 slots each, stopping 3 mm before the edge) and both U-shaped rows round the lace slot (6 and 7 slots, the inner row's gaps beside the middle of the outer row's slots), and **all 30 holes** at their own size (0.113").
- **One card for both hands:** use it as it is for the left palm, turned over for the right. The outline only lines up with the cut leather one way, so it has no lettering.
- **Left out:** the inner seam line and all lettering.
- **Image:** `../../renders/palm-cardboard-template-2mm-60mm.png`
- **Made by:** `../../scripts/palm_template.py` (from the left-hand regular-printer sheet and `items/palm.dxf`).

## `latest/`

Byte-for-byte copies of the six files above, so they're all in one place: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-colour.dxf`, `right-cutting-machine-palm-colour.dxf`. When a current file is replaced, its copy here is replaced too.
