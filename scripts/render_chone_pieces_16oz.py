"""The 16 oz Chone body and Outside Thumb (Chone thumb) apart, side by side at one scale.

Right hand (the left is the mirror), each turned as it is in the finished glove. Solid: the
cut line. Dashed: the pattern's inner line. Orange: the 5 mm seam allowance added to the
pattern (the cut piece minus the pattern's own outline), with the stitch line (the pattern's
outline) along it in blue. Red: the cut edges of the body and thumb that are sewn together.

With a second file name, also draws the two joined, stitch line on stitch line (blue on
blue), laid flat, with a close-up of the seam.

Usage: python scripts/render_chone_pieces_16oz.py archives/renders/16oz-chone-body-and-thumb-apart.png [archives/renders/16oz-chone-body-and-thumb-joined.png]
Needs ezdxf, shapely, matplotlib.
"""
import math
import sys

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon

import overlay_palm_16oz as o
from compare_palm_over_chone import CUT16, MM, SHEET16, layers, longest, mm
from compare_thumb_seam_16oz import outer_loop


def joined(out, pieces):
    """pieces: (label, colour, cut line, stitch line, joining cut edge), already in place."""
    fig, axs = plt.subplots(1, 2, figsize=(19, 14), layout="constrained")
    stitch = [q for p in pieces for q in p[3]]
    x0, y1 = min(x for x, _ in stitch), max(y for _, y in stitch)
    x1, y0 = max(x for x, _ in stitch), min(y for _, y in stitch)
    xy = lambda q: ([(x - x1) / 10 for x, _ in q], [(y - y0) / 10 for _, y in q])
    for ax in axs:
        for label, colour, ring, st, cut_edge in pieces:
            ax.fill(*xy(ring), color=colour, alpha=0.22, lw=0)
            ax.plot(*xy(ring + ring[:1]), color=colour, lw=2.2, label=label)
        for k, (_, _, _, st, cut_edge) in enumerate(pieces):
            ax.plot(*xy(cut_edge), color="#d1242f", lw=2.5, label=None if k else "Red: each piece's cut edge, inside the glove")
            ax.plot(*xy(st), color="#1f5fd0", lw=3, label=None if k else "Blue: the stitch lines, on top of each other")
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_xlabel("cm")
    axs[0].set_title("Joined, laid flat", fontsize=18)
    axs[1].set_title("The seam, close up", fontsize=18)
    axs[1].set(xlim=((x0 - x1) / 10 - 2.6, 2.6), ylim=(-1, (y1 - y0) / 10 + 1))
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, fontsize=16, frameon=False)
    fig.suptitle("16 oz, right hand: Chone thumb and Chone body joined blue on blue", fontsize=19)
    fig.savefig(out, dpi=90)


