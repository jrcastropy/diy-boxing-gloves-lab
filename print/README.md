# Print

True-size A4 PDFs of every current piece, one PDF each. **Print at 100% ("actual size"), not "fit to page".** Every page has check rulers made from real units (inches and cm). Measure them before you cut.

All are for the left hand. There are no right-hand prints yet. The leather pieces are at the **cutting-machine size**, so the paper matches the cut leather. On the 14 oz that is bigger than the regular-printer sheet.

| 14 oz (`14oz/`) | 16 oz (`16oz/`) | Pages |
| --- | --- | --- |
| `palm.pdf`, with holes and marking lines | `palm.pdf`, with holes and marking lines | 2 |
| `thumb.pdf`, with holes and marking lines | `inside-thumb.pdf`, with holes and marking lines | 1 |
| `chone-body.pdf` | `chone.pdf` | 3 |
| `chone-thumb.pdf` | `outside-thumb.pdf` | 1 |
| `chone-cuff.pdf` | `cuff.pdf` | 1 |
| `thumb-strap.pdf` | `thumb-strap.pdf` | 1 |
| `finger-pad.pdf` | `finger-pad.pdf` | 1 |
| `mould-1.pdf` (3 pages), `mould-2.pdf` (2), `cuff-mould.pdf` (1): the foam moulds | `mould-1.pdf` (3 pages), `cuff-mould.pdf` (1): the foam moulds | |

The palm and thumb are printed from the cardboard patterns, which have the same outline as the leather pieces.

On a piece with more than one page, cut exactly on the solid border, butt the edges together and tape. There are no overlaps. The small map in the top-right corner shows where the page goes.

To redraw them after the current DXFs change (all but the 14 oz moulds), from the repo's root:

```
uv run --with ezdxf --with shapely --with matplotlib python scripts/make_prints.py
```

The 14 oz moulds come from `scripts/print_free.py` and `dxf/14oz/foam_moulds/left-foam-moulds.dxf`.

| Source file | What it is |
| --- | --- |
| `source/16oz-boxing-glove-patterns.pdf` | **Source, not made here:** the 16 oz lace-up pattern as a scanned PDF (8 A4 pages, 2 × 4 tiles). Its scale bar is wrong, so don't trust it. Traced into `archives/dxf/Laces Boxing 16OZ - traced from scanned PDF.dxf`; see [`../docs/16oz-pdf-trace.md`](../docs/16oz-pdf-trace.md). |

Older prints are in `../archives/print/` (gitignored).
