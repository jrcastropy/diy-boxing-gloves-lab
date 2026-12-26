# Scripts

Python scripts that read the DXF patterns in [`../dxf/`](../dxf/) and produce renders, prints, scaled DXFs and the 3D viewer's data.

Run them **from the repo root**, so the `dxf/`, `archives/renders/` and `print/` paths below work. The scripts import helpers from each other (for example `poly()` from `render_pieces.py`), so keep them together in this folder.

Libraries: `ezdxf` and `matplotlib` for all of them. Some also need `shapely`, `scipy` or `numpy`. The easiest way to get them is `uv run --with …`, as in the commands below.

## Analysis and renders

| Script | What it does |
| --- | --- |
| `render_pieces.py` | Draws each pattern piece on its own, with no neighbouring pieces. Also provides shared helpers (`poly`, `center`, `inside`). |
| `join_chone_cuff.py` | Moves the Chone Cuff so its top outer line sits on the Chone's bottom inner line, and draws the two as one image. Also provides `horizontal_edge` and the piece handles. |
| `overlay_palm.py` | Lays the Front Palm, optionally scaled, over the joined Chone and Chone Cuff. |
| `overlay_palm_16oz.py` | The same for the 16 oz DXF (use the mirrored one): picks the pieces by where they sit on the sheet (its outlines are split into several splines), joins the Cuff to the Chone, and puts the Palm's notch corner on the join's left end. Optional scale; `--thumb` also lays the Outside Thumb on the Chone's lower-left edge. |
| `mirror_pieces_16oz.py` | (also `sheet`: mirrors the whole 16 oz sheet for the other hand, labels kept readable) Mirrors the 16 oz pieces you name (`palm`, `inside-thumb`, `cuff`) left-to-right in place (labels kept readable), so every piece of the traced sheet is drawn for the same direction. Refuses to overwrite. |
| `reshape_cuff_16oz.py` | Makes the 16 oz Cuff follow the Chone: squares off the Chone's bottom-right corner, then redraws the Cuff with its top as long as the Chone's bottom, its right side carrying on from the Chone's right edge, its own left-side slope and height, and the inner line at its old allowance. Changes the lines in place (same handles). Refuses to overwrite. |
| `scale_chone_16oz.py` | Scales the 16 oz Chone, Outside Thumb and Cuff together (by default so the join's right corners land on the Palm's right edge), each about a point that keeps it clear of the other pieces on the sheet. Refuses to overwrite. |
| `widen_right_16oz.py` | Widens the 16 oz Chone and Cuff on their right side only (the extra width eases in across the middle of the Chone's rounded top), so everything on the left and every height stays the same. Default amount: what brings the join's right corners onto the Palm's right edge on the overlay; or give inches. Refuses to overwrite. |
| `compare_16oz_versions.py` | Draws several 16 oz versions' Chone, Cuff and Outside Thumb over each other, joined as sewn, with sizes. |
| `leather_cut_16oz.py` | 16 oz leather cut (lay it out on mats with `leather_cut.py layout`, which names its outputs "Laces Boxing 16OZ" / `archives/renders/16oz-...` for a 16 oz source): outer cut lines only, 5 mm join strips (Chone/Cuff, Chone/Outside Thumb), Cuff bottom cut to the Palm's with the Cuff joined outer to outer. Refuses to overwrite. |
| `render_leather_cut_16oz.py` | Picture of a 16 oz leather cut over the pattern's outer lines. |
| `render_mat.py` | Picture of a laid-out mat as Silhouette Studio shows it (for mats not made by `leather_cut.py layout`, e.g. mirrored ones). |
| `render_sheet.py` | Picture of a whole DXF sheet, black on white (ezdxf's drawing add-on). |
| `palm_template_16oz.py` | 16 oz Palm cardboard marking template (the 14 oz `palm_template.py` rules on the 16 oz lines). Refuses to overwrite. |
| `compare_14oz_16oz.py` | Draws the 14 oz and 16 oz pieces over each other with sizes: Chone (16 oz with its Outside Thumb sewn on) and Palm. |
| `compare_palm_over_chone.py` | Overlays the palm over the Chone, as cut and joined: 14 oz before the 2026-12-19 upscale (read from git) against the current 14 oz, and each of those against the current 16 oz. Draws the three Thumbs too. |
| `scale_thumb_16oz.py` | Makes the 16 oz Inside Thumb bigger, so it reaches both notch corners sewn 5 mm in: `sheet` (right-hand printer sheet) or `mat` (left-hand palm-colour mat). Refuses to overwrite. |
| `compare_palm_cards_16oz.py` | Picture of the 16 oz palm card before and after 2026-12-21, side by side and overlaid, with the gaps. Usage: `python scripts/compare_palm_cards_16oz.py archives/renders/16oz-palm-card-before-vs-after.png` |
| `scale_all_16oz.py` | Scales the whole 16 oz glove to its current size (`SIZE16`): `sheet`, `palm` (mat, strap not scaled) or `chone` (mat, without the Thumb Panel, new layout). Refuses to overwrite. |
| `remove_notches_16oz.py` | Closes the five small notches in the 16 oz cut lines (four on the Palm, one on the Chone), on a sheet or a mat; `cards_16oz.py` uses it for the palm card. Usage: `python scripts/remove_notches_16oz.py SRC.dxf DST.dxf`. Refuses to overwrite. |
| `cards_16oz.py` | The 16 oz `palm` and `thumb` cardboard marking cards, with the 14 oz cards' lines, but the palm keeps its own curved line and has no straight diagonal one. Refuses to overwrite. |
| `add_mould_16oz.py` | Puts the 16 oz foam Mould 1 on a regular-printer sheet (`sheet`), swaps the one already there for another (`replace`), or makes its cardboard pattern (`card`). Refuses to overwrite. |
| `cuff_mould_from_cuff.py` | Makes a foam Cuff Mould from the current Cuff, 14 oz or 16 oz: its outline moved in 5 mm all round (or another distance). Left hand, upright. Refuses to overwrite. |
| `cuff_mould_16oz.py` | Makes the current 16 oz foam Cuff Mould: top edge as long as Mould 1's bottom edge, 87 mm high, right side following the Palm's, 5 mm in. Refuses to overwrite. |
| `add_cuff_mould_16oz.py` | Puts the 16 oz foam Cuff Mould on a regular-printer sheet, below Mould 1, with its label. Refuses to overwrite. |
| `thumb_on_palm_3d_16oz.py` | The clean 3D view for the 16 oz: only the Palm and Thumb, cut edges flush, switching between the new Thumb and the one before 2026-12-21 (gap in red). How it works: `docs/stitched-seam-3d.md`. Made from `viewer/thumb-stitched-3d-palm-and-thumb.html`. Writes no DXF. |
| `thumb_stitched_3d_16oz.py` | The 3D view of `thumb_stitched_3d.py` for the 16 oz, switching between the current Thumb (its gap shown in red) and one scaled to fit. Writes no DXF. |
| `thumb_seam_page_16oz.py` | Makes `viewer/thumb-seam-length-16oz.html`: the 16 oz Palm notch and Inside Thumb compared at the stitch line, 0 to 6 mm in, with the current Thumb and one scaled to fit. Writes no DXF. |
| `render_chone_pieces_16oz.py` | The 16 oz Chone body and Outside Thumb apart, at one scale, as cut, with the added seam allowance coloured and the edges that are sewn together marked. Also the two joined, stitch line on stitch line. |
| `compare_thumb_seam_16oz.py` | The 16 oz Thumb seam, outer line to outer line: the Palm notch (corner to corner) against the Inside Thumb's hooked edge (tip to tip), measured along the curve and drawn as bars with `compare_thumb_seam.py`'s `draw_bars`. |
| `compare_thumb_seam.py` | Straightens the two edges of the Thumb seam and draws them side by side at true length. |
| `thumb_seam_3d.py` | Writes `viewer/thumb-seam-3d.html`, a 3D view (three.js) of the Thumb sewn edge to edge onto the Front Palm's thumb notch, matched by distance along the edge: start at A, centred or at B, Thumb direction, fold angle. Extra length past A or B shows in red. Uses the cut lines; only the seam edges are exact. Template: `thumb_seam_3d.html`. Usage: `python scripts/thumb_seam_3d.py archives/dxf/latest.dxf viewer/thumb-seam-3d.html` |
| `thumb_stitched_3d.py` | Writes `viewer/thumb-stitched-3d.html`, a 3D view of the 14 oz Front Palm, Thumb and Chone thumb sewn together 5 mm inside the cut edge, turned right side out and filled, at real size, with no stretch in the leather. Unfinished and not used: the puffed shape is wrong. Use the palm-and-Thumb pages in `docs/stitched-seam-3d.md`. Template: `thumb_stitched_3d.html`. Usage: `python scripts/thumb_stitched_3d.py viewer/thumb-stitched-3d.html` (needs shapely) |
| `trim_cuff_to_palm.py` | Cuts the 14 oz Chone Cuff's bottom level with the Front Palm's bottom on a cutting mat, with the Cuff's top cut edge on the Chone body's inner line. Usage: `python scripts/trim_cuff_to_palm.py "<cuff mat>.dxf" "<palm mat>.dxf" "<new cuff mat>.dxf"` (needs shapely) |
| `cuff_side_to_palm.py` | Brings the 14 oz Chone Cuff's lace side out to the Front Palm's edge on the left hand's cutting mat; run `trim_cuff_to_palm.py` first and make the right hand with `mirror_hand.py mat`. Usage: `python scripts/cuff_side_to_palm.py "<left cuff mat>.dxf" "<left palm mat>.dxf" "<new left cuff mat>.dxf"` (needs shapely) |
| `chone_vs_mould.py` | Lays foam Mould 1 inside the Chone at several sizes, coloured by how much room is left to wrap the foam. It writes `archives/renders/chone-vs-mould1.png` (fixed input and output, no arguments). |
| `compare_mould1_outlines.py` | Overlays Mould 1 from several DXFs (whole mould and a thumb close-up) and labels each thumb's neck-to-tip length, measured on the first one's centre line. Refuses to overwrite. |
| `measure_thumb_reach.py` | Straight-line distance from Mould 1's thumb tip (where the centre line meets the outline) to the wrist corner on the thumb side, for several DXFs, drawn in one image. Refuses to overwrite. |
| `measure_piece_size.py` | Draws one piece (e.g. `chone`, `mould-1`) with its length and width: the box around it as it sits on the sheet, in inches and cm. Refuses to overwrite. |
| `chone_mould_relation.py` | Fits Mould 1 inside the Chone stitch line where the gap is most even, and reports the gap region by region. Also compares Mould 2 to Mould 1, and the Cuff Mould to the Chone Cuff. |

## Scaled patterns

| Script | What it does |
| --- | --- |
| `scale_palm.py` | Saves a copy of the DXF with the Front Palm scaled. Nothing else changes. |
| `scale_cuff.py` | Scales the Chone Cuff so its top outer edge is exactly as long as the Chone's bottom outer edge. |
| `scale_chone.py` | Scales the Chone and the Chone Cuff by the same amount, so they still match. |
| `grow_mould_thumb.py` | Lines up Mould 1's thumb in the Chone's thumb (flat, from the DXF) and moves the thumb edge out by a fraction of the gap to the Chone stitch line (0.5 = half). The rest of Mould 1 stays the same. Refuses to overwrite an existing file. |
| `turn_mould_thumb.py` | Turns Mould 1's thumb about the middle of its base so its centre line points at the same angle as the Chone's thumb (flat, from the DXF, with the wrist edge on the Chone's wrist stitch line). The notch, wrist corner and the rest of Mould 1 stay put, and the Chone doesn't change. Refuses to overwrite an existing file. |
| `mould1_from_chone_scaled.py` | Replaces Mould 1 with the Chone cut line scaled evenly to Mould 1's area (mirrored, wrist edge on Mould 1's wrist edge), so every angle matches the Chone. Refuses to overwrite an existing file. |
| `narrow_mould_thumb.py` | Makes Mould 1's thumb narrower by a set amount in inches, both edges moving in evenly toward the thumb's centre line. The thumb keeps its length; the notch, wrist corner and the rest of Mould 1 stay put. Refuses to overwrite an existing file. |
| `lengthen_mould_thumb.py` | Makes Mould 1's thumb longer by a set amount, stretched evenly along the line from the middle of the thumb's neck to its tip. The neck, the wrist corner and the rest of Mould 1 stay put. `preview` and `preview-in-chone` modes draw options without writing a DXF; `write` makes the DXF; `write-smooth` does it for an outline that is already smooth curves (the smoothed Mould 1) by moving only the thumb's own curves, so the corners and the rest of the outline stay exact. `--name` labels previews of a different Mould 1. Refuses to overwrite an existing file. |
| `mirror_hand.py` | Makes right-hand and left-hand versions. `right-sheet`: mirrors the Front Palm and Thumb of the full sheet (they were drawn for the left hand) and slides the Thumb clear of the Chone. `left-sheet`: mirrors a whole right-hand sheet. Both flip each block of lettering back so it reads normally. `mat`: mirrors a laid-out cutting mat as a whole, keeping its size, Studio position and gaps. Refuses to overwrite an existing file. |
| `swap_palm_hand.py` | Swaps the palm and Thumb between the hands, so the palm's notch goes to the other side (it belongs opposite the Chone's thumb). `sheet`: mirrors only those two pieces on a regular-printer sheet, lettering kept readable. `moulds`: the same for the foam moulds and the 14 oz Back Palm and Thumb linings. `card`: mirrors a cardboard pattern. The palm-colour mats just change places. Refuses to overwrite. |
| `pack_mat.py` | Packs a cutting mat's pieces as short as possible: 2 mm from the mat's edges and 3 mm between pieces by default; the mat size is only the limit. Tries every placing order and 90° turn on a 1 mm grid, then tightens with the exact shapes and checks the gaps. Writes the DXF moved for Silhouette Studio and a PNG of the mat with the used length marked. `draw` makes the PNG for an existing mat file. Refuses to overwrite an existing file. |
| `scale_thumb.py` | Scales the whole Thumb uniformly about its centre so its seam edge (curved top edge, tip to tip, cut line) gets a set number of mm longer. `sheet` for a pattern sheet (slides the Thumb clear of other pieces), `mat` for a cutting mat (pack it again after). Refuses to overwrite. |
| `scale_mat.py` | Scales every piece of a cutting mat by a set factor, except the layers named (pack it again after with `pack_mat.py`). Usage: `python scripts/scale_mat.py <mat.dxf> <new.dxf> 1.083 thumb`. Refuses to overwrite. |
| `add_strap.py` | Adds the thumb strap (a plain rectangle, layer `thumb-strap`) to a cutting mat at a given place, and stops if it is too close to a piece or the edge. Refuses to overwrite. |
| `add_finger_pad.py` | Adds the finger pad (a half circle, layer `finger-pad`) to a cutting mat at a given place, and stops if it is too close to a piece or the edge. Usage: `python scripts/add_finger_pad.py <mat.dxf> <new.dxf> 30 <x mm> <y down mm>`. Refuses to overwrite. |
| `scale_moulds_card.py` | `moulds`: takes Mould 1, Mould 2 and the Cuff Mould from a regular-printer sheet and scales them (keeps handles, so `print_free.py` prints the result). `card`: scales a palm cardboard template whole and turns it to fit the mat. Refuses to overwrite. |
| `outer_edge_only.py` | Copies cutting-mat DXFs into a folder with every hole removed, leaving only each piece's outer cut line. Refuses to overwrite. |
| `palm_template.py` | Cardboard marking template for the Front Palm: the outline of a cutting-machine `items/palm.dxf`, with slots along the palm's dashed lines (2 mm wide, about 60 mm long by default; the first templates used `1.5 12`) (the two U rows staggered) and its holes, taken from a regular-printer sheet. Leaves out the inner seam line, and has no lettering. Drawn for one hand. Writes a DXF and an upright PNG. Usage: `python scripts/palm_template.py <regular-printer.dxf> <items/palm.dxf> <out.dxf> <out.png> [width mm] [length mm]`. Refuses to overwrite. |
| `thumb_template.py` | Cardboard marking template for the 14 oz Thumb: the outline of a cutting-machine `items/thumb.dxf` with the Thumb's 3 holes from a regular-printer sheet, scaled to match. `--marks` adds the gather-stitch, centre and strap lines. Leaves out the inner seam line and lettering. Drawn for one hand. Usage: `python scripts/thumb_template.py <regular-printer.dxf> <items/thumb.dxf> <out.dxf> <out.png> [--marks]`. Refuses to overwrite. |
| `palm_card_lines.py` | Adds the strap, second grip rows, straight line and centre line to the 14 oz palm card, and widens the double U. Usage: `python scripts/palm_card_lines.py <palm card.dxf> <left regular-printer.dxf> <out.dxf> <out.png>`. Refuses to overwrite. |
| `split_items.py` | Splits cutting-mat DXFs into one DXF per piece, named after its layer (14 oz `palm`, `thumb`, `chone-body`, …; 16 oz `chone`, `cuff`, `palm`, …), each moved so its top-left is 10 mm in from the mat's top-left for Silhouette Studio. Makes `dxf/<hand>/cutting-machine/items/`. Refuses to overwrite. |
| `slim_mould_thumb.py` | Makes Mould 1's thumb narrower by a set amount on each side, keeping its round tip and its length. Full narrowing from the neck out (the bottom edge fades out toward the wrist). `preview-in-chone` draws options; `write` makes the DXF. Refuses to overwrite. |
| `swap_config_outline.py` | Copies a viewer config and swaps one item's outline (one that came in through the DXF import) for the same piece from another DXF. It finds the import's mirror and shift by matching the old DXF, so the new outline lands in the same place. Bends, poses and the other items are kept. Refuses to overwrite an existing file. |
| `dxf_link.py` | Shared helper: finds which DXF piece a viewer item is and gives its link (file, handle, mirror, turn, shift) and its outline as Bézier curves, for the viewer's Edit pattern tab. |
| `link_configs.py` | Adds those DXF links to viewer configs (the viewer won't load a config without them). Backs each config up first. |
| `../sewing-lab/serve_viewer.py` | Serves the repo for the viewer (`python3 sewing-lab/serve_viewer.py`, then open http://localhost:8000/viewer/chone-fit-lab.html). The Edit pattern tab reads DXFs and saves edited ones into `dxf/` through it. |
| `scale_palm_thumb.py` | Scales the Front Palm and the Thumb by the same amount, so the Thumb seam stays matched. Refuses to overwrite an existing file. |

## Printing

| Script | What it does |
| --- | --- |
| `print_pdf.py` | True-size A4 PDF of chosen pieces (default: Front Palm and Thumb), with check rulers built from real units. |
| `print_tiled.py` | Tiles a piece too big for one A4 page across a grid of pages, with alignment marks in the overlaps. |
| `make_images.py` | Draws every picture in `images/` from the current files: each piece, palm over Chone, full layout, colours, cardboard patterns, and 14 oz against 16 oz. |
| `make_size_chart.py` | Writes `docs/size-chart.md`: the size of every current piece, measured from the DXFs. |
| `make_prints.py` | **The current prints:** true-size A4 PDFs of every current piece in `print/14oz/` and `print/16oz/`, at the cutting-machine size, with `print_free.py`'s butt joins. |
| `print_free.py` | Finds the fewest A4 pages for a large piece. Pages can be portrait or landscape and don't have to form a grid. Pages **butt** together: each page prints only the region it owns, with a solid cut border, and has no overlaps or alignment marks. |

## 3D viewer data

| Script | What it does |
| --- | --- |
| `export_3d.py` | Exports the Chone and both foam moulds as flat triangle meshes in one shared frame, to `viewer/glove-data.js`. See [`../docs/chone-fit-lab.md`](../docs/chone-fit-lab.md). |
| `mould_from_chone.py` | Designs one foam mould from the Chone's stitch line (pulled in by the foam thickness plus ease, wrist edge flush). Writes a DXF and, optionally, a viewer config. See "A mould designed from the Chone" in `archives/docs/PATTERN-NOTES.md`. |

## Importing a scanned pattern

| Script | What it does |
| --- | --- |
| `pdf_scan_to_dxf.py` | Traces a scanned, tiled pattern PDF (one image per page) into a DXF at the PDF's printed size: butts the tiles at their corner marks, turns solid and dotted lines into splines along the middle of each drawn line, lace holes into circles and piece names into MTEXT, and rebuilds a cut line that ran off the page from its stitch line. The tile layout, label names and positions are set at the top for `print/source/16oz-boxing-glove-patterns.pdf`. Optional third argument: an image of the traced lines over the scan. Refuses to overwrite. Needs `pymupdf`, `pillow`, `numpy`, `scipy`, `scikit-image`, `shapely`, `ezdxf`. |

## Commands

These are the commands used to make the files in this repo. Add `uv run --with ezdxf --with matplotlib --with shapely --with scipy` in front of any of them if you don't have the libraries installed.

```sh
python scripts/pdf_scan_to_dxf.py print/source/16oz-boxing-glove-patterns.pdf "archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf" archives/renders/16oz-traced-over-scan.png
python scripts/mirror_pieces_16oz.py "archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf" "archives/dxf/Laces Boxing 16OZ - palm and inside thumb mirrored.dxf" palm inside-thumb
python scripts/mirror_pieces_16oz.py "archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf" "archives/dxf/Laces Boxing 16OZ - palm, inside thumb and cuff mirrored.dxf" palm inside-thumb cuff
python scripts/reshape_cuff_16oz.py "archives/dxf/Laces Boxing 16OZ - palm, inside thumb and cuff mirrored.dxf" "archives/dxf/Laces Boxing 16OZ - cuff follows chone.dxf"
python scripts/scale_chone_16oz.py "archives/dxf/Laces Boxing 16OZ - cuff follows chone.dxf" "archives/dxf/Laces Boxing 16OZ - chone, outside thumb and cuff 108.5%.dxf"
python scripts/widen_right_16oz.py "archives/dxf/Laces Boxing 16OZ - cuff follows chone.dxf" "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" 0.7166
python scripts/overlay_palm_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-palm-over-chone-with-cuff.png
python scripts/overlay_palm_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-palm-over-chone-with-cuff-and-thumb.png --thumb
python scripts/compare_14oz_16oz.py dxf/14oz/right/regular-printer/right-regular-printer.dxf "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/chone-14oz-vs-16oz.png archives/renders/palm-14oz-vs-16oz.png
python scripts/compare_palm_over_chone.py archives/renders/palm-over-chone-14oz-previous-vs-current-vs-16oz.png archives/renders/palm-over-chone-14oz-previous-vs-16oz.png
python scripts/scale_thumb_16oz.py mat "archives/dxf/Laces Boxing 16OZ - leather cut - left hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf" "archives/dxf/Laces Boxing 16OZ - leather cut - inside thumb 106.5% - left hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf"
python scripts/scale_thumb_16oz.py sheet "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - right hand.dxf" "archives/dxf/Laces Boxing 16OZ - inside thumb 106.5% - right hand.dxf"
# the two cards below come out the way they were before 2026-12-24; then run swap_palm_hand.py card on them (the thumb one needs the right hand's item)
python scripts/cards_16oz.py palm "archives/dxf/Laces Boxing 16OZ - palm cardboard template 101.06% - grip 23.1mm, strap, curved and centre lines, no notches - both hands, no lettering - studio top 10mm.dxf" archives/renders/16oz-palm-cardboard-template-101.06.png
python scripts/cards_16oz.py thumb dxf/16oz/right/cutting-machine/items/inside-thumb.dxf "archives/dxf/Laces Boxing 16OZ - thumb cardboard template 101.06% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf" archives/renders/16oz-thumb-cardboard-template-101.06.png
python scripts/thumb_on_palm_3d_16oz.py viewer/thumb-stitched-3d-16oz-palm-and-thumb.html
python scripts/thumb_stitched_3d_16oz.py viewer/thumb-stitched-3d-16oz.html
python scripts/thumb_seam_page_16oz.py viewer/thumb-seam-length-16oz.html
python scripts/render_chone_pieces_16oz.py archives/renders/16oz-chone-body-and-thumb-apart.png archives/renders/16oz-chone-body-and-thumb-joined.png
python scripts/compare_16oz_versions.py archives/renders/16oz-widened-vs-not.png "archives/dxf/Laces Boxing 16OZ - cuff follows chone.dxf=not widened" "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf=widened 0.72\" (18.2 mm) on the right"
python scripts/leather_cut_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf"
python scripts/render_leather_cut_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf" archives/renders/16oz-leather-cut.png
python scripts/overlay_palm_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-leather-cut-palm-over-chone.png --thumb --cut "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf"
python scripts/palm_template_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" "archives/dxf/Laces Boxing 16OZ - palm cardboard template - no lettering - 2mm x 60mm slots - studio top 10mm.dxf" archives/renders/16oz-palm-cardboard-template-2mm-60mm.png
python scripts/leather_cut.py layout "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf" 12 24 chone,cuff,outside-thumb,thumb-panel "chone colour"
python scripts/leather_cut.py layout "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf" 12 24 palm,inside-thumb "palm colour"
# (then rename the two mats with their hand: chone colour = right hand, palm colour = left hand)
python scripts/mirror_pieces_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - right hand.dxf" palm inside-thumb
python scripts/mirror_pieces_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - right hand.dxf" "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right - left hand.dxf" sheet
python scripts/mirror_hand.py mat "archives/dxf/Laces Boxing 16OZ - leather cut - right hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf" "archives/dxf/Laces Boxing 16OZ - leather cut - left hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf"
python scripts/mirror_hand.py mat "archives/dxf/Laces Boxing 16OZ - leather cut - left hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf" "archives/dxf/Laces Boxing 16OZ - leather cut - right hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf"
python scripts/render_mat.py "archives/dxf/Laces Boxing 16OZ - leather cut - left hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf" archives/renders/16oz-leather-cut-left-hand-chone-colour-12x24-10mm-edge-10mm-gap.png "16 oz left hand, Chone colour"
python scripts/split_items.py dxf/16oz/right/cutting-machine/items dxf/16oz/right/cutting-machine/right-cutting-machine-chone-body-colour.dxf dxf/16oz/right/cutting-machine/right-cutting-machine-chone-thumb-and-cuff-colour.dxf dxf/16oz/right/cutting-machine/right-cutting-machine-palm-colour.dxf
python scripts/compare_thumb_seam_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-thumb-seam-compare.png

python scripts/render_pieces.py "archives/dxf/Laces Boxing 14OZ - palm 96%.dxf" archives/renders
python scripts/join_chone_cuff.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/renders/chone-with-cuff.png
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/renders/palm-over-chone-with-cuff.png 0.96
python scripts/compare_thumb_seam.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/renders/thumb-seam-compare.png 0.96
python scripts/chone_vs_mould.py
python scripts/chone_mould_relation.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/renders/chone-mould-relation.png

python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/print/moulds-A4-tiled-butt.pdf "Mould 1" "Mould 2"

python scripts/scale_palm.py "archives/dxf/Laces Boxing 14OZ (1).dxf" "archives/dxf/Laces Boxing 14OZ - palm 96%.dxf" 0.96
python scripts/scale_cuff.py "archives/dxf/Laces Boxing 14OZ - palm 96%.dxf" "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf"
python scripts/scale_chone.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - chone 105%.dxf" 1.05
python scripts/scale_chone.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - chone 102%.dxf" 1.02
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ - chone 102%.dxf" archives/renders/palm-over-chone-with-cuff-102.png
python scripts/scale_chone.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - chone 103%.dxf" 1.03
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ - chone 103%.dxf" archives/renders/palm-over-chone-with-cuff-103.png

python scripts/print_pdf.py "archives/dxf/Laces Boxing 14OZ - palm 96%.dxf" archives/print/thumb-and-palm-A4.pdf

python scripts/scale_palm_thumb.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - palm+thumb 95%.dxf" 0.95
python scripts/print_pdf.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 95%.dxf" archives/print/thumb-and-palm-95-A4.pdf
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 95%.dxf" archives/renders/palm-over-chone-with-cuff-95.png
python scripts/scale_palm_thumb.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - palm+thumb 96%.dxf" 0.96
python scripts/print_pdf.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 96%.dxf" archives/print/thumb-and-palm-96-A4.pdf
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 96%.dxf" archives/renders/palm-over-chone-with-cuff-96.png
python scripts/scale_palm_thumb.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - palm+thumb 97%.dxf" 0.97
python scripts/print_pdf.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 97%.dxf" archives/print/thumb-and-palm-97-A4.pdf
python scripts/overlay_palm.py "archives/dxf/Laces Boxing 14OZ - palm+thumb 97%.dxf" archives/renders/palm-over-chone-with-cuff-97.png
python scripts/print_pdf.py "archives/dxf/Laces Boxing 14OZ - chone 105%.dxf" archives/print/chone-cuff-105-A4.pdf "Chone Cuff"
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - chone 105%.dxf" archives/print/chone-105-A4-tiled-butt.pdf "Chone"

python scripts/grow_mould_thumb.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 thumb half gap v2.dxf" archives/renders/mould1-thumb-half-gap-v2.png 0.5
python scripts/turn_mould_thumb.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 thumb chone angle.dxf" archives/renders/mould1-thumb-chone-angle.png
python scripts/mould1_from_chone_scaled.py "archives/dxf/Laces Boxing 14OZ - palm 96% cuff matched.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" archives/renders/mould1-minified-chone.png
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" archives/print/mould1-minified-chone-A4-tiled-butt.pdf "Mould 1"
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" archives/print/mould1-smoothed-A4-tiled-butt.pdf "Mould 1"
python scripts/lengthen_mould_thumb.py preview "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" archives/renders/mould1-smoothed-thumb-longer-preview.png 0.25 0.5 0.75 --name smoothed
python scripts/lengthen_mould_thumb.py preview-in-chone "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" archives/renders 0.25 0.5 0.75 --name smoothed
python scripts/lengthen_mould_thumb.py write-smooth "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.25in.dxf" archives/renders/mould1-smoothed-thumb-longer-0.25in.png 0.25 --name smoothed
python scripts/lengthen_mould_thumb.py write-smooth "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.5in.dxf" archives/renders/mould1-smoothed-thumb-longer-0.5in.png 0.5 --name smoothed
python scripts/lengthen_mould_thumb.py write-smooth "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in.dxf" archives/renders/mould1-smoothed-thumb-longer-0.75in.png 0.75 --name smoothed
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.25in.dxf" archives/print/mould1-smoothed-thumb+0.25in-A4-tiled-butt.pdf "Mould 1"
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.5in.dxf" archives/print/mould1-smoothed-thumb+0.5in-A4-tiled-butt.pdf "Mould 1"
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in.dxf" archives/print/mould1-smoothed-thumb+0.75in-A4-tiled-butt.pdf "Mould 1"
python scripts/lengthen_mould_thumb.py write-smooth "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" archives/renders/mould1-smoothed-thumb+0.75in-longer-2cm.png 0.7874015748 --name "smoothed +0.75in"
python scripts/print_free.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" archives/print/mould1-smoothed-thumb+0.75in+2cm-A4-tiled-butt.pdf "Mould 1"
python scripts/compare_mould1_outlines.py archives/renders/mould1-smoothed-vs-thumb+0.75in-vs-+0.75in+2cm.png "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" "Original (smoothed)" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in.dxf" "Thumb +0.75in" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" "Thumb +0.75in +2cm"
python scripts/measure_thumb_reach.py archives/renders/mould1-thumb-tip-to-wrist-corner-straight.png "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all.dxf" "Original (smoothed)" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in.dxf" "Thumb +0.75in" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" "Thumb +0.75in +2cm"
python scripts/measure_piece_size.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" mould-1 "archives/renders/mould1-thumb+0.75in+2cm-length-width.png"
python scripts/measure_piece_size.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone - edited - smoothed all thumb +0.75in +2cm.dxf" chone archives/renders/chone-length-width.png
python scripts/narrow_mould_thumb.py "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb -0.25in.dxf" archives/renders/mould1-minified-chone-thumb-narrow-0.25in.png 0.25
python scripts/lengthen_mould_thumb.py preview-in-chone "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" archives/renders 0.25 0.5 0.75
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone slim 0.125in each side.dxf" archives/renders/mould1-minified-chone-slim-0.125in-each-side.png 0.125
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone slim 0.25in each side.dxf" archives/renders/mould1-minified-chone-slim-0.25in-each-side.png 0.25
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.25in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.25in slim 0.125in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.25in-slim-0.125in-each-side.png 0.125
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.25in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.25in slim 0.25in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.25in-slim-0.25in-each-side.png 0.25
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.5in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.5in slim 0.125in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.5in-slim-0.125in-each-side.png 0.125
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.5in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.5in slim 0.25in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.5in-slim-0.25in-each-side.png 0.25
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.75in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.75in slim 0.125in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.75in-slim-0.125in-each-side.png 0.125
python scripts/slim_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.75in.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.75in slim 0.25in each side.dxf" archives/renders/mould1-minified-chone-thumb+0.75in-slim-0.25in-each-side.png 0.25
python scripts/lengthen_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.25in.dxf" archives/renders/mould1-minified-chone-thumb-longer-0.25in.png 0.25
python scripts/lengthen_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.5in.dxf" archives/renders/mould1-minified-chone-thumb-longer-0.5in.png 0.5
python scripts/lengthen_mould_thumb.py write "archives/dxf/Laces Boxing 14OZ - mould1 minified chone.dxf" "archives/dxf/Laces Boxing 14OZ - mould1 minified chone thumb +0.75in.dxf" archives/renders/mould1-minified-chone-thumb-longer-0.75in.png 0.75

python scripts/export_3d.py "archives/dxf/Laces Boxing 14OZ (1).dxf" viewer/glove-data.js

python scripts/mould_from_chone.py "archives/dxf/Laces Boxing 14OZ (1).dxf" "archives/dxf/Mould from Chone - 1in foam.dxf" --foam 1.0 \
  --config viewer/config/mould-from-chone-flat.json --base viewer/config/chone-fit-config.json
```

## Testing the Sewing Lab

`test_sewing.mjs` checks `sewing-lab/`: the thumb seam against the known lengths, the usual seams, the gathers and ruffles and how they're drawn on the glove (`NEAT=off` in front tests it with **Neat folds** off), Edit pattern, Draw color, and that the glove closes round thin foam (10 mm) and doesn't round very thick foam (50 mm). It needs Node 18+ and the `delaunator` package, installed anywhere outside the repo. Run one size and foam thickness per terminal to finish sooner:

```sh
node scripts/test_sewing.mjs <folder>/node_modules/delaunator/index.js "" 6 14oz 10
```
