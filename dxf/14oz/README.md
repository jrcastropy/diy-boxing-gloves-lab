# DXF patterns: 14 oz

Pattern files for the 14 oz lace-up boxing glove, in plain-text DXF with units in inches. The current files are in one folder per hand, then one folder per machine. Everything older is in [`../../archives/dxf/`](../../archives/dxf/), with its own [README](../../archives/dxf/README.md).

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
        palm.dxf  thumb.dxf  thumb-strap.dxf  finger-pad.dxf  chone-body.dxf  chone-thumb.dxf  chone-cuff.dxf
  right/          (the same, for the right hand)
  latest/         copies of the eight files above (not the items), in one folder
  cardboard_patterns/
    palm-cardboard-pattern.dxf    cardboard marking template for the Front Palm, left hand
    thumb-cardboard-pattern.dxf   cardboard marking template for the Thumb, left hand
    right-palm-cardboard-pattern.dxf, right-thumb-cardboard-pattern.dxf  the same for the right hand
    mould-1-cardboard-pattern.dxf  the outline of foam Mould 1, left hand
    cuff-mould-cardboard-pattern.dxf  the outline of the foam Cuff Mould, left hand
  foam_moulds/
    left-foam-moulds.dxf  right-foam-moulds.dxf    Mould 1, Mould 2 and the Cuff Mould, to go with the cutting-machine leather
    cuff-mould.dxf    the Cuff Mould on its own, left hand, 130.4 × 101.8 mm
```

The 16 oz glove has the same layout in [`../16oz/`](../16oz/README.md). Older and working DXFs of both are in `../../archives/dxf/`.

## Sizes

The cutting-machine pieces are bigger than the regular-printer ones. **Don't mix pieces from one with pieces from the other.** The size of every cutting-machine piece is in [`../../docs/size-chart.md`](../../docs/size-chart.md).

The Thumb is made to reach both corners of the palm's thumb notch when sewn 5 mm from the edge, with no stretch in the leather: at that line the Thumb is 163.3 mm and the notch 162.5 mm.

## Regular printer: `<hand>/regular-printer/<hand>-regular-printer.dxf`

The full pattern sheet for one hand: every piece (Front Palm, linings, Chone, Chone Cuff, Thumb, Thumb Panel, the foam Moulds, the Cuff Mould) with inner lines, holes, dash marks, lettering and the scale bar. On each hand's sheet the palm's thumb notch is on the other side from the Chone's thumb, as on the cutting-machine mats. The Chone's lace side runs into the Cuff's in one smooth line, as on the cutting-machine pieces.

## Cutting machine: `<hand>/cutting-machine/`

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour, **three colours**. Only the leather pieces, **outer cut line only (no holes)**, 10 mm from the mat's edges and between pieces. Moved for Silhouette Studio: y runs negative, so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces |
| --- | --- |
| `<hand>-cutting-machine-chone-body-colour.dxf` | Chone body (upright) |
| `<hand>-cutting-machine-chone-thumb-and-cuff-colour.dxf` | Chone thumb, Chone Cuff |
| `<hand>-cutting-machine-palm-colour.dxf` | Front Palm (upright), Thumb (beside the palm), thumb strap (above the Thumb), finger pad (below the palm) |

- **Hands:** the palm and everything in its colour (Thumb, thumb strap, finger pad) face the opposite way from the Chone, because they are sewn good sides together. Fingers up, the palm's notch is on the left in the left hand's files and on the right in the right hand's; the Chone's thumb is on the other side. The foam moulds' and linings' thumb sides are on the Chone thumb's side. **Cut every colour smooth side up.** The palm lies upside down on the mat, fingers at the bottom.
- **How they join:** the outer (cut) edges of the Cuff's top and of the Chone thumb's straight side sit on the Chone body's inner line, one join strip (5.15 mm) in from the body's cut edge.
- **Cuff:** level with the Front Palm at the bottom and on the lace side. Its top edge is the same length as the Chone body's line it joins (162.6 mm), and the Chone body's lace side runs into the Cuff's in one smooth line.
- **Finger pad:** a half circle of 6 cm radius, 120 × 60 mm, that the four fingers rest on inside the glove. The same for both hands and both sizes. Made by `../../scripts/add_finger_pad.py`.
- **Pictures:** [`../../images/14oz/`](../../images/14oz/)
- **Foam moulds** to go with this leather: `foam_moulds/<hand>-foam-moulds.dxf`, printed in `../../print/14oz/mould-1.pdf`, `mould-2.pdf` and `cuff-mould.pdf`. The ones on the regular-printer sheets are too small for it.

### `items/`: one piece per file

`palm.dxf`, `thumb.dxf`, `thumb-strap.dxf`, `finger-pad.dxf` (palm colour), `chone-body.dxf` (its own colour) and `chone-thumb.dxf`, `chone-cuff.dxf` (the third colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left (x = 10 mm, y = −10 mm). Made by `scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `palm.dxf` | 6.589 × 11.360 in |
| `thumb.dxf` | 4.155 × 6.749 in |
| `thumb-strap.dxf` | 0.370 × 1.480 in |
| `finger-pad.dxf` | 4.724 × 2.362 in |
| `chone-body.dxf` | 8.822 × 16.040 in |
| `chone-thumb.dxf` | 5.863 × 6.274 in |
| `chone-cuff.dxf` | 6.400 × 4.656 in |

