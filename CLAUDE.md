# CLAUDE.md

## Every piece is cut smooth side up

Every leather piece is drawn as seen from its good (smooth) side, and all leather is cut smooth side up. The palm and Chone are sewn good sides together, so in one hand's files they face opposite ways. Fingers up, the right hand's palm has its notch on the right and its Chone has the thumb on the left; the left hand is the mirror. The user decided this on 2026-12-26. Read [`docs/pattern-rules.md`](docs/pattern-rules.md) before touching, drawing or explaining any piece.

## Git

Commit and push straight to `main`. Don't create a branch first, even when on `main`.

## How `dxf/` is laid out

Two gloves, one folder each, both laid out the same way:

```
dxf/
  14oz/
    left/
      regular-printer/left-regular-printer.dxf          full pattern sheet
      cutting-machine/left-cutting-machine-chone-body-colour.dxf             12"x24" mat
      cutting-machine/left-cutting-machine-chone-thumb-and-cuff-colour.dxf   12"x24" mat
      cutting-machine/left-cutting-machine-palm-colour.dxf    12"x24" mat
      cutting-machine/items/<piece>.dxf                 one piece per file
    right/                                              the same, for the right hand
    latest/                                             copies of the eight files above, all in one folder
    cardboard_patterns/palm-cardboard-pattern.dxf       cardboard marking template for the palm (left hand; right-palm-cardboard-pattern.dxf for the right)
    cardboard_patterns/thumb-cardboard-pattern.dxf      the same for the Thumb (right-thumb-cardboard-pattern.dxf for the right hand)
    cardboard_patterns/mould-1-cardboard-pattern.dxf    outline of foam Mould 1
    cardboard_patterns/cuff-mould-cardboard-pattern.dxf outline of the foam Cuff Mould, the same file as foam_moulds/cuff-mould.dxf
    foam_moulds/<hand>-foam-moulds.dxf                  foam moulds for the cutting-machine leather (14 oz only)
    foam_moulds/cuff-mould.dxf                          foam Cuff Mould, left hand (both sizes)
    README.md                                           the current 14 oz files and their sizes
  16oz/                                                 the same, for the 16 oz glove, but with one chone-colour mat per hand (six files)
```

`archives/` at the repo root is gitignored, so it's only on this computer:

- `archives/dxf/`: every older and working DXF of both sizes, with its own README (was `dxf/archives/` until 2026-12-23)
- `archives/renders/`: older pictures and comparisons, with its own README (was `renders/` until 2026-12-23). The current pictures are in `images/`, redrawn by `scripts/make_images.py`.
- `archives/print/`: older A4 prints. The current ones are in `print/14oz/` and `print/16oz/`, one PDF per piece at the cutting-machine size, remade by `scripts/make_prints.py`.

The size of every current piece is in `docs/size-chart.md`, remade by `scripts/make_size_chart.py`.

- **The current files** are the ones in `dxf/<size>/left/` and `dxf/<size>/right/`, named `<hand>-<regular-printer|cutting-machine>[-<colour>].dxf`. "The latest", "the current pattern" and "the latest cutting files" mean these, for the size being talked about. If the size isn't clear, ask. **`dxf/<size>/latest/`** holds byte-for-byte copies of that size's files (14 oz: eight, 16 oz: six; not the items).
- **Regular printer** (A4 on a normal printer): the full sheet, every piece.
- **Cutting machine** (Silhouette Cameo 4 Plus): leather pieces only, outer cut line only (no holes), 10 mm from the mat's edges and between pieces, moved for Studio. `items/` has each piece on its own, made by `scripts/split_items.py` from that hand's mats.
  - 14 oz has three leather colours since 2026-12-20: Chone body; Chone thumb and Cuff; palm (Front Palm, Thumb, thumb strap, finger pad). No Thumb Panel: the user doesn't need it. 16 oz has two: Chone and palm.
  - 14 oz pieces: `palm`, `thumb`, `thumb-strap`, `finger-pad`, `chone-body`, `chone-thumb`, `chone-cuff`.
  - 16 oz pieces: `chone`, `outside-thumb`, `cuff`, `palm`, `inside-thumb`, `thumb-strap` (10.1 × 60.8 mm; the 14 oz one is 9.4 × 37.6 mm), `finger-pad`.
  - **Finger pad** (2026-12-25): what the four fingers rest on inside the glove. A half circle of 3 cm radius, 60 × 30 mm, the same on both sizes and hands, on the palm-colour mats only (`scripts/add_finger_pad.py`). Not in the Sewing Lab or on the regular-printer sheets.
