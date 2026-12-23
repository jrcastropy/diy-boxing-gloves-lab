"""Trace a scanned, tiled pattern PDF (one image per page) into a DXF at the PDF's printed size.

Made for print/source/16oz-boxing-glove-patterns.pdf (16 oz lace-up glove, 8 A4 pages, 2 x 4 tiles).
The tiles are butted at their corner marks, then:
  - solid lines (cut lines, lace slot, notches) -> SPLINE on "Layer 1" (centre of the drawn line)
  - dotted lines (stitch lines)                  -> SPLINE on "Layer 1"
  - small rings (lace holes)                     -> CIRCLE on "Layer 1"
  - piece names                                  -> MTEXT on "Labels"
A cut line that runs off the scanned page (the Chone's right side) is rebuilt by offsetting
that piece's stitch line outward by the piece's own measured seam allowance.

The designer's scale bar is left out: its "inch" ticks are 1.107" apart at the PDF's size and its
"cm" ticks disagree with them, as in the 14 oz pattern. Size comes from the PDF itself: the page
image is 1260 px across 595 pt, so 152.47 px = 1 inch.

Usage (from the repo root):
  uv run --with pymupdf --with pillow --with numpy --with scipy --with scikit-image --with shapely --with ezdxf \
    python scripts/pdf_scan_to_dxf.py print/source/16oz-boxing-glove-patterns.pdf "archives/dxf/<name>.dxf" [overlay.png]
The optional overlay draws the traced lines over the stitched scan. Refuses to overwrite.
"""
import io
import sys
from pathlib import Path

import ezdxf
import numpy as np
import pymupdf
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import splev, splprep
from shapely.geometry import LineString, Point, Polygon
from skimage.morphology import disk, skeletonize

# --- layout of this PDF ------------------------------------------------------------------
TILES = {0: (1, 1), 1: (1, 2), 2: (2, 1), 3: (2, 2), 4: (1, 3), 5: (2, 3), 6: (1, 4), 7: (2, 4)}  # page -> (col,row)
MARK_X = {1: (20, 1228), 2: (31, 1238)}  # corner-mark columns in each page's pixels
MARK_Y = {1: (20, 1599), 2: (30, 1599), 3: (30, 1599), 4: (30, 1538)}
RULER_BOTTOM = 145  # the scale bar lies above this row of the stitched image
# piece name, rough centre in stitched px, rotation in degrees (the exact spot comes from the scan)
LABELS = [
    ("PALM\\P16OZ", (483, 446), 0), ("CUFF\\P16OZ", (544, 2180), 0), ("CHONE\\P16OZ", (1853, 1404), 0),
    ("CHONE LINNING\\P16OZ", (1177, 3199), 90), ("PALM LINNING\\P16OZ", (1193, 4503), 90),
    ("OUTSIDE THUMB\\P16OZ", (560, 5559), -35), ("THUMB LINNING\\P16OZ", (1392, 5529), 90),
    ("INSIDE THUMB\\P16OZ", (2044, 5375), 0), ("THUMB PANEL 16OZ", (844, 6117), 0),
]
THRESH = 170  # grey level below which a pixel is ink
DASH_BRIDGE = 7  # px; the palm's dashes are up to 12 px apart, parallel stitch lines >= 21 px apart


def page_images(pdf):
    doc = pymupdf.open(pdf)
    ims, dpi = {}, None
    for p in doc:
        xref = p.get_images(full=True)[0][0]
        x0, y0, x1, y1 = p.get_image_info(xrefs=True)[0]["bbox"]
        im = Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("L")
        d = im.width / ((x1 - x0) / 72)
        assert abs(im.height / ((y1 - y0) / 72) - d) < 0.05, "non-square pixels"
        assert dpi is None or abs(d - dpi) < 0.01, "pages differ in resolution"
        dpi = d
        ims[p.number] = np.array(im)
    return ims, dpi


