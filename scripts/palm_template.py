"""Cardboard marking template for the Front Palm, cut on the Silhouette.

The leather is cut on the machine with its outer line only. This makes a cardboard
piece of the same outline with thin slots along the palm's stitch lines and small
round holes at its holes. Lay it on the cut leather, edges matching, and trace
through the slots and holes with a ballpoint pen.

  * Outline: the palm from a cutting-machine items file (exactly the leather's cut line,
    turned and placed as in that file, so it opens on the mat the same way).
  * Slots: along the 4 dashed lines of the palm on a regular-printer sheet (the two
    straight lines across the top and the two U-shaped rows round the lace slot).
    The inner seam line is left out. Each slot is SLOT_W wide with rounded ends, about
    SLOT_L long, with BRIDGE of cardboard between slots so the template stays in one
    piece. Slots start and end exactly at each line's ends. The two U rows are only
    ~4 mm apart, so the inner row's bridges sit beside the outer row's slots (staggered).
    The straight lines stop with 3 mm of cardboard before the outer edge.
  * Holes: each palm hole, same size (0.113").
  * An "L" cut in two strokes on the knuckle side: reads "L" with the left-hand face
    up; turn the template over for the right hand (reads backwards).

The marks are moved from the printer sheet onto the items outline by the rotation
(no mirroring, no scaling) that best matches the two outlines; the match is printed.

Usage: python scripts/palm_template.py <regular-printer.dxf> <items/palm.dxf> <out.dxf> <out.png>
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import substring, unary_union

MM = 1 / 25.4
SLOT_W = 1.5 * MM
SLOT_L = 12 * MM
BRIDGE = 4 * MM
END_MARGIN = 3 * MM + SLOT_W / 2  # 3 mm of cardboard past the slot's rounded end
PALM_OUTER = "2EE"  # Front Palm outer cut line on the regular-printer sheet
DASH = (0.08, 0.11)  # length of one dash mark, in
HOLE = 0.353  # length (circumference) of one hole, in
LINK = 0.12  # dashes closer than this belong to the same line (they're 0.106" apart)


def pts(e):
    return [(p.x, p.y) for p in e.flattening(0.002)]


def marks(doc):
    """The palm's outline, its dashed lines (ordered polylines) and hole centres."""
    outline = Polygon(pts(doc.entitydb[PALM_OUTER]))
    dashes, holes = [], []
    for e in doc.modelspace():
        if e.dxf.handle == PALM_OUTER:
            continue
        try:
            p = pts(e)
        except Exception:
            continue
        if len(p) < 2:
            continue
        g = LineString(p)
        if not outline.buffer(0.05).contains(g):
            continue
        if DASH[0] < g.length < DASH[1]:
            dashes.append((g.centroid.x, g.centroid.y))
        elif abs(g.length - HOLE) < 0.01 and outline.contains(g):
            holes.append((g.centroid.x, g.centroid.y))
    C = np.array(dashes)
    D = cdist(C, C)
    np.fill_diagonal(D, 9)
    n, lab = connected_components(D < LINK)
    chains = [chain(C[lab == k]) for k in range(n)]
    # The outer U row has a gap at its top centre: join chains whose ends nearly meet
    # and point at each other (not the U rows' bottom ends, which sit side by side).
    joined = True
    while joined:
        joined = False
        for i in range(len(chains)):
            for j in range(i + 1, len(chains)):
                a, b = chains[i], chains[j]
                for aa in (a, a[::-1]):
                    for bb in (b, b[::-1]):
                        gapv = bb[0] - aa[-1]
                        tang = aa[-1] - aa[-2]
                        along = abs(gapv @ tang) / np.hypot(*gapv) / np.hypot(*tang)
                        if np.hypot(*gapv) < 0.3 and along > 0.9 and not joined:
                            chains[i] = np.vstack([aa, bb])
                            del chains[j]
                            joined = True
                if joined:
                    break
            if joined:
                break
    lines = [extend(LineString(c), 0.05) for c in chains]  # to the far end of the end dashes
    return outline, lines, holes


def chain(Q):
    """Order points along their line, nearest neighbour from one end."""
    D = cdist(Q, Q)
    np.fill_diagonal(D, 9)
    ends = np.where((D < LINK).sum(1) == 1)[0]
    order = [ends[0]]
    left = set(range(len(Q))) - {ends[0]}
    while left:
        i = min(left, key=lambda k: D[order[-1], k])
        order.append(i)
        left.remove(i)
    return Q[order]


def extend(line, d):
    c = np.array(line.coords)
    a = c[0] + (c[0] - c[1]) / np.hypot(*(c[0] - c[1])) * d
    b = c[-1] + (c[-1] - c[-2]) / np.hypot(*(c[-1] - c[-2])) * d
    return LineString([a, *c, b])


def even_slots(line):
    """(start, end) distances: slots from end to end with BRIDGE between."""
    L = line.length
    n = max(1, round((L + BRIDGE) / (SLOT_L + BRIDGE)))
    s = (L - (n - 1) * BRIDGE) / n
    return [(k * (s + BRIDGE), k * (s + BRIDGE) + s) for k in range(n)]


def staggered_slots(line, ref, ref_slots):
    """Slots on line with each bridge beside the middle of one of ref's slots."""
    mids = sorted(line.project(ref.interpolate((a + b) / 2)) for a, b in ref_slots)
    mids = [m for m in mids if BRIDGE < m < line.length - BRIDGE]
    cuts, start = [], 0.0
    for m in mids:
        cuts.append((start, m - BRIDGE / 2))
        start = m + BRIDGE / 2
    cuts.append((start, line.length))
    return cuts


def slot(line, a, b):
    return substring(line, a, b).buffer(SLOT_W / 2, quad_segs=8)


