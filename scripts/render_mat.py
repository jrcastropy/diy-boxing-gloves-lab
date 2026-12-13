"""Picture of a laid-out cutting mat as Silhouette Studio shows it (inches from the mat's
top-left, y down), in the same style as leather_cut.py layout: mat outline, the 10 mm edge
margin dashed in red, each piece filled in its colour with its size.

Usage: python scripts/render_mat.py MAT.dxf OUT.png "Title" [mat width in] [mat height in]
Defaults: 12 x 24. Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon

from leather_cut import EDGE_MARGIN, LAYOUT_GAP, MM, PIECE_COLOURS, is_hole
from render_pieces import poly


def main(src, out, title, mat_w="12", mat_h="24"):
    mat_w, mat_h = float(mat_w), float(mat_h)
    if Path(out).exists():
        sys.exit(f"{out} exists, not overwriting")
    fig, ax = plt.subplots(figsize=(8 * mat_w / 14, 8.6 * mat_h / 15))
    ax.add_patch(plt.Rectangle((0, 0), mat_w, mat_h, fill=False, lw=2, color="k"))
    ax.add_patch(plt.Rectangle((EDGE_MARGIN, EDGE_MARGIN), mat_w - 2 * EDGE_MARGIN, mat_h - 2 * EDGE_MARGIN,
                               fill=False, lw=0.8, ls="--", color="r"))
    for e in ezdxf.readfile(src).modelspace():
        c = PIECE_COLOURS.get(e.dxf.layer, "k")
        ring = [(x, y) for x, y, *_ in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)
        ring = [(x, -y) for x, y in ring]
        ring = ring + ring[:1]
        ax.plot([x for x, _ in ring], [y for _, y in ring], color=c, lw=0.8 if is_hole(e) else 1.2)
        if not is_hole(e):
            g = Polygon(ring)
            ax.fill(*g.exterior.xy, color=c, alpha=0.15)
            b = g.bounds
            pt = g.representative_point()
            ax.text(pt.x, pt.y, f'{e.dxf.layer}\n{b[2] - b[0]:.2f}" x {b[3] - b[1]:.2f}"',
                    ha="center", va="center", fontsize=9, color=c)
    ax.set_xlim(-0.5, mat_w + 0.5)
    ax.set_ylim(mat_h + 0.5, -0.5)
    ax.xaxis.tick_top()
    ax.set_aspect("equal")
    ax.set_xticks(range(0, int(mat_w) + 1))
    ax.set_yticks(range(0, int(mat_h) + 1))
    ax.grid(alpha=0.3)
    ax.set_title(f'{title}: {mat_w:g}" x {mat_h:g}" mat as in Silhouette Studio (inches from top-left)\n'
                 f"{LAYOUT_GAP / MM:g} mm between pieces, {EDGE_MARGIN / MM:g} mm from the edges (red dashes)", pad=20)
    fig.savefig(out, dpi=90, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:])
