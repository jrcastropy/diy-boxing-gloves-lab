"""Scale the whole 16 oz glove by SIZE16 (101.06%, the Palm 3 mm longer: 281.7 -> 284.7 mm).

sheet: a full sheet; every line, hole and label is scaled together.
palm:  a left-hand palm-colour mat; the pieces are scaled from the mat's top-left corner, so they
       keep their layout. The thumb strap stays exactly as it is (1 x 6 cm).
chone: a left-hand Chone-colour mat; the Thumb Panel is left out, the Cuff goes to the top right and
       the Outside Thumb, turned a quarter or a little more, to the top left; 10 mm gaps and edges.
The other hand is the mirror: mirror_pieces_16oz.py ... sheet, mirror_hand.py mat.

Usage: python scripts/scale_all_16oz.py sheet|palm|chone SRC.dxf DST.dxf
Needs ezdxf, shapely, matplotlib. Refuses to overwrite.
"""
import sys

import ezdxf
from ezdxf.math import Matrix44
from shapely import affinity
from shapely.geometry import Polygon

from compare_palm_over_chone import SIZE16
from mirror_hand import refuse

IN, GAP = 25.4, 10.0
W, H = 12 * IN, 24 * IN


def poly(e):
    return Polygon([(p[0] * IN, p[1] * IN) for p in e.get_points()])


def put(e, g):
    e.set_points([(x / IN, y / IN) for x, y in list(g.exterior.coords)[:-1]], format="xy")


def check(msp):
    s = {e.dxf.layer: poly(e) for e in msp}
    for n, g in s.items():
        a, b, c, d = g.bounds
        edge = min(a, W - c, -d, H + b)
        assert edge > GAP - 0.01, (n, edge)
        print(f"  {n}: {c - a:.1f} x {d - b:.1f} mm, {edge:.2f} mm to the nearest mat edge")
    v = list(s)
    gap = min(s[a].distance(s[b]) for i, a in enumerate(v) for b in v[:i])
    assert gap > GAP - 0.01, gap
    print(f"  smallest gap {gap:.2f} mm")


def chone(msp):
    e = {x.dxf.layer: x for x in msp}
    msp.delete_entity(e.pop("thumb-panel"))
    grow = {n: affinity.scale(poly(x), SIZE16, SIZE16, origin=(0, 0)) for n, x in e.items()}
    at = lambda g, x, y: affinity.translate(g, x - g.bounds[0], y - g.bounds[3])  # top-left at x, y
    body, w = grow["chone"], grow["chone"].bounds[2] - grow["chone"].bounds[0]
    cuff = at(grow["cuff"], W - GAP - (grow["cuff"].bounds[2] - grow["cuff"].bounds[0]), -GAP)
    for turn in range(90, 115, 5):  # the first turn that fits
        thumb = at(affinity.rotate(grow["outside-thumb"], turn), GAP, -GAP)
        if thumb.distance(cuff) < GAP:
            continue
        both = cuff.union(thumb)
        best = None
        for j in range(19):
            x = GAP + (W - 2 * GAP - w) * j / 18
            lo, hi = 0.0, 330.0  # how far down the Chone's top is
            for _ in range(16):
                m = (lo + hi) / 2
                lo, hi = (lo, m) if at(body, x, -m).distance(both) >= GAP else (m, hi)
            if best is None or hi < best[0] - 0.02:
                best = (hi, {"cuff": cuff, "outside-thumb": thumb, "chone": at(body, x, -hi)})
        if min(g.bounds[1] for g in best[1].values()) >= GAP - H:
            break
    else:
        sys.exit("no layout fits the mat")
    for n, g in best[1].items():
        put(e[n], g)
    print(f"  Outside Thumb turned {turn} degrees")


def main(cmd, src, dst):
    refuse(dst)
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    if cmd == "sheet":
        for e in msp:
            e.transform(Matrix44.scale(SIZE16, SIZE16, SIZE16))
        print(f"  {len(msp)} entities x {SIZE16}")
    else:
        if cmd == "palm":
            for e in msp:
                if e.dxf.layer != "thumb-strap":
                    put(e, affinity.scale(poly(e), SIZE16, SIZE16, origin=(GAP, -GAP)))
        else:
            chone(msp)
        check(msp)
    doc.saveas(dst)
    print(dst)


if __name__ == "__main__":
    main(*sys.argv[1:])
