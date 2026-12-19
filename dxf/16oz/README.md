# DXF patterns: 16 oz

Pattern files for the 16 oz lace-up boxing glove, traced from a scanned PDF (see [`../../docs/16oz-pdf-trace.md`](../../docs/16oz-pdf-trace.md)), in plain-text DXF with units in inches. The same layout as the 14 oz in [`../14oz/`](../14oz/README.md): one folder per hand, then one per machine. The archive files they're copies of are in [`../archives/`](../archives/README.md).

```
dxf/16oz/
  left/
    regular-printer/
      left-regular-printer.dxf
    cutting-machine/
      left-cutting-machine-chone-colour.dxf
      left-cutting-machine-palm-colour.dxf
      items/
        chone.dxf  outside-thumb.dxf  cuff.dxf  thumb-panel.dxf  palm.dxf  inside-thumb.dxf
  right/          (the same, for the right hand)
  latest/         copies of the six files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Palm, both hands
```

## One Thumb size

Unlike the 14 oz, the 16 oz uses the **same Inside Thumb on the printer and the cutting machine**, at the pattern's size. The 14 oz's machine files have their own scaling (see [`../14oz/README.md`](../14oz/README.md)). The 16 oz Inside Thumb's hook is 3.2 mm longer than the Palm's notch, outer line to outer line (`../../renders/16oz-thumb-seam-compare.png`), so it isn't scaled.

## Hands

Each hand is laid out like the 14 oz. The Palm's thumb notch is on the opposite side to the Chone's thumb, and the Inside Thumb goes with the Palm. The Cuff, Outside Thumb and Thumb Panel go with the Chone.

- **Right hand:** the Chone, Cuff and Outside Thumb as drawn, with the Chone's thumb on the left, as on the 14 oz right hand. The Palm and Inside Thumb face the way the PDF drew them.
- **Left hand:** the right hand mirrored.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full sheet for one hand: every piece (Palm, Cuff, Chone, Outside Thumb, Inside Thumb, Thumb Panel, Chone Lining, Palm Lining, Thumb Lining) with inner lines, holes and lettering.

| File | Copy of (in `../archives/`) |
| --- | --- |
| `right/regular-printer/right-regular-printer.dxf` | `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - right hand.dxf` |
| `left/regular-printer/left-regular-printer.dxf` | `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - left hand.dxf` |

- **Since:** 2026-12-13, the first 16 oz files here; they replace nothing.
- **What's new:** one sheet per hand.
  - The right-hand sheet is `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf` with the Palm and Inside Thumb mirrored, each about its own centre (`../../scripts/mirror_pieces_16oz.py ... palm inside-thumb`). That sheet had them mirrored to face the Chone, for the palm-over-Chone pictures.
  - The left-hand sheet is the right-hand one mirrored whole (`mirror_pieces_16oz.py ... sheet`), with the lettering kept readable.
- **What was edited:** compared with the PDF trace:
  - The Cuff follows the Chone's right side, and the Chone's bottom-right corner is squared.
  - The Chone and Cuff are widened 0.72" (18.2 mm) on the right side only.
  - The Cuff is mirrored to go with the Chone.

  The details are in `../../docs/16oz-pdf-trace.md`.
- **What was deleted:** nothing.
- **Images:** `../../renders/16oz-sheet-right-hand.png`, `../../renders/16oz-sheet-left-hand.png` (`../../scripts/render_sheet.py`).

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Leather pieces only, **outer cut line only (no holes)**, at least 10 mm from the mat's edges and from the next piece. Moved for Silhouette Studio (top-left 10 mm in from the mat's top-left, y negative), so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces | Copy of (in `../archives/`) |
| --- | --- | --- |
| `<hand>-cutting-machine-chone-colour.dxf` | Chone (upright), Outside Thumb, Cuff, Thumb Panel (each turned 90°) | `Laces Boxing 16OZ - leather cut - <hand> hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf` |
| `<hand>-cutting-machine-palm-colour.dxf` | Palm (turned 90°), Inside Thumb (turned 270°) | `Laces Boxing 16OZ - leather cut - <hand> hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf` |

- **Since:** 2026-12-13, the first 16 oz files here; they replace nothing.
- **What's new:** the 16 oz cut for the cutting machine, one mat per leather colour per hand.
  - Laid out by `../../scripts/leather_cut.py layout` from `Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf`.
  - That gives the right-hand Chone-colour mat and the left-hand palm-colour mat. The other two are those mats mirrored whole (`../../scripts/mirror_hand.py mat`, as for the 14 oz).
- **What was edited** (by `../../scripts/leather_cut_16oz.py`):
  - **5 mm strips on both joins:** below the Chone's bottom edge and above the Cuff's top edge, and along the Chone's lower-left edge and the Outside Thumb's straight edge (the thumb seam).
  - **Cuff joined outer line to outer line:** the Cuff's top outer line butts the Chone's bottom outer line, and the strips make the seam.
  - **Cuff bottom cut 0.441" (11.2 mm)**, so it lines up with the Palm's bottom edge.
- **What was deleted:** the linings, every inner line, the holes (18 on the Palm, 2 on the Inside Thumb) and the lettering.
- **Images:**
  - `../../renders/16oz-leather-cut-<hand>-hand-<chone|palm>-colour-12x24-10mm-edge-10mm-gap.png`
  - `../../renders/16oz-leather-cut-palm-over-chone.png`: the cut pieces joined as sewn, with the Cuff ending at the Palm's bottom.

### `items/`: one piece per file

`chone.dxf`, `outside-thumb.dxf`, `cuff.dxf`, `thumb-panel.dxf` (Chone colour) and `palm.dxf`, `inside-thumb.dxf` (palm colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left. Made by `../../scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `chone.dxf` | 9.690 × 15.936 in |
| `outside-thumb.dxf` | 6.069 × 6.943 in |
| `cuff.dxf` | 4.111 × 6.836 in |
| `thumb-panel.dxf` | 0.433 × 6.959 in |
| `palm.dxf` | 11.092 × 6.702 in |
| `inside-thumb.dxf` | 7.038 × 3.519 in |

## Cardboard patterns: `cardboard_patterns/`

### `palm-cardboard-pattern.dxf`

- **Copy of:** `../archives/Laces Boxing 16OZ - palm cardboard template - no lettering - 2mm x 60mm slots - studio top 10mm.dxf`
- **Since:** 2026-12-13; it replaces nothing.
- **What it is:** the same rules as the 14 oz card. The Palm's outer cut line, and on layer `template-marks`:
  - slots 2 mm wide and about 60 mm long, with 4 mm of card between them, along the two double lines across the top, both rows of the U round the lace slot, and the curved line from the thumb crotch to the right side;
  - close pairs of lines are staggered;
  - every slot is at least 3 mm from the edge;
  - all 18 lace holes, at their own size.
- **One card for both hands:** use it as it is for the left palm, and turn it over for the right. It's drawn upright, not turned as on the mat.
- **Left out:** the inner seam line and all lettering.
- **Image:** `../../renders/16oz-palm-cardboard-template-2mm-60mm.png`
- **Made by:** `../../scripts/palm_template_16oz.py`.

## `latest/`

Byte-for-byte copies of the six files above, in one folder: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-colour.dxf`, `right-cutting-machine-palm-colour.dxf`.
