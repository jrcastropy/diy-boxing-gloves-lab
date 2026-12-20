"""The 16 oz cardboard marking cards with the same lines as the 14 oz ones
(palm_card_lines.py, thumb_template.py --marks). Slots 2 mm wide, 3 mm of card at the edge.

palm: the Palm's cut line without its edge notches, the 18 lace holes, and
  * grip    the two inner grip lines, 23.1 mm apart as on the 14 oz card (30.2 mm in the
            pattern; each moved the same amount towards the other), each with a second row
            5 mm of card away, above the top one and below the bottom one; gaps staggered.
  * U       the pattern's inner row, and an outer row 5 mm of card outside it.
  * curve   the pattern's curved line from the thumb crotch to the right side.
  * strap   10 mm, square to the edge, 3 cm up the left edge from the top grip line.
  * centre  from the top edge towards the middle of the top grip line; 2 cm, or
            shorter if needed to leave 2.5 mm of card above the grip row.
thumb: the outline of items/inside-thumb.dxf, the Thumb's 2 holes, and three 10 mm slots:
  * gather  8 cm along the outer edge from the long tip.
  * centre  67.4% of the way along the outer edge from the long tip, as on the 14 oz card
            (there it is beside a third hole, which the 16 oz Thumb doesn't have).
  * strap   1 cm further along the edge.

One card for both hands (turn it over). No lettering.

Usage: python scripts/cards_16oz.py palm OUT.dxf OUT.png
       python scripts/cards_16oz.py thumb ITEM.dxf OUT.dxf OUT.png
Needs ezdxf, shapely, matplotlib, scipy. Refuses to overwrite.
"""
import math
import sys
from pathlib import Path

import ezdxf
import matplotlib
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, substring, unary_union

import palm_template as pt
from compare_palm_over_chone import SHEET16, SIZE16
from compare_thumb_seam import sharp_corners
from compare_thumb_seam_16oz import BOXES, outer_loop
from remove_notches_16oz import close_notches

matplotlib.use("Agg")
import matplotlib.pyplot as plt

IN = 25.4
UP = IN * SIZE16  # inches on the traced sheet to mm on the glove; slots and gaps are not scaled
SW, EDGE, SPACE = 2, 3, 5  # mm: slot width, card at the edge, card between double rows
R, GAP = SW / 2, SPACE + SW
BAND = 23.1  # mm between the inner grip lines on the current 14 oz card
LACE = range(0x8B, 0x9D)
CENTRE = 0.674

slot = lambda line: line.buffer(R, quad_segs=8)
pts = lambda e: [(p.x * UP, p.y * UP) for p in e.flattening(0.001)]


def across(ring, q, o):
    """A 10 mm slot square to the edge at length q, starting EDGE in."""
    at = lambda s: np.array(ring.interpolate(s % ring.length).coords[0])
    t = at(q + 1) - at(q - 1)
    n = np.array([-t[1], t[0]]) / np.hypot(*t)
    if not o.contains(Point(at(q) + n)):
        n = -n
    return slot(LineString([at(q) + n * (EDGE + R), at(q) + n * (EDGE + 10 - R)]))


