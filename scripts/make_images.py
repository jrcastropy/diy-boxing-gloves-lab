"""Draw every picture in images/ from the current pattern files in dxf/14oz/ and dxf/16oz/.

For each size, in images/<size>/:
- items/<piece>.png             each leather piece on its own, left hand, as cut (cutting machine)
- items/<mould>.png             each foam mould on its own, left hand: mould-1 and cuff-mould, and the 14 oz mould-2
- palm-over-chone-with-cuff.png the palm over the joined Chone, Chone thumb and Cuff, left hand
- chone-body-thumb-and-cuff.png the joined Chone, Chone thumb and Cuff without the palm, left hand
- mould-1-palm-over-chone.png   foam Mould 1 between the joined back and the palm, left hand, only moved: the bottom
                                of its thumb crotch is on the palm's upper notch corner
- full-layout.png               the whole left-hand regular-printer sheet
- colours/<hand>-<colour>.png   each cutting-machine mat, both hands
- cardboard/<card>.png          the cardboard patterns: palm, thumb, mould-1 and cuff-mould
and images/14oz-vs-16oz.png, both sizes over each other.

Redraws (overwrites) the images. Run it again after the current DXFs change.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely --with matplotlib python scripts/make_images.py [14oz|16oz]
"""
import math
import sys
from pathlib import Path

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf import bbox
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from shapely.geometry import Polygon

import render_mat
from compare_palm_over_chone import CUR, STRIP, glove14, layers, longest, move, thumb_alone
from leather_cut import PIECE_COLOURS
from print_tiled import PIECES
from thumb_stitched_3d import mm, rot

# degrees each left-hand piece or card is turned from its place on the mat, so it stands upright
TURN = {"14oz": {"palm": 180, "mould-2": 180}, "16oz": {"cuff": 90, "outside-thumb": -1}}
CARD_TURN = {"14oz": {"palm": 180, "thumb": 0, "mould-1": 0, "cuff-mould": 0}, "16oz": {"palm": 0, "thumb": -90, "mould-1": 0, "cuff-mould": 0}}
# foam moulds drawn in items/: name -> file, and its handle where the file holds more than one mould
FOAMS = {"14oz": {"mould-1": ("foam_moulds/left-foam-moulds.dxf", PIECES["Mould 1"][0]),
                  "mould-2": ("foam_moulds/left-foam-moulds.dxf", PIECES["Mould 2"][0]),
                  "cuff-mould": ("foam_moulds/cuff-mould.dxf", None)},
         "16oz": {"mould-1": ("cardboard_patterns/mould-1-cardboard-pattern.dxf", None),
                  "cuff-mould": ("foam_moulds/cuff-mould.dxf", None)}}
STRIP16 = 5.12  # mm, the 16 oz join strip
COLOURS = {"14oz": ("chone-body", "chone-thumb-and-cuff", "palm"), "16oz": ("chone", "palm")}


def canvas(rings, pad, mirror=False):
    """A figure at 0.05 in per mm (long side at most 14 in) around the rings. mirror: drawn left to right swapped,
    lettering not. The joined glove is worked out with its thumb on the left; the left-hand files have it on the right."""
    xs, ys = [x for r in rings for x, _ in r], [y for r in rings for _, y in r]
    w, h = max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad
    k = min(0.05, 14 / max(w, h))
    fig = plt.figure(figsize=(w * k, h * k))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(min(xs) - pad, max(xs) + pad), ylim=(min(ys) - pad, max(ys) + pad))
    if mirror:
        ax.invert_xaxis()
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def closed(p):
    return zip(*(p + p[:1]))


def item(src, out, turn=0, handle=None, colour=None):
    doc = ezdxf.readfile(src)
    (e,) = [doc.entitydb[handle]] if handle else doc.modelspace()
    p = rot(mm(e), math.radians(turn))
    colour = colour or PIECE_COLOURS[e.dxf.layer]
    fig, ax = canvas([p], 14)
    ax.fill(*closed(p), color=colour, alpha=0.15, lw=0)
    ax.plot(*closed(p), color=colour, lw=2)
    x0, y0, x1, y1 = Polygon(p).bounds
    ax.text((x0 + x1) / 2, y0 - 7, f"{x1 - x0:.1f} × {y1 - y0:.1f} mm", ha="center", va="center", fontsize=11, color="#333")
    fig.savefig(out, dpi=120, facecolor="white")