def assemble(ims):
    colw = {c: x1 - x0 for c, (x0, x1) in MARK_X.items()}
    rowh = {r: y1 - y0 for r, (y0, y1) in MARK_Y.items()}
    out = np.full((sum(rowh.values()), sum(colw.values())), 255, np.uint8)
    for p, (c, r) in TILES.items():
        (x0, x1), (y0, y1) = MARK_X[c], MARK_Y[r]
        ox = sum(colw[k] for k in range(1, c))
        oy = sum(rowh[k] for k in range(1, r))
        out[oy:oy + y1 - y0, ox:ox + x1 - x0] = ims[p][y0:y1, x0:x1]
    # the edge row/column of a tile is faint: borrow the darker of its neighbours so lines stay joined
    for y in np.cumsum([rowh[r] for r in sorted(rowh)])[:-1]:
        for k in (y, y - 1):
            out[k] = np.minimum(out[k], np.maximum(out[k - 1], out[k + 1]))
    for x in [colw[1]]:
        for k in (x, x - 1):
            out[:, k] = np.minimum(out[:, k], np.maximum(out[:, k - 1], out[:, k + 1]))
    return out


def classify(img):
    lab, _ = nd.label(img < THRESH, structure=np.ones((3, 3)))
    solid = np.zeros(img.shape, bool)
    dash = np.zeros(img.shape, bool)
    holes, glyphs = [], []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        if sl[0].stop <= RULER_BOTTOM:
            continue  # scale bar and its labels
        m = lab[sl] == i
        h, w = m.shape
        big, area = max(h, w), int(m.sum())
        if big >= 60:
            solid[sl] |= m
        elif big <= 11 and area <= 34:
            dash[sl] |= m
        elif 18 <= big <= 32 and abs(h - w) <= 2 and area / (np.pi * big) < 3 \
                and nd.binary_fill_holes(m).sum() > 2.2 * area:
            ys, xs = np.nonzero(m)
            holes.append(fit_circle(xs + sl[1].start, ys + sl[0].start))
        elif big >= 12 and area / (h * w) > 0.15:
            glyphs.append(((sl[1].start + sl[1].stop) / 2, (sl[0].start + sl[0].stop) / 2, h, w))
    return solid, dash, holes, glyphs


def fit_circle(x, y):
    A = np.c_[2 * x, 2 * y, np.ones(len(x))]
    cx, cy, c = np.linalg.lstsq(A, x**2 + y**2, rcond=None)[0]
    return cx, cy, np.sqrt(c + cx**2 + cy**2)


# --- skeleton -> polylines ---------------------------------------------------------------
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def length(p):
    return float(np.sum(np.hypot(*np.diff(p, axis=0).T)))


def is_closed(p):
    return len(p) > 3 and np.allclose(p[0], p[-1])


def trace(skel):
    """Split a 1-px skeleton into (x, y) polylines between junctions and ends; plain loops come back closed."""
    pts = set(zip(*np.nonzero(skel)))
    nbrs = {p: [(p[0] + dy, p[1] + dx) for dy, dx in NB if (p[0] + dy, p[1] + dx) in pts] for p in pts}
    nodes = {p for p, n in nbrs.items() if len(n) != 2}
    seen, paths = set(), []

    def walk(start, nxt):
        path, prev, cur = [start, nxt], start, nxt
        while cur not in nodes:
            cands = [q for q in nbrs[cur] if q != prev]
            if not cands:
                break
            prev, cur = cur, cands[0]
            path.append(cur)
            if cur == path[0]:
                break
        return path

    for n in nodes:
        for q in nbrs[n]:
            if (n, q) in seen:
                continue
            p = walk(n, q)
            for a, b in zip(p, p[1:]):
                seen.update({(a, b), (b, a)})
            paths.append(p)
    used = {q for p in paths for q in p}
    for p in pts:
        if p not in used:
            loop = walk(p, nbrs[p][0])
            used.update(loop)
            paths.append(loop)
    return [np.array([(x, y) for y, x in p], float) for p in paths]


def clean(paths, spur):
    """Drop short dangling branches and re-join the paths they split."""
    while True:
        # stubs of 2-3 px between neighbouring junction pixels; the ends they joined meet again in snap_ends
        paths = snap_ends([p for p in paths if is_closed(p) or length(p) > 3])
        ends = {}
        for p in paths:
            for e in (tuple(p[0]), tuple(p[-1])):
                ends[e] = ends.get(e, 0) + 1
        keep = [p for p in paths if is_closed(p) or length(p) >= spur
                or (ends[tuple(p[0])] > 1) == (ends[tuple(p[-1])] > 1)]
        done = len(keep) == len(paths)
        paths = join_ends(keep, tol=0)
        if done:
            return paths


