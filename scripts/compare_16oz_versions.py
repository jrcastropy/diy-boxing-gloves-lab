"""Draw several versions of the 16 oz Chone, Cuff and Outside Thumb over each other, joined
as they are sewn (Cuff under the Chone as in overlay_palm_16oz.py, Outside Thumb on the
Chone's lower-left edge), outer cut lines, in sheet coordinates. Prints their sizes.

Usage: python scripts/compare_16oz_versions.py OUT.png "FILE.dxf=label" ["FILE.dxf=label" ...]
The first version is drawn thickest, in grey.
"""
import sys

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf import bbox
from shapely import affinity
from shapely.geometry import Polygon

import overlay_palm_16oz as o
from compare_thumb_seam_16oz import outer_loop

STYLES = [("#888888", 2.6), ("#1f4fd6", 1.6), ("#d62728", 1.2), ("#1a9e3a", 1.0)]


def P(pts):
    g = Polygon(pts)
    return g if g.is_valid else g.buffer(0)


def load(path):
    doc = ezdxf.readfile(path)
    msp, db = doc.modelspace(), doc.entitydb
    pc = o.pieces(msp)
    chone = P(outer_loop(msp, o.BOXES["chone"]))
    cuff = P(outer_loop(msp, o.BOXES["cuff"]))
    ox0, ox1, _ = o.span(db[o.CHONE_OUTER_BOTTOM])
    _, _, cy = o.span(db[o.CHONE_INNER_BOTTOM])
    ux0, ux1, uy = o.span(db[o.CUFF_OUTER_TOP])
    cuff = affinity.translate(cuff, (ox0 + ox1) / 2 - (ux0 + ux1) / 2, cy - uy)
    o.attach_thumb(msp, db, pc["outside thumb"])
    b = bbox.extents([db[h] for h in pc["outside thumb"]])
    thumb = P(outer_loop(msp, (b.extmin.x - 0.01, b.extmax.x + 0.01, b.extmin.y - 0.01, b.extmax.y + 0.01)))
    return chone, cuff, thumb


def main(out, versions):
    fig, ax = plt.subplots(figsize=(10, 12.5))
    for k, (path, label) in enumerate(versions):
        colour, lw = STYLES[k % len(STYLES)]
        shapes = load(path)
        for i, g in enumerate(shapes):
            ax.plot(*g.exterior.xy, color=colour, lw=lw, label=label if i == 0 else None)
        print(label)
        for g, name in zip(shapes, ("Chone", "Cuff", "Outside Thumb")):
            x0, y0, x1, y1 = g.bounds
            print(f'  {name}: {x1 - x0:.3f}" x {y1 - y0:.3f}", {g.area:.1f} sq in')
    ax.set_aspect("equal")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper left")
    ax.set_title("16 oz Chone, Cuff and Outside Thumb (outer cut lines, joined as sewn)")
    ax.set_xlabel("inches")
    fig.tight_layout()
    fig.savefig(out, dpi=100, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1], [tuple(a.rsplit("=", 1)) for a in sys.argv[2:]])
