"""Make the Thumb bigger so its seam edge (the curved top edge, tip to tip, on the
cut line) gets longer by a set amount, sewn edge to edge onto the palm's notch.

The whole Thumb (outline, inner line, holes, lettering) is scaled uniformly about
the centre of its outline's bounding box, by (edge + extra) / edge.

sheet: a full pattern sheet (Thumb is handle 32E, as in latest.dxf). If the bigger
  Thumb would touch another piece it is slid left until it is 0.1" clear.
mat:   a cutting mat (Thumb is layer "thumb"). Only the Thumb changes: every other
  piece stays exactly where it is. If the bigger Thumb comes closer than the gap
  to another piece (or the edge margin to the mat's edge), it is moved the
  shortest distance, without turning, to where it fits.

Usage:
  python scripts/scale_thumb.py sheet "dxf/<sheet>.dxf" "dxf/<new>.dxf" 8   (mm longer)
  python scripts/scale_thumb.py mat "dxf/<mat>.dxf" "dxf/<new>.dxf" 8 <mat w in> <mat h in> [edge mm=2] [gap mm=3]
Refuses to overwrite.
"""
import math
import sys

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

from compare_thumb_seam import sharp_corners, shorter_arc
from leather_cut import MM, is_hole
from mirror_hand import clear_left, piece_ents, refuse
from render_pieces import PIECES, poly


def edge_length(e):
    pts = poly(e)
    if math.dist(pts[0], pts[-1]) < 1e-6:
        pts = pts[:-1]
    tips = sharp_corners(pts)
    assert len(tips) == 2, tips
    return shorter_arc(pts, *tips)


def scale(ents, outline, extra_mm):
    before = edge_length(outline)
    f = (before + float(extra_mm) * MM) / before
    b = bbox.extents([outline])
    cx, cy = (b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2
    m = Matrix44.chain(Matrix44.translate(-cx, -cy, 0), Matrix44.scale(f, f, 1), Matrix44.translate(cx, cy, 0))
    for e in ents:
        e.transform(m)
    after = edge_length(outline)
    b = bbox.extents([outline])
    print(f"thumb scaled {f * 100:.2f}%: seam edge {before / MM:.1f} -> {after / MM:.1f} mm, "
          f"size {b.extmax.x - b.extmin.x:.3f} x {b.extmax.y - b.extmin.y:.3f} in")


def sheet(src, dst, extra_mm):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    ents = piece_ents(msp, "thumb")
    scale(ents, doc.entitydb[PIECES["thumb"][0]], extra_mm)
    shift = clear_left(msp, "thumb")
    if shift:
        for e in ents:
            e.transform(Matrix44.translate(-shift, 0, 0))
        print(f"slid {shift:.2f} in left to clear the other pieces")
    doc.saveas(dst)


def mat(src, dst, extra_mm, mat_w, mat_h, edge_mm="2", gap_mm="3"):
    """Only the Thumb changes: it is scaled about its centre, then, if it now comes
    closer than gap_mm to another piece or edge_mm to the mat's edge, moved the
    shortest distance (no turning) to where it fits. Every other piece and hole
    stays exactly where it was."""
    from shapely import affinity
    from shapely.geometry import Polygon, box

    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    ents = [e for e in msp if e.dxf.layer == "thumb"]
    outline = next(e for e in ents if not is_hole(e))
    scale(ents, outline, extra_mm)
    shape = lambda e: Polygon([(x, y) for x, y, *_ in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)).buffer(0)
    me = shape(outline)
    others = [shape(e) for e in msp if e.dxf.layer != "thumb" and not is_hole(e)]
    edge, gap = float(edge_mm) * MM, float(gap_mm) * MM
    area = box(edge, -float(mat_h) + edge, float(mat_w) - edge, -edge)
    fits = lambda s: area.contains(s) and all(s.distance(o) >= gap for o in others)
    best = (0.0, 0.0) if fits(me) else None
    step, r = 0.5 * MM, 0
    while best is None:
        r += 1
        cands = [(i * step, j * step) for i in range(-r, r + 1) for j in range(-r, r + 1) if max(abs(i), abs(j)) == r]
        ok = [c for c in cands if fits(affinity.translate(me, *c))]
        if ok:
            best = min(ok, key=lambda c: math.hypot(*c))
        if r * step > float(mat_h):
            sys.exit("the bigger Thumb does not fit on this mat with the other pieces fixed")
    if best != (0.0, 0.0):
        for e in ents:
            e.transform(Matrix44.translate(best[0], best[1], 0))
        print(f"thumb moved {best[0] / MM:+.1f} mm across, {best[1] / MM:+.1f} mm up to keep the gaps")
    me = shape(outline)
    print(f"closest gap {min(me.distance(o) for o in others) / MM:.2f} mm, "
          f"edge {min(me.bounds[0], float(mat_w) - me.bounds[2], -me.bounds[3], float(mat_h) + me.bounds[1]) / MM:.2f} mm")
    doc.saveas(dst)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"sheet": sheet, "mat": mat}[cmd](*args)
