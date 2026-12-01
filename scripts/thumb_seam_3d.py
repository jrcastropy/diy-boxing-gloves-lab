"""3D view of the Thumb sewn edge to edge onto the Front Palm's thumb notch.

Takes the cut (outer) lines of the Front Palm and the Thumb from a pattern sheet,
finds the palm's thumb notch (corner A to corner B) and the Thumb's top edge (tip
to tip), and writes a self-contained HTML page (three.js) where the Thumb's edge
is zipped onto the notch by distance along the edge: the point 3 cm along the
Thumb's edge sits on the point 3 cm along the notch. Any extra length runs on past
the end of the seam and is drawn in red. The Thumb can be folded up from the palm
and the seam started at A, centred, or ended at B.

Only the seam edges are exact. The rest of the Thumb is placed by its distance
from its edge, so it bends with the seam; that part is an approximation.

Usage: python scripts/thumb_seam_3d.py dxf/archives/latest.dxf viewer/thumb-seam-3d.html
"""
import json
import math
import sys

import ezdxf

from compare_thumb_seam import sharp_corners
from render_pieces import poly


def closed(p):
    return p[:-1] if math.dist(p[0], p[-1]) < 1e-6 else p


def arc(pts, i, j):
    n = len(pts)

    def walk(a, b):
        out, k = [pts[a]], a
        while k != b:
            k = (k + 1) % n
            out.append(pts[k])
        return out

    length = lambda s: sum(math.dist(s[k], s[k + 1]) for k in range(len(s) - 1))
    return min((walk(i, j), walk(j, i)), key=length)


def main(dxf, out):
    doc = ezdxf.readfile(dxf)
    palm = closed(poly(doc.entitydb["2EE"]))
    xmin = min(p[0] for p in palm)
    ymin = min(p[1] for p in palm)
    c = [i for i in sharp_corners(palm) if palm[i][0] < xmin + 0.5 and palm[i][1] > ymin + 0.5]
    notch = arc(palm, max(c, key=lambda i: palm[i][1]), min(c, key=lambda i: palm[i][1]))
    thumb = closed(poly(doc.entitydb["32E"]))
    t1, t2 = sharp_corners(thumb)
    edge = arc(thumb, t1, t2)
    # Thumb edge runs from the tip nearer the palm's corner A, so A meets A.
    if math.dist(edge[0], notch[0]) > math.dist(edge[-1], notch[0]):
        edge = edge[::-1]
    mm = lambda pts: [[round(x * 25.4, 3), round(y * 25.4, 3)] for x, y in pts]
    data = {"palm": mm(palm), "notch": mm(notch), "thumb": mm(thumb), "edge": mm(edge), "source": dxf}
    html = open(__file__.replace("thumb_seam_3d.py", "thumb_seam_3d.html")).read()
    with open(out, "w") as f:
        f.write(html.replace("/*DATA*/null", json.dumps(data)))
    L = lambda s: sum(math.dist(s[k], s[k + 1]) for k in range(len(s) - 1)) * 25.4
    print(f"palm notch {L(notch):.1f} mm, thumb edge {L(edge):.1f} mm -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
