"""Add the thumb strap (a plain rectangle that ties the Thumb to the Chone) to a cutting mat.

The strap is a closed polyline on its own layer, "thumb-strap", standing upright with its
top-left at the given place. Nothing else on the mat changes. Stops if the strap is closer
than the gap to another piece or to the mat's edge.

Usage: python scripts/add_strap.py <mat.dxf> <new.dxf> <width mm> <length mm> <x in> <y down in> <mat w in> <mat h in> [gap mm=10]
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from shapely.geometry import box

from leather_cut import MM, is_hole
from pack_mat import outline_of

LAYER = "thumb-strap"


def main(src, dst, w, h, x, y, mat_w, mat_h, gap="10"):
    if Path(dst).exists():
        sys.exit(f"{dst} exists, not overwriting")
    w, h, gap = (float(v) * MM for v in (w, h, gap))
    x, y, mat_w, mat_h = map(float, (x, y, mat_w, mat_h))
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    if any(e.dxf.layer == LAYER for e in msp):
        sys.exit("this mat already has a strap")
    strap = box(x, -y - h, x + w, -y)
    near = min((strap.distance(outline_of(e)) / MM, e.dxf.layer) for e in msp if not is_hole(e))
    edge = min(x, mat_w - x - w, y, mat_h - y - h) / MM
    if min(near[0], edge) < gap / MM - 1e-6:
        sys.exit(f"too close: {near[0]:.1f} mm to {near[1]}, {edge:.1f} mm to the mat's edge")
    if LAYER not in doc.layers:
        doc.layers.add(LAYER)
    msp.add_lwpolyline([(x, -y - h), (x + w, -y - h), (x + w, -y), (x, -y)], close=True, dxfattribs={"layer": LAYER})
    doc.saveas(dst)
    print(f"strap {w / MM:g} x {h / MM:g} mm; {near[0]:.1f} mm from {near[1]}, {edge:.1f} mm from the mat's edge")


if __name__ == "__main__":
    main(*sys.argv[1:])
