"""Lay the 16 oz Palm over the joined Chone + Cuff, like overlay_palm.py does for 14 oz.

The traced 16 oz DXF has its outlines split into several splines, so pieces are picked
by the box they sit in on the sheet, not by handle.

- Cuff: moved (not rotated or scaled) so its top OUTER line sits on the Chone's bottom
  INNER line, centred on the Chone's bottom OUTER line (as join_chone_cuff.py).
- Palm: as in overlay_palm.py, the lower corner of the thumb notch (outer line) is put
  on the left end of the join (the cuff's top-left outer corner). Moved, never rotated
  or mirrored; optionally scaled about that corner. Use the DXF with the Palm already
  mirrored (mirror_pieces_16oz.py): as traced, its notch faces away from the Chone's thumb.

- Outside Thumb (with --thumb): its straight edge is laid on the Chone's lower-left
  straight edge, outer line to outer line, with its tip on the Chone's bottom-left corner.
  Rotated and moved, not mirrored or scaled.

Colours: Chone black, Cuff blue, Palm red, Outside Thumb green, join line red.

Usage: python scripts/overlay_palm_16oz.py "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf" archives/renders/16oz-palm-over-chone-with-cuff.png [scale] [--thumb] [--cut LEATHER_CUT.dxf] [--outer-join]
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
    # roomy enough for the scaled pieces (scale_chone_16oz.py), still clear of their neighbours
    "cuff": (-0.5, 7.6, 23.95, 28.72),  # checked before the Chone, so its wider right side is not taken for the Chone
    "chone": (6.9, 18.0, 24.0, 42.5),
    "outside thumb": (-0.5, 7.5, 0.95, 7.7),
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


def attach_thumb(msp, db, ents):
    """Rotate and move the Outside Thumb onto the Chone's lower-left edge (see the docstring)."""
    from compare_thumb_seam import sharp_corners
    from compare_thumb_seam_16oz import outer_loop

    th = outer_loop(msp, BOXES["outside thumb"])
    ends = []
    for i in sharp_corners(th, thr=30):
        if not ends or math.dist(th[i], th[ends[-1]]) > 0.15:
            ends.append(i)
    # the straight edge: the pair of corners joined by a stretch of outline as long as the
    # straight line between them (a loop's start point can show up as a false corner)
    from compare_thumb_seam import shorter_arc
    pairs = [(a, b) for k, a in enumerate(ends) for b in ends[k + 1:] if math.dist(th[a], th[b]) > 2]
    ends = list(min(pairs, key=lambda ab: shorter_arc(th, *ab) - math.dist(th[ab[0]], th[ab[1]])))
    tip, top = sorted((th[i] for i in ends), key=lambda q: q[1])  # tip = the lower end
    edge = math.dist(tip, top)
    bottom = poly(db[CHONE_OUTER_BOTTOM])
    c0 = min(bottom, key=lambda q: q[0])  # Chone bottom-left outer corner
    ch = outer_loop(msp, BOXES["chone"])
    c1 = min((q for q in ch if q[1] > c0[1] + 0.5 and q[0] < c0[0] + 0.1 and q[1] < c0[1] + 6),
             key=lambda q: abs(math.dist(q, c0) - edge))
    ang = math.atan2(c1[1] - c0[1], c1[0] - c0[0]) - math.atan2(top[1] - tip[1], top[0] - tip[0])
    m = Matrix44.chain(Matrix44.translate(-tip[0], -tip[1], 0), Matrix44.z_rotate(ang),
                       Matrix44.translate(c0[0], c0[1], 0))
    for h in ents:
        e = db[h]
        if e.dxftype() == "MTEXT":
            e.dxf.insert = m.transform(e.dxf.insert)
            e.dxf.rotation = e.dxf.get("rotation", 0) + math.degrees(ang)
        else:
            e.transform(m)
        e.dxf.color = 6 if e.dxftype() == "LWPOLYLINE" else 3
    return edge, math.dist(c0, c1)


