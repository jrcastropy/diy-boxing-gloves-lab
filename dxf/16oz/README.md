# DXF patterns: 16 oz

Pattern files for the 16 oz lace-up boxing glove, traced from a scanned PDF (see [`../../docs/16oz-pdf-trace.md`](../../docs/16oz-pdf-trace.md)), in plain-text DXF with units in inches. The same layout as the 14 oz in [`../14oz/`](../14oz/README.md): one folder per hand, then one per machine. The archive files they're copies of are in [`../../archives/dxf/`](../../archives/dxf/README.md).

```
dxf/16oz/
  left/
    regular-printer/
      left-regular-printer.dxf
    cutting-machine/
      left-cutting-machine-chone-colour.dxf
      left-cutting-machine-palm-colour.dxf
      items/
        chone.dxf  outside-thumb.dxf  cuff.dxf  palm.dxf  inside-thumb.dxf  thumb-strap.dxf
  right/          (the same, for the right hand)
  latest/         copies of the six files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Palm, both hands
    thumb-cardboard-pattern.dxf   the same for the Inside Thumb
```

## Everything at 101.06%

On 2026-12-21 the whole 16 oz glove was scaled up evenly to 101.06%, so the Palm is 3 mm longer (281.7 to 284.7 mm): every piece on the cutting files and the printer sheets, linings included (`../../scripts/scale_all_16oz.py`). Not scaled: the thumb strap (1 × 6 cm) and the cards' slot sizes and gaps. Sizes in the older notes below are from before this.

## One Thumb size

The 16 oz uses the **same Inside Thumb on the printer and the cutting machine**. The 14 oz's machine files have their own scaling (see [`../14oz/README.md`](../14oz/README.md)).

Since 2026-12-21 it is **106.5% of the traced pattern's size** (106.53%: 190.5 × 95.2 mm as it lies on the mat). Sewn 5 mm from the edge, its stitch line is 165.9 mm against the Palm notch's 163.9 mm, so both tips reach the corners with 2 mm spare. (At 101.06% these are 167.9 and 165.6 mm, and the Thumb is 192.5 × 96.2 mm.) Before, it was 154.6 mm: 9.3 mm short. The older check (3.2 mm longer than the notch) compared the cut edges, not the stitch lines.

## No notches

Since 2026-12-21 the cut lines have no notches. The traced pattern had five small ones, about 3 mm deep: four on the Palm's sides, at the grip lines, and one at the top of the Chone. The user had them removed from the cutting files, the printer sheets and the palm card (`../../scripts/remove_notches_16oz.py`). Each is now a short straight edge across its mouth; nothing else changed. The other pieces never had any.

## Hands

Each hand is laid out like the 14 oz. The Palm's thumb notch is on the opposite side to the Chone's thumb, and the Inside Thumb goes with the Palm. The Cuff, Outside Thumb and Thumb Panel go with the Chone.

- **Right hand:** the Chone, Cuff and Outside Thumb as drawn, with the Chone's thumb on the left, as on the 14 oz right hand. The Palm and Inside Thumb face the way the PDF drew them.
- **Left hand:** the right hand mirrored.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full sheet for one hand: every piece (Palm, Cuff, Chone, Outside Thumb, Inside Thumb, Thumb Panel, Chone Lining, Palm Lining, Thumb Lining) with inner lines, holes and lettering.

| File | Copy of (in `../../archives/dxf/`) |
| --- | --- |
| `right/regular-printer/right-regular-printer.dxf` | `Laces Boxing 16OZ - all 101.06% - inside thumb 106.5%, no notches - right hand.dxf` |
| `left/regular-printer/left-regular-printer.dxf` | `Laces Boxing 16OZ - all 101.06% - inside thumb 106.5%, no notches - left hand.dxf` |

