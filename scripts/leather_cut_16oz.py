"""16 oz leather cut: the 14 oz cutting-file changes (scripts/leather_cut.py), made on the
16 oz pattern. Pieces stay where they are on the sheet (no mat layout yet).

1. Leather pieces only, outer cut line only, each a closed polyline on its own layer:
   palm, chone, cuff, outside-thumb, inside-thumb, thumb-panel. Linings, inner (stitch)
   lines, holes and labels are left out, as on the 14 oz cutting files.
2. Chone to Outside Thumb (the 14 oz "chone thumb" join): 5 mm strip added along the
   Chone's lower-left straight edge (bottom-left corner up to where the Outside Thumb's
   straight edge ends, 4.90") and along the Outside Thumb's straight edge.
3. Chone to Cuff: 5 mm added below the Chone's bottom edge, with straight up-and-down
   sides at the Chone's own bottom corners, and above the Cuff's top edge (leather_cut.py
   join-edges). The Chone's strip has straight sides at its own corners, so it never reaches
   past the Cuff's sides. (A first try added the thumb-seam strip first, which carried the
   bottom edge out to the left, and the bottom strip then stuck out past the Cuff.)
4. Cuff bottom cut straight across where the Palm's bottom edge is in the finished glove.
   The pieces are joined OUTER LINE TO OUTER LINE (the user's rule, 2026-12-13): the Cuff's
   top outer line butts the Chone's bottom outer line and the two 5 mm strips make the seam.
   The Palm sits on the Chone as in overlay_palm_16oz.py (its notch corner on the Chone's
   bottom inner line, at the Cuff's left top corner). This is 4.8 mm lower than the
   pattern's own seam rule (Cuff on the Chone's inner line), so more comes off the Cuff
   than with that rule (--inner-join, 6.3 mm).

Strip ends (as leather_cut.py split-chone): the piece's own edge arriving at the end is
carried on straight to the strip's outer line if it gets there within MAX_EXTEND x the
allowance (meets the edge at 53 degrees or more); otherwise the strip has a square end.

Usage: python scripts/leather_cut_16oz.py SRC DST [--inner-join]
  --inner-join: trim the Cuff for the pattern's seam rule instead (Cuff's top outer line on
  the Chone's bottom inner line); not used.
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from shapely.geometry import Polygon, box

import overlay_palm_16oz as o
from compare_thumb_seam import sharp_corners, shorter_arc
from compare_thumb_seam_16oz import outer_loop

MM = 1 / 25.4
ALLOW = 5 * MM
MAX_EXTEND = 1.25
BOXES = {
    "palm": o.BOXES["palm"],
    "chone": o.BOXES["chone"],
    "cuff": o.BOXES["cuff"],
    "outside-thumb": o.BOXES["outside thumb"],
    "inside-thumb": (11.3, 15.2, 0.0, 7.2),
    "thumb-panel": (1.6, 8.8, 0.4, 1.0),
}


def P(pts):
    g = Polygon(pts)
    return g if g.is_valid else g.buffer(0)


def edge_strip(g, a_pt, b_pt, a=ALLOW):
    """g plus a strip of width a along the straight edge a_pt-b_pt, on the outside."""
    ux, uy = b_pt[0] - a_pt[0], b_pt[1] - a_pt[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux
    mid = ((a_pt[0] + b_pt[0]) / 2 + nx * 0.01, (a_pt[1] + b_pt[1]) / 2 + ny * 0.01)
    if g.contains(Polygon([(mid[0] - 1e-4, mid[1]), (mid[0] + 1e-4, mid[1]), (mid[0], mid[1] + 1e-4)])):
        nx, ny = -nx, -ny  # normal must point out of the piece
    ring = list(g.exterior.coords)[:-1]

    def off(q):
        return (q[0] - a_pt[0]) * nx + (q[1] - a_pt[1]) * ny

    def end(e):
        square = (e[0] + nx * a, e[1] + ny * a)
        i = min(range(len(ring)), key=lambda k: math.dist(ring[k], e))
        for step in (1, -1):  # walk off the edge, along the piece's other edge
            k = i
            while math.dist(ring[k % len(ring)], e) < 0.1 and abs(k - i) < len(ring):
                k += step
            q = ring[k % len(ring)]
            if abs(off(q)) > 0.02:
                break
        d = ((e[0] - q[0]) / math.dist(q, e), (e[1] - q[1]) / math.dist(q, e))
        along = d[0] * nx + d[1] * ny
        if along <= 0 or 1 / along > MAX_EXTEND:
            return square, "square"
        t = a / along
        return (e[0] + d[0] * t, e[1] + d[1] * t), "carried on"

    ea, ka = end(a_pt)
    eb, kb = end(b_pt)
    strip = P([a_pt, b_pt, eb, ea])
    return g.union(strip.buffer(1e-9)).simplify(0.001), (ka, kb)


def flat_strip(g, side, a=ALLOW):
    """g plus a strip below (side -1) or above (+1) its flat bottom/top edge, straight sides."""
    ring = list(g.exterior.coords)[:-1]
    ys = [q[1] for q in ring]
    y = max(ys) if side > 0 else min(ys)
    flat = [q for q in ring if abs(q[1] - y) < 0.01]
    x0, x1 = min(q[0] for q in flat), max(q[0] for q in flat)
    strip = box(x0, min(y, y + side * a), x1, max(y, y + side * a))
    return g.union(strip.buffer(1e-9)).simplify(0.001), x1 - x0


def main(src, dst, inner_join=False):
    if Path(dst).exists():
        sys.exit(f"{dst} already exists; not overwriting")
    doc = ezdxf.readfile(src)
    msp, db = doc.modelspace(), doc.entitydb
    g = {n: P(outer_loop(msp, b)) for n, b in BOXES.items()}

    # where the Cuff and Palm sit in the finished glove (overlay rule), before any change
    ox0, ox1, cyo = o.span(db[o.CHONE_OUTER_BOTTOM])
    _, _, cyi = o.span(db[o.CHONE_INNER_BOTTOM])
    ux0, ux1, uy = o.span(db[o.CUFF_OUTER_TOP])
    cuff_dy = (cyi if inner_join else cyo) - uy
    (px, py), _ = o.notch_corner(db[o.PALM_NOTCH_SIDE])
    palm_dy = cyi - py
    palm_bottom = g["palm"].bounds[1] + palm_dy
    cut_y = palm_bottom - cuff_dy  # the Palm's bottom, in the Cuff's sheet position

    # Chone's lower-left straight edge and the Outside Thumb's straight edge
    th = list(g["outside-thumb"].exterior.coords)[:-1]
    ends = []
    for i in sharp_corners(th, thr=30):
        if not ends or math.dist(th[i], th[ends[-1]]) > 0.15:
            ends.append(i)
    pairs = [(a, b) for k, a in enumerate(ends) for b in ends[k + 1:] if math.dist(th[a], th[b]) > 2]
    ta, tb = min(pairs, key=lambda ab: shorter_arc(th, *ab) - math.dist(th[ab[0]], th[ab[1]]))
    t_tip, t_top = sorted((th[ta], th[tb]), key=lambda q: q[1])
    edge = math.dist(t_tip, t_top)
    ch = list(g["chone"].exterior.coords)[:-1]
    c0 = min(o.poly(db[o.CHONE_OUTER_BOTTOM]), key=lambda q: q[0])  # Chone bottom-left outer corner
    c1 = min((q for q in ch if c0[1] + 0.5 < q[1] < c0[1] + 6 and q[0] < c0[0] + 0.1),
             key=lambda q: abs(math.dist(q, c0) - edge))

    out = {}
    side, kc = edge_strip(g["chone"], c0, c1)
    bottom, w_ch = flat_strip(g["chone"], -1)
    out["chone"] = side.union(bottom).simplify(0.001)
    out["outside-thumb"], kt = edge_strip(g["outside-thumb"], t_tip, t_top)
    cuff, w_cu = flat_strip(g["cuff"], +1)
    x0, y0, x1, y1 = cuff.bounds
    if not y0 < cut_y < y1:
        sys.exit(f"Palm bottom ({cut_y:.3f}) is not inside the Cuff ({y0:.3f}..{y1:.3f})")
    out["cuff"] = cuff.intersection(box(x0 - 1, cut_y, x1 + 1, y1 + 1)).simplify(0.001)
    for n in ("palm", "inside-thumb", "thumb-panel"):
        out[n] = g[n].simplify(0.001)

    new = ezdxf.new("R2018", setup=False)
    new.header["$INSUNITS"] = 1
    nm = new.modelspace()
    for n, shape in out.items():
        new.layers.add(n)
        nm.add_lwpolyline(list(shape.exterior.coords)[:-1], close=True, dxfattribs={"layer": n})
    new.saveas(dst)

    print(f"Chone lower-left edge {math.dist(c0, c1):.3f}\" / Outside Thumb straight edge {edge:.3f}\": "
          f"+5 mm each (Chone strip ends: {kc[0]} at the bottom corner, {kc[1]} at the top; "
          f"Thumb strip ends: {kt[0]} at the tip, {kt[1]} at the top)")
    print(f"Chone bottom edge {w_ch:.3f}\" +5 mm; Cuff top edge {w_cu:.3f}\" +5 mm")
    print(f"Cuff: {cut_y - g['cuff'].bounds[1]:.3f}\" ({(cut_y - g['cuff'].bounds[1]) * 25.4:.1f} mm) cut off the bottom")
    for n, shape in out.items():
        b = shape.bounds
        print(f"  {n}: {b[2] - b[0]:.3f}\" x {b[3] - b[1]:.3f}\"")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--inner-join"]
    main(args[0], args[1], "--inner-join" in sys.argv)
