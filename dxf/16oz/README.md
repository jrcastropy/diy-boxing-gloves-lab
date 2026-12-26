# DXF patterns: 16 oz

Pattern files for the 16 oz lace-up boxing glove, traced from a scanned PDF (see [`../../docs/16oz-pdf-trace.md`](../../docs/16oz-pdf-trace.md)), in plain-text DXF with units in inches. The same layout as the 14 oz in [`../14oz/`](../14oz/README.md): one folder per hand, then one per machine.

```
dxf/16oz/
  left/
    regular-printer/
      left-regular-printer.dxf
    cutting-machine/
      left-cutting-machine-chone-body-colour.dxf
      left-cutting-machine-chone-thumb-and-cuff-colour.dxf
      left-cutting-machine-palm-colour.dxf
      items/
        chone.dxf  outside-thumb.dxf  cuff.dxf  palm.dxf  inside-thumb.dxf  thumb-strap.dxf  finger-pad.dxf
  right/          (the same, for the right hand)
  latest/         copies of the eight files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Palm, left hand
    thumb-cardboard-pattern.dxf   the same for the Inside Thumb, left hand
    right-palm-cardboard-pattern.dxf, right-thumb-cardboard-pattern.dxf  the same two for the right hand
    mould-1-cardboard-pattern.dxf  the outline of foam Mould 1, left hand
    cuff-mould-cardboard-pattern.dxf  the outline of the foam Cuff Mould, left hand
  foam_moulds/
    cuff-mould.dxf                foam Cuff Mould, left hand: top edge 136.8 mm, the same as Mould 1's bottom edge; 87 mm high; its right side follows the Palm's, 5 mm in. Made by `../../scripts/cuff_mould_16oz.py`
```

## Sizes

The regular printer and the cutting machine use the same sizes. Since 2026-12-25 the Palm is as tall as the 14 oz cutting-machine Palm, 288.6 mm. The size of every piece is in [`../../docs/size-chart.md`](../../docs/size-chart.md).

The Inside Thumb is 92.9 × 185.7 mm, about 3 mm longer than the Palm's thumb notch when sewn. In the files, 5 mm in from the edge, the Thumb is 161.4 mm and the notch 167.8 mm.

## No notches

Since 2026-12-21 the cut lines have no notches. The traced pattern had five small ones, about 3 mm deep: four on the Palm's sides, at the grip lines, and one at the top of the Chone. The user had them removed from the cutting files, the printer sheets and the palm card (`../../scripts/remove_notches_16oz.py`). Each is now a short straight edge across its mouth; nothing else changed. The other pieces never had any.

## Hands

As on the 14 oz, the palm and everything in its colour (Thumb, thumb strap, finger pad) face the opposite way from the Chone, because they are sewn good sides together. Fingers up, the palm's notch is on the left in the left hand's files and on the right in the right hand's; the Chone's thumb is on the other side. The foam moulds' and linings' thumb sides are on the Chone thumb's side. **Cut every colour smooth side up.**

- **Right hand:** the Chone, Cuff and Outside Thumb as drawn, with the Chone's thumb on the left, as on the 14 oz right hand. The Palm's notch is on the right.
- **Left hand:** the right hand mirrored.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full sheet for one hand: every piece (Palm, Cuff, Chone, Outside Thumb, Inside Thumb, Thumb Panel, Chone Lining, Palm Lining, Thumb Lining, foam Mould 1, foam Cuff Mould) with inner lines, holes and lettering.

The left hand's leather pieces are the mirror of the right's.

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Leather pieces only, **outer cut line only (no holes)**, at least 10 mm from the mat's edges and from the next piece. Moved for Silhouette Studio (top-left 10 mm in from the mat's top-left, y negative), so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces |
| --- | --- |
| `<hand>-cutting-machine-chone-body-colour.dxf` | Chone body (upright) |
| `<hand>-cutting-machine-chone-thumb-and-cuff-colour.dxf` | Outside Thumb, Cuff (no Thumb Panel) |
| `<hand>-cutting-machine-palm-colour.dxf` | Palm and Inside Thumb (both upright), thumb strap (10.1 × 60.8 mm), finger pad (below them) |

