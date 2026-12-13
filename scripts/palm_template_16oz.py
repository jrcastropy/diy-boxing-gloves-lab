"""Cardboard marking template for the 16 oz Palm, cut on the Silhouette: the same rules
as the 14 oz one (scripts/palm_template.py), on the 16 oz pattern's lines.

  * Outline: the Palm's outer cut line, exactly as in the 16 oz leather cut
    (scripts/leather_cut_16oz.py: the traced outer loop, simplified 0.001").
  * Slots, SLOT_W wide, about SLOT_L long, BRIDGE of cardboard between them, along every
    marking line inside the Palm except the inner seam line. The 16 oz palm draws them as
    solid lines (the 14 oz as dashes):
      - the two double lines across the top (65 / 6A and 5B / 5C, 3.8 mm apart),
      - the U round the lace slot, both rows (outer 69 + 68, inner 6B, 4.2 mm apart),
      - the curved line from the thumb crotch to the right side (5F).
    In each close pair the second line's bridges sit beside the middle of the first
    line's slots (staggered), so the card between them stays in one piece. Every line
    stops with 3 mm of cardboard before the outer edge.
  * Holes: the 18 lace holes, at their own size.
  * No lettering (it shows which face is up); one card for both hands, turned over.
  * Placed for Silhouette Studio: top-left 10 mm in from the mat's top-left (y negative).

Usage: python scripts/palm_template_16oz.py PATTERN.dxf OUT.dxf OUT.png [slot width mm] [slot length mm]
Refuses to overwrite.
"""
import sys
from pathlib import Path

import ezdxf
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import linemerge, unary_union

import overlay_palm_16oz as o
import palm_template as pt
from compare_thumb_seam_16oz import outer_loop

MM = 1 / 25.4
PAIRS = [("65", "6A"), ("5B", "5C"), ("69+68", "6B")]  # (first, staggered against it)
SINGLE = ["5F"]


def main(src, out_dxf, out_png, width_mm=None, length_mm=None):
    if width_mm:
        pt.SLOT_W = float(width_mm) * MM
    if length_mm:
        pt.SLOT_L = float(length_mm) * MM
    end_margin = 3 * MM + pt.SLOT_W / 2
    for p in (out_dxf, out_png):
        if Path(p).exists():
            sys.exit(f"{p} exists, not overwriting")
    doc = ezdxf.readfile(src)
    msp, db = doc.modelspace(), doc.entitydb
    outline = Polygon(outer_loop(msp, o.BOXES["palm"]))
    outline = (outline if outline.is_valid else outline.buffer(0)).simplify(0.001)
    inset = outline.buffer(-end_margin)

    def line(spec):
        g = linemerge([LineString([(q.x, q.y) for q in db[h].flattening(0.002)]) for h in spec.split("+")])
        g = g.intersection(inset)
        assert g.geom_type == "LineString", (spec, g.geom_type)
        return g

    cuts, lines = [], []
    for a, b in PAIRS:
        la, lb = line(a), line(b)
        sa = pt.even_slots(la)
        sb = pt.staggered_slots(lb, la, sa)
        cuts += [pt.slot(la, *s) for s in sa] + [pt.slot(lb, *s) for s in sb]
        lines += [la, lb]
        ua = unary_union([pt.slot(la, *s) for s in sa])
        ub = unary_union([pt.slot(lb, *s) for s in sb])
        print(f"  {a} / {b}: {la.distance(lb) / MM:.1f} mm apart, {len(sa)} + {len(sb)} slots, "
              f"narrowest card between them {ua.distance(ub) / MM:.1f} mm")
    for a in SINGLE:
        la = line(a)
        sa = pt.even_slots(la)
        cuts += [pt.slot(la, *s) for s in sa]
        lines.append(la)
        print(f"  {a}: {len(sa)} slots")
    holes = [e for e in o.pieces(msp)["palm"] if db[e].dxftype() == "CIRCLE"]
    # Centre from the drawn points: the mirrored circles keep their centre in a flipped
    # coordinate system (extrusion 0,0,-1), so dxf.center alone is in the wrong place.
    for h in holes:
        c = np.array([(q.x, q.y) for q in db[h].flattening(0.001)])
        cuts.append(Point(c.mean(0)).buffer(db[h].dxf.radius, quad_segs=16))

    shapes = unary_union(cuts)
    shapes = list(shapes.geoms) if isinstance(shapes, MultiPolygon) else [shapes]
    assert all(not s.interiors for s in shapes), "a cut would drop out an island"
    near = [s for s in shapes if s.distance(outline.exterior) < 2 * MM]
    for s in near:
        print(f"  note: a cut {s.distance(outline.exterior) / MM:.1f} mm from the edge at "
              f"({s.centroid.x:.2f}, {s.centroid.y:.2f}), {s.length * 25.4:.0f} mm round")
    lens = [s.length for s in shapes]

    # Studio top: top-left 10 mm in from the mat's top-left.
    x0, _, _, y1 = outline.bounds
    move = lambda g: affinity.translate(g, 10 * MM - x0, -10 * MM - y1)
    new = ezdxf.new("R2018", setup=False)
    new.header["$INSUNITS"] = 1
    nm = new.modelspace()
    new.layers.add("palm")
    new.layers.add("template-marks")
    nm.add_lwpolyline(list(move(outline).exterior.coords)[:-1], close=True, dxfattribs={"layer": "palm"})
    for s in shapes:
        nm.add_lwpolyline(list(move(s).exterior.coords)[:-1], close=True, dxfattribs={"layer": "template-marks"})
    new.saveas(out_dxf)
    b = outline.bounds
    print(f"{out_dxf}\n  palm {b[2] - b[0]:.3f} x {b[3] - b[1]:.3f} in; {len(holes)} holes; "
          f"{len(shapes)} cut shapes; slot to edge at least "
          f"{min(s.distance(outline.exterior) for s in shapes) / MM:.1f} mm")
    pt.draw(move(outline), [move(s) for s in shapes], [move(l) for l in lines], out_png, 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