- **Since:** 2026-12-21; they replace copies of `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - <hand> hand.dxf`.
- **What's new:** the Inside Thumb, with its inner line, holes and lettering, is 106.5% of its old size, so it reaches both corners of the Palm's notch (`../../scripts/scale_thumb_16oz.py sheet`). It also moved 3 mm down to stay clear of the Thumb Lining. Nothing else changed. The Thumb Lining was not scaled.
- **Also new:** the whole sheet at 101.06%.
- **How the sheets were first made (2026-12-13):**
  - The right-hand sheet is `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf` with the Palm and Inside Thumb mirrored, each about its own centre (`../../scripts/mirror_pieces_16oz.py ... palm inside-thumb`). That sheet had them mirrored to face the Chone, for the palm-over-Chone pictures.
  - The left-hand sheet is the right-hand one mirrored whole (`mirror_pieces_16oz.py ... sheet`), with the lettering kept readable.
- **What was edited:** compared with the PDF trace:
  - The Cuff follows the Chone's right side, and the Chone's bottom-right corner is squared.
  - The Chone and Cuff are widened 0.72" (18.2 mm) on the right side only.
  - The Cuff is mirrored to go with the Chone.

  The details are in `../../docs/16oz-pdf-trace.md`.
- **What was deleted:** the notches: four on the Palm, one on the Chone.
- **Images:** `../../archives/renders/16oz-sheet-right-hand.png`, `../../archives/renders/16oz-sheet-left-hand.png` (`../../scripts/render_sheet.py`).

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Leather pieces only, **outer cut line only (no holes)**, at least 10 mm from the mat's edges and from the next piece. Moved for Silhouette Studio (top-left 10 mm in from the mat's top-left, y negative), so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces | Copy of (in `../../archives/dxf/`) |
| --- | --- | --- |
| `<hand>-cutting-machine-chone-colour.dxf` | Chone (upright), Outside Thumb, Cuff (no Thumb Panel) | `Laces Boxing 16OZ - leather cut - all 101.06% - no notches, no thumb panel - <hand> hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf` |
| `<hand>-cutting-machine-palm-colour.dxf` | Palm (turned 90°), Inside Thumb (turned 270°), thumb strap | `Laces Boxing 16OZ - leather cut - all 101.06% - inside thumb 106.5%, no notches, 1x6cm thumb strap - <hand> hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf` |

- **Since:** 2026-12-21. The Chone-colour mats replace copies of `Laces Boxing 16OZ - leather cut - <hand> hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf`, and differ only in the notch. The palm-colour mats replace copies of `Laces Boxing 16OZ - leather cut - <hand> hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf`.
- **What's new (palm colour):** the Inside Thumb is 106.5% of its old size (`../../scripts/scale_thumb_16oz.py mat`, then `mirror_hand.py mat` for the right hand). The Palm is the same, moved 5.8 mm down to keep the 10 mm gap. Added a 1 × 6 cm thumb strap (layer `thumb-strap`, `../../scripts/add_strap.py`) in the top corner, beside the Thumb's tip.
- **What's new (both colours):** all pieces at 101.06%. Without the Thumb Panel, the Chone-colour mat has a new layout: Cuff and Outside Thumb at the top, the Outside Thumb turned 95°, the Chone below.
- **How the mats were first made (2026-12-13):** one mat per leather colour per hand.
  - Laid out by `../../scripts/leather_cut.py layout` from `Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf`.
  - That gives the right-hand Chone-colour mat and the left-hand palm-colour mat. The other two are those mats mirrored whole (`../../scripts/mirror_hand.py mat`, as for the 14 oz).
- **What was edited** (by `../../scripts/leather_cut_16oz.py`):
  - **5 mm strips on both joins:** below the Chone's bottom edge and above the Cuff's top edge, and along the Chone's lower-left edge and the Outside Thumb's straight edge (the thumb seam).
  - **Cuff joined outer line to outer line:** the Cuff's top outer line butts the Chone's bottom outer line, and the strips make the seam.
  - **Cuff bottom cut 0.441" (11.2 mm)**, so it lines up with the Palm's bottom edge.
