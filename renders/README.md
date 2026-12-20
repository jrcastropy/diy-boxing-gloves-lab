# Renders

PNG images of the pattern made by the scripts in [`../scripts/`](../scripts/). They're outputs, so re-run the script to update one rather than editing it.

| Image | What it shows | Made by |
| --- | --- | --- |
| `chone.png`, `chone-cuff.png`, `front-palm.png`, `thumb.png`, `thumb-panel.png`, `mould-1.png`, `mould-2.png`, `cuff-mould.png`, `scale-bar.png` | One pattern piece each, on its own | `render_pieces.py` |
| `latest-cutting-machine/14oz/`, `latest-cutting-machine/16oz/` | **The current cutting-machine files,** one image per mat, named like its DXF in `dxf/<size>/<hand>/cutting-machine/`, as Silhouette Studio shows it. Also the current cardboard patterns (`palm-cardboard-pattern.png`, and `thumb-cardboard-pattern.png`). Drawn 2026-12-20, the 16 oz palm-colour mats and cards 2026-12-21; redraw an image when its DXF is replaced. | `render_mat.py`; the cardboard ones are copies of the images named in `dxf/<size>/README.md` |
| `latest-leather/` (`front-palm.png`, `chone.png`, `chone-cuff.png`, `thumb.png`, `thumb-panel.png`) | The five leather pieces, one each on its own, from `latest.dxf` (a copy of `smoothed all thumb +0.75in +2cm`). Only Mould 1 differs from `smoothed all.dxf`, so these pieces are the same as in that file. | `render_pieces.py` on `dxf/archives/latest.dxf`, keeping only the leather pieces |
| `full-layout.png` | The whole pattern sheet, from the original DXF | not made by a script in this repo |
| `chone-with-cuff.png` | The Chone Cuff joined to the bottom of the Chone | `join_chone_cuff.py` |
| `palm-over-chone-with-cuff.png` | The Front Palm laid over the joined back | `overlay_palm.py` |
| `palm-over-chone-with-cuff-105.png` (and `-102`, `-103`, `-110`, `-115`, `-120`) | The same, using the scaled Chone test patterns | `overlay_palm.py` |
| `palm-over-chone-with-cuff-95.png` (and `-96`, `-97`) | The 95% (or 96%, 97%) Front Palm over the original Chone and matched Cuff, from the matching `palm+thumb` DXF | `overlay_palm.py` |
| `16oz-mirrored.png` | The whole 16 oz sheet with the Palm, Inside Thumb and Cuff mirrored, so every piece is drawn for the same direction | ezdxf drawing of `dxf/archives/Laces Boxing 16OZ - palm, inside thumb and cuff mirrored.dxf` |
| `16oz-sheet.png` | The whole 16 oz sheet, from `dxf/archives/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf` | ezdxf drawing |
| `16oz-sheet-right-hand.png`, `16oz-sheet-left-hand.png` | The 16 oz right- and left-hand sheets, from `dxf/16oz/<hand>/regular-printer/<hand>-regular-printer.dxf` | `render_sheet.py` |
| `16oz-palm-over-chone-with-cuff.png` | The 16 oz Palm over the 16 oz Chone and Cuff, from `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf` | `overlay_palm_16oz.py` |
| `16oz-palm-over-chone-with-cuff-and-thumb.png` | The same, with the Outside Thumb laid on the Chone's lower-left edge (its tip on the Chone's bottom-left corner) | `overlay_palm_16oz.py --thumb` |
| `16oz-widened-vs-not.png` | The 16 oz Chone, Cuff and Outside Thumb joined as sewn: not widened (`Laces Boxing 16OZ - cuff follows chone.dxf`, grey) against widened 0.72" on the right (`Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf`, blue) | `compare_16oz_versions.py` |
| `16oz-leather-cut.png` | The 16 oz leather cut: each piece's cut line over the pattern's outer line, 5 mm strips shaded, from `Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf` | `render_leather_cut_16oz.py` |
| `16oz-leather-cut-palm-over-chone.png` | Palm over the Chone with the Cuff and Outside Thumb, the leather-cut outlines in magenta, Cuff joined outer to outer and drawn as cut (its bottom on the Palm's bottom) | `overlay_palm_16oz.py --thumb --cut` |
| `16oz-palm-cardboard-template-2mm-60mm.png` | The 16 oz Palm cardboard template, from `Laces Boxing 16OZ - palm cardboard template - no lettering - 2mm x 60mm slots - studio top 10mm.dxf` | `palm_template_16oz.py` |
| `16oz-leather-cut-all-101.06-<left|right>-hand-<palm|chone>-colour-...png`, `16oz-<palm|thumb>-cardboard-template-101.06.png` | **The current 16 oz mats and cards** | `render_mat.py`, `cards_16oz.py` |
| `16oz-scaled-up-3mm-preview.png` | Every 16 oz piece before and after the 101.06% | one-off drawing |
| `16oz-palm-card-before-vs-after.png` | The 16 oz palm card before and after 2026-12-21, with the gaps between the rows | `compare_palm_cards_16oz.py` |
| `16oz-palm-cardboard-template-no-notches.png` | A 16 oz palm card before the 101.06%, from `Laces Boxing 16OZ - palm cardboard template - grip 23.1mm, strap, curved and centre lines, no notches - both hands, no lettering - studio top 10mm.dxf` | `cards_16oz.py palm` |
| `16oz-leather-cut-no-notches-<left|right>-hand-chone-colour-...png`, `16oz-leather-cut-inside-thumb-106.5-no-notches-1x6cm-strap-<left|right>-hand-palm-colour-...png` | 16 oz mats before the 101.06%, without notches, the palm-colour ones with the thumb strap (the same name without `1x6cm-strap` is before the strap) | `render_mat.py` |
| `16oz-palm-cardboard-template-grip-23.1mm.png` | The same card with the notches, superseded the same day | `cards_16oz.py palm` |
| `16oz-palm-cardboard-template-marks.png` | An earlier 16 oz palm card (straight diagonal line, grip lines 30.2 mm apart), from `Laces Boxing 16OZ - palm cardboard template - strap, grip, straight and centre lines - both hands, no lettering - studio top 10mm.dxf` | `cards_16oz.py palm` |
| `16oz-thumb-cardboard-template-106.5-marks.png` | The 16 oz Thumb card before the 101.06%, from `Laces Boxing 16OZ - thumb cardboard template 106.5% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf` | `cards_16oz.py thumb` |
| `16oz-leather-cut-inside-thumb-106.5-<left|right>-hand-palm-colour-12x24-10mm-edge-10mm-gap.png` | The 16 oz palm-colour mats with the bigger Inside Thumb, before the notches were removed | `render_mat.py` |
| `14oz-printer-thumb-seam+10mm.png` | The 14 oz printer Thumb, current (grey) against the one with a 10 mm longer seam edge (red), both hands | ezdxf and matplotlib |
| `leather-cut-left-hand-palm-colour-12x24-thumb-upscaled-seam+12mm.png`, `leather-cut-right-hand-...` | The 14 oz palm-colour mats with the Thumb scaled up evenly, seam edge 1 cm longer | `render_mat.py` |
| `leather-cut-left-hand-palm-colour-12x24-thumb-upscaled-to-fit.png`, `leather-cut-right-hand-...` | The 14 oz palm-colour mats with the Thumb scaled up evenly to reach both palm corners, sewn 5 mm from the edge | `render_mat.py` |
| `14oz-thumb-before-vs-upscaled-to-fit.png` | The 14 oz cutting-machine Thumb, current against upscaled to fit: side by side and laid over each other, same scale | ezdxf and matplotlib |
| `14oz-chone-and-moulds-previous-vs-109.7.png` | What-if picture only: the 14 oz Thumb, Chone thumb, Chone body, Cuff and foam moulds, previous size against 9.7% bigger. Only the Thumb was really made bigger | ezdxf and matplotlib |
| `14oz-chone-thumb-joined-to-body-previous-vs-109.7.png` | What-if picture only: the 14 oz Chone thumb placed on the Chone body, its outer edge on the body's inner line, previous size against both pieces 9.7% bigger | ezdxf and matplotlib |
| `14oz-palm-over-chone-previous-vs-109.7.png` | What-if picture only: the 14 oz palm over the Chone body, Chone thumb and Cuff, previous size against those three 9.7% bigger. The palm is the same in both, and the outer edges of the Chone thumb and Cuff are on the body's inner lines | ezdxf and matplotlib |
| `14oz-palm-over-chone-cuff-trimmed-to-palm.png` | The 14 oz palm over the Chone body, Chone thumb and Cuff, as now against the Cuff trimmed level with the palm's bottom. Outer edges of the Chone thumb and Cuff on the body's inner lines | ezdxf and matplotlib |
| `14oz-palm-over-chone-cuff-level-with-palm.png` | The same, with the Cuff level with the palm on the bottom and the lace side | ezdxf and matplotlib |
| `leather-cut-left-hand-chone-thumb-and-cuff-colour-12x24-109.6-cuff-level-with-palm.png`, `leather-cut-right-hand-...` | The 14 oz Chone thumb and Cuff mats with that Cuff | `render_mat.py` |
| `leather-cut-left-hand-chone-thumb-and-cuff-colour-12x24-109.6-cuff-trimmed-to-palm.png`, `leather-cut-right-hand-...` | The 14 oz Chone thumb and Cuff mats with the Cuff trimmed to the palm | `render_mat.py` |
| `14oz-thumb-cardboard-template-106.3.png` | The 14 oz Thumb cardboard template, from `Laces Boxing 14OZ - thumb cardboard template 106.3% - both hands, no lettering - studio top 10mm.dxf` | `thumb_template.py` |
| `14oz-thumb-cardboard-template-106.3-marks.png` | The 14 oz Thumb cardboard template with the gather, centre and strap lines, from `Laces Boxing 14OZ - thumb cardboard template 106.3% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf` | `thumb_template.py --marks` |
| `14oz-thumb-cardboard-template-116.6-marks.png` | The same for the bigger Thumb, from `Laces Boxing 14OZ - thumb cardboard template 116.6% - gather, centre and strap lines - both hands, no lettering - studio top 10mm.dxf` | `thumb_template.py` |
| `14oz-thumb-cardboard-template-marks-preview.png` | Labelled preview of the three lines on the thumb card, with their distances | one-off drawing |
| `14oz-palm-cardboard-template-108.3.png` | The 14 oz palm cardboard template before the 2026-12-20 lines, fingertips up, from `Laces Boxing 14OZ - palm cardboard template 108.3% - both hands, no lettering - studio top 10mm.dxf` | one-off drawing |
| `14oz-palm-cardboard-template-108.3-marks.png` | The 14 oz palm cardboard template with the strap, grip, straight and centre lines, from `Laces Boxing 14OZ - palm cardboard template 108.3% - strap, grip, straight and centre lines - both hands, no lettering - studio top 10mm.dxf` | `palm_card_lines.py` |
| `14oz-palm-cardboard-template-marks-preview.png`, `...-preview-2.png` | Labelled previews of the new palm card lines (first and second version; the second still has two short pieces by the lace slot that were dropped) | one-off drawings |
| `16oz-leather-cut-<right|left>-hand-chone-colour-12x24-10mm-edge-10mm-gap.png` | The 16 oz Chone-colour mats, right and left hand, as Silhouette Studio shows them, from `Laces Boxing 16OZ - leather cut - right hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf` and `Laces Boxing 16OZ - leather cut - left hand - chone colour 12x24 - studio top 10mm edge 10mm gap.dxf` | `render_mat.py` |
| `16oz-leather-cut-<right|left>-hand-palm-colour-12x24-10mm-edge-10mm-gap.png` | The 16 oz palm-colour mats, right and left hand, from `Laces Boxing 16OZ - leather cut - right hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf` and `Laces Boxing 16OZ - leather cut - left hand - palm colour 12x24 - studio top 10mm edge 10mm gap.dxf` | `render_mat.py` |
| `16oz-thumb-seam-compare.png` | The 16 oz Thumb seam straightened: Palm notch outer line (6.317") vs Inside Thumb hooked edge outer line (6.443"), outer to outer (Palm and Inside Thumb are the same in every 16 oz file) | `compare_thumb_seam_16oz.py` |
| `chone-14oz-vs-16oz.png` | Outer cut lines over each other: the 14 oz Chone (thumb included, right-hand printer sheet) and the 16 oz Chone with its Outside Thumb sewn on, from `Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf` | `compare_14oz_16oz.py` |
| `palm-14oz-vs-16oz.png` | The same for the palms (the 14 oz right-hand palm mirrored to face the same way) | `compare_14oz_16oz.py` |
| `thumb-seam-compare.png` | The two edges of the Thumb seam, straightened side by side | `compare_thumb_seam.py` |
| `chone-vs-mould1.png` | Mould 1 inside the Chone at 100/110/115/120%, coloured by how much room is left to wrap the foam | `chone_vs_mould.py` |
| `chone-mould-relation.png` | The gap between each mould and the leather that covers it, after the even-gap fit | `chone_mould_relation.py` |

[`../scripts/README.md`](../scripts/README.md) has the exact commands.
