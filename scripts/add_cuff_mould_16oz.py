"""Put the 16 oz foam Cuff Mould on a regular-printer sheet, below Mould 1, with its label.

Reads dxf/16oz/foam_moulds/cuff-mould.dxf (left hand); `right` mirrors it. Nothing already on the sheet changes.

Usage: python scripts/add_cuff_mould_16oz.py left|right SHEET.dxf OUT.dxf
Needs ezdxf. Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox

GAP = 0.5  # inches below the piece above it

hand, src, out = sys.argv[1:]
assert hand in ("left", "right")
if Path(out).exists():
    sys.exit(f"{out} exists, not overwriting")
(mould,) = ezdxf.readfile("dxf/16oz/foam_moulds/cuff-mould.dxf").modelspace()
pts = [(-x if hand == "right" else x, y) for x, y in mould.get_points("xy")]
doc = ezdxf.readfile(src)
msp = doc.modelspace()
assert not any("CUFF MOULD" in t.text for t in msp.query("MTEXT")), "the sheet already has a Cuff Mould"
(label,) = [t for t in msp.query("MTEXT") if "MOULD 1" in t.text]
xs, ys = zip(*pts)
b = bbox.extents(msp)
cx = label.dxf.insert.x  # under the hand part of Mould 1
dx, dy = cx - (min(xs) + max(xs)) / 2, b.extmin.y - GAP - max(ys)
msp.add_lwpolyline([(x + dx, y + dy) for x, y in pts], close=True, dxfattribs={"layer": "Layer 1"})
msp.add_mtext("CUFF MOULD\\P16OZ", dxfattribs={"layer": "Labels", "char_height": 0.25, "attachment_point": 5, "insert": (cx, (min(ys) + max(ys)) / 2 + dy)})
doc.saveas(out)
