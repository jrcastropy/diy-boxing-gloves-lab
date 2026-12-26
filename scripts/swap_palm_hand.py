"""Swap the palm and Thumb between the left and right hand, so its thumb notch goes to the other side.
Used on 2026-12-24, and again on 2026-12-26 to put it opposite the Chone's thumb (docs/pattern-rules.md).

sheet: a full regular-printer sheet with only the palm and the Thumb (outline, inner line, holes, marks)
  mirrored left-to-right about their own centre. Lettering is kept readable. A mirrored piece that would
  come too close to a neighbour is slid sideways, as little as possible.
moulds: the same for the foam moulds, and on the 14 oz the Back Palm and Thumb linings. The 14 oz moulds overlap on the sheet, so
  the three are mirrored as one block.
card: a cardboard pattern mirrored whole about its centre, so it stays in the same place on the mat.

The palm-colour mats need no new drawing: the left one and the right one just change places.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely --with matplotlib python scripts/swap_palm_hand.py sheet 14oz|16oz SRC.dxf DST.dxf
  (the same with moulds instead of sheet)
  uv run --with ezdxf --with shapely --with matplotlib python scripts/swap_palm_hand.py card SRC.dxf DST.dxf
Refuses to overwrite.
"""
import sys

import ezdxf
from ezdxf import bbox
from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

from mirror_hand import cx_of, is_letter, mirror_x, piece_ents, refuse
from render_pieces import PIECES, center, inside, poly

# 16 oz left sheet: an entity lying inside the box belongs to the piece (x0, x1, y0, y1)
BOXES16 = {"palm": (10.1, 17.1, 29.42, 40.9), "inside-thumb": (1.5, 5.5, -0.3, 7.4)}
MOULD16 = {"mould-1": (2.3, 14.6, -13.4, -0.5)}
LININGS14 = {"back palm lining": "10D", "thumb lining": "350"}  # their outlines on the 14 oz sheets
GAP = 0.09  # inches to the next piece, or what it was if that is less


def flip(ents, cx):
    text = [e for e in ents if e.dxftype() == "MTEXT"]
    rings = [e for e in ents if e.dxftype() == "CIRCLE"]
    mirror_x([e for e in ents if e.dxftype() not in ("MTEXT", "CIRCLE")], cx)
    for e in rings:  # moved by its centre, so it isn't turned to face the other way
        x, y, z = e.ocs().to_wcs(e.dxf.center)
        e.dxf.extrusion = (0, 0, 1)  # some were stored facing backwards by an earlier mirroring
        e.dxf.center = (2 * cx - x, y, z)
    for e in text:  # moved with its piece, not mirrored
        x, y, z = e.dxf.insert
        e.dxf.insert = (x + 2 * (cx - cx_of([e])), y, z)
        if e.dxf.hasattr("rotation"):
            e.dxf.rotation = -e.dxf.rotation


def lines(ents):
    return unary_union([LineString(poly(e)) for e in ents if e.dxftype() == "SPLINE"])


def inside_of(msp, handle):
    o = poly(msp.doc.entitydb[handle])
    return [e for e in msp if e.dxf.handle == handle or inside(center(e)[0], o)]


def sheet(size, src, dst, moulds=False):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    labels = []
    if size == "14oz" and moulds:
        block, seen = [], set()
        for n in ("mould-1", "mould-2", "cuff-mould"):
            ents = [e for e in piece_ents(msp, n) if e.dxf.handle not in seen]
            seen |= {e.dxf.handle for e in ents}
            block += ents
            labels.append([e for e in ents if e.dxf.handle not in sum(PIECES.values(), []) and is_letter(e)])
        groups = {"moulds": block, **{n: inside_of(msp, h) for n, h in LININGS14.items()}}
        labels += [[e for e in groups[n] if e.dxf.handle != h and is_letter(e)] for n, h in LININGS14.items()]
    elif size == "14oz":
        groups = {n: piece_ents(msp, n) for n in ("front-palm", "thumb")}
    else:
        b = bbox.extents(msp)
        groups = {n: [e for e in msp for q in [bbox.extents([e])] if y0 <= q.extmin.y and q.extmax.y <= y1
                     and x0 <= q.extmin.x and q.extmax.x <= x1] for n, (x0, x1, y0, y1) in
                 {n: v if "left hand" in src else (b.extmin.x + b.extmax.x - v[1], b.extmin.x + b.extmax.x - v[0], *v[2:])
                  for n, v in (MOULD16 if moulds else BOXES16).items()}.items()}
    for name, ents in groups.items():
        mine = {e.dxf.handle for e in ents}
        letters = [q for q in labels if q and q[0].dxf.handle in mine] or [
            [e for e in ents if size == "14oz" and e.dxf.handle not in PIECES[name] and is_letter(e)]]
        rest = lines([e for e in msp if e.dxf.handle not in mine])
        gap = min(GAP, lines(ents).distance(rest) - 1e-3)  # never closer than it was
        cx = cx_of(ents)
        flip(ents, cx)
        for q in filter(None, letters):
            mirror_x(q, cx_of(q))
        me = lines(ents)
        dx = min((s * k / 100 for k in range(300) for s in (1, -1)
                  if affinity.translate(me, s * k / 100).distance(rest) >= gap), key=abs)
        if dx:
            for e in ents:
                e.translate(dx, 0, 0)
        print(f"{name}: {len(ents)} entities, {sum(map(len, letters))} letters kept readable, slid {dx:.2f} in")
    doc.saveas(dst)


def card(src, dst):
    refuse(dst)
    doc = ezdxf.readfile(src)
    ents = list(doc.modelspace())
    a = bbox.extents(ents)
    flip(ents, cx_of(ents))
    b = bbox.extents(ents)
    assert a.extmin.isclose(b.extmin, abs_tol=1e-3) and a.extmax.isclose(b.extmax, abs_tol=1e-3)
    print(f"{len(ents)} entities mirrored")
    doc.saveas(dst)


if __name__ == "__main__":
    {"sheet": sheet, "moulds": lambda *a: sheet(*a, moulds=True), "card": card}[sys.argv[1]](*sys.argv[2:])