def save(o, cuts, layer, dxf, png, turn=0):
    """Check the card, write it 10 mm in from the mat's top-left, and draw the written file."""
    thin = min(a.distance(b) for i, a in enumerate(cuts) for b in cuts[:i])
    edge = min(c.distance(o.exterior) for c in cuts)
    assert all(o.contains(c) and c.geom_type == "Polygon" and not c.interiors for c in cuts)
    assert thin > 1.9 and edge > 2.9, (thin, edge)
    assert o.difference(unary_union(cuts)).geom_type == "Polygon", "the card would fall apart"
    x0, _, _, y1 = o.bounds
    move = lambda g: affinity.scale(affinity.translate(g, 10 - x0, -10 - y1), 1 / IN, 1 / IN, origin=(0, 0))
    doc = ezdxf.new("R2018", setup=False)
    doc.header["$INSUNITS"] = 1
    for g, l in [(o, layer)] + [(c, "template-marks") for c in cuts]:
        if l not in doc.layers:
            doc.layers.add(l)
        doc.modelspace().add_lwpolyline(list(move(g).exterior.coords)[:-1], close=True, dxfattribs={"layer": l})
    doc.saveas(dxf)
    w, h = o.bounds[2] - x0, y1 - o.bounds[1]
    print(f"{dxf}\n  {w / IN:.3f} x {h / IN:.3f} in, {len(cuts)} cuts; narrowest card {thin:.1f} mm, to the edge {edge:.1f} mm")
    shapes = [(e.dxf.layer, affinity.rotate(Polygon([p[:2] for p in e.get_points()]), turn, origin=(0, 0)))
              for e in ezdxf.readfile(dxf).modelspace()]
    b = shapes[0][1].bounds
    fig = plt.figure(figsize=(8, 8 * (b[3] - b[1]) / (b[2] - b[0])))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    for l, g in shapes:
        body = l == layer
        ax.fill(*g.exterior.xy, fc="#f4ecd8" if body else "white", ec="black", lw=1.5 if body else 0.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(png, dpi=160, facecolor="white")


def palm(dxf, png):
    doc = ezdxf.readfile(SHEET16)
    db = doc.entitydb
    o = Polygon(outer_loop(doc.modelspace(), BOXES["palm"])).buffer(0).simplify(0.001)
    o = affinity.scale(o, UP, UP, origin=(0, 0))
    ring, n = close_notches(list(o.exterior.coords)[:-1])
    assert n == 4
    o = Polygon(ring)
    inset = o.buffer(-(EDGE + R))
    cuts = []

    fit = lambda h: np.polyfit(*np.array(pts(db[h])).T, 1)
    mx = o.centroid.x
    closer = (np.polyval(fit("6A"), mx) - np.polyval(fit("5B"), mx) - BAND) / 2
    print(f"  each grip line moved {closer:.2f} mm")

    def grip(h, side):
        m, k = fit(h)
        k -= side * closer

        row = lambda d: LineString([(x, m * x + k + d) for x in (-50, 250)]).intersection(inset)
        a, b = row(0), row(side * GAP)
        L, M, q = a.length, b.length, 2 + R
        cuts.extend(slot(substring(a, *s)) for s in ((0, L / 2 - q), (L / 2 + q, L)))
        cuts.extend(slot(substring(b, *s)) for s in ((0, M / 4 - q), (M / 4 + q, 3 * M / 4 - q), (3 * M / 4 + q, M)))
        return a, m, k

    top, m, k = grip("6A", 1)
    grip("5B", -1)

    inner = LineString(pts(db["6B"])).simplify(0.01)
    outer = max((inner.offset_curve(d, quad_segs=32) for d in (GAP, -GAP)), key=lambda l: l.length)
    pt.SLOT_W, pt.SLOT_L, pt.BRIDGE = SW, 65, 4 + SW
    so = pt.even_slots(outer)
    cuts += [slot(substring(outer, *s)) for s in so]
    cuts += [slot(substring(inner, *s)) for s in pt.staggered_slots(inner, outer, so)]

    curve = LineString(pts(db["5F"])).simplify(0.01).intersection(inset)
    assert curve.geom_type == "LineString"
    cuts += [slot(substring(curve, *v)) for v in pt.even_slots(curve)]

    ring = o.exterior
    left = min((Point(c) for c in LineString([(-50, m * -50 + k), (250, m * 250 + k)]).intersection(o).coords), key=lambda c: c.x)
    q = ring.project(left)
    q += 30 if ring.interpolate((q + 5) % ring.length).y > left.y else -30
    cuts.append(across(ring, q, o))
    mid = top.interpolate(0.5, normalized=True).x
    up = max(c[1] for c in LineString([(mid, 0), (mid, 2000)]).intersection(o).coords)
    low = max(up - EDGE - 20, m * mid + k + GAP + R + 2.5)  # 2.5 mm of card above the grip row
    cuts.append(slot(LineString([(mid, up - EDGE - R), (mid, low + R)])))
    print(f"  centre line {up - EDGE - low:.1f} mm")

    for h in LACE:
        e = db[f"{h:X}"]
        assert e.dxftype() == "CIRCLE"
        cuts.append(Point(np.mean(pts(e)[:-1], axis=0)).buffer(e.dxf.radius * UP, quad_segs=16))
    save(o, cuts, "palm", dxf, png)


def thumb(item, dxf, png):
    doc = ezdxf.readfile(SHEET16)
    src = Polygon(outer_loop(doc.modelspace(), BOXES["inside thumb"])).buffer(0)
    (e,) = ezdxf.readfile(item).modelspace()
    o = Polygon([(p[0], p[1]) for p in e.get_points()])
    f = math.sqrt(o.area / src.area)
    grow = lambda g: affinity.scale(g, f, f, origin=(0, 0))
    off, ang, dx, dy = pt.best_fit(grow(src), o)
    assert off < 0.01, f"outlines don't match: {off:.4f} in"
    move = lambda g: affinity.scale(affinity.translate(affinity.rotate(grow(g), ang, origin=(0, 0)), dx, dy), IN, IN, origin=(0, 0))
    o = affinity.scale(o, IN, IN, origin=(0, 0))
    cuts = []
    for h in ("9D", "9E"):
        c = doc.entitydb[h]
        centre = Point(np.mean([(p.x, p.y) for p in c.flattening(0.001)][:-1], axis=0))
        cuts.append(move(centre).buffer(c.dxf.radius * f * IN, quad_segs=16))
    ring = o.exterior
    p = [(x / IN, y / IN) for x, y in list(ring.coords)[:-1]]
    tips = []
    for i in sharp_corners(p, thr=30):
        if all(math.dist(p[i], t) > 0.15 for t in tips):
            tips.append(p[i])
    assert len(tips) == 2, tips
    c = (o.centroid.x / IN, o.centroid.y / IN)
    short, long = sorted(tips, key=lambda t: math.dist(t, c))
    a, b = (ring.project(Point(t[0] * IN, t[1] * IN)) for t in (long, short))
    ahead = (b - a) % ring.length
    way, outer = max(((1, ahead), (-1, ring.length - ahead)), key=lambda v: v[1])
    s = {"gather": 80, "centre": CENTRE * outer, "strap": CENTRE * outer + 10}
    cuts += [across(ring, a + way * v, o) for v in s.values()]
    print(f"  scale {f:.4f}, outlines within {off * IN:.2f} mm; outer edge {outer:.1f} mm; "
          + ", ".join(f"{n} at {v:.1f}" for n, v in s.items()))
    # drawn like the 14 oz card: the two tips level, long tip on the right
    turn = -math.degrees(math.atan2(long[1] - short[1], long[0] - short[0]))
    save(o, cuts, "thumb", dxf, png, turn)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    for f in args[-2:]:
        if Path(f).exists():
            sys.exit(f"{f} exists, not overwriting")
    {"palm": palm, "thumb": thumb}[cmd](*args)
