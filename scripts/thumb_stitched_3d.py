"""3D view of the 14 oz Front Palm, Thumb and Chone thumb sewn together and turned right
side out, filled as if by the thumb foam. No stretch in the leather.

Every seam is sewn 5 mm inside the cut edge. The 5 mm strips are turned inside, so each
piece is drawn up to its stitch line and the stitch lines are joined. The Chone thumb is
gathered onto the Thumb: flat for the first GATHER mm from the wrist corner, then evenly.

Stops if the Thumb is too short for the palm, or the Chone thumb for the Thumb.

Usage: python scripts/thumb_stitched_3d.py viewer/thumb-stitched-3d.html
Template: thumb_stitched_3d.html. Needs shapely. How it works: docs/stitched-seam-3d.md.
"""
import json
import math
import sys
from pathlib import Path

import ezdxf
from shapely.geometry import LineString, Polygon
from shapely.ops import linemerge

from compare_thumb_seam import sharp_corners
from render_pieces import poly
from thumb_seam_3d import arc, closed

MM = 25.4
ROOT = Path(__file__).resolve().parent.parent / "dxf"
SEW = 5  # mm inside the cut edge
GATHER = 80  # mm along the Thumb from its long tip to where the gathers start (the Thumb card's mark)


def mm(e):
    pts = [p[:2] for p in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)
    return [(x * MM, y * MM) for x, y in closed(pts)]


def corners(p):
    return sharp_corners([(x / MM, y / MM) for x, y in p])


def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in p]


def notch(p):
    xs, ys = [x for x, _ in p], [y for _, y in p]
    c = [i for i in corners(p) if p[i][0] < min(xs) + 13 and min(ys) + 13 < p[i][1] < max(ys) - 13]
    return arc(p, max(c, key=lambda i: p[i][1]), min(c, key=lambda i: p[i][1]))


def seam_edge(p):
    """The Thumb's seam edge, from the short point (beside the bend) to the long one."""
    e = arc(p, *corners(p))
    (ax, ay), (bx, by) = e[0], e[-1]
    deep = max(e, key=lambda v: abs((bx - ax) * (v[1] - ay) - (by - ay) * (v[0] - ax)))
    return e if math.dist(e[0], deep) < math.dist(e[-1], deep) else e[::-1]


def stitch(p, e, d):
    if d == 0:
        return e
    q = Polygon(p).buffer(0).buffer(-d, join_style=2, mitre_limit=20)
    q = max(getattr(q, "geoms", [q]), key=lambda g: g.area)
    s = q.exterior.intersection(LineString(e).buffer(d + 0.05 * 1, quad_segs=64))
    if s.geom_type != "LineString":
        s = linemerge([x for x in s.geoms if x.length > 1e-5])
    assert s.geom_type == "LineString", (d, s.geom_type)
    c = list(s.coords)
    return c if math.dist(c[0], e[0]) < math.dist(c[-1], e[0]) else c[::-1]


def turns_left(e):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(e, e[1:] + e[:1])) > 0


def notch_on_right(p):
    """The notch's two corners are the sharp ones between the palm's top and bottom."""
    xs, ys = [x for x, _ in p], [y for _, y in p]
    mid = [p[i] for i in corners(p) if min(ys) + 13 < p[i][1] < max(ys) - 13]
    return sum(x > max(xs) - 13 for x, _ in mid) > sum(x < min(xs) + 13 for x, _ in mid)


def inset(p, d):
    q = Polygon(p).buffer(0).buffer(-d, join_style=2, mitre_limit=20)
    q = max(getattr(q, "geoms", [q]), key=lambda g: g.area)
    return [tuple(v) for v in q.exterior.coords[:-1]]


def split(p, a, b):
    """The two ways round outline p from point a to point b (its nearest vertices)."""
    i, j = (min(range(len(p)), key=lambda k: math.dist(p[k], v)) for v in (a, b))
    q = p + p
    return q[i:(j if j > i else j + len(p)) + 1], q[j:(i if i > j else i + len(p)) + 1][::-1]


length = lambda c: LineString(c).length


