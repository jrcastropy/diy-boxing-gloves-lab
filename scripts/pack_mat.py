"""Pack a cutting mat's pieces as short as possible, with small gaps.

Takes a laid-out mat DXF (one piece per layer, holes on the piece's layer) and
packs its pieces again: EDGE mm from the mat's edges, GAP mm between pieces.
The mat size is only the limit: the design is made as short (top to bottom, as
Silhouette Studio shows the mat) as the pieces allow, so less of the mat and the
leather is used. Pieces turn only in 90-degree steps (they keep their direction
on the hide) and are never mirrored (they keep their hand).

Search: every placing order and every 90-degree turn of each piece. Each piece
goes as high, then as far left, as it fits, found on a 1 mm grid with the
shapes made a little bigger so the grid can't hide a clash. The shortest result
is then tightened with the exact shapes: each piece is pushed up, then left, in
0.05 mm steps while it keeps GAP from every piece and EDGE from the mat's edges.
Last, the exact gaps and edge distances are checked.

The design is written as Silhouette Studio wants it: top-left of the mat at
(0, 0), y running negative, so with Import "As is" it opens on the mat.

Usage:
  python scripts/pack_mat.py "dxf/<mat>.dxf" "dxf/<new>.dxf" archives/renders/<new>.png <mat w in> <mat h in> [edge mm=2] [gap mm=3]
  python scripts/pack_mat.py draw "dxf/<mat>.dxf" archives/renders/<new>.png <mat w in> <mat h in> [edge mm=2] [gap mm=3]
    (draws an existing mat file, e.g. one mirrored with mirror_hand.py mat)
Refuses to overwrite.
"""
import itertools
import math
import sys
from pathlib import Path

import ezdxf
import numpy as np
from ezdxf.math import Matrix44
from scipy.signal import fftconvolve
from shapely import affinity
from shapely.geometry import Polygon
from shapely.prepared import prep

from leather_cut import MM, PIECE_COLOURS, is_hole
from render_pieces import poly

RES = 1 * MM  # search grid
FINE = 0.05 * MM  # tightening step


def outline_of(e):
    ring = [(x, y) for x, y, *_ in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)
    return Polygon(ring).buffer(0)


def raster(shape, grow):
    """Cells (RES square, origin at the shape's top-left) the grown shape covers."""
    from matplotlib.path import Path as MPath

    g = shape.buffer(grow)
    x0, y0, x1, y1 = g.bounds
    nx, ny = int(math.ceil((x1 - x0) / RES)) + 1, int(math.ceil((y1 - y0) / RES)) + 1
    xs = x0 + (np.arange(nx) + 0.5) * RES
    ys = y1 - (np.arange(ny) + 0.5) * RES  # row 0 at the top
    X, Y = np.meshgrid(xs, ys)
    pts = np.c_[X.ravel(), Y.ravel()]
    m = np.zeros(len(pts), bool)
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    for p in polys:
        m |= MPath(np.asarray(p.exterior.coords)).contains_points(pts)
    return m.reshape(ny, nx), (x0, y1)


