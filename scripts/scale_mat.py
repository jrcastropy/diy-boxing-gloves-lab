"""Scale the pieces of a cutting-mat DXF by a set factor, except the layers named.

Each piece (one layer) is scaled uniformly about the centre of its own box. The
pieces may then be too close together or off the mat: lay the result out again
with pack_mat.py before cutting.

Usage: python scripts/scale_mat.py "<mat>.dxf" "<new>.dxf" <factor, e.g. 1.083> [layer to leave alone ...]
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44


def main(src, dst, factor, *keep):
    if Path(dst).exists():
        sys.exit(f"{dst} exists, not overwriting")
    f = float(factor)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    layers = sorted({e.dxf.layer for e in msp})
    missing = set(keep) - set(layers)
    if missing:
        sys.exit(f"no such layer: {', '.join(sorted(missing))}")
    for layer in layers:
        ents = [e for e in msp if e.dxf.layer == layer]
        b = bbox.extents(ents)
        k = 1.0 if layer in keep else f
        if k != 1.0:
            c = b.center
            m = Matrix44.chain(Matrix44.translate(-c.x, -c.y, 0), Matrix44.scale(k, k, 1),
                               Matrix44.translate(c.x, c.y, 0))
            for e in ents:
                e.transform(m)
        a = bbox.extents(ents)
        print(f"{layer}: x{k:g}  {b.size.x:.3f} x {b.size.y:.3f} -> {a.size.x:.3f} x {a.size.y:.3f} in")
    doc.saveas(dst)


if __name__ == "__main__":
    main(*sys.argv[1:])
