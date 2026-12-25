"""Add the finger pad (the half circle the four fingers rest on, inside the glove) to a cutting mat.

The pad is a closed polyline on its own layer, "finger-pad", flat side at the bottom, with the
top-left of its box at the given place. Its curve is drawn in 1 degree steps (within 0.002 mm of a
true arc), because the other scripts read polylines as straight segments. Nothing else on the mat
changes. Stops if the pad is closer than the gap to another piece or to the mat's edge.

Usage: python scripts/add_finger_pad.py <mat.dxf> <new.dxf> <radius mm> <x mm> <y down mm> [mat w in=12] [mat h in=24] [gap mm=10]
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from shapely.geometry import Polygon

from leather_cut import MM, is_hole
from pack_mat import outline_of

LAYER = "finger-pad"


def main(src, dst, r, x, y, mat_w="12", mat_h="24", gap="10"):
    if Path(dst).exists():
        sys.exit(f"{dst} exists, not overwriting")
    r, x, y, gap = (float(v) * MM for v in (r, x, y, gap))
    mat_w, mat_h = float(mat_w), float(mat_h)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    if any(e.dxf.layer == LAYER for e in msp):
        sys.exit("this mat already has a finger pad")
    pts = [(x + r + r * math.cos(math.radians(a)), -y - r + r * math.sin(math.radians(a))) for a in range(181)]
    pad = Polygon(pts)
    near = min((pad.distance(outline_of(e)) / MM, e.dxf.layer) for e in msp if not is_hole(e))
    edge = min(x, mat_w - x - 2 * r, y, mat_h - y - r) / MM
    if min(near[0], edge) < gap / MM - 1e-6:
        sys.exit(f"too close: {near[0]:.1f} mm to {near[1]}, {edge:.1f} mm to the mat's edge")
    if LAYER not in doc.layers:
        doc.layers.add(LAYER)
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": LAYER})
    doc.saveas(dst)
    print(f"finger pad {2 * r / MM:g} x {r / MM:g} mm; {near[0]:.1f} mm from {near[1]}, {edge:.1f} mm from the mat's edge")


if __name__ == "__main__":
    main(*sys.argv[1:])
