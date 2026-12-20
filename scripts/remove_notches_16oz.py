"""Close the small notches in the 16 oz cut lines: four on the Palm's sides, one at the top of the
Chone. Each becomes a short straight edge across its mouth; nothing else changes.

Works on the traced sheets (a notch is two short splines making a V) and on the mats (one closed
polyline per piece). cards_16oz.py uses close_notches() for the palm card.

Usage: python scripts/remove_notches_16oz.py SRC.dxf DST.dxf
Needs ezdxf, shapely. Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from ezdxf.math import Vec3
from shapely.geometry import Point, Polygon

IN = 25.4
SHEET_PAIRS = [("32", "33"), ("35", "36"), ("38", "39"), ("3B", "3C"), ("55", "56")]


def close_notches(ring):
    """ring: an outline's points in mm (not repeated at the end). Returns (points, notches closed)."""
    g = Polygon(ring)
    d = g.buffer(1.2, join_style=2).buffer(-1.2, join_style=2).difference(g)
    slits = [s for s in getattr(d, "geoms", [d]) if s.area > 1]
    ring = list(ring)
    for s in slits:
        near = s.buffer(0.35)  # takes in the mouth's rounded corners too
        hit = [near.contains(Point(p)) for p in ring]
        k = hit.index(False)
        ring, hit = ring[k:] + ring[:k], hit[k:] + hit[:k]
        a, b = hit.index(True), len(hit) - 1 - hit[::-1].index(True)
        assert all(hit[a:b + 1]) and math.dist(ring[a], ring[b]) < 3, (a, b, math.dist(ring[a], ring[b]))
        ring = ring[:a + 1] + ring[b:]
    return ring, len(slits)


def main(src, dst):
    if Path(dst).exists():
        sys.exit(f"{dst} exists, not overwriting")
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    n = 0
    if any(e.dxftype() == "SPLINE" for e in msp):
        for a, b in SHEET_PAIRS:
            a, b = doc.entitydb[a], doc.entitydb[b]
            ends = [(list(e.flattening(0.001))[0], list(e.flattening(0.001))[-1]) for e in (a, b)]
            p, q = max(((u, v) for u in ends[0] for v in ends[1] if u.distance(v) > 1e-3),
                       key=lambda t: min(t[0].distance(w) for w in ends[1]) + min(t[1].distance(w) for w in ends[0]))
            assert p.distance(q) * IN < 2.5 and max(u.distance(v) for u, v in ends) * IN < 5
            s = msp.add_spline(degree=3, dxfattribs={"layer": a.dxf.layer, "color": a.dxf.color})
            s.control_points = [Vec3(p).lerp(q, t / 3) for t in range(4)]
            s.knots = [0] * 4 + [1] * 4
            msp.delete_entity(a)
            msp.delete_entity(b)
            print(f"  closed, {p.distance(q) * IN:.1f} mm across")
            n += 1
    else:
        for e in msp:
            ring, k = close_notches([(p[0] * IN, p[1] * IN) for p in e.get_points()])
            if k:
                e.set_points([(x / IN, y / IN) for x, y in ring], format="xy")
                print(f"  {e.dxf.layer}: {k} closed")
            n += k
    doc.saveas(dst)
    print(f"{dst}: {n} notches closed")


if __name__ == "__main__":
    main(*sys.argv[1:])
