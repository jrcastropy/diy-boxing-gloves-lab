"""Cardboard marking template for the 14 oz Thumb, cut on the Silhouette.

Goes with palm_template.py: lay it on the cut leather, edges matching, and mark
through the holes with a ballpoint pen.

  * Outline: the Thumb from a cutting-machine items file, unchanged (layer "thumb").
  * Holes (layer "template-marks"): the Thumb's 3 holes from a regular-printer sheet,
    scaled with the piece, because the machine's Thumb is bigger than the printer's.
  * Lines (with --marks, layer "template-marks"): three slots 2 mm wide and 10 mm long,
    square to the edge and starting 3 mm in from it:
      gather  where the gather stitch starts, 8 cm along the lower edge from the long tip;
      centre  the centre of the thumb, beside the lower-left hole with 2 mm of card between;
      strap   where the thumb strap goes, 1 cm further along the edge (middle to middle).
  * Left out: the inner seam line and the lettering.

The holes are moved onto the items outline by the scale and rotation (no mirroring)
that match the two outlines; the match is checked and printed. One card serves both
hands (turn it over for the other hand).

Usage: python scripts/thumb_template.py <regular-printer.dxf> <items/thumb.dxf> <out.dxf> <out.png> [--marks]
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon

from mirror_hand import piece_ents
from palm_template import MM, best_fit, pts
from render_pieces import PIECES

HOLE = 0.368  # circumference of one Thumb hole on the printer sheet, in

SLOT_W, SLOT_L, EDGE, CARD = 2 * MM, 10 * MM, 3 * MM, 2 * MM
GATHER, STRAP = 80 * MM, 10 * MM


def marks(outline, holes, r):
    """The three slots, on the Thumb turned as on the printer sheet (long tip right)."""
    ring = outline.exterior
    at = lambda q: np.array(ring.interpolate(q % ring.length).coords[0])
    tip = ring.project(Point(max(ring.coords)))
    way = 1 if at(tip + 1)[1] < at(tip - 1)[1] else -1  # along the lower edge

    def slot(q):
        t = at(q + 0.02) - at(q - 0.02)
        n = np.array([-t[1], t[0]]) / np.hypot(*t)
        if not outline.contains(Point(at(q) + n * 0.04)):
            n = -n
        a, b = EDGE + SLOT_W / 2, EDGE + SLOT_L - SLOT_W / 2
        return LineString([at(q) + n * a, at(q) + n * b]).buffer(SLOT_W / 2, quad_segs=8)

    hole = min(holes, key=lambda c: c.x)
    centre = ring.project(hole)
    while slot(centre).distance(hole) - r < CARD:
        centre += way * 0.002
    return {"gather": slot(tip + way * GATHER), "centre": slot(centre),
            "strap": slot(centre + way * STRAP)}


def main(sheet, item, out_dxf, out_png, flag=None):
    assert flag in (None, "--marks"), flag
    for p in (out_dxf, out_png):
        if Path(p).exists():
            sys.exit(f"{p} exists, not overwriting")
    src = ezdxf.readfile(sheet)
    outline = Polygon(pts(src.entitydb[PIECES["thumb"][0]]))
    holes = []
    for e in piece_ents(src.modelspace(), "thumb"):
        p = pts(e)
        if len(p) > 3 and math.dist(p[0], p[-1]) < 1e-6:
            g = Polygon(p)
            x0, y0, x1, y1 = g.bounds
            # A hole is a circle of the known size (letters aren't).
            if abs(g.length - HOLE) < 0.01 and abs((x1 - x0) - (y1 - y0)) < 0.005:
                holes.append(g.centroid)
    assert len(holes) == 3, len(holes)

    doc = ezdxf.readfile(item)
    msp = doc.modelspace()
    (target,) = list(msp)
    tpoly = Polygon(pts(target))
    f = math.sqrt(tpoly.area / outline.area)
    grow = lambda g: affinity.scale(g, f, f, origin=(0, 0))
    h, ang, dx, dy = best_fit(grow(outline), tpoly)
    assert h < 0.01, f"outlines don't match: {h:.4f} in"
    move = lambda g: affinity.translate(affinity.rotate(grow(g), ang, origin=(0, 0)), dx, dy)
    r = HOLE * f / math.pi / 2
    centres = [move(c) for c in holes]
    assert all(tpoly.contains(c.buffer(r)) for c in centres)
    doc.layers.add("template-marks")
    for c in centres:
        msp.add_circle((c.x, c.y), r, dxfattribs={"layer": "template-marks"})
    slots = {}
    if flag:
        back = lambda g, a: affinity.rotate(g, a, origin=(0, 0))
        slots = {k: back(g, ang) for k, g in
                 marks(back(tpoly, -ang), [back(c, -ang) for c in centres], r).items()}
        cuts = list(slots.values()) + [c.buffer(r) for c in centres]
        assert all(tpoly.buffer(-2.5 * MM).contains(g) for g in cuts)
        assert all(a.distance(b) > 1.9 * MM for i, a in enumerate(cuts) for b in cuts[:i])
    for g in slots.values():
        msp.add_lwpolyline(list(g.exterior.coords)[:-1], close=True,
                           dxfattribs={"layer": "template-marks"})
    doc.saveas(out_dxf)

    x0, y0, x1, y1 = tpoly.bounds
    print(f"{out_dxf}\n  scale {f * 100:.2f}%, rotated {ang}°, outlines within {h * 25.4:.3f} mm")
    print(f"  size {x1 - x0:.3f} x {y1 - y0:.3f} in, top-left ({x0 * 25.4:.1f}, {y1 * 25.4:.1f}) mm")
    print(f"  {len(centres)} holes, {2 * r:.3f} in; nearest to the edge "
          f"{min(c.distance(tpoly.exterior) - r for c in centres) * 25.4:.1f} mm")
    for k, g in slots.items():
        print(f"  {k} line: {g.distance(tpoly.exterior) / MM:.1f} mm in from the edge, "
              f"{min(g.distance(c) - r for c in centres) / MM:.1f} mm from the nearest hole")
    draw(tpoly, [c.buffer(r) for c in centres] + list(slots.values()), out_png, ang)


def draw(outline, holes, out, ang):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Turned the way the Thumb sits on the printer sheet.
    up = lambda g: affinity.rotate(g, -ang, origin=outline.centroid)
    o = up(outline)
    x0, y0, x1, y1 = o.bounds
    fig = plt.figure(figsize=(9, 9 * (y1 - y0) / (x1 - x0)))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.fill(*o.exterior.xy, color="#f4ecd8", ec="black", lw=1.5)
    for g in holes:
        ax.fill(*up(g).exterior.xy, color="white", ec="black", lw=1)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=200, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:])