- **The current pieces are the baseline (100%).** Their sizes, in mm, are in `docs/size-chart.md`. When the user gives a percentage, apply it evenly to every piece they mean, from the current size, and answer in mm. Don't bring up earlier scaling steps or older percentages, and don't write them in the docs.
- **14 oz:** the cutting-machine pieces are bigger than the regular-printer ones; don't mix the two. The Thumb is sized so both its tips reach the palm's corners sewn 5 mm from the edge, with no stretch in the leather: 5 mm inside the cut line it is 163.3 mm against the notch's 162.5 mm. At the cut line its seam edge is longer than the notch, on purpose. Never count on leather stretching. The Cuff is cut level with the palm at the bottom and on the lace side (`trim_cuff_to_palm.py`, `cuff_side_to_palm.py`); redo that if only the palm, Chone or Cuff changes size. The Chone body's lace side runs into the Cuff's in one smooth line, with no step: keep it that way. Join: the Cuff's and the Chone thumb's outer (cut) edges go on the Chone body's inner line, one 5.15 mm strip in. The palm-colour mat also has a 9.4 × 37.6 mm thumb strap (`scripts/add_strap.py`). The linings aren't needed.
- **16 oz:** the same sizes on both machines. The Palm is 288.6 mm long, the same as the 14 oz cutting-machine palm (2026-12-25). No Thumb Panel on the cutting machine: the user doesn't need it.
- **16 oz Palm's sides** (2026-12-25, the user's choice): below the notch the Palm follows the Cuff's edge, and its lace side stays 3.7 mm inside the Cuff and Chone, from the bottom to about 21 cm up. Redo it (`archives/scripts/palm_sides_16oz.py`) if only the Palm, Cuff or Chone changes size.
- **16 oz Thumb:** 92.9 × 185.7 mm, the user's choice (2026-12-26): 3 mm spare when sewn. The user sewed the one 1 mm longer and it fits. In the files its line 5 mm in is 161.4 mm against the notch's 167.8 mm: don't make it bigger to match. If it changes, redo both thumb cards. Both 16 oz cards were made by `scripts/cards_16oz.py`, then scaled with the glove.
- **16 oz foam Mould 1:** 315.6 × 326.0 mm, on the regular-printer sheets, as a cardboard pattern and in `print/16oz/`. Not in the cutting-machine files: the user doesn't want it there. There is no 16 oz Mould 2.
- **Cuff Mould** (2026-12-25), both sizes: `dxf/<size>/foam_moulds/cuff-mould.dxf`, drawn for the left hand. 14 oz: 130.4 × 101.8 mm, the user's size, the same Cuff Mould as in `<hand>-foam-moulds.dxf`. 16 oz, the user's measurements: top edge as long as Mould 1's bottom edge (136.8 mm), 87 mm high, right side following the Palm's right side 5 mm in (`scripts/cuff_mould_16oz.py`), also as `cardboard_patterns/cuff-mould-cardboard-pattern.dxf` (the same file) and in `print/16oz/`. The Sewing Lab reads it, for Edit pattern and the 3D glove. It starts at 25.4 mm thick there, like Mould 1, with its own slider. The 14 oz printer sheets still hold older, smaller moulds. The 16 oz one is on the printer sheets (2026-12-25), not in the cutting-machine files.
- **16 oz leather cut** (`scripts/leather_cut_16oz.py`):
  - 5 mm strips at the Chone/Cuff and Chone/Outside Thumb joins.
  - No notches since 2026-12-21 (`scripts/remove_notches_16oz.py`): the sheets, mats and palm card have none. Remove them again if a file is rebuilt from the traced pattern.
  - The Cuff is joined outer line to outer line, and its bottom is cut level with the palm's bottom.