- **What was deleted:** the Thumb Panel (2026-12-21, not needed; it is still on the printer sheets), the five notches, the linings, every inner line, the holes (18 on the Palm, 2 on the Inside Thumb) and the lettering.
- **Images:**
  - `../../archives/renders/16oz-leather-cut-all-101.06-<hand>-hand-chone-colour-12x24-10mm-edge-10mm-gap.png`
  - `../../archives/renders/16oz-leather-cut-all-101.06-<hand>-hand-palm-colour-12x24-10mm-edge-10mm-gap.png`
  - `../../archives/renders/16oz-leather-cut-palm-over-chone.png`: the cut pieces joined as sewn, with the Cuff ending at the Palm's bottom.

### `items/`: one piece per file

`chone.dxf`, `outside-thumb.dxf`, `cuff.dxf` (Chone colour) and `palm.dxf`, `inside-thumb.dxf`, `thumb-strap.dxf` (palm colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left. Made by `../../scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `chone.dxf` | 9.793 × 16.106 in |
| `outside-thumb.dxf` | 6.598 × 6.572 in |
| `cuff.dxf` | 4.155 × 6.909 in |
| `palm.dxf` | 11.210 × 6.774 in |
| `inside-thumb.dxf` | 7.578 × 3.789 in |
| `thumb-strap.dxf` | 0.394 × 2.362 in |

## Cardboard patterns: `cardboard_patterns/`

The same marking lines as the 14 oz cards. One card for both hands: use it as it is for the left hand, and turn it over for the right. Slots are 2 mm wide and at least 3 mm from the edge. Left out: the inner seam line and all lettering. Made by `../../scripts/cards_16oz.py`.

### `palm-cardboard-pattern.dxf`

- **Copy of:** `../../archives/dxf/Laces Boxing 16OZ - palm cardboard template 101.06% - grip 23.1mm, strap, curved and centre lines, no notches - both hands, no lettering - studio top 10mm.dxf`
- **Since:** 2026-12-21; it replaces a copy of `Laces Boxing 16OZ - palm cardboard template - no lettering - 2mm x 60mm slots - studio top 10mm.dxf`.
- **What it is:** the Palm's outer cut line and, on layer `template-marks`, the 18 lace holes and these slots.
- **What's new:** a thumb strap line (10 mm, 3 cm up the left edge from the top grip line) and a 2 cm centre line at the top.
- **What was edited:**
  - The two inner grip lines are 23.1 mm apart, as on the current 14 oz card (were 30.2 mm). Each moved 3.7 mm towards the other.
  - The two rows of each grip line and of the U are 5 mm of card apart, 7 mm middle to middle (were about 4 mm). The grip rows are drawn straight.
  - The outline (apart from the notches), the lace holes and the curved line from the thumb crotch to the right side are the same.
- **What was deleted:** the four notches on the sides.
- **Images:** `../../archives/renders/16oz-palm-cardboard-template-101.06.png`, and `../../archives/renders/16oz-palm-card-before-vs-after.png` (against the card it replaced)

### `thumb-cardboard-pattern.dxf`

- **Copy of:** `../../archives/dxf/Laces Boxing 16OZ - thumb cardboard template 101.06% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf`
- **Since:** 2026-12-21; the first 16 oz Thumb card.
- **What it is:** the outline of the left hand's `items/inside-thumb.dxf`, the Thumb's 2 holes scaled with it, and three 10 mm slots: where the gather stitch starts, 8 cm along the outer edge from the long tip; the centre of the thumb; and where the thumb strap goes, 1 cm further along.
- **The centre mark** is 67.4% of the way along the outer edge, as on the 14 oz card. There it is beside a third hole, which the 16 oz Thumb doesn't have. It hasn't been checked on a sewn glove.
- **Image:** `../../archives/renders/16oz-thumb-cardboard-template-101.06.png`

## `latest/`

Byte-for-byte copies of the six files above, in one folder: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-colour.dxf`, `right-cutting-machine-palm-colour.dxf`.