def snap_ends(paths, tol=3.0):
    """Give path ends that lie within tol px of each other (one junction) the same exact point."""
    paths = [p.copy() for p in paths]
    ends = [(i, k) for i, p in enumerate(paths) if not is_closed(p) for k in (0, -1)]
    xy = np.array([paths[i][k] for i, k in ends]) if ends else np.zeros((0, 2))
    group = list(range(len(ends)))

    def root(a):
        while group[a] != a:
            group[a] = group[group[a]]
            a = group[a]
        return a

    for a in range(len(ends)):
        for b in np.nonzero(np.hypot(*(xy[a + 1:] - xy[a]).T) <= tol)[0] + a + 1:
            group[root(a)] = root(b)
    for g in {root(a) for a in range(len(ends))}:
        members = [a for a in range(len(ends)) if root(a) == g]
        if len(members) > 1:
            c = xy[members].mean(0)
            for a in members:
                i, k = ends[a]
                paths[i][k] = c
    return paths


def join_ends(paths, tol):
    """Join open paths whose ends meet (within tol px, used by exactly two path ends); close self-meeting ones."""
    paths = list(paths)
    while True:
        ends = [(i, k, paths[i][-1 if k else 0]) for i in range(len(paths)) if not is_closed(paths[i]) for k in (0, 1)]
        pair = None
        for a in range(len(ends)):
            near = [b for b in range(len(ends)) if b != a and np.hypot(*(ends[a][2] - ends[b][2])) <= tol]
            if len(near) == 1:
                b = near[0]
                if len([c for c in range(len(ends)) if c != b and np.hypot(*(ends[b][2] - ends[c][2])) <= tol]) == 1:
                    pair = (ends[a], ends[b])
                    break
        if pair is None:
            return paths
        (i, ki, _), (j, kj, _) = pair
        if i == j:
            paths[i] = np.vstack([paths[i], paths[i][:1]])
            continue
        a = paths[i] if ki == 1 else paths[i][::-1]
        b = paths[j] if kj == 0 else paths[j][::-1]
        new = np.vstack([a, b[1:] if np.allclose(a[-1], b[0]) else b])
        paths = [p for k, p in enumerate(paths) if k not in (i, j)] + [new]


def bridge_gaps(paths, maxgap=30.0, ang=30.0):
    """Join two open ends up to maxgap px apart when both point at each other (a break in a dotted line)."""
    def tangent(p, k):
        q = p if k == 0 else p[::-1]
        back = q[min(len(q) - 1, 8)]
        v = q[0] - back
        return v / (np.linalg.norm(v) + 1e-9)

    while True:
        ends = [(i, k) for i, p in enumerate(paths) if not is_closed(p) and length(p) > 8 for k in (0, 1)]
        best = None
        for a in range(len(ends)):
            for b in range(a + 1, len(ends)):
                (i, ki), (j, kj) = ends[a], ends[b]
                pa, pb = paths[i][0 if ki == 0 else -1], paths[j][0 if kj == 0 else -1]
                g = pb - pa
                d = float(np.linalg.norm(g))
                if not 0 < d <= maxgap or (i == j and length(paths[i]) < 3 * maxgap):
                    continue
                g = g / d
                if np.degrees(np.arccos(np.clip(tangent(paths[i], ki) @ g, -1, 1))) < ang and \
                        np.degrees(np.arccos(np.clip(tangent(paths[j], kj) @ -g, -1, 1))) < ang:
                    if best is None or d < best[0]:
                        best = (d, ends[a], ends[b])
        if best is None:
            return paths
        _, (i, ki), (j, kj) = best
        if i == j:
            paths[i] = np.vstack([paths[i], paths[i][:1]])
            continue
        a = paths[i] if ki == 1 else paths[i][::-1]
        b = paths[j] if kj == 0 else paths[j][::-1]
        paths = [p for k, p in enumerate(paths) if k not in (i, j)] + [np.vstack([a, b])]