def pack(src, dst, png, mat_w, mat_h, edge_mm="2", gap_mm="3"):
    for f in (dst, png):
        if Path(f).exists():
            sys.exit(f"{f} exists, not overwriting")
    mat_w, mat_h = float(mat_w), float(mat_h)
    edge, gap = float(edge_mm) * MM, float(gap_mm) * MM
    area_w, area_h = mat_w - 2 * edge, mat_h - 2 * edge
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    shapes = {e.dxf.layer: outline_of(e) for e in msp if not is_hole(e)}
    names = sorted(shapes)
    # Area grid: cols across, rows down from the area's top.
    cols, rows = int(area_w / RES), int(area_h / RES)
    slack = RES * 0.75  # a grid cell's half-diagonal, so a clear grid means clear shapes
    rot_shape, rot_mask = {}, {}
    for n in names:
        for r in (0, 90, 180, 270):
            s = affinity.rotate(shapes[n], r, origin=(0, 0))
            rot_shape[n, r] = s
            rot_mask[n, r] = raster(s, slack)  # the piece itself
            rot_mask[n, r, "keepout"] = raster(s, gap + slack)  # where no other piece may go

    def place_all(order, rots):
        taken = np.zeros((rows, cols), np.float32)
        placed, bottom = [], 0
        for n, r in zip(order, rots):
            mask, _ = rot_mask[n, r]
            h, w = mask.shape
            if h > rows or w > cols:
                return None
            clash = fftconvolve(taken, mask[::-1, ::-1].astype(np.float32), mode="valid")
            free = np.argwhere(clash < 0.5)
            if not len(free):
                return None
            i, j = free[0]  # highest row, then leftmost
            placed.append((n, r, i, j))
            bottom = max(bottom, i + h)
            if best[0] is not None and bottom >= best[0]:
                return None  # already no shorter than the best
            keep, (kx0, ky1) = rot_mask[n, r, "keepout"]
            _, (px0, py1) = rot_mask[n, r]
            # keepout's top-left sits (gap) up-left of the piece mask's top-left
            oi, oj = i - int(round((ky1 - py1) / RES)), j - int(round((px0 - kx0) / RES))
            kh, kw = keep.shape
            ti0, tj0 = max(oi, 0), max(oj, 0)
            ti1, tj1 = min(oi + kh, rows), min(oj + kw, cols)
            taken[ti0:ti1, tj0:tj1] = np.maximum(
                taken[ti0:ti1, tj0:tj1], keep[ti0 - oi:ti1 - oi, tj0 - oj:tj1 - oj])
        return bottom, placed

    best = [None, None]
    for order in itertools.permutations(names):
        for rots in itertools.product((0, 90, 180, 270), repeat=len(names)):
            res = place_all(order, rots)
            if res and (best[0] is None or res[0] < best[0]):
                best = list(res)
    if best[0] is None:
        sys.exit(f"pieces don't fit on a {mat_w:g}x{mat_h:g} mat")

    # Grid position -> exact shape in Studio coordinates (area top-left at (edge, -edge)).
    final = {}
    for n, r, i, j in best[1]:
        _, (px0, py1) = rot_mask[n, r]
        dx = edge + j * RES - px0
        dy = -edge - i * RES - py1
        final[n] = [r, dx, dy]
    cur = lambda n: affinity.translate(rot_shape[n, final[n][0]], final[n][1], final[n][2])
    area = Polygon([(edge, -edge), (mat_w - edge, -edge), (mat_w - edge, -mat_h + edge), (edge, -mat_h + edge)])
    prep_area = prep(area)

    def ok(n, s):
        return prep_area.contains(s) and all(s.distance(cur(o)) >= gap for o in final if o != n)

    order = [p[0] for p in best[1]]
    for _ in range(3):
        for n in order:
            for ddx, ddy in ((0, FINE), (-FINE, 0)):
                while ok(n, affinity.translate(cur(n), ddx, ddy)):
                    final[n][1] += ddx
                    final[n][2] += ddy

    # Exact checks.
    gaps = {(a, b): cur(a).distance(cur(b)) for a, b in itertools.combinations(order, 2)}
    edges = {n: min(cur(n).bounds[0], mat_w - cur(n).bounds[2], -cur(n).bounds[3], mat_h + cur(n).bounds[1])
             for n in order}
    assert all(g >= gap - 1e-9 for g in gaps.values()), gaps
    assert all(v >= edge - 1e-9 for v in edges.values()), edges
    xs = [b for n in order for b in (cur(n).bounds[0], cur(n).bounds[2])]
    ys = [b for n in order for b in (cur(n).bounds[1], cur(n).bounds[3])]
    used_w, used_h = max(xs) + edge, -min(ys) + edge  # mat used, edge margin included

    for e in msp:
        r, dx, dy = final[e.dxf.layer]
        e.transform(Matrix44.chain(Matrix44.z_rotate(math.radians(r)), Matrix44.translate(dx, dy, 0)))
    doc.saveas(dst)

    for n in order:
        b = cur(n).bounds
        print(f"{n}: turned {final[n][0]} deg, x {b[0]:.3f}..{b[2]:.3f} y {b[1]:.3f}..{b[3]:.3f}")
    print("closest gap: " + ", ".join(f"{a}/{b} {g / MM:.2f} mm" for (a, b), g in sorted(gaps.items(), key=lambda kv: kv[1])[:3]))
    print(f"closest edge: {min(edges.values()) / MM:.2f} mm")
    print(f'mat used (with the {edge_mm} mm edge): {used_w:.3f}" wide x {used_h:.3f}" long '
          f'of {mat_w:g}" x {mat_h:g}" ({used_w * 25.4:.0f} x {used_h * 25.4:.0f} mm)')
    draw(msp, png, mat_w, mat_h, edge, gap, used_w, used_h, final, Path(dst).name)