def letter_l(cx, cy, h=12 * MM, w=7 * MM):
    x0, y0 = cx - w / 2, cy - h / 2
    strokes = [LineString([(x0, y0 + h), (x0, y0)]), LineString([(x0, y0), (x0 + w, y0)])]
    return unary_union([s.buffer(SLOT_W / 2, quad_segs=8) for s in strokes])


def best_fit(src, dst):
    """Rotation (0/90/180/270, no mirror) + shift taking polygon src onto dst."""
    best = None
    for ang in (0, 90, 180, 270):
        g = affinity.rotate(src, ang, origin=(0, 0))
        dx = dst.centroid.x - g.centroid.x
        dy = dst.centroid.y - g.centroid.y
        g = affinity.translate(g, dx, dy)
        h = g.exterior.hausdorff_distance(dst.exterior)
        if best is None or h < best[0]:
            best = (h, ang, dx, dy)
    return best


def main(sheet, item, out_dxf, out_png):
    for p in (out_dxf, out_png):
        if Path(p).exists():
            sys.exit(f"{p} exists, not overwriting")
    outline, lines, holes = marks(ezdxf.readfile(sheet))
    assert len(lines) == 4 and len(holes) == 30, (len(lines), len(holes))
    lines.sort(key=lambda l: (l.bounds[3] - l.bounds[1]))  # 2 straight, then 2 U rows
    straight, urows = lines[:2], sorted(lines[2:], key=lambda l: -l.length)
    gap = urows[0].distance(urows[1].interpolate(0.5, normalized=True))
    inset = outline.buffer(-END_MARGIN)

    cuts = []
    for line in straight:
        line = line.intersection(inset)
        assert line.geom_type == "LineString"
        cuts += [slot(line, a, b) for a, b in even_slots(line)]
    outer_u, inner_u = urows
    outer_slots = even_slots(outer_u)
    inner_slots = staggered_slots(inner_u, outer_u, outer_slots)
    cuts += [slot(outer_u, a, b) for a, b in outer_slots]
    cuts += [slot(inner_u, a, b) for a, b in inner_slots]
    cuts += [Point(h).buffer(HOLE / np.pi / 2, quad_segs=16) for h in holes]

    # "L" on the knuckle side, lower down: the widest clear spot right of the U rows.
    others = unary_union(cuts)
    best = None
    for x in np.arange(outline.bounds[0], outline.bounds[2], 0.05):
        for y in np.arange(outline.bounds[1] + 1.0, outline.bounds[1] + 4.0, 0.05):
            L = letter_l(x, y)
            if not inset.contains(L.buffer(5 * MM)) or x < outer_u.bounds[2]:
                continue
            d = min(L.distance(others), L.distance(outline.exterior))
            if best is None or d > best[0]:
                best = (d, x, y)
    letter = letter_l(best[1], best[2])
    cuts.append(letter)

    shapes = unary_union(cuts)
    shapes = list(shapes.geoms) if isinstance(shapes, MultiPolygon) else [shapes]
    assert all(not s.interiors for s in shapes), "a cut would drop out an island"
    assert all(outline.buffer(-2 * MM).contains(s) for s in shapes)

    # Move onto the items outline.
    doc = ezdxf.readfile(item)
    msp = doc.modelspace()
    (target,) = list(msp)
    tpoly = Polygon(pts(target))
    h, ang, dx, dy = best_fit(outline, tpoly)
    assert h < 0.01, f"outlines don't match: {h:.4f} in"
    move = lambda g: affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), dx, dy)
    doc.layers.add("template-marks")
    for s in shapes:
        msp.add_lwpolyline(list(move(s).exterior.coords)[:-1], close=True,
                           dxfattribs={"layer": "template-marks"})
    doc.saveas(out_dxf)

    # Narrowest cardboard between the two U rows' slots, and between slots and the edge.
    ou = unary_union([slot(outer_u, a, b) for a, b in outer_slots])
    iu = unary_union([slot(inner_u, a, b) for a, b in inner_slots])
    print(f"{out_dxf}")
    print(f"  outline match: rotated {ang}°, within {h * 25.4:.3f} mm")
    print(f"  U rows {gap / MM:.1f} mm apart; narrowest cardboard between their slots "
          f"{ou.distance(iu) / MM:.1f} mm (at a bridge); straight-line slot to edge "
          f"{min(s.distance(outline.exterior) for s in shapes) / MM:.1f} mm")
    print(f"  slots: outer U {len(outer_slots)}, inner U {len(inner_slots)}, "
          f"lengths {min(b - a for a, b in outer_slots + inner_slots) / MM:.1f}–"
          f"{max(b - a for a, b in outer_slots + inner_slots) / MM:.1f} mm; holes {len(holes)}; "
          f"cut shapes {len(shapes)}")
    draw(tpoly, [move(s) for s in shapes], [move(l) for l in lines], out_png, ang)


def draw(outline, shapes, lines, out, ang):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Drawn upright (palm as on the printer sheet) so it reads like the pattern.
    c = outline.centroid
    up = lambda g: affinity.rotate(g, -ang, origin=c)
    o = up(outline)
    x0, y0, x1, y1 = o.bounds
    fig = plt.figure(figsize=(8, 8 * (y1 - y0) / (x1 - x0)))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.fill(*o.exterior.xy, color="#f4ecd8", ec="black", lw=1.2)
    for l in lines:
        ax.plot(*up(l).xy, color="#d33", lw=0.6, ls=(0, (2, 2)))
    for s in shapes:
        ax.fill(*up(s).exterior.xy, color="white", ec="black", lw=0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=200)


if __name__ == "__main__":
    main(*sys.argv[1:])