def glove(palm, notch_edge, thumb, seam, chone, wrist=None):
    """The page's data for one glove, left hand, in mm: every piece up to its stitch lines.
    notch_edge and seam run from the finger corner to the wrist corner. wrist: a point beside
    the Chone thumb's wrist corner; without it, the end away from the rounded crotch is used."""
    r = lambda c: [[round(x, 2), round(y, 2)] for x, y in c]

    # Palm: up to the stitch line in the notch, its other edges as cut.
    line = stitch(palm, notch_edge, SEW)
    body = Polygon(palm).buffer(0).difference(LineString(notch_edge).buffer(SEW, cap_style=2, quad_segs=32))
    body = max(getattr(body, "geoms", [body]), key=lambda g: g.area)

    # Thumb, inside its stitch lines: seam a goes to the palm, seam b to the Chone thumb.
    # a runs from the finger corner to the wrist corner, b from the wrist corner back.
    a = stitch(thumb, seam, SEW)
    ways = split(inset(thumb, SEW), a[0], a[-1])
    b = max(ways, key=lambda w: abs(length(w) - length(a)))[::-1]
    cut = max(split(thumb, seam[0], seam[-1]), key=length)[::-1]
    gather = LineString(b).project(LineString(cut).interpolate(GATHER))

    # Chone thumb, inside its stitch lines: the straight side joins the Chone body, the rest
    # (the rim) goes to the Thumb, from the bottom corner round to the crotch.
    c = inset(chone, SEW)
    k = corners(c)
    q = c + c
    sides = [q[i:(j if j > i else j + len(c)) + 1] for i, j in zip(k, k[1:] + k[:1])]
    side = max((s for s in sides if length(s) < 1.01 * math.dist(s[0], s[-1])), key=length)
    rim = max(split(c, side[0], side[-1]), key=length)
    cs = [chone[i] for i in corners(chone)]
    crowd = lambda v: sum(math.dist(v, w) < 15 for w in cs)  # the rounded crotch has several corners
    away = (lambda v: math.dist(v, wrist)) if wrist else crowd
    if away(rim[0]) > away(rim[-1]):
        rim = rim[::-1]
    back = min(split(c, rim[-1], rim[0]), key=length)
    assert turns_left(rim) != turns_left(b), "the Chone thumb is for the other hand"

    data = {"sew": SEW, "gather": round(gather, 1),
            "palm": {"outline": r(body.exterior.coords[:-1]), "seam": r(line), "len": round(length(line), 1)},
            "thumb": {"a": r(a), "b": r(b), "lenA": round(length(a), 1), "lenB": round(length(b), 1)},
            "chone": {"rim": r(rim), "back": r(back), "len": round(length(rim), 1), "lenBack": round(length(back), 1)}}
    print("palm", data["palm"]["len"], "thumb", data["thumb"]["lenA"], data["thumb"]["lenB"], "chone thumb", data["chone"]["len"], data["chone"]["lenBack"], "gather from", data["gather"])
    if data["chone"]["len"] < data["thumb"]["lenB"]:
        sys.exit("the Chone thumb is too short for this Thumb")
    return data


def page(data, html=None):
    html = html or Path(__file__).with_suffix(".html").read_text()
    return html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))


def main(out):
    load = lambda f: {x.dxf.layer: mm(x) for x in ezdxf.readfile(f).modelspace()}
    e = load(ROOT / "14oz/left/cutting-machine/left-cutting-machine-palm-colour.dxf")
    palm, thumb = e["front-palm"], e["thumb"]
    (chone,) = load(ROOT / "14oz/left/cutting-machine/items/chone-thumb.dxf").values()
    if not notch_on_right(palm):  # worked out with the notch on the left once the palm is upright
        palm, thumb = ([(-x, y) for x, y in p] for p in (palm, thumb))
    palm = rot(palm, math.pi)
    data = glove(palm, notch(palm), thumb, seam_edge(thumb), chone)
    if data["thumb"]["lenA"] < data["palm"]["len"]:
        sys.exit("this Thumb is too short to reach both corners")
    Path(out).write_text(page(data))


if __name__ == "__main__":
    main(sys.argv[1])
