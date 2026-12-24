"""Bring the 14 oz Chone Cuff's lace side (away from the thumb) out to the Front Palm's
edge, on a left-hand cutting mat. Make the right hand with mirror_hand.py mat.

As sewn, the Cuff's top cut edge sits on the Chone body's inner line, with its thumb-side
corner on the palm's lower thumb-notch corner. The lace side becomes a straight line along
the palm's edge. The thumb side, the top and the bottom stay on their lines. The Cuff is
then slid on the mat to stay 10 mm from its edge; the other pieces don't move.

Run trim_cuff_to_palm.py first, so the bottom is already level with the palm.

Usage: python scripts/cuff_side_to_palm.py "<left cuff mat>.dxf" "<left palm mat>.dxf" "<new left cuff mat>.dxf"
Refuses to overwrite. Needs shapely.
"""
import math
import sys

import ezdxf
from shapely.geometry import LineString, Polygon

from mirror_hand import refuse
from thumb_stitched_3d import MM, mm, notch, notch_on_right, rot

EDGE, GAP = 10, 10  # mm


def main(src, palm_mat, dst):
    refuse(dst)
    layer = lambda f, n: next(mm(e) for e in ezdxf.readfile(f).modelspace() if e.dxf.layer == n)
    palm = layer(palm_mat, "front-palm")
    if not notch_on_right(palm):  # upside down on its mat, the left hand's notch is on the left
        palm = [(-x, y) for x, y in palm]
    palm = rot(palm, math.pi)
    n = notch(palm)
    cx, cy = min((n[0], n[-1]), key=lambda v: v[1])
    palm = Polygon([(x - cx, y - cy) for x, y in palm])

    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    (ent,) = [e for e in msp if e.dxf.layer == "chone-cuff"]
    old = mm(ent)
    top, left = max(y for _, y in old), None
    # The back of the glove faces the other way from the palm: mirror the Cuff to lay it under.
    left = min(-x for x, y in old if y > top - 0.01)
    cuff = [(-x - left, y - top) for x, y in old]
    bottom = min(y for _, y in cuff)
    if abs(bottom - palm.bounds[1]) > 0.05:
        sys.exit("trim the Cuff's bottom to the palm first (trim_cuff_to_palm.py)")
    edge = lambda y: LineString([(-900, y), (900, y)]).intersection(palm).bounds[2]
    a, b = (edge(-0.01), 0.0), (edge(bottom + 0.01), bottom)
    off = max(abs(a[0] + (b[0] - a[0]) * k / 50 - edge(-0.01 + (bottom + 0.02) * k / 50)) for k in range(51))
    mid = max(x for x, _ in cuff) / 2
    thumb_side = sorted((p for p in cuff if p[0] < mid), key=lambda p: p[1])  # bottom to top
    new = thumb_side + [a, b]
    was = lambda y: LineString([(-900, y), (900, y)]).intersection(Polygon(cuff)).bounds[2]
    print(f"lace side moved out {a[0] - was(-0.01):.2f} mm at the top, {b[0] - was(bottom + 0.01):.2f} mm at the bottom; "
          f"palm's edge is straight there to {off:.2f} mm")
    back = [(-(x + left), y + top) for x, y in new]
    shift = EDGE - min(x for x, _ in back)
    back = [(x + shift, y) for x, y in back]
    g = Polygon(back)
    assert g.is_valid
    for e in msp:
        if e is not ent:
            d = g.distance(Polygon(mm(e)))
            assert d >= GAP, f"only {d:.1f} mm from {e.dxf.layer}"
    msp.add_lwpolyline([(x / MM, y / MM) for x, y in back], close=True, dxfattribs={"layer": "chone-cuff"})
    msp.delete_entity(ent)
    doc.saveas(dst)
    x0, y0, x1, y1 = g.bounds
    print(f"Cuff {(x1 - x0) / MM:.3f} x {(y1 - y0) / MM:.3f} in, top edge {a[0] - 0:.1f} mm, slid {shift:.2f} mm on the mat")


if __name__ == "__main__":
    main(*sys.argv[1:])
