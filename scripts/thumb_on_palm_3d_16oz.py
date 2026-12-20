"""The clean 3D view of only the Palm and Thumb, cut edges flush, for the 16 oz.

Made from the saved 14 oz page viewer/thumb-stitched-3d-palm-and-thumb.html, with the 16 oz
pieces and a switch between the Thumb now (106.5%) and the one before 2026-12-21. A Thumb that is too short
is not stretched: it starts at the wrist corner and the stitch line it can't reach is red.

Usage: python scripts/thumb_on_palm_3d_16oz.py viewer/thumb-stitched-3d-16oz-palm-and-thumb.html
Needs ezdxf, shapely, matplotlib. Writes no DXF.
"""
import json
import re
import sys
from pathlib import Path

from shapely.geometry import LineString

from compare_palm_over_chone import SIZE16, seam_edge
from thumb_seam_page_16oz import SEW, fitted, length, trim
from thumb_stitched_3d import stitch

SOURCE = Path(__file__).resolve().parent.parent / "viewer/thumb-stitched-3d-palm-and-thumb.html"
EDITS = [
    ("<title>Thumb stitched to palm</title>", "<title>16 oz thumb stitched to palm</title>"),
    ("A 3D model of a boxing glove's Thumb leather stitched to the Front Palm. Turn and zoom it, and open or close the Thumb. It shows one Thumb at its real size, sewn 5 mm from the edge. The two cut edges are flush from corner to corner, with no stretch in the leather.",
     "A 3D model of a 16 oz boxing glove's Thumb leather stitched to the Palm. Turn and zoom it, open or close the Thumb, and switch between the Thumb in the pattern files, which reaches both corners, and the old one, which was too short. Sewn 5 mm from the edge, with no stretch in the leather."),
    ("</style>", "#pick{grid-column:1/-1}\n</style>"),
    ('<div class="controls">\n', '<div class="controls">\n<fieldset id="pick"><legend>Which Thumb</legend><label><input type="radio" name="set" id="set-0" checked><span>New, <span id="pct"></span>% bigger</span></label><label><input type="radio" name="set" id="set-1">Old</label></fieldset>\n'),
    ("The slider only opens and closes the Thumb. The Thumb's size never changes. Its cut edge is longer than the palm's because the stitches run 5 mm inside, and that extra gathers in small folds along the seam. Sizes come from the left-hand cutting file.",
     "The slider only opens and closes the Thumb; it never changes its size. Blue is the stitch line, red is the part of it the Thumb can't reach. The Thumb's cut edge is longer than the palm's because the stitches run 5 mm inside, and that extra gathers in small folds along the seam. Sizes come from the 16 oz cutting file; the old Thumb is the one used until 2026-12-21."),
    ("const key=S.d;", "const key=S.set+'_'+S.d;"),
    ("const P=D.palm,T=D.thumb,M=mesh()", "D=ALL.sets[S.set];const gap=D.gap,P=D.palm,T=D.thumb,M=mesh()"),
    ("Math.min(Lp,u*Lp/M.L)", "Math.min(Lp,gap+u*(Lp-gap)/M.L)"),
    ("for(let s=0;s+2.4<=Ls;s+=4)grp.add(tube([pt(s),pt(s+1.2).setZ(1.9),pt(s+2.4)],.5,0x1747c0));",
     "for(let s=gap;s+2.4<=Ls;s+=4)grp.add(tube([pt(s),pt(s+1.2).setZ(1.9),pt(s+2.4)],.5,0x1747c0));\n"
     "if(gap)grp.add(tube([0,.25,.5,.75,1].map(k=>pt(gap*k)),1.1,0xe01f30));"),
    ("$('say').textContent='Edge to edge, with both tips on the corners';",
     "$('say').textContent=gap?`Old Thumb: it stops ${gap.toFixed(1)} mm short`:'New 16 oz Thumb: both tips reach the corners';"),
    ("This is the Thumb in the new test file: ${T.seam} mm along this edge. Your current one is ${D.now} mm.",
     "Along the stitches the palm is ${P.len} mm and this Thumb is ${T.len} mm."),
    ("const begin=s=>{if(s&&s.fold>=0){", "[0,1].forEach(i=>$('set-'+i).addEventListener('change',()=>{S.set=i;later()}));$('pct').textContent=ALL.pct;\n"
     "const begin=s=>{if(s&&s.fold>=0){S.set=s.set===1?1:0;$('set-'+S.set).checked=true;"),
]


def main(out):
    _, *parts, k = fitted()
    palm, notch, now, bigger = ([(x * SIZE16, y * SIZE16) for x, y in c] for c in parts)
    pts = lambda c: [[round(x, 2), round(y, 2)] for x, y in LineString(c).simplify(0.02).coords]
    line = trim(stitch(palm, notch, SEW))
    p = {"outline": pts(palm + palm[:1])[:-1], "edge": pts(notch), "stitch": pts(line), "len": round(length(line), 1)}
    sets = []
    for t in (bigger, now):
        e = seam_edge(t)
        s = trim(stitch(t, e, SEW))
        sets.append({"sew": SEW, "gap": round(max(0, length(line) - length(s)), 1), "palm": p,
                     "thumb": {"outline": pts(t + t[:1])[:-1], "edge": pts(e), "stitch": pts(s), "len": round(length(s), 1)}})
        print("palm", p["len"], "thumb", sets[-1]["thumb"]["len"], "gap", sets[-1]["gap"])
    html = SOURCE.read_text()
    for a, b in EDITS:
        assert html.count(a) == 1, a
        html = html.replace(a, b)
    data = json.dumps({"pct": f"{(k - 1) * 100:.1f}", "sets": sets}, separators=(",", ":"))
    html, n = re.subn(r"const D=\{.*?\}\},", lambda _: f"const ALL={data};let D=ALL.sets[0];const ", html, count=1)
    assert n == 1
    html, n = re.subn(r"\bS=\{", "S={set:0,", html, count=1)
    assert n == 1
    Path(out).write_text(html)


if __name__ == "__main__":
    main(sys.argv[1])
