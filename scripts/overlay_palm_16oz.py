"""Lay the 16 oz Palm over the joined Chone + Cuff, like overlay_palm.py does for 14 oz.

The traced 16 oz DXF has its outlines split into several splines, so pieces are picked
by the box they sit in on the sheet, not by handle.

- Cuff: moved (not rotated or scaled) so its top OUTER line sits on the Chone's bottom
  INNER line, centred on the Chone's bottom OUTER line (as join_chone_cuff.py).
- Palm: as in overlay_palm.py, the lower corner of the thumb notch (outer line) is put
  on the left end of the join (the cuff's top-left outer corner). Moved, never rotated
  or mirrored; optionally scaled about that corner. Use the DXF with the Palm already
  mirrored (mirror_pieces_16oz.py): as traced, its notch faces away from the Chone's thumb.

Colours: Chone black, Cuff blue, Palm red, join line red.

Usage: python scripts/overlay_palm_16oz.py "dxf/archives/Laces Boxing 16OZ - palm, inside thumb and cuff mirrored.dxf" renders/16oz-palm-over-chone-with-cuff.png [scale]
"""
import math
import sys

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

from join_chone_cuff import render
from render_pieces import poly

# Boxes (x0, x1, y0, y1) on the traced sheet; an entity belongs to the piece whose box
# holds its whole bounding box.
BOXES = {
    "palm": (0.0, 7.0, 28.74, 40.0),
    "cuff": (0.0, 7.0, 24.2, 28.72),
    "chone": (6.9, 16.1, 24.0, 40.0),
}
CHONE_OUTER_BOTTOM, CHONE_INNER_BOTTOM = "58", "78"
CUFF_OUTER_TOP = "48"
PALM_NOTCH_SIDE = "3E"  # outer line: thumb notch and the straight lower side below it


def pieces(msp):
    out = {k: set() for k in BOXES}
    for e in msp:
        b = bbox.extents([e])
        if not b.has_data:
            continue
        for name, (x0, x1, y0, y1) in BOXES.items():
            if x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1:
                out[name].add(e.dxf.handle)
                break
    return out


def span(e):
    """(x_left, x_right, mean y) of a near-horizontal edge."""
    pts = poly(e)
    return min(p[0] for p in pts), max(p[0] for p in pts), sum(p[1] for p in pts) / len(pts)


def notch_corner(e):
    """Sharpest turn on the notch-side outline: where the notch curve meets the lower side."""
    pts = poly(e)
    r = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, r[-1]) >= 0.03:
            r.append(p)
    best, bdeg = None, 0
    for a, b, c in zip(r, r[1:], r[2:]):
        turn = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        deg = abs((math.degrees(turn) + 180) % 360 - 180)
        if deg > bdeg:
            best, bdeg = b, deg
    return best, bdeg


def main(dxf, out, scale=1.0):
    doc = ezdxf.readfile(dxf)
    msp = doc.modelspace()
    db = doc.entitydb
    p = pieces(msp)

    # cuff onto the Chone
    ox0, ox1, _ = span(db[CHONE_OUTER_BOTTOM])
    cx0, cx1, cy = span(db[CHONE_INNER_BOTTOM])
    ux0, ux1, uy = span(db[CUFF_OUTER_TOP])
    dx, dy = (ox0 + ox1) / 2 - (ux0 + ux1) / 2, cy - uy
    for h in p["cuff"]:
        db[h].transform(Matrix44.translate(dx, dy, 0))
        db[h].dxf.color = 5
    for h in p["chone"]:
        db[h].dxf.color = 7
    tx, ty = ux0 + dx, cy
    seam = msp.add_line((min(cx0, tx), cy), (max(cx1, ux1 + dx), cy), dxfattribs={"color": 1})

    # palm: notch corner onto the join's left end
    (px, py), deg = notch_corner(db[PALM_NOTCH_SIDE])
    move = Matrix44.chain(
        Matrix44.translate(-px, -py, 0),
        Matrix44.scale(scale, scale, 1),
        Matrix44.translate(tx, ty, 0),
    )
    for h in p["palm"]:
        db[h].transform(move)
        db[h].dxf.color = 1

    keep = p["chone"] | p["cuff"] | p["palm"] | {seam.dxf.handle}
    b = render(doc, keep, out)

    pb = bbox.extents([db[h] for h in p["palm"]])
    cb = bbox.extents([db[h] for h in p["cuff"]])
    hb = bbox.extents([db[h] for h in p["chone"]])
    print(f"pieces: palm {len(p['palm'])}, cuff {len(p['cuff'])}, chone {len(p['chone'])} entities")
    print(f"cuff moved by dx={dx:.3f} dy={dy:.3f}")
    print(f"join: Chone inner bottom {cx1 - cx0:.3f} in, Cuff outer top {ux1 - ux0:.3f} in")
    print(f"palm scale {scale:.3f} ; notch corner ({px:.3f},{py:.3f}), turn {deg:.0f} deg -> ({tx:.3f},{ty:.3f})")
    print(f"palm bottom vs cuff bottom: {pb.extmin.y - cb.extmin.y:+.3f} (positive = palm ends higher)")
    print(f"palm right vs chone right: {pb.extmax.x - hb.extmax.x:+.3f} (positive = palm sticks out)")
    print(f"overall size: W={b.size.x:.3f} L={b.size.y:.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