def main(out, out_joined=None):
    cut = layers(CUT16)
    doc = ezdxf.readfile(SHEET16)
    msp, db = doc.modelspace(), doc.entitydb
    p = o.pieces(msp)
    e = msp.add_lwpolyline([(x / MM, y / MM) for x, y in cut["outside-thumb"]], close=True)
    own = msp.add_lwpolyline(outer_loop(msp, o.BOXES["outside thumb"]), close=True)
    body_own = [(x * MM, y * MM) for x, y in outer_loop(msp, o.BOXES["chone"])]
    o.attach_thumb(msp, db, p["outside thumb"] | {e.dxf.handle, own.dxf.handle})
    thumb, body = mm(e), cut["chone"]
    pattern = {"outside thumb": mm(own), "chone": body_own}

    def inner(name, ring):
        """The piece's own lines that are well inside the pattern's outline."""
        edge, found = Polygon(pattern[name]).exterior, []
        for h in p[name]:
            if db[h].dxftype() == "SPLINE":
                q = [(x * MM, y * MM) for x, y in o.poly(db[h])]
                if edge.distance(LineString(q).interpolate(0.5, normalized=True)) > 2:
                    found.append(q)
        return found

    te = longest(thumb)
    ang = math.atan2(te[1][1] - te[0][1], te[1][0] - te[0][0])
    s = list(Polygon(body).simplify(0.1).exterior.coords)
    be = max((sorted(q, key=lambda v: v[1]) for q in zip(s, s[1:]) if math.dist(*q) > 20
              and abs(math.atan2(*(lambda a, b: (b[1] - a[1], b[0] - a[0]))(*sorted(q, key=lambda v: v[1]))) - ang) < 0.02),
             key=lambda q: math.dist(*q))

    stitches = {}
    fig, axs = plt.subplots(1, 2, figsize=(17, 15), layout="constrained")
    boxes = [Polygon(r).bounds for r in (thumb, body)]
    half = max(max(b[2] - b[0], b[3] - b[1]) for b in boxes) / 20 + 2
    for ax, name, ring, b, seam, title in ((axs[0], "outside thumb", thumb, boxes[0], te, "Chone thumb (Outside Thumb)"),
                                           (axs[1], "chone", body, boxes[1], be, "Chone body")):
        place = lambda q: ([(x - b[0]) / 10 for x, _ in q], [(y - b[1]) / 10 for _, y in q])
        ax.fill(*place(ring), color="#1b8a4b", alpha=0.10, lw=0)
        ax.plot(*place(ring + ring[:1]), color="#1b8a4b", lw=2.2, label="Cut line")
        for k, q in enumerate(inner(name, ring)):
            ax.plot(*place(q), color="#444", lw=1.3, ls=(0, (5, 3)), label="Pattern's inner line" if k == 0 else None)
        cut_g, own_g = Polygon(ring).buffer(0), Polygon(pattern[name]).buffer(0)
        # opening by 1 mm drops the slivers where the two outlines run together
        added = cut_g.difference(own_g).buffer(-1).buffer(1.01, join_style=2).intersection(cut_g).difference(own_g)
        for k, g in enumerate(getattr(added, "geoms", [added])):
            ax.fill(*place(list(g.exterior.coords)), color="#ff9f1c", alpha=0.75, lw=0,
                    label="Seam allowance added (5 mm)" if k == 0 else None)
            line = own_g.exterior.intersection(g.buffer(0.05))
            for j, q in enumerate(getattr(line, "geoms", [line])):
                if g.bounds[3] - g.bounds[1] > 50 and q.length > 50:  # the thumb seam, not the Cuff's
                    stitches[name] = list(q.coords)
                ax.plot(*place(list(q.coords)), color="#1f5fd0", lw=3, label="Inner line of the seam allowance (stitch line)" if k == j == 0 else None)
            print(f"  {name}: added strip {g.bounds[2] - g.bounds[0]:.1f} x {g.bounds[3] - g.bounds[1]:.1f} mm, {g.area:.0f} mm2")
        L = math.dist(*seam)
        ax.plot(*place(seam), color="#d1242f", lw=3, label="Outer line of the seam allowance (cut edge)")
        w, h = b[2] - b[0], b[3] - b[1]
        ax.set_title(f"{title}\n{w:.0f} × {h:.0f} mm, joining edge {L:.1f} mm", fontsize=18)
        ax.set(xlim=(w / 20 - half * 0.68, w / 20 + half * 0.68), ylim=(-1.5, 2 * half - 2.5), xlabel="cm")
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        print(f"{title}: {w:.1f} x {h:.1f} mm, joining edge {L:.1f} mm")
    fig.legend(*axs[1].get_legend_handles_labels(), loc="outside lower center", ncols=3, fontsize=16, frameon=False)
    fig.suptitle("16 oz, right hand, as cut, same scale", fontsize=19)
    fig.savefig(out, dpi=90)
    if out_joined:
        a, b = stitches["outside thumb"], stitches["chone"]
        print(f"blue lines: at most {LineString(b).hausdorff_distance(LineString(a)):.1f} mm apart, "
              f"{LineString(a).length:.1f} and {LineString(b).length:.1f} mm long")
        joined(out_joined, [("Chone body", "#555555", body, b, be), ("Chone thumb", "#1f7a80", thumb, a, te)])


if __name__ == "__main__":
    main(*sys.argv[1:])
