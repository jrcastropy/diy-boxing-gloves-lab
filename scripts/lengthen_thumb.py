"""Make the Thumb on a pattern sheet longer, without making it wider, so that its
seam edge (tip to tip, on the cut line) gets longer by a set amount.

The outline and inner line are stretched along the tip-to-tip direction only.
Holes, dash marks and lettering keep their size and shape and move with the
leather. If the longer Thumb would touch another piece it is slid left until it
is 0.1" clear. Nothing else on the sheet changes.

With a mat size it works on a cutting mat instead (Thumb is layer "thumb"): the
longer Thumb is moved the shortest distance, without turning, to where it keeps the
margins; if it can't, the thumb strap is moved too. The Front Palm stays put.

Usage:
  python scripts/lengthen_thumb.py "dxf/<sheet>.dxf" "dxf/<new>.dxf" 10   (mm longer)
  python scripts/lengthen_thumb.py "dxf/<mat>.dxf" "dxf/<new>.dxf" 10 12 24   (mat size, in; 10 mm margins)
Refuses to overwrite.
"""
import math
import sys

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

from compare_thumb_seam import sharp_corners
from leather_cut import MM
from mirror_hand import clear_left, piece_ents, refuse
from render_pieces import PIECES, poly
from scale_thumb import edge_length


def stretch(f, angle, cx, cy):
    return Matrix44.chain(Matrix44.translate(-cx, -cy, 0), Matrix44.z_rotate(-angle), Matrix44.scale(f, 1, 1),
                          Matrix44.z_rotate(angle), Matrix44.translate(cx, cy, 0))


def fit(movers, fixed, mat_w, mat_h, margin=10 * MM):
    """Move each group in turn the shortest distance to where it clears the rest."""
    from shapely import affinity
    from shapely.geometry import Polygon, box

    shape = lambda e: Polygon([p[:2] for p in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)).buffer(0)
    area = box(margin, margin - mat_h, mat_w - margin, -margin).buffer(1e-4)
    placed = [shape(e) for e in fixed]
    for name, e in movers:
        me = shape(e)
        ok = lambda x, y: (lambda s: area.contains(s) and all(s.distance(o) >= margin - 1e-4 for o in placed))(affinity.translate(me, x, y))
        step = 0.5 * MM
        n = int(max(mat_w, mat_h) / step)
        spots = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda c: math.hypot(*c))
        spot = next((c for c in spots if ok(*c)), None)
        if spot is None:
            sys.exit(f"{name} does not fit on this mat")
        e.transform(Matrix44.translate(*spot, 0))
        placed.append(shape(e))
        print(f"{name} moved {spot[0] / MM:+.1f} mm across, {spot[1] / MM:+.1f} mm up")


def main(src, dst, extra_mm, mat_w=None, mat_h=None):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    if mat_w:
        ents = [e for e in msp if e.dxf.layer == "thumb"]
        assert len(ents) == 1, "expected the Thumb's outer line only"
        outline = ents[0]
    else:
        ents = piece_ents(msp, "thumb")
        outline = doc.entitydb[PIECES["thumb"][0]]
    pts = poly(outline)
    if math.dist(pts[0], pts[-1]) < 1e-6:
        pts = pts[:-1]
    a, b = (pts[i] for i in sharp_corners(pts))
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    box = bbox.extents([outline])
    cx, cy = box.center.x, box.center.y
    before = edge_length(outline)
    target = before + float(extra_mm) * MM

    def length(f):
        e = outline.copy()
        e.transform(stretch(f, angle, cx, cy))
        return edge_length(e)

    lo, hi = 1.0, 1.5
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if length(mid) < target else (lo, mid)
    m = stretch(hi, angle, cx, cy)
    for e in ents:
        eb = bbox.extents([e])
        if max(eb.size.x, eb.size.y) > 1.5:  # outline and inner line
            print("stretched", e.dxf.handle, e.dxftype())
            e.transform(m)
        else:
            d = m.transform(eb.center) - eb.center
            e.transform(Matrix44.translate(d.x, d.y, 0))
    if mat_w:
        strap = [("thumb-strap", e) for e in msp if e.dxf.layer == "thumb-strap"]
        fit([("thumb", outline)] + strap, [e for e in msp if e.dxf.layer not in ("thumb", "thumb-strap")], float(mat_w), float(mat_h))
    shift = 0 if mat_w else clear_left(msp, "thumb")
    for e in ents:
        e.transform(Matrix44.translate(-shift, 0, 0))
    box = bbox.extents([outline])
    print(f"stretched {hi * 100:.2f}% along the length: seam edge {before / MM:.1f} -> {edge_length(outline) / MM:.1f} mm, "
          f"size {box.size.x:.3f} x {box.size.y:.3f} in, slid {shift:.3f} in left, {len(ents)} entities")
    doc.saveas(dst)


if __name__ == "__main__":
    main(*sys.argv[1:])
