"""Draw the 14 oz and 16 oz pieces over each other (outer cut lines), with sizes.

- Chone: the 14 oz Chone (one piece, thumb included) against the 16 oz Chone with its
  Outside Thumb laid on its lower-left edge (as overlay_palm_16oz.py --thumb does).
- Palm: the 14 oz Front Palm against the 16 oz Palm. The 14 oz right-hand sheet's palm is
  drawn for the right hand, so it is mirrored in the picture to face the same way.

Each pair is lined up at its bottom-right corner, bottoms level.

Usage: python scripts/compare_14oz_16oz.py 14OZ.dxf 16OZ.dxf archives/renders/chone-14oz-vs-16oz.png archives/renders/palm-14oz-vs-16oz.png
       14OZ.dxf: e.g. dxf/14oz/right/regular-printer/right-regular-printer.dxf
"""
import sys

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf import bbox
from shapely import affinity
from shapely.geometry import Polygon, box

import overlay_palm_16oz as o
from compare_thumb_seam_16oz import outer_loop
from render_pieces import poly

CHONE_14, PALM_14 = "95", "2EE"


def P(pts):
    g = Polygon(pts)
    return g if g.is_valid else g.buffer(0)


def bottom_right(g):
    pts = list(g.exterior.coords)
    y = min(p[1] for p in pts)
    return max(p[0] for p in pts if p[1] < y + 0.05), y


def to_origin(*geoms):
    x, y = bottom_right(geoms[0])
    return [affinity.translate(g, -x, -y) for g in geoms]


def notch_left(p):
    x0, y0, x1, y1 = p.bounds
    band = p.intersection(box(x0, y0 + 0.45 * (y1 - y0), x1, y0 + 0.6 * (y1 - y0)))
    mid = (x0 + x1) / 2
    return band.intersection(box(x0, y0, mid, y1)).area < band.intersection(box(mid, y0, x1, y1)).area


def size(g):
    x0, y0, x1, y1 = g.bounds
    return f'{x1 - x0:.2f}" x {y1 - y0:.2f}", {g.area:.1f} sq in'


def draw(out, title, items, fill=None):
    fig, ax = plt.subplots(figsize=(10, 11))
    for g, colour, label, lw in items:
        x, y = g.exterior.xy
        ax.plot(x, y, color=colour, lw=lw, label=label)
    for g, colour in fill or []:
        ax.fill(*g.exterior.xy, color=colour, alpha=0.06)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25)
    ax.set_xlabel("inches (bottom-right corners lined up at 0,0)")
    ax.set_title(title)
    ax.legend(loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=100, facecolor="white")
    plt.close(fig)


def main(dxf14, dxf16, out_chone, out_palm):
    d14 = ezdxf.readfile(dxf14)
    c14, p14 = P(poly(d14.entitydb[CHONE_14])), P(poly(d14.entitydb[PALM_14]))

    d16 = ezdxf.readfile(dxf16)
    msp, db = d16.modelspace(), d16.entitydb
    pc = o.pieces(msp)
    chone16 = P(outer_loop(msp, o.BOXES["chone"]))
    palm16 = P(outer_loop(msp, o.BOXES["palm"]))
    o.attach_thumb(msp, db, pc["outside thumb"])
    b = bbox.extents([db[h] for h in pc["outside thumb"]])
    thumb16 = P(outer_loop(msp, (b.extmin.x - 0.01, b.extmax.x + 0.01, b.extmin.y - 0.01, b.extmax.y + 0.01)))
    both16 = chone16.union(thumb16)

    (c14,) = to_origin(c14)
    ch16, th16, u16 = to_origin(chone16, thumb16, both16)
    draw(out_chone, "Chone with thumb, outer cut lines: 14 oz vs 16 oz", [
        (c14, "black", f"14 oz Chone, thumb included: {size(c14)}", 2),
        (ch16, "#1f4fd6", f"16 oz Chone: {size(ch16)}", 1.6),
        (th16, "#1a9e3a", f"16 oz Outside Thumb, sewn on: {size(th16)}", 1.6),
    ], fill=[(u16, "#1f4fd6"), (c14, "black")])

    mirrored = notch_left(p14) != notch_left(palm16)
    if mirrored:
        p14 = affinity.scale(p14, -1, 1, origin="centroid")
    (p14,), (p16,) = to_origin(p14), to_origin(palm16)
    draw(out_palm, "Palm, outer cut lines: 14 oz vs 16 oz", [
        (p14, "black", f"14 oz Front Palm{' (mirrored to match)' if mirrored else ''}: {size(p14)}", 2),
        (p16, "#d62728", f"16 oz Palm: {size(p16)}", 1.6),
    ], fill=[(p14, "black"), (p16, "#d62728")])

    print(f"14 oz Chone (thumb incl.): {size(c14)}")
    print(f"16 oz Chone + Outside Thumb: {size(u16)} ({u16.area / c14.area * 100:.0f}% of the 14 oz)")
    print(f"14 oz palm: {size(p14)};  16 oz palm: {size(p16)}")
    print(f"Chone (with thumb) / palm area: 14 oz {c14.area / p14.area:.2f}, 16 oz {u16.area / p16.area:.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
