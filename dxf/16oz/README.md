# DXF patterns: 16 oz

Pattern files for the 16 oz lace-up boxing glove, traced from a scanned PDF (see [`../../docs/16oz-pdf-trace.md`](../../docs/16oz-pdf-trace.md)), in plain-text DXF with units in inches. The same layout as the 14 oz in [`../14oz/`](../14oz/README.md): one folder per hand, then one per machine.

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
    palm-cardboard-pattern.dxf    cardboard marking template for the Palm, left hand
    thumb-cardboard-pattern.dxf   the same for the Inside Thumb
    mould-1-cardboard-pattern.dxf  the outline of foam Mould 1, left hand
```

## Sizes

The regular printer and the cutting machine use the same sizes. The size of every piece is in [`../../docs/size-chart.md`](../../docs/size-chart.md).

The Inside Thumb is made to reach both corners of the Palm's thumb notch when sewn 5 mm from the edge: at that line the Thumb is 167.9 mm and the notch 165.6 mm.

## No notches

Since 2026-12-21 the cut lines have no notches. The traced pattern had five small ones, about 3 mm deep: four on the Palm's sides, at the grip lines, and one at the top of the Chone. The user had them removed from the cutting files, the printer sheets and the palm card (`../../scripts/remove_notches_16oz.py`). Each is now a short straight edge across its mouth; nothing else changed. The other pieces never had any.

## Hands

Each hand is laid out like the 14 oz: the palm's thumb notch is on the same side as the Chone's thumb: on the right in the left hand's files, on the left in the right hand's. The Inside Thumb goes with the Palm. Foam Mould 1's thumb is on that side too. When cutting leather, one of the two colours goes smooth side up and the other smooth side down, or the palm and the Chone won't match when sewn. The Cuff, Outside Thumb and Thumb Panel go with the Chone.

- **Right hand:** the Chone, Cuff and Outside Thumb as drawn, with the Chone's thumb on the left, as on the 14 oz right hand.
- **Left hand:** the right hand mirrored.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full sheet for one hand: every piece (Palm, Cuff, Chone, Outside Thumb, Inside Thumb, Thumb Panel, Chone Lining, Palm Lining, Thumb Lining, foam Mould 1) with inner lines, holes and lettering.

The left hand's leather pieces are the mirror of the right's.

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Leather pieces only, **outer cut line only (no holes)**, at least 10 mm from the mat's edges and from the next piece. Moved for Silhouette Studio (top-left 10 mm in from the mat's top-left, y negative), so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces |
| --- | --- |
| `<hand>-cutting-machine-chone-colour.dxf` | Chone (upright), Outside Thumb, Cuff (no Thumb Panel) |
| `<hand>-cutting-machine-palm-colour.dxf` | Palm (turned 90°), Inside Thumb (turned 270°), thumb strap (1 × 6 cm) |

- **How they join:** the Cuff's top meets the Chone's bottom outer line to outer line, and the Outside Thumb's straight edge meets the Chone's lower-left edge the same way. Each side has a 5 mm strip for the seam.
- **Cuff:** its bottom lines up with the Palm's bottom edge.
- **Pictures:** [`../../images/16oz/`](../../images/16oz/)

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

The same marking lines as the 14 oz cards. The cards are drawn for the left hand. There are no right-hand cards yet. Slots are 2 mm wide and at least 3 mm from the edge. Left out: the inner seam line and all lettering. Made by `../../scripts/cards_16oz.py`.

### `palm-cardboard-pattern.dxf`

The Palm's outer cut line, the 18 lace holes, and slots for: the thumb strap (10 mm, 3 cm up the left edge from the top grip line), the grip lines (the two inner ones 23.1 mm apart), the U, the curved line from the thumb crotch to the right side, and a 2 cm centre line at the top. Double rows have 5 mm of card between them.

### `thumb-cardboard-pattern.dxf`

The outline of `items/inside-thumb.dxf`, the Thumb's 2 holes, and three 10 mm slots: where the gather stitch starts, 8 cm along the outer edge from the long tip; the centre of the thumb; and where the thumb strap goes, 1 cm further along. The centre mark hasn't been checked on a sewn glove.

### `mould-1-cardboard-pattern.dxf`

The outline of foam Mould 1, 301.4 × 316.6 mm, to draw round on the foam. No slots or holes. It is too wide to sit 10 mm in from both sides of the 12" mat, so cut it by hand from the print, `../../print/16oz/mould-1.pdf`. Made by `../../scripts/add_mould_16oz.py`.

Mould 1 is the only 16 oz foam mould. It isn't in the cutting-machine files.

## `latest/`

Byte-for-byte copies of the six files above, in one folder: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-colour.dxf`, `right-cutting-machine-palm-colour.dxf`.
