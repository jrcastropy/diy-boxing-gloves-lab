"""Picture of the 16 oz palm card before and after 2026-12-21: side by side and laid over each other,
with the gaps between the double rows (middle to middle, measured from the files).

Usage: python scripts/compare_palm_cards_16oz.py OUT.png
"""
import sys

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely import affinity
from shapely.geometry import LineString, Polygon

A = "archives/dxf/Laces Boxing 16OZ - palm cardboard template - "
OLD = A + "no lettering - 2mm x 60mm slots - studio top 10mm.dxf"
NEW = A + "grip 23.1mm, strap, curved and centre lines, no notches - both hands, no lettering - studio top 10mm.dxf"
RED, BLUE = "#d62728", "#1f4fd6"


def load(f):
    g = [(e.dxf.layer, Polygon([(p[0] * 25.4, p[1] * 25.4) for p in e.get_points()])) for e in ezdxf.readfile(f).modelspace()]
    (o,) = [p for l, p in g if l == "palm"]
    x, y = o.bounds[:2]
    mv = lambda p: affinity.translate(p, -x, -y)
    return mv(o), [mv(p) for l, p in g if l != "palm"]


def middles(cuts, line, axis):
    """Middles of the slots a line crosses, along x (axis 0) or y (1)."""
    hit = [c.intersection(line).bounds for c in cuts if c.intersects(line)]
    return sorted((b[axis] + b[axis + 2]) / 2 for b in hit if b[axis + 2] - b[axis] < 3)


def main(out):
    (o, old), (o2, new) = load(OLD), load(NEW)
    assert o.symmetric_difference(o2).area < 12  # only the four notches
    w, h = o.bounds[2:]
    fig, axs = plt.subplots(1, 3, figsize=(24, 14.5), layout="constrained")
    for ax, title, sets, body in ((axs[0], "BEFORE", [(old, RED)], o), (axs[1], "AFTER", [(new, BLUE)], o2),
                            (axs[2], "BOTH: before red, after blue", [(old, RED), (new, BLUE)], o2)):
        ax.fill(*body.exterior.xy, fc="#f4ecd8", ec="black", lw=1.8)
        for cuts, c in sets:
            for g in cuts:
                ax.fill(*g.exterior.xy, fc=c, ec=c, alpha=0.6 if len(sets) == 2 else 0.9, lw=0.5)
        ax.set_title(title, fontsize=26, weight="bold")
        ax.set(xlim=(-6, w + 42), ylim=(-6, h + 5), aspect="equal")
        ax.axis("off")
    for ax, cuts, name in ((axs[0], old, "before"), (axs[1], new, "after")):
        y = middles(cuts, LineString([(60, 205), (60, 262)]), 1)
        x = middles(cuts, LineString([(0, 50), (w, 50)]), 0)
        assert len(y) == len(x) == 4, (y, x)
        print(name, "grip gaps", [round(b - a, 1) for a, b in zip(y, y[1:])], "U gaps", [round(b - a, 1) for a, b in zip(x, x[1:])])
        for a, b in zip(y, y[1:]):
            ax.annotate("", (w + 5, a), (w + 5, b), arrowprops={"arrowstyle": "<->", "lw": 1.5, "shrinkA": 0, "shrinkB": 0})
            ax.text(w + 9, (a + b) / 2, f"{b - a:.1f} mm", fontsize=19, va="center")
        ax.text(x[3] + 5, 50, f"U rows\n{x[3] - x[2]:.1f} mm", fontsize=19, va="center")
    fig.savefig(out, dpi=80, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