- **How they join:** the Cuff's top meets the Chone's bottom outer line to outer line, and the Outside Thumb's straight edge meets the Chone's lower-left edge the same way. Each side has a 5 mm strip for the seam.
- **Cuff:** its bottom lines up with the Palm's bottom edge. On the thumb side the Palm follows the Cuff's edge below the notch. On the lace side the Palm stays 3.7 mm inside the Cuff and Chone, from the bottom to about 21 cm up.
- **Finger pad:** a half circle of 6 cm radius, 120 × 60 mm, that the four fingers rest on inside the glove. The same for both hands and both sizes. Made by `../../scripts/add_finger_pad.py`.
- **Pictures:** [`../../images/16oz/`](../../images/16oz/)

### `items/`: one piece per file

`chone.dxf` (Chone body colour), `outside-thumb.dxf`, `cuff.dxf` (Chone thumb and Cuff colour) and `palm.dxf`, `inside-thumb.dxf`, `thumb-strap.dxf`, `finger-pad.dxf` (palm colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left. Made by `../../scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `chone.dxf` | 9.924 × 16.321 in |
| `outside-thumb.dxf` | 6.596 × 6.744 in |
| `cuff.dxf` | 4.210 × 7.001 in |
| `palm.dxf` | 6.864 × 11.360 in |
| `inside-thumb.dxf` | 3.657 × 7.313 in |
| `thumb-strap.dxf` | 0.399 × 2.394 in |
| `finger-pad.dxf` | 4.724 × 2.362 in |

## Cardboard patterns: `cardboard_patterns/`

The same marking lines as the 14 oz cards. The cards are drawn for the left hand. The Palm and Thumb also have right-hand ones, `right-palm-cardboard-pattern.dxf` and `right-thumb-cardboard-pattern.dxf`. Lay a card on the leather's smooth side. Slots are 2 mm wide and at least 3 mm from the edge. Left out: the inner seam line and all lettering. Made by `../../scripts/cards_16oz.py`, then scaled with the glove.

### `palm-cardboard-pattern.dxf`

The Palm's outer cut line, the 18 lace holes, and slots for: the thumb strap (10 mm, 3 cm up the left edge from the top grip line), the grip lines (the two inner ones 23.4 mm apart), the U, the curved line from the thumb crotch to the right side, and a 2 cm centre line at the top. Double rows have 5 mm of card between them.

### `thumb-cardboard-pattern.dxf` and `right-thumb-cardboard-pattern.dxf`

Left and right hand, each 7.313 × 3.657 in in Studio.

The outline of `items/inside-thumb.dxf`, the Thumb's 2 holes, and three 10 mm slots: where the gather stitch starts, 8 cm along the outer edge from the long tip; the centre of the thumb; and where the thumb strap goes, 1 cm further along. The centre mark hasn't been checked on a sewn glove.

### `mould-1-cardboard-pattern.dxf`

The outline of foam Mould 1, 315.6 × 326.0 mm, to draw round on the foam. No slots or holes. It is wider than the 12" mat, so cut it by hand from the print, `../../print/16oz/mould-1.pdf`. Made by `../../scripts/add_mould_16oz.py`.

### `cuff-mould-cardboard-pattern.dxf`

The outline of the foam Cuff Mould, 136.8 × 87.0 mm, to draw round on the foam. No slots or holes. A copy of `foam_moulds/cuff-mould.dxf`: copy it again if that changes. Print: `../../print/16oz/cuff-mould.pdf`.

There is no 16 oz Mould 2. Mould 1 isn't in the cutting-machine files.

## `latest/`

Byte-for-byte copies of the eight files above, in one folder: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-body-colour.dxf`, `left-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-body-colour.dxf`, `right-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `right-cutting-machine-palm-colour.dxf`.
