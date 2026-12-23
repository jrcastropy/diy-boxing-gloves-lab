"""The 16 oz Thumb seam, like compare_thumb_seam.py does for 14 oz, but outer line to outer line.

- Palm: thumb-notch OUTER line, from the notch's top corner to its lower corner.
- Inside Thumb: the hooked (concave) edge's OUTER line, tip to tip; it has the notch's shape.

Both measured along the curve and drawn as straight bars at true length.
The traced outlines are split into several splines, so each piece's are chained into
loops and the largest loop (the cut line) is used.

Usage: python scripts/compare_thumb_seam_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-thumb-seam-compare.png
"""
import math
import sys

import ezdxf
from ezdxf import bbox

from compare_thumb_seam import draw_bars, sharp_corners, shorter_arc
from render_pieces import poly

BOXES = {"palm": (0.0, 7.0, 28.74, 40.0), "inside thumb": (11.3, 15.2, 0.0, 7.2)}
# Notch corners on the palm's outer line (mirrored file): top, where the notch leaves the
# palm's left side under the knuckle band; lower, where it meets the straight lower side.
NOTCH_TOP, NOTCH_LOWER = (0.143, 36.709), (0.105, 32.877)


def outer_loop(msp, box):
    x0, x1, y0, y1 = box
    segs = []
    for e in msp:
        if e.dxftype() != "SPLINE":
            continue
        b = bbox.extents([e])
        if x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1:
            segs.append(poly(e))
    loops = []
    while segs:
        cur = segs.pop(0)
        while segs:
            d, i, t = min(
                (math.dist(cur[-1], t[0]), i, t)
                for i, s in enumerate(segs) for t in (s, s[::-1])
            )
            if d > 0.02:
                break
            cur += t[1:]
            segs.pop(i)
        loops.append(cur)

    def area(p):
        return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]))) / 2

    loop = max(loops, key=area)
    return loop[:-1] if math.dist(loop[0], loop[-1]) < 1e-6 else loop


def palm_notch_outer(msp):
    pts = outer_loop(msp, BOXES["palm"])
    a, b = (min(range(len(pts)), key=lambda i: math.dist(pts[i], c)) for c in (NOTCH_TOP, NOTCH_LOWER))
    assert math.dist(pts[a], NOTCH_TOP) < 0.02 and math.dist(pts[b], NOTCH_LOWER) < 0.02
    return shorter_arc(pts, a, b)


def inside_thumb_hook_outer(msp):
    pts = outer_loop(msp, BOXES["inside thumb"])
    tips = []
    for i in sharp_corners(pts, thr=30):
        if not tips or math.dist(pts[i], pts[tips[-1]]) > 0.15:
            tips.append(i)
    assert len(tips) == 2, tips
    return shorter_arc(pts, *tips)


def main(dxf, out):
    msp = ezdxf.readfile(dxf).modelspace()
    palm = palm_notch_outer(msp)
    thumb = inside_thumb_hook_outer(msp)
    bars = [
        ("16 oz Palm notch, outer line", palm, "#d62728"),
        ("16 oz Inside Thumb hooked edge, outer line", thumb, "#1f4fd6"),
    ]
    longer, diff = draw_bars(bars, out, ("Palm", "Inside Thumb"))
    print(f"palm notch outer: {palm:.3f}\" ({palm * 25.4:.1f} mm)   inside thumb hook outer: {thumb:.3f}\" "
          f"({thumb * 25.4:.1f} mm)   {longer} longer by {abs(diff):.3f}\" ({abs(diff) * 25.4:.1f} mm)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
