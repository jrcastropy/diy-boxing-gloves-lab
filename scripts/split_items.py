"""Split cutting-mat DXFs into one DXF per piece, for cutting a single item.

Each piece (one layer of the mat) is written on its own as "<folder>/<piece>.dxf",
unchanged except for being moved for Silhouette Studio: its top-left 10 mm in from
the mat's top-left (x = 10 mm, y = -10 mm, y running negative). It keeps the turn it
has on the mat. Layer "front-palm" is written as "palm.dxf"; the others keep their
layer name (thumb, chone-body, chone-thumb, chone-cuff, thumb-panel).

Usage: python scripts/split_items.py "<folder>" "<mat 1>.dxf" "<mat 2>.dxf" ...
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox

from leather_cut import MM, to_studio_top

NAMES = {"front-palm": "palm"}


def main(folder, *srcs):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for src in srcs:
        layers = sorted({e.dxf.layer for e in ezdxf.readfile(src).modelspace()})
        for layer in layers:
            dst = folder / f"{NAMES.get(layer, layer)}.dxf"
            if dst.exists():
                sys.exit(f"{dst} exists, not overwriting")
            doc = ezdxf.readfile(src)
            msp = doc.modelspace()
            for e in [e for e in msp if e.dxf.layer != layer]:
                msp.delete_entity(e)
            to_studio_top(doc, 10 * MM)
            doc.saveas(dst)
            b = bbox.extents(msp)
            print(f"{dst}: {len(msp)} entity, {b.size.x:.3f} x {b.size.y:.3f} in, "
                  f"top-left at x {b.extmin.x:.3f}, y {b.extmax.y:.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
