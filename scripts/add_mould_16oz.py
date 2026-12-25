"""Put the 16 oz foam Mould 1 on the regular-printer sheets and on a cardboard card.

MOULD.dxf is the left-hand mould (its outline is the entity HANDLE).
  sheet  adds it below the other pieces of a 16 oz regular-printer sheet, with its label;
         `right` mirrors it. Nothing already on the sheet changes.
  replace  puts it in place of the mould a sheet already has: same middle, same top edge.
         The label and everything else stay as they are. `right` mirrors it.
  card   the outline alone, its top-left 10 mm in from the mat's top-left like the other cards.
         Drawn for the left hand. Works for the 14 oz too (dxf/14oz/foam_moulds/left-foam-moulds.dxf, 320).

Usage: python scripts/add_mould_16oz.py sheet left|right MOULD.dxf HANDLE SHEET.dxf OUT.dxf
       python scripts/add_mould_16oz.py replace left|right MOULD.dxf HANDLE SHEET.dxf OUT.dxf
       python scripts/add_mould_16oz.py card MOULD.dxf HANDLE OUT.dxf
Needs ezdxf. Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

GAP = 0.5  # inches between the mould and the pieces above it
IN = 25.4


def outline(src, handle):
    e = ezdxf.readfile(src).entitydb[handle]
    return e.construction_tool()


def place(msp, curve, layer, x, top, mirror=False):
    """The curve on the sheet, its middle at x (or its left side, if x is ('left', value)) and its top at `top`."""
    e = msp.add_spline(dxfattribs={"layer": layer})
    e.apply_construction_tool(curve)
    if mirror:
        e.transform(Matrix44.scale(-1, 1, 1))
    b = bbox.extents([e])
    dx = x[1] - b.extmin.x if isinstance(x, tuple) else x - b.center.x
    e.transform(Matrix44.translate(dx, top - b.extmax.y, 0))
    return e


def sheet(hand, mould, handle, src, out):
    assert hand in ("left", "right")
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    assert not any("MOULD" in t.text for t in msp.query("MTEXT")), "the sheet already has a mould"
    b = bbox.extents(msp)
    e = place(msp, outline(mould, handle), "Layer 1", b.center.x, b.extmin.y - GAP, hand == "right")
    m = bbox.extents([e])
    # over the hand part, not the middle of the box, which is near the thumb crotch
    x = m.extmin.x + m.size.x * (0.7 if hand == "left" else 0.3)
    msp.add_mtext("MOULD 1\\P16OZ", dxfattribs={"layer": "Labels", "char_height": 0.3, "attachment_point": 5, "insert": (x, m.center.y)})
    doc.saveas(out)


def replace(hand, mould, handle, src, out):
    assert hand in ("left", "right")
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    (label,) = [t for t in msp.query("MTEXT") if "MOULD 1" in t.text]
    x, y, _ = label.dxf.insert
    box = {e: bbox.extents([e]) for e in msp.query("SPLINE")}
    (old,) = [e for e, b in box.items() if b.extmin.x < x < b.extmax.x and b.extmin.y < y < b.extmax.y]
    others = [b for e, b in box.items() if e is not old]
    b = box[old]
    new = place(msp, outline(mould, handle), old.dxf.layer, b.center.x, b.extmax.y, hand == "right")
    new.dxf.color, new.dxf.lineweight = old.dxf.color, old.dxf.lineweight
    assert not any(bbox.extents([new]).has_overlap(o) for o in others), "it runs into another piece"
    msp.delete_entity(old)
    doc.saveas(out)


def card(mould, handle, out):
    doc = ezdxf.new("R2018", setup=False)
    doc.header["$INSUNITS"] = 1
    doc.layers.add("mould-1")
    place(doc.modelspace(), outline(mould, handle), "mould-1", ("left", 10 / IN), -10 / IN)
    doc.saveas(out)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    if Path(args[-1]).exists():
        sys.exit(f"{args[-1]} exists, not overwriting")
    {"sheet": sheet, "replace": replace, "card": card}[cmd](*args)