CUT_LAYERS = {"chone": "chone", "cuff": "cuff", "outside-thumb": "outside thumb"}


def main(dxf, out, scale=1.0, thumb=False, cut=None, outer_join=False):
    doc = ezdxf.readfile(dxf)
    msp = doc.modelspace()
    db = doc.entitydb
    p = pieces(msp)
    if cut:
        # The leather-cut outlines (scripts/leather_cut_16oz.py, same sheet positions) go
        # with their pieces, in magenta; the pattern's own lines stay for reference.
        for e in ezdxf.readfile(cut).modelspace():
            name = CUT_LAYERS.get(e.dxf.layer)
            if name and (thumb or name != "outside thumb"):
                c = msp.add_lwpolyline([(x, y) for x, y, *_ in e.get_points()], close=True)
                p[name].add(c.dxf.handle)

    # cuff onto the Chone
    ox0, ox1, oy = span(db[CHONE_OUTER_BOTTOM])
    cx0, cx1, cy = span(db[CHONE_INNER_BOTTOM])
    ux0, ux1, uy = span(db[CUFF_OUTER_TOP])
    # --outer-join (implied by --cut, the rule for the leather cut): the Cuff's top outer line
    # butts the Chone's bottom outer line and the 5 mm strips make the seam; otherwise the
    # Cuff sits on the Chone's inner line (the pattern's seam rule).
    dx, dy = (ox0 + ox1) / 2 - (ux0 + ux1) / 2, (oy if outer_join else cy) - uy
    for h in p["cuff"]:
        db[h].transform(Matrix44.translate(dx, dy, 0))
        db[h].dxf.color = 5
    for h in p["chone"]:
        db[h].dxf.color = 7
    for h in p["cuff"] | p["chone"] | p["outside thumb"]:
        if db[h].dxftype() == "LWPOLYLINE":
            db[h].dxf.color = 6
    if cut:
        # The Cuff is cut off at the bottom: clip the pattern's own Cuff lines there too,
        # so the picture shows the Cuff as it is cut.
        from shapely.geometry import LineString, box
        cut_cuff = [db[h] for h in p["cuff"] if db[h].dxftype() == "LWPOLYLINE"]
        y_cut = min(y for e in cut_cuff for _, y, *_ in e.get_points())
        for h in list(p["cuff"]):
            e = db[h]
            if e.dxftype() != "SPLINE":
                continue
            g = LineString([(q.x, q.y) for q in e.flattening(0.002)]).intersection(box(-99, y_cut, 99, 99))
            p["cuff"].discard(h)
            msp.delete_entity(e)
            for part in getattr(g, "geoms", [g]):
                if part.geom_type == "LineString" and part.length > 0.01:
                    n = msp.add_lwpolyline(list(part.coords), dxfattribs={"color": 5})
                    p["cuff"].add(n.dxf.handle)
    tx, ty = ux0 + dx, cy
    seam = msp.add_line((min(cx0, tx), cy), (max(cx1, ux1 + dx), cy), dxfattribs={"color": 1})

    # thumb first, while only the Chone sits in the Chone's box
    if thumb:
        edge, on_chone = attach_thumb(msp, db, p["outside thumb"])
        print(f"outside thumb: straight edge {edge:.3f}\" laid on the Chone's lower-left edge ({on_chone:.3f}\" chord)")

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

    keep = p["chone"] | p["cuff"] | p["palm"] | {seam.dxf.handle} | (p["outside thumb"] if thumb else set())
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
    argv = sys.argv[1:]
    cut = argv[argv.index("--cut") + 1] if "--cut" in argv else None
    args = [a for i, a in enumerate(argv) if a not in ("--thumb", "--cut", "--outer-join") and (i == 0 or argv[i - 1] != "--cut")]
    main(args[0], args[1], float(args[2]) if len(args) > 2 else 1.0, "--thumb" in argv, cut, "--outer-join" in argv or cut is not None)
