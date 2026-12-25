"""True-size A4 prints of every current piece, one PDF each, in print/14oz/ and print/16oz/.

Left hand, at the cutting-machine size, so the paper matches the cut leather (there are
no right-hand prints yet). The palm and the thumb come from the cardboard patterns: the same
outline as the leather piece, plus the holes and marking lines. The rest come from
dxf/<size>/left/cutting-machine/items/. The 14 oz foam moulds are not made here
(print_free.py, from dxf/14oz/foam_moulds/); the 16 oz Mould 1 and Cuff Mould are, from their
cardboard patterns.

A piece too big for one page goes on as few as possible with butt joins (print_free.py):
cut on the solid border, butt the edges together, tape. Every page has check rulers.
Print at 100% / "Actual size" (NOT "Fit to page"). Overwrites the PDFs.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely --with matplotlib python scripts/make_prints.py [14oz|16oz]
"""
import math
import sys
from pathlib import Path

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from make_images import CARD_TURN, TURN, closed
from print_free import A4, CUT_LW, as_polys, draw_region, mini_map, search, snap_edges
from print_tiled import MARGIN, margin_rulers
from thumb_stitched_3d import MM, mm, rot

PAD = 0.05  # inches kept clear around a piece; with more, the 16 oz palm is a hair too wide for a page
# the pieces printed from their cardboard pattern
CARDS = {"14oz": {"palm": "palm", "thumb": "thumb"}, "16oz": {"palm": "palm", "inside-thumb": "thumb"}}


def rings(src, turn):
    """Every line of the file in inches, turned upright, the piece's outline first."""
    out = [[(x / MM, y / MM) for x, y in rot(mm(e), math.radians(turn))] for e in ezdxf.readfile(src).modelspace()]
    return sorted(out, key=lambda r: -Polygon(r).buffer(0).area)


def layout(shape):
    """The pages: one, centred, if the piece fits; else print_free's fewest pages with butt joins."""
    x0, y0, x1, y1 = shape.bounds
    for pw, ph in (A4, A4[::-1]):
        w, h = pw - 2 * MARGIN, ph - 2 * MARGIN
        if x1 - x0 <= w and y1 - y0 <= h:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            rect = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            return [{"pw": pw, "ph": ph, "rect": rect, "own": rect}]
    pages, taken = [], Polygon()
    for (_, pw, ph, w, h), x, y in search(shape):
        rect = box(x, y, x + w, y + h)
        pages.append({"pw": pw, "ph": ph, "rect": rect, "own": rect.difference(taken).intersection(box(*shape.bounds)).buffer(0)})
        taken = taken.union(rect)
    snap_edges(pages, shape)
    pages = [p for p in pages if p["own"].area > 1e-3]
    owns = [p["own"] for p in pages]
    assert unary_union(owns).buffer(1e-6).contains(shape.buffer(-1e-6)), "the pages don't cover the piece"
    assert all(a.intersection(b).area < 1e-6 for i, a in enumerate(owns) for b in owns[i + 1:]), "pages overlap"
    assert all(p["own"].difference(p["rect"]).area < 1e-4 for p in pages), "outside the printable area"
    assert all(o.area - o.buffer(-0.1).buffer(0.1, join_style=2).area < 1e-3 for o in owns), "a page has a sliver"
    return sorted(pages, key=lambda p: (-round(p["own"].bounds[3], 1), p["own"].bounds[0]))


def make(lines, title, out):
    outline = Polygon(lines[0]).buffer(0)
    pages = layout(outline.buffer(PAD))
    x0, y0, x1, y1 = outline.bounds
    size = f"{(x1 - x0) * MM:.1f} x {(y1 - y0) * MM:.1f} mm"
    with PdfPages(out) as pdf:
        for i, p in enumerate(pages):
            pw, ph = p["pw"], p["ph"]
            a, b, c, d = p["rect"].bounds
            fig = plt.figure(figsize=(pw, ph))
            pg = fig.add_axes([0, 0, 1, 1])
            pg.set(xlim=(0, pw), ylim=(0, ph))
            pg.axis("off")
            ax = fig.add_axes([MARGIN / pw, MARGIN / ph, (c - a) / pw, (d - b) / ph])
            ax.set(xlim=(a, c), ylim=(b, d))
            ax.axis("off")
            clip = PathPatch(MplPath.make_compound_path(*[MplPath(list(q.exterior.coords), closed=True)
                                                          for q in as_polys(p["own"])]), transform=ax.transData, visible=False)
            ax.add_patch(clip)
            for k, r in enumerate(lines):
                ln, = ax.plot(*closed(r), color="black", lw=0.5 if k else 0.8)
                ln.set_clip_path(clip)
            note = "Print at 100% / Actual size."
            if len(pages) > 1:
                draw_region(ax, p["own"], color="black", lw=CUT_LW, solid_capstyle="projecting", clip_on=False)
                note += " Cut exactly on the solid border, butt the edges together, tape."
                rects = [q["rect"].bounds for q in pages]
                w = max(r[2] for r in rects) - min(r[0] for r in rects)
                h = max(r[3] for r in rects) - min(r[1] for r in rects)
                s = (MARGIN - 0.15) / h
                mini_map(pg, pages, i, pw - MARGIN - w * s, ph - MARGIN + 0.05, s)
            pg.text(MARGIN, ph - MARGIN + 0.32, f"{title}  -  {size}  -  page {i + 1} of {len(pages)}", fontsize=8, va="bottom")
            pg.text(MARGIN, ph - MARGIN + 0.12, note + " Left hand.", fontsize=6, va="bottom")
            margin_rulers(pg)
            pdf.savefig(fig)
            plt.close(fig)
    print(f"{out}: {size}, {len(pages)} page{'s' * (len(pages) > 1)}")


def main(*sizes):
    for size in sizes or ("14oz", "16oz"):
        src, out = Path("dxf") / size, Path("print") / size
        out.mkdir(parents=True, exist_ok=True)
        for f in sorted((src / "left/cutting-machine/items").glob("*.dxf")):
            lines = rings(f, TURN[size].get(f.stem, 0))
            card = CARDS[size].get(f.stem)
            if card:
                item = Polygon(lines[0]).buffer(0)
                lines = rings(src / "cardboard_patterns" / f"{card}-cardboard-pattern.dxf", CARD_TURN[size][card])
                c = Polygon(lines[0]).buffer(0)
                off = [max(abs(u - v) for u, v in zip(*(((g.bounds[2] - g.bounds[0]), (g.bounds[3] - g.bounds[1])) for g in (item, c)))) * MM,
                       abs(item.area - c.area) / item.area]
                assert off[0] < 0.2 and off[1] < 0.002, f"{size} {f.stem}: the card doesn't match the leather piece {off}"
            make(lines, f"{size[:2]} oz {f.stem.replace('-', ' ')}", out / f"{f.stem}.pdf")
        if size == "16oz":
            for m in ("mould-1", "cuff-mould"):
                make(rings(src / f"cardboard_patterns/{m}-cardboard-pattern.dxf", 0), f"16 oz {m.replace('-', ' ')}", out / f"{m}.pdf")


if __name__ == "__main__":
    main(*sys.argv[1:])
