"""Make the 16 oz foam Cuff Mould, for the left hand.

Top edge: the same length as Mould 1's bottom edge. Height: 87 mm. Right side: follows the Palm's right side below
the thumb notch, 5 mm in from its edge. Left side: straight down. Its top is 5 mm below the notch's lower corner,
where the lab places it. Reads the current Palm and Mould 1; top-left 10 mm in from the mat's top-left.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely python scripts/cuff_mould_16oz.py OUT.dxf [height mm = 87]
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from ezdxf import path
from shapely.geometry import LineString, Polygon

IN, EDGE = 25.4, 5
PALM = "dxf/16oz/left/cutting-machine/items/palm.dxf"
MOULD = "dxf/16oz/cardboard_patterns/mould-1-cardboard-pattern.dxf"


def outline(f):
    (e,) = ezdxf.readfile(f).modelspace()
    return Polygon([(p.x * IN, p.y * IN) for p in path.make_path(e).flattening(0.0005)])


def bottom_edge(mould):
    """Length of Mould 1's straight bottom edge: from its lowest point to the corner on the lace side."""
    x0, y0, x1, _ = mould.bounds
    low = min(mould.exterior.coords, key=lambda q: q[1])
    corner = min(mould.exterior.coords, key=lambda q: (q[0] - x0) + (q[1] - y0))
    line = LineString([low, corner])
    off = max(mould.exterior.distance(line.interpolate(i / 50, normalized=True)) for i in range(51))
    assert off < 0.1, f"Mould 1's bottom edge isn't straight ({off:.2f} mm off)"
    return line.length


def main(out, height="87"):
    if Path(out).exists():
        sys.exit(f"{out} exists, not overwriting")
    palm, height, width = outline(PALM), float(height), bottom_edge(outline(MOULD))
    _, y0, _, _ = palm.bounds
    notch = max((q for q in palm.exterior.coords if q[1] < y0 + 130), key=lambda q: q[0])  # its lower corner
    inner, top = palm.buffer(-EDGE, join_style="mitre"), notch[1] - EDGE

    def right(y):
        return inner.intersection(LineString([(-1000, y), (1000, y)])).bounds[2]

    side = [(right(top - height * i / 87), top - height * i / 87) for i in range(88)]
    x0 = side[0][0] - width
    mould = Polygon([(x0, top), *side, (x0, top - height)]).simplify(0.02)
    pts = [((x - x0 + 10) / IN, (y - top - 10) / IN) for x, y in mould.exterior.coords[:-1]]
    doc = ezdxf.new("R2018", setup=False)
    doc.header["$INSUNITS"] = 1
    doc.layers.add("cuff-mould")
    doc.modelspace().add_lwpolyline(pts, close=True, dxfattribs={"layer": "cuff-mould"})
    doc.saveas(out)
    print(f"top {width:.1f}, bottom {side[-1][0] - x0:.1f}, height {height:.1f} mm, {len(pts)} points; "
          f"top right corner {notch[0] - side[0][0]:.2f} mm in from the notch corner")


if __name__ == "__main__":
    main(*sys.argv[1:])
