"""Widen the 16 oz Chone and Cuff on their right side only, so the join's right corners
reach the Palm's right outer edge on the overlay. Everything on the left (the thumb side,
the Outside Thumb, the Palm) and every height stays the same.

- Chone: everything left of x = BAND[0] stays put, everything right of BAND[1] moves right
  by the full amount, and in between the move eases in smoothly (smoothstep), so the
  rounded top is widened without a step. The band is the middle of the top, around the
  centre notch, which moves by about half and so stays near the middle. Only the top and
  bottom lines cross the band; the bottom lines just get longer.
- Cuff: everything right of its middle moves right by the full amount (its top and
  bottom stretch, its right side moves as it is).
- Labels move by half, so they stay centred.

The amount, by default, is what puts the Cuff's top-right and the Chone's bottom-right
outer corners on the Palm's right outer edge, with the Palm pinned at the join's left end
as in overlay_palm_16oz.py (the mean of the two; they differ by about 0.003").

Usage: python scripts/widen_right_16oz.py SRC DST [inches]
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from shapely.geometry import LineString

import overlay_palm_16oz as o
from compare_thumb_seam_16oz import outer_loop

BAND = (11.0, 13.4)  # x range on the sheet where the Chone's extra width eases in (top notch at 12.32-12.37)


def needed(doc):
    msp, db = doc.modelspace(), doc.entitydb
    bx0, bx1, yb = o.span(db[o.CHONE_OUTER_BOTTOM])
    _, _, yi = o.span(db[o.CHONE_INNER_BOTTOM])
    (px, py), _ = o.notch_corner(db[o.PALM_NOTCH_SIDE])
    palm = outer_loop(msp, o.BOXES["palm"])
    ring = LineString(palm + [palm[0]])

    def right_x(h):
        y = py + h
        hit = ring.intersection(LineString([(px - 1, y), (px + 20, y)]))
        return max(g.x for g in getattr(hit, "geoms", [hit])) - px

    w = bx1 - bx0
    cuff, chone = right_x(0) - w, right_x(-(yi - yb)) - w
    return (cuff + chone) / 2, cuff, chone


def shift_entity(e, fx):
    """Move every defining point of e by fx(x) in x."""
    if e.dxftype() == "MTEXT":
        p = e.dxf.insert
        e.dxf.insert = (p.x + fx(p.x), p.y, p.z)
        return
    if e.dxftype() == "CIRCLE":
        c = e.dxf.center
        e.dxf.center = (c.x + fx(c.x), c.y, c.z)
        return
    e.control_points = [(x + fx(x), y, z) for x, y, z in e.control_points]
    if len(e.fit_points):
        e.fit_points = [(x + fx(x), y, z) for x, y, z in e.fit_points]


def main(src, dst, amount=None):
    if Path(dst).exists():
        sys.exit(f"{dst} already exists; not overwriting")
    doc = ezdxf.readfile(src)
    d, d_cuff, d_chone = needed(doc)
    if amount is not None:
        d = amount
    msp = doc.modelspace()
    p = o.pieces(msp)
    db = doc.entitydb

    def chone_fx(x):
        t = min(max((x - BAND[0]) / (BAND[1] - BAND[0]), 0.0), 1.0)
        return d * t * t * (3 - 2 * t)

    for h in p["chone"]:
        e = db[h]
        shift_entity(e, (lambda x: d / 2) if e.dxftype() == "MTEXT" else chone_fx)

    cb = bbox.extents([db[h] for h in p["cuff"]])
    mid = (cb.extmin.x + cb.extmax.x) / 2
    for h in p["cuff"]:
        e = db[h]
        shift_entity(e, (lambda x: d / 2) if e.dxftype() == "MTEXT" else (lambda x: d if x > mid else 0.0))

    doc.saveas(dst)
    print(f"needed: Cuff corner {d_cuff:.4f}\", Chone corner {d_chone:.4f}\"; widened by {d:.4f}\" ({d * 25.4:.1f} mm)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