# --- a cut line clipped by the page edge -----------------------------------------------------
def rebuild_clipped(solid, dotted, W, H, edge=12):
    """Close a cut line whose two ends sit on the scan's border, using its stitch line offset outward."""
    out, notes = [], []
    for p in solid:
        on_edge = lambda q: q[0] <= edge or q[0] >= W - 1 - edge or q[1] <= edge or q[1] >= H - 1 - edge
        if is_closed(p) or not (on_edge(p[0]) and on_edge(p[-1])):
            out.append(p)
            continue
        loops = [d for d in dotted if is_closed(d)]
        stitch = min(loops, key=lambda d: LineString(d).distance(LineString(p)))
        ring = LineString(stitch)
        dist = np.array([ring.distance(Point(q)) for q in p[::4]])
        allow = float(np.median(dist))
        off = shapely.segmentize(Polygon(stitch).buffer(allow, join_style=2, mitre_limit=5).exterior, 1.0)
        off = np.array(off.coords)
        # the stretch of the offset ring between the two ends, on the side away from the existing line
        ia = int(np.argmin(np.hypot(*(off - p[-1]).T)))
        ib = int(np.argmin(np.hypot(*(off - p[0]).T)))
        n = len(off) - 1
        arc1 = off[[(ia + k) % n for k in range((ib - ia) % n + 1)]]
        arc2 = off[[(ia - k) % n for k in range((ia - ib) % n + 1)]]
        arc = min((arc1, arc2), key=length)
        gaps = [float(np.hypot(*(arc[0] - p[-1]))), float(np.hypot(*(arc[-1] - p[0])))]
        # an end the offset misses (a rounded stitch corner): run both lines on straight until they meet
        arc = corner_fix(p[::-1], arc[::-1])[::-1] if gaps[1] > 3 else arc
        arc = corner_fix(p, arc) if gaps[0] > 3 else arc
        dev = np.array([LineString(off).distance(Point(q)) for q in p[::4]])
        notes.append(f"rebuilt {length(arc):.0f} px of cut line from the stitch line + {allow:.2f} px allowance; "
                     f"offset vs existing cut line: median {np.median(dev):.2f} px, 95% within {np.percentile(dev, 95):.2f} px; "
                     f"end gaps {gaps[0]:.1f} / {gaps[1]:.1f} px")
        out.append(np.vstack([p, arc[1:-1], p[:1]]))
    return out, notes


def corner_fix(p, arc, near=40, far=160):
    """p ends at E; arc starts near E. Replace arc's first `near` px with the corner where the two lines meet."""
    E = p[-1]
    dp = np.hypot(*(p - E).T)
    seg_p = p[(dp > 15) & (dp < 90)]
    da = np.hypot(*(arc - E).T)
    seg_a = arc[(da > near) & (da < far)]
    (p0, v0), (p1, v1) = fit_line(seg_p), fit_line(seg_a)
    t = np.linalg.solve(np.c_[v0, -v1], p1 - p0)
    C = p0 + t[0] * v0
    rest = arc[da >= near]
    return np.vstack([E, C, rest])


def fit_line(pts):
    c = pts.mean(0)
    v = np.linalg.svd(pts - c)[2][0]
    return c, v


