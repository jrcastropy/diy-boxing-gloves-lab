"""Overlay picture: the palm over the Chone, 14 oz before the upscale / current 14 oz / current 16 oz.

"Before the upscale" is the 14 oz cutting-machine files as they were until 2026-12-19, read
from git (OLD_COMMIT).

Cut (outer) lines only, true size, left as cut. Every version has the palm's lower
thumb-notch corner at 0,0, on the end of the Chone and Cuff join.

- 14 oz (from the left-hand mats): the cut edges of the Cuff's top and of the Chone thumb's
  straight side sit on the Chone body's inner line, one strip in from its cut edge (5 mm
  before the upscale, 5.15 mm now).
- 16 oz (from the leather-cut file the mats were laid out from): placed as in
  overlay_palm_16oz.py --thumb --cut. Its pieces are checked against the current mats.
- The Thumb is drawn on its own: long tip at 0,0, the other seam tip straight above.

Usage: python scripts/compare_palm_over_chone.py OUT.png [OLD_VS_16.png]
       OLD_VS_16.png: only the 14 oz before the upscale against the current 16 oz, larger
Needs ezdxf, shapely, matplotlib.
"""
import io
import math
import subprocess
import sys

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.math import Matrix44
from shapely import affinity
from shapely.geometry import Polygon

import overlay_palm_16oz as o
from compare_thumb_seam import sharp_corners
from remove_notches_16oz import close_notches
from thumb_seam_3d import arc
from thumb_stitched_3d import MM, mm, notch, notch_on_right, rot

NOW = "dxf/14oz/left/cutting-machine/left-cutting-machine-"
CUR = [NOW + c + "-colour.dxf" for c in ("chone-body", "chone-thumb-and-cuff", "palm")]
OLD_COMMIT = "84718e2~1"
OLD = [NOW + c + "-colour.dxf" for c in ("chone", "palm")]
SHEET16 = "archives/dxf/Laces Boxing 16OZ - chone and cuff widened 0.72in on the right.dxf"
CUT16 = "archives/dxf/Laces Boxing 16OZ - leather cut - outer line only, 5mm join strips, cuff trimmed to palm.dxf"
MATS16 = ["dxf/16oz/left/cutting-machine/left-cutting-machine-%s-colour.dxf" % c for c in ("chone-body", "chone-thumb-and-cuff", "palm")]
SIZE16 = 1.024156  # brings the archived 16 oz sheet and leather cut to the current size
STRIP_OLD, STRIP = 5, 5.15  # mm, the 14 oz join strip before the upscale and now


def layers(f):
    return {e.dxf.layer: mm(e) for e in ezdxf.readfile(f).modelspace()}


def old_layers(f):
    txt = subprocess.run(["git", "show", f"{OLD_COMMIT}:{f}"], capture_output=True, check=True).stdout.decode()
    return {e.dxf.layer: mm(e) for e in ezdxf.read(io.StringIO(txt.replace("\r\n", "\n"))).modelspace()}


def turned_like(p, ref, name):
    """p turned by 0/90/180/270 degrees to lie the way ref does (the same shape at another size)."""
    def unit(q):
        g = Polygon(q).buffer(0)
        g = affinity.translate(g, -g.centroid.x, -g.centroid.y)
        return affinity.scale(g, 1 / math.sqrt(g.area), 1 / math.sqrt(g.area), origin=(0, 0))
    r = unit(ref)
    off, k = min((unit(rot(p, k * math.pi / 2)).symmetric_difference(r).area, k) for k in range(4))
    size = math.sqrt(Polygon(ref).buffer(0).area / Polygon(p).buffer(0).area)
    print(f"  {name}: turned {k * 90}, shapes differ by {off:.2%} of the area, now {size:.1%} of the old size")
    return rot(p, k * math.pi / 2)


def move(p, dx, dy):
    return [(x + dx, y + dy) for x, y in p]


