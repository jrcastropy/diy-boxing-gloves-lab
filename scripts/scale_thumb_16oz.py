"""Make the 16 oz Inside Thumb bigger so it reaches both corners of the Palm's notch when sewn
5 mm from the edge (the 14 oz rule: 2 mm longer than the notch at the stitch line).

The size comes from thumb_seam_page_16oz.py's fitted(): 106.53%. The whole Inside Thumb is
scaled evenly; no other piece changes shape.

sheet: a full right-hand sheet. Outline, inner line, holes and lettering are scaled about the
  middle of the piece, then moved the shortest distance that keeps 0.1" to the other pieces.
mat:   a left-hand palm-colour mat. The Thumb keeps its top-left corner; the Palm is moved
  straight down until there is 10 mm between them again.
The other hand is the mirror: mirror_pieces_16oz.py ... sheet, mirror_hand.py mat.

Usage: python scripts/scale_thumb_16oz.py sheet|mat SRC.dxf DST.dxf
Needs ezdxf, shapely, matplotlib. Refuses to overwrite.
"""
import math
import sys

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from leather_cut_16oz import BOXES
from mirror_hand import refuse
from thumb_seam_page_16oz import fitted

MM = 1 / 25.4
MAT, EDGE = (12, 24), 10 * MM


def grow(ents, k, at):
    m = Matrix44.chain(Matrix44.translate(-at[0], -at[1], 0), Matrix44.scale(k, k, k), Matrix44.translate(*at, 0))
    for e in ents:
        e.transform(m)


def shift(ents, dx, dy):
    for e in ents:
        e.transform(Matrix44.translate(dx, dy, 0))


def sheet(src, dst, k):
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    x0, x1, y0, y1 = BOXES["inside-thumb"]
    boxes = [(e, bbox.extents([e])) for e in msp]
    ents = [e for e, b in boxes if b.has_data and x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1]
    line = lambda e: LineString([(p.x, p.y) for p in e.flattening(0.005)])
    shape = lambda es: unary_union([line(e) for e in es if e.dxftype() != "MTEXT"])
    ids = {e.dxf.handle for e in ents}
    other = shape([e for e, b in boxes if b.has_data and e.dxf.handle not in ids])
    before = shape(ents)
    a, b, c, d = before.bounds
    grow(ents, k, ((a + c) / 2, (b + d) / 2))
    me = shape(ents)
    spots = [(i * .02, j * .02) for i in range(-60, 61) for j in range(-60, 61)]
    for dx, dy in sorted(spots, key=lambda s: math.hypot(*s)):
        if affinity.translate(me, dx, dy).distance(other) >= 0.1:
            break
    else:
        sys.exit("no room for the bigger Thumb")
    shift(ents, dx, dy)
    me = shape(ents)
    print(f"{len(ents)} entities x {k:.4f}, moved {dx / MM:.1f}, {dy / MM:.1f} mm; "
          f"gap to the other pieces {before.distance(other) / MM:.1f} -> {me.distance(other) / MM:.1f} mm; "
          f"{(me.bounds[2] - me.bounds[0]) / MM:.1f} x {(me.bounds[3] - me.bounds[1]) / MM:.1f} mm")
    doc.saveas(dst)


def mat(src, dst, k):
    doc = ezdxf.readfile(src)
    e = {x.dxf.layer: x for x in doc.modelspace()}
    assert set(e) == {"palm", "inside-thumb"}
    g = lambda n: Polygon([(p[0], p[1]) for p in e[n].get_points()])
    x0, _, _, y1 = g("inside-thumb").bounds
    gap = min(g("palm").distance(g("inside-thumb")), EDGE)
    grow([e["inside-thumb"]], k, (x0, y1))
    down = 0
    while g("palm").distance(g("inside-thumb")) < gap - 1e-9:
        shift([e["palm"]], 0, -0.1 * MM)
        down += 0.1
    for n in e:
        a, b, c, d = g(n).bounds
        assert min(a, MAT[0] - c, -d, b + MAT[1]) > EDGE - 0.01, (n, a, b, c, d)
        print(f"{n}: {c - a:.3f} x {d - b:.3f} in ({(c - a) / MM:.1f} x {(d - b) / MM:.1f} mm)")
    print(f"Thumb x {k:.4f}; Palm moved {down:.1f} mm down; gap {g('palm').distance(g('inside-thumb')) / MM:.2f} mm")
    doc.saveas(dst)


if __name__ == "__main__":
    cmd, src, dst = sys.argv[1:]
    refuse(dst)
    {"sheet": sheet, "mat": mat}[cmd](src, dst, fitted()[-1])