# --- smoothing ---------------------------------------------------------------------------
def corners(p, win=6, ang=40):
    """Indices where the direction turns by more than `ang` degrees over +-win px."""
    out = []
    for i in range(win, len(p) - win):
        v1, v2 = p[i] - p[i - win], p[i + win] - p[i]
        c = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9)
        if np.degrees(np.arccos(np.clip(c, -1, 1))) > ang:
            out.append(i)
    res, run = [], []
    for i in out:  # the middle of each run of turning indices
        if run and i - run[-1] > 1:
            res.append(run[len(run) // 2])
            run = []
        run.append(i)
    if run:
        res.append(run[len(run) // 2])
    return res


def split_at_corners(p):
    """Split a polyline at sharp corners so each stretch is smoothed on its own; (part, closed) pairs."""
    closed = is_closed(p)
    cs = corners(np.vstack([p[-7:-1], p, p[1:7]]) if closed else p)
    cs = [c - 6 for c in cs] if closed else cs
    cs = sorted({c % (len(p) - 1) for c in cs}) if closed else cs
    if not cs:
        return [(p, closed)]
    if closed:
        p = np.vstack([p[cs[0]:-1], p[:cs[0] + 1]])
        cs = [c - cs[0] for c in cs]
    cuts = sorted(set([0] + cs + [len(p) - 1]))
    return [(p[a:b + 1], False) for a, b in zip(cuts, cuts[1:]) if b > a]


def smooth(p, closed, step=3.0, s_px=0.35):
    q = p[:-1] if closed else p
    keep = np.r_[True, np.any(np.diff(q, axis=0) != 0, axis=1)]
    q = q[keep]
    if len(q) < 8:
        return p
    tck, _ = splprep([q[:, 0], q[:, 1]], s=len(q) * s_px**2, per=closed, k=3)
    x, y = splev(np.linspace(0, 1, max(int(length(p) / step), 4) + 1), tck)
    out = np.c_[x, y]
    if not closed:
        out[0], out[-1] = p[0], p[-1]
    return out


# --- main --------------------------------------------------------------------------------
def main():
    pdf, out = sys.argv[1], Path(sys.argv[2])
    overlay = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    for f in (out, overlay):
        if f and f.exists():
            sys.exit(f"refusing to overwrite {f}")
    ims, dpi = page_images(pdf)
    img = assemble(ims)
    H, W = img.shape
    solid, dash, holes, glyphs = classify(img)

    s_paths = clean(trace(skeletonize(nd.binary_closing(solid, np.ones((3, 3))) | solid)), spur=10)
    s_paths = [p for p in s_paths if length(p) > 20]
    band = nd.binary_dilation(dash, disk(DASH_BRIDGE))
    lab, _ = nd.label(band, structure=np.ones((3, 3)))
    for i, sl in enumerate(nd.find_objects(lab), 1):  # small clusters are the tile labels "(1, 1)" etc.
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) < 60:
            band[sl][lab[sl] == i] = False
    d_paths = bridge_gaps(clean(trace(skeletonize(band)), spur=14))
    shared = {}
    for p in d_paths:
        for e in (tuple(p[0]), tuple(p[-1])):
            shared[e] = shared.get(e, 0) + 1
    # drop short loose bits; keep short stretches that link two other stitch lines
    d_paths = [p for p in d_paths if length(p) > 30 or (shared[tuple(p[0])] > 1 and shared[tuple(p[-1])] > 1)]
    s_paths, notes = rebuild_clipped(s_paths, d_paths, W, H)

    def to_in(xy):
        return [(x / dpi, (H - y) / dpi) for x, y in xy]

    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = 1  # inches, like the 14 oz files
    doc.header["$MEASUREMENT"] = 0
    doc.layers.add("Layer 1")
    doc.layers.add("Labels", color=1)
    msp = doc.modelspace()
    n_spl = 0
    for p in s_paths + d_paths:
        for q, closed in split_at_corners(p):
            sm = smooth(q, closed)
            pts = to_in(sm)
            if len(pts) < 2 or length(np.array(pts)) == 0:
                continue
            bs = ezdxf.math.global_bspline_interpolation(pts, degree=min(3, len(pts) - 1))
            msp.add_spline(dxfattribs={"layer": "Layer 1"}).apply_construction_tool(bs)
            n_spl += 1
    r = float(np.median([h[2] for h in holes]))
    for cx, cy, _ in holes:
        msp.add_circle(to_in([(cx, cy)])[0], r / dpi, dxfattribs={"layer": "Layer 1"})

    g = np.array(glyphs)
    for text, (x, y), rot in LABELS:
        near = g[np.hypot(g[:, 0] - x, g[:, 1] - y) < 180]
        cx, cy = (near[:, 0].min() + near[:, 0].max()) / 2, (near[:, 1].min() + near[:, 1].max()) / 2
        cap = np.median(near[:, 3] if rot == 90 else near[:, 2]) if rot in (0, 90) else np.median(near[:, 2:].min(1))
        m = msp.add_mtext(text, dxfattribs={"layer": "Labels", "char_height": cap / dpi, "rotation": rot,
                                            "attachment_point": 5})
        m.set_location(to_in([(cx, cy)])[0])

    doc.saveas(out)
    print(f"{dpi:.3f} px per inch; sheet {W / dpi:.2f} x {H / dpi:.2f} in")
    print(f"solid paths {len(s_paths)} ({sum(map(is_closed, s_paths))} closed), dotted paths {len(d_paths)} "
          f"({sum(map(is_closed, d_paths))} closed), {n_spl} splines, {len(holes)} holes of {2 * r / dpi * 25.4:.2f} mm")
    for n in notes:
        print(n)

    if overlay:
        rgb = Image.fromarray(img).convert("RGB")
        dr = ImageDraw.Draw(rgb)
        for p in s_paths:
            dr.line([tuple(v) for v in p], fill=(220, 0, 0), width=1)
        for p in d_paths:
            dr.line([tuple(v) for v in p], fill=(0, 120, 255), width=1)
        for cx, cy, _ in holes:
            dr.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(0, 170, 0))
        rgb.save(overlay)


if __name__ == "__main__":
    main()
