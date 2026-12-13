"""Mirror the 16 oz Palm and Inside Thumb left-to-right, in place, so every piece of the
traced 16 oz sheet is drawn for the same direction.

As traced, the Palm's thumb notch is on the right while the Chone's thumb is on the left,
and the Inside Thumb (sewn into that notch) is reversed with it. Each piece is mirrored
about the vertical line through the middle of its own bounding box, so it stays where it
is on the sheet. Labels (MTEXT) are moved with their piece but stay readable.

Pieces are picked by the box they sit in on the sheet (the traced outlines are split into
several splines, so there is no single outline handle).

Usage: python scripts/mirror_pieces_16oz.py "dxf/archives/Laces Boxing 16OZ - traced from scanned PDF.dxf" "dxf/archives/Laces Boxing 16OZ - palm and inside thumb mirrored.dxf"
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

# (x0, x1, y0, y1): an entity whose whole bounding box lies inside belongs to the piece.
BOXES = {
    "palm": (0.0, 7.0, 28.74, 40.0),
    "inside thumb": (11.3, 15.2, 0.0, 7.2),
}


def main(src, dst):
    if Path(dst).exists():
        sys.exit(f"{dst} already exists; not overwriting")
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    for name, (x0, x1, y0, y1) in BOXES.items():
        ents = []
        for e in msp:
            b = bbox.extents([e])
            if b.has_data and x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1:
                ents.append(e)
        b = bbox.extents(ents)
        cx = (b.extmin.x + b.extmax.x) / 2
        m = Matrix44.chain(Matrix44.translate(-cx, 0, 0), Matrix44.scale(-1, 1, 1), Matrix44.translate(cx, 0, 0))
        labels = []
        for e in ents:
            if e.dxftype() == "MTEXT":
                e.dxf.insert = m.transform(e.dxf.insert)
                if e.dxf.hasattr("rotation"):
                    e.dxf.rotation = -e.dxf.rotation
                labels.append(e.text.replace("\\P", " "))
            else:
                e.transform(m)
        nb = bbox.extents(ents)
        print(f"{name}: {len(ents)} entities {labels}, mirrored about x={cx:.3f}; "
              f"box x {b.extmin.x:.3f}..{b.extmax.x:.3f} -> {nb.extmin.x:.3f}..{nb.extmax.x:.3f}")
    doc.saveas(dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