## Cardboard patterns: `cardboard_patterns/`

Cardboard marking templates, cut on the Cameo 4 Plus. The leather is cut with its outer line only; lay the card on the cut piece, edges matching, and trace through the slots and holes with a ballpoint pen.

The cards are drawn for the left hand. The palm and Thumb also have right-hand ones: `right-palm-cardboard-pattern.dxf` and `right-thumb-cardboard-pattern.dxf`. Lay a card on the leather's smooth side. No inner seam line and no lettering.

### `palm-cardboard-pattern.dxf`

The Front Palm's outer cut line, the same as `items/palm.dxf`, with slots 2.04 mm wide along the marking lines and the palm's holes (0.115"):

- thumb strap line: 9.4 mm long, 2.8 cm up the left edge from the top grip line;
- two rows for each of the two grip lines, 4.7 mm of card between the rows;
- one straight line through the three circles on the right, from edge to edge, left out between the U's two sides;
- the double U around the lace slot, 4.7 mm of card between the rows;
- centre line: 1.9 cm long, through the top hole.

Only 1.2 mm of card is left between the bottom grip row and the three holes below it. Made by `../../scripts/palm_card_lines.py`.

### `mould-1-cardboard-pattern.dxf`

The outline of foam Mould 1, 277.2 × 314.5 mm, to draw round on the foam. No slots or holes. The same outline as Mould 1 in `foam_moulds/left-foam-moulds.dxf`: remake it if that changes. Made by `../../scripts/add_mould_16oz.py card`.

### `cuff-mould-cardboard-pattern.dxf`

The outline of the foam Cuff Mould, 130.4 × 101.8 mm, to draw round on the foam. No slots or holes. A copy of `foam_moulds/cuff-mould.dxf`: copy it again if that changes. Print: `../../print/14oz/cuff-mould.pdf`.

### `thumb-cardboard-pattern.dxf`

The Thumb's outer cut line, the same as `items/thumb.dxf`, with its 3 holes (0.129") and three slots, 1.9 × 9.4 mm, starting 2.8 mm in from the edge:

- gather stitch start: 7.5 cm along the edge from the long tip;
- centre of the thumb: beside the lower-left hole;
- thumb strap: 9.4 mm further along the edge from the centre line.

Made by `../../scripts/thumb_template.py ... --marks`.

## `latest/`

Byte-for-byte copies of the eight files above, so they're all in one place: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-body-colour.dxf`, `left-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-body-colour.dxf`, `right-cutting-machine-chone-thumb-and-cuff-colour.dxf`, `right-cutting-machine-palm-colour.dxf`. When a current file is replaced, its copy here is replaced too.
