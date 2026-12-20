"""Cut the 14 oz Chone Cuff's bottom level with the Front Palm's bottom, on a cutting mat.

As sewn, the Cuff's top cut edge sits on the Chone body's inner line, and the palm's lower
thumb-notch corner sits at the end of that same line. So the Cuff has to be as tall as the
palm is from that corner down to its bottom edge. The cut is straight across; the Cuff's
top, its sides and every other piece stay exactly where they are.

Usage: python scripts/trim_cuff_to_palm.py "<cuff mat>.dxf" "<palm mat>.dxf" "<new cuff mat>.dxf"
Refuses to overwrite. Needs shapely.
"""
import math
import sys

import ezdxf
from shapely.geometry import Polygon, box

from mirror_hand import refuse
from thumb_stitched_3d import MM, mm, notch, notch_on_right, rot


def drop(palm):
    """From the palm's lower thumb-notch corner down to its bottom edge, in mm."""
    ys = [y for _, y in palm]
    flat = lambda level: sum(math.dist(a, b) for a, b in zip(palm, palm[1:] + palm[:1])
                             if abs(a[1] - level) < 0.01 and abs(b[1] - level) < 0.01)
    if flat(max(ys)) > flat(min(ys)):  # the straight wrist edge is at the top: upside down on the mat
        palm = rot(palm, math.pi)
    if notch_on_right(palm):  # the other hand: mirror it
        palm = [(-x, y) for x, y in palm]
    n = notch(palm)
    return min(n[0][1], n[-1][1]) - min(y for _, y in palm)


def main(src, palm_mat, dst):
    refuse(dst)
    (palm,) = [mm(e) for e in ezdxf.readfile(palm_mat).modelspace() if e.dxf.layer == "front-palm"]
    tall = drop(palm)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    (cuff,) = [e for e in msp if e.dxf.layer == "chone-cuff"]
    g = Polygon(mm(cuff))
    x0, y0, x1, y1 = g.bounds
    off = (y1 - y0) - tall
    if not 0 < off < 25:
        sys.exit(f"nothing sensible to trim: Cuff {y1 - y0:.1f} mm tall, palm needs {tall:.1f} mm")
    g = g.intersection(box(x0 - 1, y1 - tall, x1 + 1, y1 + 1))
    msp.add_lwpolyline([(x / MM, y / MM) for x, y in list(g.exterior.coords)[:-1]], close=True,
                       dxfattribs={"layer": "chone-cuff"})
    msp.delete_entity(cuff)
    doc.saveas(dst)
    print(f"Cuff {y1 - y0:.2f} -> {tall:.2f} mm tall ({off:.2f} mm off the bottom), {(x1 - x0) / MM:.3f} x {tall / MM:.3f} in")


if __name__ == "__main__":
    main(*sys.argv[1:])
