"""Scale the 16 oz Chone, Outside Thumb and Cuff together, so the Chone gets bigger than
the Palm by the amount the user asked for.

Default 108.5%: on the Palm-over-Chone overlay (overlay_palm_16oz.py, Palm pinned at the
join's left end) this puts the Chone's bottom-right outer corner and the Cuff's top-right
outer corner on the Palm's right outer edge (108.47% and 108.51%; 0.003" apart).

Each piece is scaled uniformly, everything inside it included (stitch line, notches,
label), about a fixed point chosen so it stays clear of the other pieces on the sheet:
  Chone          its bounding box's bottom-left (6.972, 24.123): 0.19" clear
  Cuff           its top-left outer corner (0.148, 28.694): 0.03" clear of the Chone lining
  Outside Thumb  (7.313, 2.645), on its right side: 0.07" clear
The Chone then reaches past the traced sheet's right and top edges (to x 16.7", y 41.2").
Nothing else changes.

Usage: python scripts/scale_chone_16oz.py SRC DST [percent]
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

PIECES = {  # name: (box the piece sits in on the sheet: x0, x1, y0, y1), pivot
    "chone": ((6.9, 16.1, 24.0, 40.0), (6.972, 24.123)),
    "cuff": ((0.0, 7.0, 24.2, 28.72), (0.148, 28.694)),
    "outside thumb": ((0.4, 7.5, 1.0, 7.4), (7.313, 2.645)),
}


def main(src, dst, percent=108.5):
    if Path(dst).exists():
        sys.exit(f"{dst} already exists; not overwriting")
    s = percent / 100
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    groups = {}
    for name, ((x0, x1, y0, y1), _) in PIECES.items():
        groups[name] = [
            e for e in msp
            if (b := bbox.extents([e])).has_data
            and x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1
        ]
    for name, (_, (px, py)) in PIECES.items():
        m = Matrix44.chain(Matrix44.translate(-px, -py, 0), Matrix44.scale(s, s, 1), Matrix44.translate(px, py, 0))
        before = bbox.extents(groups[name])
        for e in groups[name]:
            e.transform(m)
        after = bbox.extents(groups[name])
        print(f"{name}: {len(groups[name])} entities, {before.size.x:.3f} x {before.size.y:.3f} -> "
              f"{after.size.x:.3f} x {after.size.y:.3f}")
    doc.saveas(dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 108.5)
