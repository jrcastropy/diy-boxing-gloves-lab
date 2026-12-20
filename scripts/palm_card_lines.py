"""Add the user's marking lines to the 14 oz palm cardboard template.

Takes the 108.3% palm card and a left-hand regular-printer sheet (for the exact stitch
lines), and changes only the cuts on layer "template-marks"; the outline is untouched.
All slots are as wide as the card's own. Directions below are with the fingertips up.

  * strap   10 mm, square to the edge, 3 cm up the left edge from the top grip line.
  * grip    a second row above the top grip line and another below the bottom one,
            5 mm of card between the rows; gaps staggered.
  * U       the outer row of the double U is redrawn 5 mm of card outside the inner row.
  * line    one straight line, the best fit through the three circles on the right, from
            edge to edge; left out between the U's two sides. The circles join its slot.
  * centre  2 cm down from the top edge (starting 3 mm in), through the top hole.

Usage: python scripts/palm_card_lines.py <palm card.dxf> <left regular-printer.dxf> <out.dxf> <out.png>
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring, unary_union

import palm_template as pt

IN = 25.4
SW = 2.166  # slot width, mm (the card's 2 mm at 108.3%)
R = SW / 2
SPACE, EDGE = 5, 3  # card between double rows; card left at the edge
GAP = SPACE + SW


def slot(line):
    return line.buffer(R, quad_segs=8)


def ends(line):
    return np.array(min(line.coords)), np.array(max(line.coords))


def main(card, sheet, out_dxf, out_png):
    for p in (out_dxf, out_png):
        if Path(p).exists():
            sys.exit(f"{p} exists, not overwriting")
    doc = ezdxf.readfile(card)
    msp = doc.modelspace()
    # Work in mm, fingertips up, bottom-left of the outline's box at 0,0.
    raw = []
    for e in msp:
        p = ([(v[0], v[1]) for v in e.get_points()] if e.dxftype() == "LWPOLYLINE"
             else [(v.x, v.y) for v in e.flattening(0.0005)])
        raw.append((e, affinity.scale(Polygon(p), -IN, -IN, origin=(0, 0))))
    (outline,) = [g for e, g in raw if e.dxf.layer == "front-palm"]
    x0, y0 = outline.bounds[:2]
    to_mm = lambda g: affinity.translate(g, -x0, -y0)
    back = lambda g: affinity.scale(affinity.translate(g, x0, y0), -1 / IN, -1 / IN, origin=(0, 0))
    o = to_mm(outline)
    ring, width = o.exterior, o.bounds[2]
    cuts = [(e, to_mm(g)) for e, g in raw if e.dxf.layer == "template-marks"]
    inset = o.buffer(-(EDGE + R))

    # The stitch lines, from the sheet, moved onto the card.
    so, lines, _ = pt.marks(ezdxf.readfile(sheet))
    f = (o.area / so.area) ** 0.5
    grow = lambda g: affinity.scale(g, f, f, origin=(0, 0))
    c = grow(so).centroid
    move = lambda g: affinity.translate(grow(g), o.centroid.x - c.x, o.centroid.y - c.y)
    match = move(so).exterior.hausdorff_distance(ring)
    assert match < 0.1, match
    lines = sorted(map(move, lines), key=lambda l: l.bounds[3] - l.bounds[1])
    low, top = sorted(lines[:2], key=lambda l: l.centroid.y)
    inner, outer = sorted(lines[2:], key=lambda l: l.length)
    new = {}

    for name, line, side in (("grip top", top, 1), ("grip bottom", low, -1)):
        a, b = ends(line)
        u = (b - a) / np.hypot(*(b - a))
        n = np.array([-u[1], u[0]]) * side * GAP
        g = LineString([a - u * 30 + n, b + u * 30 + n]).intersection(inset)
        L, q = g.length, 2 + R
        new[name] = [slot(substring(g, s, t)) for s, t in
                     ((0, L / 4 - q), (L / 4 + q, 3 * L / 4 - q), (3 * L / 4 + q, L))]

    u_row = max((inner.offset_curve(k, quad_segs=32) for k in (GAP, -GAP)), key=lambda l: l.length)
    pt.SLOT_W, pt.SLOT_L, pt.BRIDGE = SW, 65, 4.33
    new["U outer"] = [slot(substring(u_row, s, t)) for s, t in pt.even_slots(u_row)]

    at = lambda q: np.array(ring.interpolate(q % ring.length).coords[0])
    a, b = ends(top)
    u = (b - a) / np.hypot(*(b - a))
    q = ring.project(LineString([a + u * 40, a - u * 40]).intersection(ring))
    q += 30 if at(q + 5)[1] > at(q - 5)[1] else -30
    t = at(q + 1) - at(q - 1)
    n = np.array([-t[1], t[0]]) / np.hypot(*t)
    if not o.contains(Point(at(q) + n)):
        n = -n
    new["strap"] = [slot(LineString([at(q) + n * (EDGE + R), at(q) + n * (EDGE + 10 - R)]))]

    holes = [(e, g) for e, g in cuts if max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) < 3.6]
    top_hole = max(holes, key=lambda h: h[1].centroid.y)
    h = top_hole[1].centroid
    y = LineString([h, (h.x, h.y + 40)]).intersection(ring).y
    new["centre"] = [slot(LineString([(h.x, y - EDGE - R), (h.x, y - EDGE - 20 + R)])).union(top_hole[1])]

    three = [x for x in holes if x[1].centroid.x > 130 and 170 < x[1].centroid.y < 200]
    assert len(three) == 3
    P = np.array([g.centroid.coords[0] for _, g in three])
    m, k = np.polyfit(P[:, 0], P[:, 1], 1)
    full = LineString([(-5, m * -5 + k), (width + 5, m * (width + 5) + k)])
    inside_u = Polygon(u_row.coords)
    free = full.intersection(inset).difference(unary_union(new["U outer"]).buffer(2.5 + R)).difference(inside_u)
    pieces = [s for s in free.geoms if s.length > 4]
    assert len(pieces) == 2, pieces
    new["line"] = [unary_union([slot(s)] + [g for _, g in three if g.intersects(slot(s))]) for s in pieces]

    # Replace: old outer U row, and the 4 circles that are now part of a slot.
    gone = [x for x in cuts if outer.buffer(1.6).contains(x[1])]
    assert len(gone) == 6
    gone += [top_hole] + three
    dead = {e.dxf.handle for e, _ in gone}
    kept = [g for e, g in cuts if e.dxf.handle not in dead]
    for e, _ in gone:
        msp.delete_entity(e)
    added = [g for v in new.values() for g in v]
    every = kept + added
    assert all(g.geom_type == "Polygon" and not g.interiors for g in added)
    assert all(o.buffer(-2.9).contains(g) for g in added)
    thin = min(a.distance(b) for i, a in enumerate(every) for b in every[:i])
    assert thin > 1.2, thin
    assert o.difference(unary_union(every)).geom_type == "Polygon", "the card would fall apart"
    for g in added:
        msp.add_lwpolyline(list(back(g).exterior.coords)[:-1], close=True,
                           dxfattribs={"layer": "template-marks"})
    doc.saveas(out_dxf)
    print(f"{out_dxf}\n  sheet match {match:.2f} mm; {len(cuts)} cuts before, {len(gone)} removed, "
          f"{len(added)} added, {len(every)} now; narrowest card {thin:.2f} mm")
    print("  line pieces:", ", ".join(f"{s.length + SW:.1f} mm" for s in pieces))


def draw(path, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    shapes = []
    for e in ezdxf.readfile(path).modelspace():
        p = ([(v[0], v[1]) for v in e.get_points()] if e.dxftype() == "LWPOLYLINE"
             else [(v.x, v.y) for v in e.flattening(0.002)])
        shapes.append((e.dxf.layer, np.array(p) * -1))
    shapes.sort(key=lambda s: s[0] != "front-palm")
    size = np.ptp(shapes[0][1], axis=0)
    fig = plt.figure(figsize=(8, 8 * size[1] / size[0]))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    for layer, p in shapes:
        body = layer == "front-palm"
        ax.fill(*p.T, fc="#f4ecd8" if body else "white", ec="black", lw=1.5 if body else 0.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=160, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:])
    draw(sys.argv[3], sys.argv[4])