def foams(size):
    for name, (f, handle) in FOAMS[size].items():
        item(Path("dxf") / size / f, Path("images") / size / "items" / f"{name}.png", TURN[size].get(name, 0), handle, colour="#a67c14")


def glove16():
    """The current 16 oz left-hand pieces, joined, from dxf/16oz/ only. Both sides of a join have a
    5 mm strip and the strips lie over each other, so each piece goes two strips past the other's edge.
    0,0 is the palm's lower thumb-notch corner, on the Cuff's top left."""
    def piece(name):
        (e,) = ezdxf.readfile(f"dxf/16oz/left/cutting-machine/items/{name}.dxf").modelspace()
        return rot(mm(e), math.radians(TURN["16oz"].get(name, 0)))
    flip = lambda q: [(-x, y) for x, y in q]  # every left-hand piece has the thumb side on the right
    lap = 2 * STRIP16
    palm = flip(piece("palm"))
    cuff = flip(piece("cuff"))
    cuff = move(cuff, -min(x for x, _ in cuff), -max(y for _, y in cuff))
    # the palm's bottom is level with the Cuff's; its lower notch corner is the leftmost point below the notch,
    # the highest one, as the edge runs straight down from there
    foot = min(y for _, y in palm)
    palm = move(palm, -min(x for x, y in palm if y < foot + 130), min(y for _, y in cuff) - foot)
    corner = max((v for v in palm if v[0] < 0.06 and v[1] < min(y for _, y in palm) + 130), key=lambda v: v[1])
    assert abs(corner[1]) < 2, f"the 16 oz palm's notch corner is {corner[1]:.1f} mm off the join"
    body = flip(piece("chone"))
    low = min(y for _, y in body)
    right = max(x for x, y in body if y < low + 0.1)
    body = move(body, max(x for x, _ in cuff) - right, -lap - low)
    # the Chone's straight thumb-side edge, lower end first
    s = list(Polygon(body).simplify(0.15).exterior.coords)
    mid = sum(x for x, _ in body) / len(body)
    (x0, y0), (x1, y1) = max((sorted(q, key=lambda v: v[1]) for q in zip(s, s[1:])
                              if max(q[0][0], q[1][0]) < mid and max(q[0][1], q[1][1]) < 150), key=lambda q: math.dist(*q))
    d = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    th = flip(piece("outside-thumb"))
    a, b = longest(th)
    for s0, s1 in ((a, b), (b, a)):
        q = rot(move(th, -s0[0], -s0[1]), math.atan2(uy, ux) - math.atan2(s1[1] - s0[1], s1[0] - s0[0]))
        c = Polygon(q).centroid
        if ux * c.y - uy * c.x > 0:  # the piece is on the left of the edge
            thumb = move(q, x0 + uy * lap, y0 - ux * lap)
            k = (-STRIP16 - min(y for _, y in thumb)) / uy  # along the edge, its foot one strip below the join
            thumb = move(thumb, ux * k, uy * k)
    return {"palm": palm, "cuff": cuff, "chone": body, "chone thumb": thumb,
            "thumb": thumb_alone(flip(piece("inside-thumb")))}


def glove(size):
    return glove14({k: v for f in CUR for k, v in layers(f).items()}, STRIP) if size == "14oz" else glove16()


