# CLAUDE.md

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
    cardboard_patterns/palm-cardboard-pattern.dxf       cardboard marking template for the palm (both hands, flip it)
    cardboard_patterns/thumb-cardboard-pattern.dxf      the same for the Thumb
    README.md                                           what each 14 oz file is a copy of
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
  - 14 oz has three leather colours since 2026-12-20: Chone body; Chone thumb and Cuff; palm (Front Palm, Thumb, thumb strap). No Thumb Panel: the user doesn't need it. 16 oz has two: Chone and palm.
  - 14 oz pieces: `palm`, `thumb`, `thumb-strap`, `chone-body`, `chone-thumb`, `chone-cuff`.
  - 16 oz pieces: `chone`, `outside-thumb`, `cuff`, `palm`, `inside-thumb`, `thumb-strap` (1 × 6 cm; the 14 oz one is 1 × 4 cm).
- **14 oz: the cutting-machine files are bigger than the printer ones** (since 2026-12-19), as % of the printer's: Front Palm 108.3%, Chone body, Chone thumb and Chone Cuff 109.6% (108.3%, then +1.2%), Thumb 116.6% (since 2026-12-20). The Thumb is sized so both its tips reach the palm's corners with the cut edges lined up, sewn 5 mm from the edge, with no stretch in the leather: 5 mm inside the cut line it is 174.6 mm against the notch's 172.6 mm. So its seam edge (186.1 mm) is longer than the notch (167.7 mm) at the cut line, on purpose. Never count on leather stretching. Since 2026-12-20 the Cuff is cut level with the palm at the bottom and on the lace side (`trim_cuff_to_palm.py`, `cuff_side_to_palm.py`); redo that if the palm, Chone or Cuff is rescaled. Join: the Cuff's and the Chone thumb's outer (cut) edges go on the Chone body's inner line, one 5.5 mm strip in. The palm-colour mat also has a 1 × 4 cm thumb strap (`scripts/add_strap.py`). The earlier "100% Thumb is 8 mm short" finding was wrong. The palm card is at 108.3%; matching foam moulds are in `archives/dxf/` (`foam moulds 108.3%`); the linings aren't needed. To rebuild the 14 oz cutting files from a printer sheet, use these sizes (`scale_mat.py`, `scale_thumb.py mat`, `add_strap.py`, `pack_mat.py`).
- **16 oz: everything is at 101.06%** of the traced (widened) pattern since 2026-12-21, on both machines, so the Palm is 284.7 mm long (`scripts/scale_all_16oz.py`, `SIZE16`). The thumb strap isn't scaled. No Thumb Panel on the cutting machine: the user doesn't need it.
- **16 oz: one Thumb size** on both machines, and on top of the 101.06%: 106.53% of the traced pattern since 2026-12-21 (`scripts/scale_thumb_16oz.py`). Sewn 5 mm from the edge it is 167.9 mm against the notch's 165.6 mm; the old one was 9.3 mm short. Don't apply the 14 oz scaling to it. The Outside Thumb and Thumb Lining were not scaled. Both 16 oz cards come from `scripts/cards_16oz.py`.
- **16 oz leather cut** (`scripts/leather_cut_16oz.py`):
  - 5 mm strips at the Chone/Cuff and Chone/Outside Thumb joins.
  - No notches since 2026-12-21 (`scripts/remove_notches_16oz.py`): the sheets, mats and palm card have none. Remove them again if a file is rebuilt from the traced pattern.
  - The Cuff is joined outer line to outer line, and its bottom is cut level with the palm's bottom.
- **Hands**, on both sizes: the palm's thumb notch is on the opposite side to the Chone's thumb. The other hand is the mirror (`mirror_hand.py mat` for mats; `mirror_pieces_16oz.py ... sheet` for the 16 oz sheet).
- What each current file is a copy of, and what changed, is written only in `dxf/14oz/README.md` and `dxf/16oz/README.md`. `dxf/README.md` is just an index. Everything in `archives/dxf/` (including the old `latest.dxf` and `latest-cutting-machine-*` pointers, which are no longer used) is listed in [`archives/dxf/README.md`](archives/dxf/README.md). Don't call any archived file "latest".

## After creating a new DXF

1. Save it under its own descriptive name in `archives/dxf/`, and add its row to the table in `archives/dxf/README.md` as usual. Don't write new files into `left/`, `right/` or `latest/` directly.
2. Then ask the user, word for word:
   - for a full pattern sheet: **"Do you want to make this the latest regular-printer file now? If yes, I will start creating copies."**
   - for ready-to-cut mat files: **"Do you want to make these the latest cutting-machine files now? If yes, I will start creating copies."**
3. Only if they say yes:
   - Copy each new file over its current file in `dxf/<size>/<hand>/...` and over its copy in `dxf/<size>/latest/` (plain copies, no edits), then check they're identical (`cmp`).
   - For cutting-machine files, remove that hand's `items/` and rebuild it with `scripts/split_items.py`.
   - Rewrite that file's part of `dxf/<size>/README.md`: **Copy of** (the source filename), **Since** (today's date, and which file it replaces), **What's new**, **What was edited**, **What was deleted** (write "nothing" if nothing was) and the A4 print or mat images.
4. If they say no, leave the current files, `latest/` and `dxf/<size>/README.md` alone.
5. When the regular-printer files change, the cutting-machine files are not updated automatically; they're rebuilt only if the user asks (for the 14 oz, at the machine sizes above).

## Silhouette Studio (cutting machine)

When the user says "import it on the app" or "open it in Silhouette", follow [`docs/silhouette-studio.md`](docs/silhouette-studio.md): open the right `dxf/<size>/<hand>/cutting-machine/` file (a whole mat, or one piece from `items/`) with `open -a "Silhouette Studio" <file>`, then ask for a ⌘A screenshot and check the size and position against that doc. Any new mat DXF must be moved for Studio (`layout` / `pack_mat.py` do it: the design's top-left in from the mat's top-left by the edge margin, y negative), or it opens above the mat. The current mats keep 10 mm between pieces and from the edges; each item file sits 10 mm in from the mat's top-left.