def draw(msp, png, mat_w, mat_h, edge, gap, used_w, used_h, final, title):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8 * mat_w / 14, 8.6 * mat_h / 15))
    ax.add_patch(plt.Rectangle((0, 0), mat_w, mat_h, fill=False, lw=2, color="k"))
    ax.add_patch(plt.Rectangle((edge, edge), mat_w - 2 * edge, mat_h - 2 * edge, fill=False, lw=0.8, ls="--", color="r"))
    ax.add_patch(plt.Rectangle((0, 0), used_w, used_h, fill=True, color="#2a7", alpha=0.06))
    ax.axhline(used_h, color="#2a7", lw=1.2, ls="-.")
    ax.text(mat_w - 0.1, used_h + 0.1, f'used: {used_h:.2f}" long ({used_h * 25.4:.0f} mm)',
            ha="right", va="top", color="#2a7", fontsize=10)
    for e in msp:
        c = PIECE_COLOURS.get(e.dxf.layer, "k")
        ring = [(x, y) for x, y, *_ in e.get_points()] if e.dxftype() == "LWPOLYLINE" else poly(e)
        ring = [(x, -y) for x, y in ring]  # Studio view: y measured down from the mat's top
        ring = ring + ring[:1]
        ax.plot([x for x, _ in ring], [y for _, y in ring], color=c, lw=0.8 if is_hole(e) else 1.2)
        if not is_hole(e):
            g = Polygon(ring)
            ax.fill(*g.exterior.xy, color=c, alpha=0.15)
            b, pt = g.bounds, g.representative_point()
            rot = final[e.dxf.layer][0] if final else 0
            ax.text(pt.x, pt.y, f'{e.dxf.layer}\n{b[2] - b[0]:.2f}" x {b[3] - b[1]:.2f}"'
                    + (f"\nturned {rot:g}°" if rot else ""), ha="center", va="center", fontsize=9, color=c)
    ax.set_xlim(-0.5, mat_w + 0.5)
    ax.set_ylim(mat_h + 0.5, -0.5)
    ax.xaxis.tick_top()
    ax.set_aspect("equal")
    ax.set_xticks(range(0, int(mat_w) + 1))
    ax.set_yticks(range(0, int(mat_h) + 1))
    ax.grid(alpha=0.3)
    ax.set_title(f"{title}\n"
                 f'{mat_w:g}" x {mat_h:g}" mat as in Silhouette Studio (inches from top-left); '
                 f"{gap / MM:g} mm between pieces, {edge / MM:g} mm from the edges (red dashes)", pad=20, fontsize=9)
    fig.savefig(png, dpi=90, bbox_inches="tight")
    plt.close(fig)


def draw_file(src, png, mat_w, mat_h, edge_mm="2", gap_mm="3"):
    """Draw an existing mat DXF (e.g. a mirrored one) the same way."""
    if Path(png).exists():
        sys.exit(f"{png} exists, not overwriting")
    from ezdxf import bbox

    mat_w, mat_h = float(mat_w), float(mat_h)
    edge = float(edge_mm) * MM
    msp = ezdxf.readfile(src).modelspace()
    b = bbox.extents(msp)
    draw(msp, png, mat_w, mat_h, edge, float(gap_mm) * MM, b.extmax.x + edge, -b.extmin.y + edge, None, Path(src).name)


if __name__ == "__main__":
    if sys.argv[1] == "draw":
        draw_file(*sys.argv[2:])
    else:
        pack(*sys.argv[1:])