def compare(out):
    """Both sizes over each other, same scale: the joined glove, the palm and the Thumb."""
    def from_corner(g):
        """The joined glove with the palm's bottom right corner at 0,0; the Thumb keeps its long tip there."""
        low = min(y for _, y in g["palm"])
        x, y = max(v for v in g["palm"] if v[1] < low + 0.5)
        return {n: q if n == "thumb" else move(q, -x, -y) for n, q in g.items()}
    a, b = from_corner(glove("14oz")), from_corner(glove("16oz"))
    back = ("chone", "chone thumb", "cuff")
    fig, axs = plt.subplots(1, 3, figsize=(24, 15), gridspec_kw={"width_ratios": [38, 21, 14]}, layout="constrained")
    for ax, names, title in zip(axs, (back + ("palm",), ("palm",), ("thumb",)),
                                ("Palm over Chone with Cuff", "Palm", "Thumb (palm side)")):
        for g, colour in ((a, "#1f5fd0"), (b, "#d9480f")):
            for n in names:
                xs, ys = ([v / 10 for v in q] for q in closed(g[n]))
                ax.fill(xs, ys, color=colour, alpha=0.07, lw=0)
                ax.plot(xs, ys, color=colour, lw=2.2)
        ax.plot(0, 0, "ko", ms=8, zorder=9)
        if len(names) == 1:
            for size, g in (("14 oz", a), ("16 oz", b)):
                x0, y0, x1, y1 = Polygon(g[names[0]]).bounds
                title += f"\n{size}: {x1 - x0:.1f} × {y1 - y0:.1f} mm"
        ax.set_title(title, fontsize=18)
        ax.invert_xaxis()  # the thumb on the right, as on the left-hand files
        ax.xaxis.set_major_formatter(lambda v, _: f"{0 - v:g}")
        ax.set_xlabel("cm")
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
    for label, x, y in (("Chone", -9, 42), ("Chone thumb", -26, 21), ("Palm", -7, 25.5), ("Cuff", -11, 5)):
        axs[0].text(x, y, label, ha="center", va="center", fontsize=16, color="#333", weight="bold")
    key = [plt.Line2D([], [], color=c, lw=3, label=n) for c, n in (("#1f5fd0", "14 oz"), ("#d9480f", "16 oz"))]
    fig.legend(handles=key, loc="outside lower center", ncols=2, fontsize=20, frameon=False)
    fig.suptitle("Current cut lines of both sizes, lined up at the dot (the palm's bottom left corner; the Thumb's long tip). Each panel has its own scale, in cm", fontsize=19)
    fig.savefig(out, dpi=100, facecolor="white")


def back(size, out):
    """The Chone body, Chone thumb and Cuff joined, left hand, without the palm."""
    g = glove(size)
    style = {"chone": ("#333333", "Chone body"), "chone thumb": ("#1f7a80", "Chone thumb"), "cuff": ("#2255cc", "Cuff")}
    items = {"14oz": ("chone-body", "chone-thumb", "chone-cuff"), "16oz": ("chone", "outside-thumb", "cuff")}[size]
    fig, ax = canvas([g[n] for n in style], 14, mirror=True)
    for z, ((n, (colour, label)), f) in enumerate(zip(style.items(), items)):
        ax.fill(*closed(g[n]), color=colour, alpha=0.15, lw=0, zorder=z)
        ax.plot(*closed(g[n]), color=colour, lw=2.5, zorder=z + 5, solid_capstyle="round")
        (e,) = ezdxf.readfile(f"dxf/{size}/left/cutting-machine/items/{f}.dxf").modelspace()
        x0, y0, x1, y1 = Polygon(rot(mm(e), math.radians(TURN[size].get(f, 0)))).bounds  # as in the size chart
        c = Polygon(g[n]).centroid
        x, y = {"chone": (75, 230), "cuff": (c.x, -60)}.get(n, (c.x, c.y))
        ax.text(x, y, f"{label}\n{x1 - x0:.1f} × {y1 - y0:.1f} mm", ha="center", va="center", fontsize=15,
                weight="bold", color=colour, zorder=20)
    fig.savefig(out, dpi=120, facecolor="white")


def overlay(size, out):
    g = glove(size)
    style = {"chone": ("#333333", "Chone"), "chone thumb": ("#1f7a80", "Chone thumb"),
             "cuff": ("#2255cc", "Cuff"), "palm": ("#cc3333", "Palm")}
    fig, ax = canvas([g[n] for n in style], 12, mirror=True)
    for z, (n, (colour, _)) in enumerate(style.items()):
        ax.fill(*closed(g[n]), color=colour, alpha=0.15, lw=0, zorder=z)
        ax.plot(*closed(g[n]), color=colour, lw=2, zorder=z + 5, solid_capstyle="round")
    c = Polygon(g["chone thumb"]).centroid
    for n, (x, y) in {"chone": (80, 300), "chone thumb": (c.x, c.y), "cuff": (130, -60), "palm": (90, 140)}.items():
        ax.text(x, y, style[n][1], ha="center", va="center", fontsize=16, weight="bold", color=style[n][0], zorder=20)
    fig.savefig(out, dpi=120, facecolor="white")