- **Hands**, on both sizes, since 2026-12-26: the palm and everything in its colour (Thumb, thumb strap, finger pad) face the opposite way from the Chone, so everything is cut smooth side up. Fingers up, the palm's notch is on the left in the left hand's files and on the right in the right hand's; the Chone's thumb is on the other side. Never load one colour smooth side down any more. The 14 oz palm lies upside down on its mat. Files in `archives/` from 2026-12-24 to 26 have the palm the other way round. The foam moulds and linings weren't changed: their thumb is on the Chone thumb's side. The Sewing Lab reads the 14 oz mould from `right-foam-moulds.dxf` because its sums want the thumb on the left. The other hand is the mirror (`mirror_hand.py mat` for mats; `mirror_pieces_16oz.py ... sheet` for the 16 oz sheet).
- `dxf/14oz/README.md` and `dxf/16oz/README.md` describe the current files only. What each is a copy of, and what changed over time, is in `archives/docs/14oz-history.md` and `16oz-history.md`: don't bring it up unless the user asks. `dxf/README.md` is just an index. Everything in `archives/dxf/` (including the old `latest.dxf` and `latest-cutting-machine-*` pointers, which are no longer used) is listed in [`archives/dxf/README.md`](archives/dxf/README.md). Don't call any archived file "latest".

## After creating a new DXF

1. Save it under its own descriptive name in `archives/dxf/`, and add its row to the table in `archives/dxf/README.md` as usual. Don't write new files into `left/`, `right/` or `latest/` directly.
2. Then ask the user, word for word:
   - for a full pattern sheet: **"Do you want to make this the latest regular-printer file now? If yes, I will start creating copies."**
   - for ready-to-cut mat files: **"Do you want to make these the latest cutting-machine files now? If yes, I will start creating copies."**
3. Only if they say yes:
   - Copy each new file over its current file in `dxf/<size>/<hand>/...` and over its copy in `dxf/<size>/latest/` (plain copies, no edits), then check they're identical (`cmp`).
   - For cutting-machine files, remove that hand's `items/` and rebuild it with `scripts/split_items.py`.
   - Update the sizes in `dxf/<size>/README.md` and remake `docs/size-chart.md`. In `archives/docs/<size>-history.md`, rewrite that file's part: **Copy of** (the source filename), **Since** (today's date, and which file it replaces), **What's new**, **What was edited**, **What was deleted** (write "nothing" if nothing was) and the A4 print or mat images.
4. If they say no, leave the current files, `latest/` and `dxf/<size>/README.md` alone.
5. When the regular-printer files change, the cutting-machine files are not updated automatically; they're rebuilt only if the user asks (for the 14 oz, at the machine sizes above).

## Silhouette Studio (cutting machine)

When the user says "import it on the app" or "open it in Silhouette", follow [`docs/silhouette-studio.md`](docs/silhouette-studio.md): open the right `dxf/<size>/<hand>/cutting-machine/` file (a whole mat, or one piece from `items/`) with `open -a "Silhouette Studio" <file>`, then ask for a ⌘A screenshot and check the size and position against that doc. Any new mat DXF must be moved for Studio (`layout` / `pack_mat.py` do it: the design's top-left in from the mat's top-left by the edge margin, y negative), or it opens above the mat. The current mats keep 10 mm between pieces and from the edges; each item file sits 10 mm in from the mat's top-left.
