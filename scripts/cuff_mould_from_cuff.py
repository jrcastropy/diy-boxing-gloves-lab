"""Make a foam Cuff Mould patterned on the Cuff: the Cuff's outline moved in by the same distance all round.

Reads the left hand's current Cuff, dxf/<size>/left/cutting-machine/items/. The mould stands upright like the
Cuff on the glove, its Chone side level at the top and its thumb side on the right (left hand), its top-left
10 mm in from the mat's top-left. The Cuff is only turned, never mirrored.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely python scripts/cuff_mould_from_cuff.py 14oz|16oz OUT.dxf [mm in from the edge = 5]
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from ezdxf import path
from shapely import affinity
from shapely.geometry import Polygon

IN = 25.4
# the Cuff's file, and the two ends of its Chone side in it (mm): lace side, thumb side
CUFF = {"14oz": ("chone-cuff", (10, -10), (172, -10)), "16oz": ("cuff", (116, -10), (117, -187))}


def main(size, out, inset="5"):
    if Path(out).exists():
        sys.exit(f"{out} exists, not overwriting")
    name, lace, thumb = CUFF[size]
    (e,) = ezdxf.readfile(f"dxf/{size}/left/cutting-machine/items/{name}.dxf").modelspace()
    cuff = Polygon([(p.x * IN, p.y * IN) for p in path.make_path(e).flattening(0.0005)])
    a, b = (min(cuff.exterior.coords, key=lambda q: math.dist(q, c)) for c in (lace, thumb))
    assert math.dist(a, lace) < 2 and math.dist(b, thumb) < 2, "the Cuff's corners have moved"
    cuff = affinity.rotate(cuff, -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), origin=(0, 0))
    mould = cuff.buffer(-float(inset), join_style="mitre").simplify(0.02)
    x0, _, _, y1 = mould.bounds
    mould = affinity.translate(mould, 10 - x0, -10 - y1)
    doc = ezdxf.new("R2018", setup=False)
    doc.header["$INSUNITS"] = 1
    doc.layers.add("cuff-mould")
    pts = [(x / IN, y / IN) for x, y in mould.exterior.coords[:-1]]
    doc.modelspace().add_lwpolyline(pts, close=True, dxfattribs={"layer": "cuff-mould"})
    doc.saveas(out)
    for n, p in (("Cuff", cuff), ("Cuff Mould", mould)):
        x0, y0, x1, y1 = p.bounds
        print(f"{size} {n}: {x1 - x0:.1f} x {y1 - y0:.1f} mm, {len(p.exterior.coords) - 1} points")
    print([tuple(round(v, 1) for v in q) for q in mould.simplify(1).exterior.coords[:-1]])


if __name__ == "__main__":
    main(*sys.argv[1:])