def mould(size, out):
    """Foam Mould 1 on the joined back, under the palm, left hand. The mould is moved, never reshaped, so that the
    bottom of its thumb crotch lies on the palm's upper notch corner (the blue dot)."""
    g = glove(size)
    if size == "14oz":
        e = ezdxf.readfile("dxf/14oz/foam_moulds/left-foam-moulds.dxf").entitydb["320"]
    else:
        (e,) = ezdxf.readfile("dxf/16oz/cardboard_patterns/mould-1-cardboard-pattern.dxf").modelspace()
    m = Polygon([(-x, y) for x, y in mm(e)]).buffer(0)  # worked out with the thumb on the left
    x0, y0, x1, y1 = m.bounds
    fine = lambda p, *b: [v for v in p.exterior.segmentize(0.2).coords if b[0] < v[0] < b[1] and b[2] < v[1] < b[3]]
    # both are upright, now with the thumb on the left: the crotch is the point furthest right between thumb and fingers
    crotch = max(fine(m, x0 + 80, x0 + 180, y0 + 60, y0 + 150), key=lambda v: v[0])
    corner = min(fine(Polygon(g["palm"]).buffer(0), -15, 25, 60, 180), key=lambda v: v[1])
    g["mould"] = move(list(m.exterior.coords)[:-1], corner[0] - crotch[0], corner[1] - crotch[1])
    style = {"chone": ("#333333", "Chone"), "chone thumb": ("#1f7a80", "Chone thumb"), "cuff": ("#2255cc", "Cuff"),
             "mould": ("#e08a00", "Mould 1"), "palm": ("#cc3333", "Palm")}
    fig, ax = canvas([g[n] for n in style], 12, mirror=True)
    for z, (n, (colour, _)) in enumerate(style.items()):
        ax.fill(*closed(g[n]), color=colour, alpha=0.35 if n == "mould" else 0.13, lw=0, zorder=z)
        ax.plot(*closed(g[n]), color=colour, lw=3 if n == "mould" else 2, zorder=z + 6)
    c = Polygon(g["chone thumb"]).centroid
    for n, (x, y) in {"chone": (80, 350), "chone thumb": (c.x - 25, c.y + 40), "cuff": (130, -75), "palm": (90, 100), "mould": (90, 220)}.items():
        ax.text(x, y, style[n][1], ha="center", va="center", fontsize=17, weight="bold", color="#8a5200" if n == "mould" else style[n][0], zorder=20)
    ax.plot(*corner, "o", color="#1400ff", ms=12, zorder=21)
    fig.savefig(out, dpi=120, facecolor="white")


def sheet(src, out):
    doc = ezdxf.readfile(src)
    b = bbox.extents(doc.modelspace())
    k = 24 / max(b.size.x, b.size.y)
    fig = plt.figure(figsize=(b.size.x * k, b.size.y * k))
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
    fig.set_size_inches(b.size.x * k, b.size.y * k)  # the backend resets it
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=120, facecolor="white")


def card(src, out, turn):
    rings = [rot(mm(e), math.radians(turn)) for e in ezdxf.readfile(src).modelspace()]
    rings.sort(key=lambda r: -Polygon(r).buffer(0).area)
    fig, ax = canvas(rings[:1], 8)
    for k, r in enumerate(rings):  # the card first, then its slots and holes
        ax.fill(*closed(r), color="white" if k else "#f4ead8", lw=0, zorder=k)
        ax.plot(*closed(r), color="k", lw=1 if k else 2, zorder=k)
    fig.savefig(out, dpi=120, facecolor="white")


def main(*sizes):
    for size in sizes or ("14oz", "16oz"):
        src, out = Path("dxf") / size, Path("images") / size
        for d in ("items", "colours", "cardboard"):
            (out / d).mkdir(parents=True, exist_ok=True)
        for f in sorted((src / "left/cutting-machine/items").glob("*.dxf")):
            item(f, out / "items" / f"{f.stem}.png", TURN[size].get(f.stem, 0))
        foams(size)
        overlay(size, out / "palm-over-chone-with-cuff.png")
        back(size, out / "chone-body-thumb-and-cuff.png")
        mould(size, out / "mould-1-palm-over-chone.png")
        sheet(src / "left/regular-printer/left-regular-printer.dxf", out / "full-layout.png")
        for hand in ("left", "right"):
            for c in COLOURS[size]:
                png = out / "colours" / f"{hand}-{c}.png"
                png.unlink(missing_ok=True)  # render_mat doesn't overwrite
                render_mat.main(src / hand / "cutting-machine" / f"{hand}-cutting-machine-{c}-colour.dxf", png,
                                f"{size[:2]} oz {hand} hand, {c.replace('-', ' ')} colour")
        for c in CARD_TURN[size]:
            card(src / "cardboard_patterns" / f"{c}-cardboard-pattern.dxf", out / "cardboard" / f"{c}.png", CARD_TURN[size][c])
        plt.close("all")
    compare(Path("images") / "14oz-vs-16oz.png")


if __name__ == "__main__":
    main(*sys.argv[1:])
