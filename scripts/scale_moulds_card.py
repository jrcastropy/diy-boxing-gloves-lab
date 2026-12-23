"""Scale the foam moulds, or the palm's cardboard marking template, to go with scaled leather.

moulds: from a regular-printer sheet, keeps only Mould 1, Mould 2 and the Cuff Mould (with
  everything drawn in them), scales each uniformly and sets them side by side, 0.5" apart.
  Handles are kept, so print_free.py can print the result.
card: scales a palm cardboard template as a whole (outline, slots and holes), turns it by the
  given angle and puts its top-left 10 mm in from the mat's top-left for Silhouette Studio.

Usage:
  python scripts/scale_moulds_card.py moulds <regular-printer.dxf> <new.dxf> <factor>
  python scripts/scale_moulds_card.py card <palm-cardboard-pattern.dxf> <new.dxf> <factor> [turn deg=0]
Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

from print_pdf import handles_for
from render_pieces import PIECES

MM = 1 / 25.4


def moulds(src, dst, factor):
    f = float(factor)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    groups = {n: set(handles_for(doc, PIECES[n])) for n in ("mould-1", "mould-2", "cuff-mould")}
    keep = set().union(*groups.values())
    assert len(keep) == sum(map(len, groups.values())), "a line belongs to two moulds"
    for e in [e for e in msp if e.dxf.handle not in keep]:
        msp.delete_entity(e)
    x = 0.0
    for n, hs in groups.items():
        ents = [doc.entitydb[h] for h in hs]
        out = doc.entitydb[PIECES[n][0]]
        before = bbox.extents([out]).size
        b = bbox.extents(ents)
        m = Matrix44.chain(Matrix44.translate(-b.extmin.x, -b.extmin.y, 0), Matrix44.scale(f, f, 1),
                           Matrix44.translate(x, 0, 0))
        for e in ents:
            e.transform(m)
        after = bbox.extents([out]).size
        x = bbox.extents(ents).extmax.x + 0.5
        print(f"{n}: {len(ents)} entities, {before.x:.3f} x {before.y:.3f} -> {after.x:.3f} x {after.y:.3f} in")
    doc.saveas(dst)


def card(src, dst, factor, turn="0"):
    f = float(factor)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    m = Matrix44.chain(Matrix44.scale(f, f, 1), Matrix44.z_rotate(math.radians(float(turn))))
    for e in msp:
        e.transform(m)
    b = bbox.extents(msp)
    for e in msp:
        e.transform(Matrix44.translate(10 * MM - b.extmin.x, -10 * MM - b.extmax.y, 0))
    doc.saveas(dst)
    b = bbox.extents(msp)
    print(f"card: {len(msp)} shapes, {b.size.x:.3f} x {b.size.y:.3f} in, top-left {b.extmin.x:.3f}, {b.extmax.y:.3f}")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    if Path(args[1]).exists():
        sys.exit(f"{args[1]} exists, not overwriting")
    {"moulds": moulds, "card": card}[cmd](*args)
