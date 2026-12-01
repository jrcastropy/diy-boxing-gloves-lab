"""Make right-hand and left-hand versions of the pattern and the cutting mats.

In latest.dxf the Chone, Chone Cuff and Thumb Panel are drawn for the right
glove, but the Front Palm and the Thumb for the left one.

right-sheet: latest.dxf with the Front Palm and the Thumb (outline, holes, dash
  marks, inner line, lettering) mirrored left-to-right about their own centre, so
  each stays where it was. Every piece on the sheet is then for the right hand.
left-sheet: the right sheet mirrored as a whole, about the sheet's centre, so
  every piece (moulds and linings too) is the mirror of its right-hand version.
In both, each block of lettering (and the scale bar) is flipped back about its
own centre, so it still reads normally where it now sits.

mat: a laid-out mat file mirrored as a whole about the design's centre. Each mat
  holds one leather colour, and all of a colour's pieces change hand together
  (palm colour: Front Palm, Thumb; Chone colour: Chone body, Chone thumb, Cuff,
  Thumb Panel), so the whole layout flips. Mirroring each piece on its own would
  break the nesting (pieces overlap). The design's bounding box, the gaps and
  the 10 mm edge margin are unchanged, so it still opens on the mat in Studio;
  the gaps between pieces are checked to be unchanged.

Usage:
  python scripts/mirror_hand.py right-sheet dxf/archives/latest.dxf "dxf/<name> - right hand.dxf"
  python scripts/mirror_hand.py left-sheet "dxf/<name> - right hand.dxf" "dxf/<name> - left hand.dxf"
  python scripts/mirror_hand.py mat "dxf/<mat>.dxf" "dxf/<new mat>.dxf"
All refuse to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox
from ezdxf.math import Matrix44

from leather_cut import MM, is_hole
from render_pieces import PIECES, SCALE_BOX, center, inside, poly

# Lettering blocks on the sheet (x0, y0, x1, y1), as drawn in latest.dxf. A block
# is every letter lying fully inside its box (holes and dash marks excluded).
LABELS = {
    "front-palm-lining": (183.3, -47.0, 188.6, -44.1),
    "back-palm-lining": (190.3, -46.4, 195.5, -43.1),
    "front-palm": (199.7, -42.0, 201.45, -41.3),
    "chone-cuff": (182.9, -58.2, 187.5, -56.2),
    "thumb": (182.2, -62.5, 183.6, -61.5),
    "thumb-lining": (182.8, -71.7, 185.0, -69.4),
    "chone": (189.2, -64.8, 192.0, -62.9),
    "mould-2": (202.7, -58.7, 205.1, -56.8),
    "mould-1": (197.6, -65.8, 200.0, -63.9),
    "cuff-mould": (202.8, -72.8, 206.5, -71.1),
    "thumb-panel": (189.7, -71.7, 192.1, -71.4),
}
LETTER_MIN, LETTER_MAX = 0.05, 1.0  # dash marks are about 0.03" long
RIGHT_FLIP = ["front-palm", "thumb"]
# Mirrored, the Thumb no longer nests in the Chone's thumb notch and overlaps it,
# so it is slid left until it is this far from every other piece.
SHEET_GAP = 0.1


def refuse(dst):
    if Path(dst).exists():
        sys.exit(f"{dst} exists, not overwriting")


def mirror_x(ents, cx):
    m = Matrix44.translate(-cx, 0, 0) @ Matrix44.scale(-1, 1, 1) @ Matrix44.translate(cx, 0, 0)
    for e in ents:
        if e.dxftype() == "LWPOLYLINE":
            # transform() would keep the points and flip the extrusion to -Z, which
            # cutting apps may ignore (drawing the piece unmirrored), so move the
            # points themselves; a mirrored arc turns the other way (bulge sign).
            if e.dxf.extrusion.z < 0:
                sys.exit("LWPOLYLINE with -Z extrusion, not handled")
            e.set_points([(2 * cx - x, y, s, w, -b) for x, y, s, w, b in e.get_points("xyseb")], "xyseb")
        else:
            e.transform(m)


def cx_of(ents):
    b = bbox.extents(ents)
    return (b.extmin.x + b.extmax.x) / 2


def is_letter(e):
    b = bbox.extents([e])
    return not is_hole(e) and LETTER_MIN < max(b.size.x, b.size.y) < LETTER_MAX


def label_groups(msp, right=False):
    """Handles of each lettering block, plus the scale bar. right: msp is a right
    sheet, where the RIGHT_FLIP pieces have moved, so their labels are taken as
    the letters inside the piece (the same letters as the box finds on latest.dxf)."""
    ents = list(msp)
    groups = {}
    for name, (x0, y0, x1, y1) in LABELS.items():
        if right and name in RIGHT_FLIP:
            groups[name] = [e.dxf.handle for e in piece_ents(msp, name)
                            if e.dxf.handle not in PIECES[name] and is_letter(e)]
            continue
        groups[name] = [e.dxf.handle for e in ents for b in [bbox.extents([e])]
                        if is_letter(e) and x0 <= b.extmin.x and b.extmax.x <= x1
                        and y0 <= b.extmin.y and b.extmax.y <= y1]
    # Scale bar: as in render_pieces.py, what lies fully in SCALE_BOX outside every piece.
    outlines = [poly(msp.doc.entitydb[h]) for hs in PIECES.values() for h in hs]
    x0, x1, y0, y1 = SCALE_BOX
    hs = []
    for e in ents:
        c, b = center(e)
        if (x0 <= b.extmin.x and b.extmax.x <= x1 and y0 <= b.extmin.y and b.extmax.y <= y1
                and e.dxf.handle not in sum(PIECES.values(), [])
                and not any(inside(c, o) for o in outlines)):
            hs.append(e.dxf.handle)
    groups["scale-bar"] = hs
    return groups


def piece_ents(msp, name):
    doc = msp.doc
    outlines = [poly(doc.entitydb[h]) for h in PIECES[name]]
    return [e for e in msp
            if e.dxf.handle in PIECES[name] or any(inside(center(e)[0], o) for o in outlines)]


def clear_left(msp, name, step=0.01):
    """How far left the piece must move to be SHEET_GAP from every other piece."""
    from shapely import affinity
    from shapely.geometry import Polygon

    doc = msp.doc
    shape = lambda n: Polygon(poly(doc.entitydb[PIECES[n][0]])).buffer(0)
    me = shape(name)
    others = [shape(n) for n in PIECES if n != name]
    shift = 0.0
    while any(affinity.translate(me, -shift).distance(o) < SHEET_GAP for o in others):
        shift += step
    return shift


def right_sheet(src, dst):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    groups = label_groups(msp)
    for name in RIGHT_FLIP:
        ents = piece_ents(msp, name)
        cx = cx_of([doc.entitydb[h] for h in PIECES[name]])
        mirror_x(ents, cx)
        lab = [doc.entitydb[h] for h in groups[name]]
        mirror_x(lab, cx_of(lab))
        shift = clear_left(msp, name)
        if shift:
            for e in ents:
                e.transform(Matrix44.translate(-shift, 0, 0))
        print(f"{name}: {len(ents)} entities mirrored about x = {cx:.3f}; "
              f"label ({len(lab)} letters) flipped back"
              + (f"; slid {shift:.2f} in left to clear the other pieces" if shift else ""))
    doc.saveas(dst)


def left_sheet(src, dst):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    groups = label_groups(msp, right=True)
    ents = list(msp)
    cx = cx_of(ents)
    mirror_x(ents, cx)
    for name, hs in groups.items():
        lab = [doc.entitydb[h] for h in hs]
        mirror_x(lab, cx_of(lab))
    print(f"whole sheet ({len(ents)} entities) mirrored about x = {cx:.3f}; "
          + ", ".join(f"{n} {len(h)}" for n, h in groups.items()) + " flipped back")
    doc.saveas(dst)


def gaps(msp):
    from shapely.geometry import Polygon

    shapes = {}
    for e in msp:
        if not is_hole(e):
            ring = [(x, y) for x, y, *_ in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)
            shapes[e.dxf.layer] = Polygon(ring).buffer(0)
    names = sorted(shapes)
    return {(a, b): shapes[a].distance(shapes[b]) for i, a in enumerate(names) for b in names[i + 1:]}


def mat(src, dst):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    before, g0 = bbox.extents(msp), gaps(msp)
    ents = list(msp)
    mirror_x(ents, cx_of(ents))
    after, g1 = bbox.extents(msp), gaps(msp)
    print("mirrored: " + ", ".join(sorted({e.dxf.layer for e in ents}))
          + f" ({sum(map(is_hole, ents))} holes)")
    print(f"design x {after.extmin.x:.3f}..{after.extmax.x:.3f} y {after.extmin.y:.3f}..{after.extmax.y:.3f} "
          f"(was x {before.extmin.x:.3f}..{before.extmax.x:.3f} y {before.extmin.y:.3f}..{before.extmax.y:.3f})")
    if g1:
        (a, b), g = min(g1.items(), key=lambda kv: kv[1])
        print(f"closest pieces: {a} / {b} {g / MM:.2f} mm")
    # Gaps may differ by a hair: mirrored curves are sampled at different points.
    if (any(abs(g1[k] - g0[k]) > 0.01 * MM for k in g0)
            or not before.extmin.isclose(after.extmin, abs_tol=1e-6)
            or not before.extmax.isclose(after.extmax, abs_tol=1e-6)):
        sys.exit("gaps or design box changed, not written")
    doc.saveas(dst)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"right-sheet": right_sheet, "left-sheet": left_sheet, "mat": mat}[cmd](*args)