def longest(p):
    """The longest straight side, as its two ends (lower first)."""
    p = list(Polygon(p).simplify(0.15).exterior.coords)
    return sorted(max(zip(p, p[1:]), key=lambda s: math.dist(*s)), key=lambda v: v[1])


def seam_edge(p):
    """The Thumb's seam edge, from the short tip (beside the bend) to the long one."""
    tips = []
    for i in sharp_corners([(x / MM, y / MM) for x, y in p], thr=30):
        if all(math.dist(p[i], p[t]) > 4 for t in tips):
            tips.append(i)
    assert len(tips) == 2, [p[i] for i in tips]
    e = arc(p, *tips)
    (ax, ay), (bx, by) = e[0], e[-1]
    deep = max(e, key=lambda v: abs((bx - ax) * (v[1] - ay) - (by - ay) * (v[0] - ax)))
    return e if math.dist(e[0], deep) < math.dist(e[-1], deep) else e[::-1]


def thumb_alone(p):
    e = seam_edge(p)
    short, tip = e[0], e[-1]
    a = math.pi / 2 - math.atan2(short[1] - tip[1], short[0] - tip[0])
    return rot(move(p, -tip[0], -tip[1]), a)


def glove14(c, strip):
    """c: the left-hand pieces, lying as on the current mats."""
    if not notch_on_right(c["front-palm"]):  # on the left-hand files the notch is on the Chone's thumb side
        c = {**c, **{n: [(-x, y) for x, y in c[n]] for n in ("front-palm", "thumb")}}
    body, palm = c["chone-body"], c["front-palm"]
    palm = rot(palm, math.pi)
    n = notch(palm)
    cx, cy = min((n[0], n[-1]), key=lambda v: v[1])
    out = {"palm": move(palm, -cx, -cy)}
    # the back faces the other way from the palm: mirror it to lay it under
    flip = lambda q: [(-x, y) for x, y in q]
    cuff = flip(c["chone-cuff"])
    top = max(y for _, y in cuff)
    out["cuff"] = move(cuff, -min(x for x, y in cuff if y > top - 0.01), -top)
    body = flip(body)
    # body: the thumb-side straight edge, moved one strip in, meets the join line at 0,0
    bottom = min(y for _, y in body)
    s = [v for v in Polygon(body).simplify(0.15).exterior.coords]
    mid = (min(x for x, _ in body) + max(x for x, _ in body)) / 2
    edge = max((sorted(q, key=lambda v: v[1]) for q in zip(s, s[1:])
                if max(q[0][0], q[1][0]) < mid and max(q[0][1], q[1][1]) < bottom + 180),
               key=lambda q: math.dist(*q))
    (x0, y0), (x1, y1) = edge
    L = math.dist(*edge)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    ix, iy = x0 + uy * strip, y0 - ux * strip  # a point on the inner line
    jy = bottom + strip
    out["chone"] = move(body, -(ix + (jy - iy) * ux / uy), -jy)
    # Chone thumb: its straight side along that inner line, piece on the left of it
    th = flip(c["chone-thumb"])
    a, b = longest(th)
    for s0, s1 in ((a, b), (b, a)):
        q = rot(move(th, -s0[0], -s0[1]), math.atan2(uy, ux) - math.atan2(s1[1] - s0[1], s1[0] - s0[0]))
        m = Polygon(q).centroid
        if ux * m.y - uy * m.x > 0:
            out["chone thumb"] = q
    print(f"  body thumb-side edge {L:.1f} mm, Chone thumb straight side {math.dist(a, b):.1f} mm")
    out["thumb"] = thumb_alone(c["thumb"])
    return out


