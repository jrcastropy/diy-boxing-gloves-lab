"""The "why the Thumb runs short" page for the 16 oz: the Palm's notch and the Inside Thumb
compared at the stitch line, 0 to 6 mm in, with the current Thumb and one scaled to fit.

The scaled Thumb is 2 mm longer than the notch, measured 5 mm inside the cut line (the 14 oz
rule). It is only drawn here; no DXF is written.

Usage: python scripts/thumb_seam_page_16oz.py viewer/thumb-seam-length-16oz.html
Template: thumb_seam_page_16oz.html. Needs ezdxf, shapely, matplotlib.
"""
import json
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon

from compare_palm_over_chone import CUT16, MM, glove16, layers, seam_edge, thumb_alone
from compare_thumb_seam_16oz import NOTCH_LOWER, NOTCH_TOP
from thumb_seam_3d import arc
from thumb_stitched_3d import stitch

SEW, SPARE = 5, 2  # mm
length = lambda c: LineString(c).length


def trim(c):
    """Drop the ~0.1 mm that stitch() carries on round the corner at each end."""
    c = list(LineString(c).simplify(0.01).coords)
    for _ in range(2):
        if math.dist(c[0], c[1]) < 0.15:
            c = c[1:]
        c = c[::-1]
    return c


def fitted():
    """The 16 oz pieces, the notch, the Thumb as it was before 2026-12-21, the same one scaled
    to fit, and that scale. All at the size before everything was scaled up by SIZE16."""
    g = glove16(1)
    g["thumb"] = thumb_alone(layers(CUT16)["inside-thumb"])
    palm, thumb = ([(float(x), float(y)) for x, y in g[n]] for n in ("palm", "thumb"))
    top = tuple((a - b) * MM for a, b in zip(NOTCH_TOP, NOTCH_LOWER))
    i, j = (min(range(len(palm)), key=lambda n: math.dist(palm[n], c)) for c in (top, (0, 0)))
    assert math.dist(palm[i], top) < 0.5 and math.dist(palm[j], (0, 0)) < 0.5
    notch = arc(palm, i, j)
    need = length(stitch(palm, notch, SEW)) + SPARE
    scaled = lambda k: [(x * k, y * k) for x, y in thumb]
    fits = lambda k: length(stitch(scaled(k), seam_edge(scaled(k)), SEW))
    lo, hi = 1.0, 1.2
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if fits(m) < need else (lo, m)
    return g, palm, notch, thumb, scaled(hi), hi


def main(out):
    _, palm, notch, thumb, bigger, hi = fitted()

    def pack(p, edge, turn):
        """Outline and stitch lines as SVG points (y down), top-left at 0,0."""
        t = (lambda v: (-v[1], v[0])) if turn else (lambda v: v)  # Thumb: seam edge on top
        x0, y0, x1, y1 = Polygon([t(v) for v in p]).bounds
        pts = lambda c: " ".join(f"{x - x0:.2f},{y1 - y:.2f}" for x, y in LineString([t(v) for v in c]).simplify(0.02).coords)
        lines = [trim(stitch(p, edge, d)) for d in range(7)]
        return {"o": pts(p + p[:1]), "s": [pts(c) for c in lines], "l": [round(length(c), 1) for c in lines],
                "w": round(x1 - x0, 1), "h": round(y1 - y0, 1)}

    data = {"pct": f"{(hi - 1) * 100:.1f}", "palm": pack(palm, notch, False),
            "now": pack(thumb, seam_edge(thumb), True), "up": pack(bigger, seam_edge(bigger), True)}
    for n in ("palm", "now", "up"):
        print(n, data[n]["l"], data[n]["w"], "x", data[n]["h"])
    print("scale", round(hi, 4))
    html = Path(__file__).with_suffix(".html").read_text()
    Path(out).write_text(html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))))


if __name__ == "__main__":
    main(sys.argv[1])
