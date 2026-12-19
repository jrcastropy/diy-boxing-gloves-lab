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

## Sizes: printer and cutting machine

The two sets are different sizes since 2026-12-19. **Don't mix pieces from one with pieces from the other.**

| Machine | Thumb | Thumb seam edge (tip to tip) | Palm's thumb notch | Everything else |
| --- | --- | --- | --- | --- |
| Regular printer (A4, cut by hand) | 100% | 159.6 mm | 154.8 mm | 100% (Front Palm at 96% of the original drawing) |
| Cutting machine (Silhouette Cameo 4 Plus) | 105.01% | 167.6 mm | 167.7 mm | **108.3%** of the printer's |

The machine's Thumb was first made 105% because a 100% one seemed 8 mm short of the palm's notch. Cut again on the machine, the 105% Thumb was much too big for the notch, as the file lengths say (167.6 against 154.8 mm). So the Thumb was kept and everything else was scaled up to 108.3%, which makes the notch match it. The new size has not been cut or sewn yet.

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

Ready-to-cut leather for the Cameo 4 Plus on the **12"×24" mat**, one mat per leather colour. Only the leather pieces, **outer cut line only (no holes)**. Moved for Silhouette Studio: y runs negative, so the design opens on the mat. How to open them: [`../../docs/silhouette-studio.md`](../../docs/silhouette-studio.md).

| File | Pieces | From the edges and between pieces | Copy of (in `../archives/`) |
| --- | --- | --- | --- |
| `<hand>-cutting-machine-chone-colour.dxf` | Chone body (upright), Chone thumb (upright), Chone Cuff (turned 90°), Thumb Panel (standing) | **4 mm** | `Laces Boxing 14OZ - leather cut - <hand> hand - chone colour 12x24 - all 108.3% except thumb - studio top 4mm edge 4mm gap - outer edge only.dxf` |
| `<hand>-cutting-machine-palm-colour.dxf` | Front Palm (upright), Thumb (beside the palm) | 10 mm | `Laces Boxing 14OZ - leather cut - <hand> hand - palm colour 12x24 - all 108.3% except thumb - studio top 10mm edge 10mm gap - outer edge only.dxf` |

- **Since:** 2026-12-19, replacing the 2026-12-01 mats, which are kept in `../archives/cut files - thumb 105% - outer edge only/` (the `12x24 ... 10mm edge 10mm gap` files).
- **What's new:** every piece is at 108.3% of the replaced files, except the Thumb, which keeps its size. The palm's thumb notch (167.7 mm) now matches the Thumb's seam edge (167.6 mm), outer line to outer line.
- **What was edited:**
  - Front Palm, Chone body, Chone thumb, Chone Cuff and Thumb Panel scaled 108.3% (`scripts/scale_mat.py`). The 5 mm join strips grew with them, to 5.4 mm.
  - Laid out again (`scripts/pack_mat.py`). The Front Palm, Thumb and Thumb Panel are turned 90° from the replaced mats; the Palm is now longer than the mat is wide. The bigger Chone set doesn't fit one mat with 10 mm spacing, so it has 4 mm.
  - The right hand is the left mirrored whole (`scripts/mirror_hand.py mat`).
- **What was deleted:** nothing.
- **Images:** `../../renders/leather-cut-<hand>-hand-<colour>-colour-12x24-all-108.3-except-thumb-<spacing>.png`; next to the replaced ones: `../../renders/14oz-all-mats-current-vs-108.3-left-hand.png`, `14oz-chone-previous-vs-108.3.png`, `14oz-palm-over-chone-previous-vs-108.3.png`
- **Foam moulds to match** (the ones on the regular-printer sheets are too small for this leather): `../archives/Laces Boxing 14OZ - foam moulds 108.3% - <hand> hand.dxf`, A4 prints `../../print/mould1-108.3-left-hand-A4-tiled-butt.pdf`, `mould2-108.3-...` and `cuff-mould-108.3-left-hand-A4.pdf`. The linings have not been scaled.

### `items/`: one piece per file

`palm.dxf`, `thumb.dxf` (palm colour) and `chone-body.dxf`, `chone-thumb.dxf`, `chone-cuff.dxf`, `thumb-panel.dxf` (Chone colour), for cutting a single piece. Each is that piece from the hand's mat, unchanged and turned as on the mat, moved so its top-left is 10 mm in from the mat's top-left (x = 10 mm, y = −10 mm). Made by `scripts/split_items.py`.

| Item | W × H (in Studio, ⌘A) |
| --- | --- |
| `palm.dxf` | 7.010 × 12.085 in |
| `thumb.dxf` | 3.981 × 6.466 in |
| `chone-body.dxf` | 9.274 × 16.861 in |
| `chone-thumb.dxf` | 6.163 × 6.595 in |
| `chone-cuff.dxf` | 5.166 × 6.643 in |
| `thumb-panel.dxf` | 0.489 × 7.922 in |

## Cardboard patterns: `cardboard_patterns/`

Cardboard marking templates, cut on the Cameo 4 Plus. The leather is cut with its outer line only; lay the card on the cut piece, edges matching, and trace through the slots and holes with a ballpoint pen.

### `palm-cardboard-pattern.dxf`

- **Copy of:** `../archives/Laces Boxing 14OZ - palm cardboard template 108.3% - both hands, no lettering - studio top 10mm.dxf`
- **Since:** 2026-12-19, replacing `../archives/Laces Boxing 14OZ - palm cardboard template - both hands, no lettering - 2mm x 60mm slots - studio top 10mm.dxf`.
- **What's new:** the same card at 108.3%, turned 90° to fit the mat, so it matches the bigger leather palm. Nothing deleted.
- **What it is:** the Front Palm's outer cut line, exactly as in `left/cutting-machine/items/palm.dxf` (7.010 × 12.085 in, top-left 10 mm in from the mat's top-left). Inside it, on layer `template-marks`: slots 2.17 mm wide along the palm's two straight lines across the top and both U-shaped rows round the lace slot, and all 30 holes (0.122").
- **One card for both hands:** use it as it is for the left palm, turned over for the right. The outline only lines up with the cut leather one way, so it has no lettering.
- **Left out:** the inner seam line and all lettering.
- **Image:** `../../renders/14oz-moulds-and-palm-card-108.3.png`
- **Made by:** `../../scripts/scale_moulds_card.py card`, from the replaced card (made by `palm_template.py`).

## `latest/`

Byte-for-byte copies of the six files above, so they're all in one place: `left-regular-printer.dxf`, `right-regular-printer.dxf`, `left-cutting-machine-chone-colour.dxf`, `left-cutting-machine-palm-colour.dxf`, `right-cutting-machine-chone-colour.dxf`, `right-cutting-machine-palm-colour.dxf`. When a current file is replaced, its copy here is replaced too.