def glove16(size=SIZE16):
    """The current 16 oz pieces; size=1 gives them as they were before everything was scaled up."""
    cut = {k: close_notches(v)[0] for k, v in layers(CUT16).items()}  # the mats have none since 2026-12-21
    mats = {k: v for f in MATS16 for k, v in layers(f).items()}
    for k, v in list(cut.items()):  # the mats' pieces are these, only moved, turned or mirrored
        if k == "inside-thumb":  # bigger on the mats since 2026-12-21
            continue
        if k == "thumb-panel":  # not cut any more
            continue
        if k == "palm":  # its sides were changed on the mats on 2026-12-25: use the mats' one, lying as on the cut
            q = mats[k] if notch_on_right(v) else [(-x, y) for x, y in mats[k]]
            m0, c0 = Polygon(q).bounds, Polygon(v).bounds
            q = [((x - m0[0]) / SIZE16 + c0[0], (y - m0[1]) / SIZE16 + c0[1]) for x, y in q]
            off = Polygon(q).buffer(0).symmetric_difference(Polygon(v).buffer(0)).area
            assert off < 600, off  # mm2; the two sides only
            cut[k] = q
            continue
        a, b = Polygon([(x * SIZE16, y * SIZE16) for x, y in v]), Polygon(mats[k])
        assert abs(a.area - b.area) < 0.5 and abs(a.length - b.length) < 0.5, (k, a.area, b.area)
    doc = ezdxf.readfile(SHEET16)
    msp, db = doc.modelspace(), doc.entitydb
    p = o.pieces(msp)
    ox0, ox1, oy = o.span(db[o.CHONE_OUTER_BOTTOM])
    _, _, cy = o.span(db[o.CHONE_INNER_BOTTOM])
    ux0, ux1, uy = o.span(db[o.CUFF_OUTER_TOP])
    dx, dy = (ox0 + ox1) / 2 - (ux0 + ux1) / 2, oy - uy
    tx, ty = ux0 + dx, cy
    e = msp.add_lwpolyline([(x / MM, y / MM) for x, y in cut["outside-thumb"]], close=True)
    o.attach_thumb(msp, db, p["outside thumb"] | {e.dxf.handle})
    (px, py), _ = o.notch_corner(db[o.PALM_NOTCH_SIDE])
    grow = lambda g, f: {k: [(x * f, y * f) for x, y in v] for k, v in g.items()}
    return {**grow({"palm": move(cut["palm"], -px * MM, -py * MM),
            "cuff": move(cut["cuff"], (dx - tx) * MM, (dy - ty) * MM),
            "chone": move(cut["chone"], -tx * MM, -ty * MM),
            "chone thumb": move(mm(e), -tx * MM, -ty * MM)}, size),
            **grow({"thumb": thumb_alone(mats["inside-thumb"])}, size / SIZE16)}


def report(name, g):
    print(name)
    for k, v in g.items():
        x0, y0, x1, y1 = Polygon(v).bounds
        print(f"  {k:12s} {(x1 - x0):6.1f} x {(y1 - y0):6.1f} mm   x {x0:.1f}..{x1:.1f}  y {y0:.1f}..{y1:.1f}")
    print(f"  Thumb seam edge {sum(math.dist(a, b) for a, b in zip(seam_edge(g['thumb']), seam_edge(g['thumb'])[1:])):.1f} mm")


def draw(ax, g, colour, names, dashed=False, z=2):
    for n in names:
        p = g[n] + g[n][:1]
        xs, ys = [x / 10 for x, _ in p], [y / 10 for _, y in p]
        if n == "palm":
            ax.fill(xs, ys, color=colour, alpha=0.13, lw=0, zorder=1)
        ax.plot(xs, ys, color=colour, lw=2.4 if dashed else 1.8, ls=(0, (4, 2.5)) if dashed else "-", zorder=z)


