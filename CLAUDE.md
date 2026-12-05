# CLAUDE.md

## Git

Commit and push straight to `main`. Don't create a branch first, even when on `main`.

## How `dxf/` is laid out

```
dxf/
  left/
    regular-printer/left-regular-printer.dxf          full pattern sheet, Thumb 100%
    cutting-machine/left-cutting-machine-chone-colour.dxf   12"x24" mat
    cutting-machine/left-cutting-machine-palm-colour.dxf    12"x24" mat, Thumb 105%
    cutting-machine/items/<piece>.dxf                 one piece per file
  right/                                              the same, for the right hand
  latest/                                             copies of the six files above, all in one folder
  cardboard_patterns/palm-cardboard-pattern.dxf       cardboard marking template for the palm (both hands, flip it)
  archives/                                           every older and working DXF, with its own README
```

- **The current files** are the ones in `dxf/left/` and `dxf/right/`, named `<hand>-<regular-printer|cutting-machine>[-<colour>].dxf`. "The latest", "the current pattern" and "the latest cutting files" mean these. **`dxf/latest/`** holds byte-for-byte copies of the six of them (not the items).
- **Regular printer** (A4 on a normal printer): the full sheet, every piece, Thumb at **100%**.
- **Cutting machine** (Silhouette Cameo 4 Plus): leather pieces only, outer cut line only (no holes), 10 mm from the mat's edges and between pieces, moved for Studio, Thumb at **105%**. `items/` has each piece on its own (`palm`, `thumb`, `chone-body`, `chone-thumb`, `chone-cuff`, `thumb-panel`), made by `scripts/split_items.py` from that hand's two mats.
- **Two Thumb sizes, both correct.** The Thumb at 100% is right when printed but came out 8 mm short when cut on the machine, so the machine files use 105%. Both are intended. Don't suggest making them match. When rebuilding cutting files from a printer sheet, scale the Thumb to 105% (`scripts/scale_thumb.py mat`).
- What each current file is a copy of, and what changed, is written only in [`dxf/README.md`](dxf/README.md). Everything in `dxf/archives/` (including the old `latest.dxf` and `latest-cutting-machine-*` pointers, which are no longer used) is listed in [`dxf/archives/README.md`](dxf/archives/README.md). Don't call any archived file "latest".

## After creating a new DXF

1. Save it under its own descriptive name in `dxf/archives/`, and add its row to the table in `dxf/archives/README.md` as usual. Don't write new files into `left/`, `right/` or `latest/` directly.
2. Then ask the user, word for word:
   - for a full pattern sheet: **"Do you want to make this the latest regular-printer file now? If yes, I will start creating copies."**
   - for ready-to-cut mat files: **"Do you want to make these the latest cutting-machine files now? If yes, I will start creating copies."**
3. Only if they say yes:
   - Copy each new file over its current file in `dxf/<hand>/...` and over its copy in `dxf/latest/` (plain copies, no edits), then check they're identical (`cmp`).
   - For cutting-machine files, remove that hand's `items/` and rebuild it with `scripts/split_items.py`.
   - Rewrite that file's part of `dxf/README.md`: **Copy of** (the source filename), **Since** (today's date, and which file it replaces), **What's new**, **What was edited**, **What was deleted** (write "nothing" if nothing was) and the A4 print or mat images.
4. If they say no, leave the current files, `latest/` and `dxf/README.md` alone.
5. When the regular-printer files change, the cutting-machine files are not updated automatically; they're rebuilt only if the user asks (with the Thumb at 105%).

## Silhouette Studio (cutting machine)

When the user says "import it on the app" or "open it in Silhouette", follow [`docs/silhouette-studio.md`](docs/silhouette-studio.md): open the right `dxf/<hand>/cutting-machine/` file (a whole mat, or one piece from `items/`) with `open -a "Silhouette Studio" <file>`, then ask for a ⌘A screenshot and check the size and position against that doc. Any new mat DXF must be moved for Studio (`layout` / `pack_mat.py` do it: the design's top-left in from the mat's top-left by the edge margin, y negative), or it opens above the mat. The current mats keep 10 mm between pieces and from the edges; each item file sits 10 mm in from the mat's top-left.
