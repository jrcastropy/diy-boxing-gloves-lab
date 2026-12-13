"""Make the 16 oz Cuff follow the Chone, and square off the Chone's bottom-right corner.

Works on the 16 oz DXF with every piece facing one direction
("... - palm, inside thumb and cuff mirrored.dxf"). Pieces stay where they are on the sheet.

1. Chone, bottom-right corner (outer line): the rebuilt right edge bulged out and hooked
   back in over its last 0.5". Below 24.6" it now runs straight down to the bottom line,
   at the x the right edge has just above (24.6"-24.9"); the bottom line is extended to meet
   it. The Chone's inner (stitch) line is not touched.
2. Cuff: top outer edge exactly as long as the Chone's bottom outer edge (corner to corner);
   right side follows the Chone's right edge (its slope over the 0.6"-4" above the bottom);
   left side keeps the Cuff's own slope; same height as before. The inner line is the outer
   one moved in by the Cuff's own stitch allowance (mean of its four sides). The Cuff is
   rebuilt from its top-left outer corner, which stays where it was on the sheet.

The lines are changed in place (same handles, layer and linetype), so the other 16 oz
scripts still find them. Straight edges are degree-1 splines; the corner is a dense
degree-1 spline through the old curve.

Usage: python scripts/reshape_cuff_16oz.py SRC DST
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
import numpy as np
from shapely.geometry import LineString, Point, Polygon

from render_pieces import poly

CHONE_RIGHT, CHONE_BOTTOM = "59", "58"
CUFF_OUTER = {"top": "48", "left": "49", "bottom": "4A", "right": "4B"}
CUFF_INNER = {"top": "75", "left": "76", "bottom": "77", "right": "72"}
CUFF_INNER_EXTRA = ("73", "74")  # tiny pieces at the inner top-right corner; replaced by the new right side
CORNER_FROM = 24.6  # y above which the Chone's right edge is kept as it is


def set_points(e, pts):
    """Make spline e a degree-1 spline through pts (in that order)."""
    n = len(pts)
    e.dxf.degree = 1
    e.fit_points = []
    e.weights = []
    e.control_points = [(x, y, 0) for x, y in pts]
    # clamped: the line starts and ends exactly on its first and last point
    e.knots = [0.0] + [float(k) for k in range(n)] + [float(n - 1)]


def mean_y(e):
    p = poly(e)
    return sum(q[1] for q in p) / len(p)


def main(src, dst):
    if Path(dst).exists():
        sys.exit(f"{dst} already exists; not overwriting")
    doc = ezdxf.readfile(src)
    db = doc.entitydb

    # --- 1. Chone bottom-right corner
    right = poly(db[CHONE_RIGHT])
    ybot = mean_y(db[CHONE_BOTTOM])
    band = [p[0] for p in right if CORNER_FROM < p[1] < CORNER_FROM + 0.3]
    xr = sum(band) / len(band)
    starts_low = right[0][1] < right[-1][1]
    kept = [p for p in right if p[1] >= CORNER_FROM]
    new_right = ([(xr, ybot)] + kept) if starts_low else (kept + [(xr, ybot)])
    set_points(db[CHONE_RIGHT], new_right)

    bottom = poly(db[CHONE_BOTTOM])
    left_first = bottom[0][0] < bottom[-1][0]
    bx0 = min(p[0] for p in bottom)
    new_bottom = [(bx0, ybot), (xr, ybot)] if left_first else [(xr, ybot), (bx0, ybot)]
    set_points(db[CHONE_BOTTOM], new_bottom)
    chone_w = xr - bx0

    # Chone right-edge slope (x per inch going down), from 0.6"-4" above the bottom
    ys = np.linspace(ybot + 0.6, ybot + 4.0, 40)
    line = LineString(new_right)
    xs = []
    for y in ys:
        hit = line.intersection(LineString([(xr - 1, y), (xr + 1, y)]))
        xs.append(hit.x if hit.geom_type == "Point" else max(g.x for g in hit.geoms))
    right_down = -np.polyfit(ys, xs, 1)[0]  # dx per inch going down

    # --- 2. Cuff
    o = {k: poly(db[h]) for k, h in CUFF_OUTER.items()}
    i = {k: poly(db[h]) for k, h in CUFF_INNER.items()}
    top_y = sum(p[1] for p in o["top"]) / len(o["top"])
    bot_y = sum(p[1] for p in o["bottom"]) / len(o["bottom"])
    H = top_y - bot_y
    lt = max(o["left"], key=lambda p: p[1])
    lb = min(o["left"], key=lambda p: p[1])
    left_down = (lb[0] - lt[0]) / (lt[1] - lb[1])  # dx per inch going down (positive = inward)
    x0 = min(p[0] for p in o["top"])

    old_outer = Polygon([lt, max(o["right"], key=lambda p: p[1]), min(o["right"], key=lambda p: p[1]), lb])
    allow = float(np.mean([old_outer.exterior.distance(Point(p)) for k in i for p in i[k]]))

    TL = (x0, top_y)
    TR = (x0 + chone_w, top_y)
    BR = (TR[0] + right_down * H, bot_y)
    BL = (x0 + left_down * H, bot_y)
    outer = Polygon([TL, TR, BR, BL])
    inner = outer.buffer(-allow, join_style=2)
    ip = list(inner.exterior.coords)[:-1]
    # name the inner corners by position
    iTL = min(ip, key=lambda p: math.dist(p, TL))
    iTR = min(ip, key=lambda p: math.dist(p, TR))
    iBR = min(ip, key=lambda p: math.dist(p, BR))
    iBL = min(ip, key=lambda p: math.dist(p, BL))

    for k, (a, b) in {"top": (TL, TR), "right": (TR, BR), "bottom": (BR, BL), "left": (BL, TL)}.items():
        set_points(db[CUFF_OUTER[k]], [a, b])
    for k, (a, b) in {"top": (iTL, iTR), "right": (iTR, iBR), "bottom": (iBR, iBL), "left": (iBL, iTL)}.items():
        set_points(db[CUFF_INNER[k]], [a, b])
    msp = doc.modelspace()
    for h in CUFF_INNER_EXTRA:
        msp.delete_entity(db[h])

    # label: keep its height, centre it across the new Cuff
    for e in msp.query("MTEXT"):
        if "CUFF" in e.text:
            e.dxf.insert = ((TL[0] + TR[0] + BR[0] + BL[0]) / 4, e.dxf.insert.y, 0)

    doc.saveas(dst)
    old_top = max(p[0] for p in o["top"]) - min(p[0] for p in o["top"])
    old_bot = max(p[0] for p in o["bottom"]) - min(p[0] for p in o["bottom"])
    print(f"Chone corner: right edge below {CORNER_FROM}\" now straight at x={xr:.3f}; bottom outer {chone_w:.3f}\"")
    print(f"Chone right edge: {right_down:+.4f}\" per inch going down (+ = outward on the right)")
    print(f"Cuff outer: top {old_top:.3f} -> {TR[0] - TL[0]:.3f}\", bottom {old_bot:.3f} -> {BR[0] - BL[0]:.3f}\", "
          f"height {H:.3f}\", left side {left_down:+.4f}\"/in inward, allowance {allow:.3f}\"")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