def main(out, out_pair=None):
    now = {k: v for f in CUR for k, v in layers(f).items()}
    old = {k: v for f in OLD for k, v in old_layers(f).items()}
    print("14 oz pieces, before the upscale and now")
    names = ("chone-body", "chone-thumb", "chone-cuff", "front-palm", "thumb")
    for n in ("front-palm", "thumb"):  # those old files had the other hand's palm and Thumb
        old[n] = [(-x, y) for x, y in old[n]]
    prev = glove14({n: turned_like(old[n], now[n], n) for n in names}, STRIP_OLD)
    cur, g16 = glove14(now, STRIP), glove16()
    for n, g in (("14 oz BEFORE THE UPSCALE", prev), ("CURRENT 14 oz", cur), ("CURRENT 16 oz", g16)):
        report(n, g)
    P, C, S = "#e07b00", "#1f5fd0", "#1b8a4b"
    back = ("chone", "chone thumb", "cuff", "palm")
    fig, axs = plt.subplots(1, 4, figsize=(29, 13), gridspec_kw={"width_ratios": [1, 1, 1, 0.62]}, layout="constrained")
    draw(axs[0], cur, C, back)
    draw(axs[0], prev, P, back, True, 3)
    draw(axs[1], cur, C, back)
    draw(axs[1], g16, S, back)
    draw(axs[2], g16, S, back)
    draw(axs[2], prev, P, back, True, 3)
    draw(axs[3], cur, C, ["thumb"])
    draw(axs[3], prev, P, ["thumb"], True, 3)
    draw(axs[3], g16, S, ["thumb"])
    every = [q for g in (prev, cur, g16) for n in back for q in g[n]]
    lim = lambda v: (min(v) / 10 - 1.5, max(v) / 10 + 1.5)
    for ax in axs[:3]:
        ax.set(xlim=lim([x for x, _ in every]), ylim=lim([y for _, y in every]))
        for n, label in (("chone", "Chone"), ("chone thumb", "Chone thumb"), ("palm", "Palm"), ("cuff", "Cuff")):
            c = Polygon(cur[n]).centroid
            x, y = {"chone": (c.x, 330), "palm": (c.x, 140), "cuff": (50, -70)}.get(n, (c.x, c.y))
            ax.text(x / 10, y / 10, label, ha="center", va="center", fontsize=14, color="#333", weight="bold")
    for ax, t in zip(axs, ("14 oz before the upscale and current 14 oz", "Current 14 oz and current 16 oz",
                           "14 oz before the upscale and current 16 oz",
                           "Thumb (palm side), all three")):
        ax.set_title(t, fontsize=17)
        ax.plot(0, 0, "ko", ms=8, zorder=5)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_xlabel("cm")
    key = [plt.Line2D([], [], color=P, lw=2.4, ls=(0, (4, 2.5)), label="14 oz before the upscale"),
           plt.Line2D([], [], color=C, lw=2, label="Current 14 oz"),
           plt.Line2D([], [], color=S, lw=2, label="Current 16 oz")]
    fig.legend(handles=key, loc="outside lower center", ncols=3, fontsize=16, frameon=False)
    fig.suptitle("Palm over Chone, cut lines, true size. Dot = palm's lower notch corner, on the end of the Chone and Cuff join",
                 fontsize=18)
    fig.savefig(out, dpi=100)
    if not out_pair:
        return
    fig, axs = plt.subplots(1, 2, figsize=(19, 15), gridspec_kw={"width_ratios": [1, 0.55]}, layout="constrained")
    for ax, names, t in ((axs[0], back, "Palm over Chone"), (axs[1], ["thumb"], "Thumb (palm side)")):
        draw(ax, g16, S, names)
        draw(ax, prev, P, names, True, 3)
        ax.plot(0, 0, "ko", ms=8, zorder=5)
        ax.set_title(t, fontsize=17)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_xlabel("cm")
    for label, x, y in (("Chone", 7, 30), ("Chone thumb", -10, 9.7), ("Palm", 9, 14), ("Cuff", 5, -7)):
        axs[0].text(x, y, label, ha="center", va="center", fontsize=15, color="#333", weight="bold")
    fig.legend(handles=[key[0], key[2]], loc="outside lower center", ncols=2, fontsize=16, frameon=False)
    fig.suptitle("14 oz before the upscale and current 16 oz, cut lines, true size. Dot = palm's lower notch corner", fontsize=18)
    fig.savefig(out_pair, dpi=90)


if __name__ == "__main__":
    main(*sys.argv[1:])
