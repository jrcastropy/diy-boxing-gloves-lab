"""Write docs/size-chart.md: the size of every current piece, measured from the DXFs.

Leather pieces: dxf/<size>/left/cutting-machine/items/ (the right hand is checked to be the
same size). Cards: dxf/<size>/cardboard_patterns/. 14 oz foam moulds:
dxf/14oz/foam_moulds/. Width x height of the
cut line, with the piece upright as in images/<size>/items/. Overwrites the chart.

Usage, from the repo's root:
  uv run --with ezdxf --with shapely --with matplotlib python scripts/make_size_chart.py
"""
import math
from datetime import date
from pathlib import Path

import ezdxf
from shapely.geometry import Polygon

from make_images import CARD_TURN, TURN
from render_pieces import poly
from print_tiled import PIECES
from thumb_stitched_3d import MM, mm, rot

MOULDS = Path("dxf/14oz/foam_moulds/left-foam-moulds.dxf")
# what the piece is, 14 oz file, 16 oz file, leather colour (14 oz; 16 oz)
ROWS = [("Palm", "palm", "palm", "palm; palm"),
        ("Thumb, palm side", "thumb", "inside-thumb", "palm; palm"),
        ("Thumb strap", "thumb-strap", "thumb-strap", "palm; palm"),
        ("Finger pad", "finger-pad", "finger-pad", "palm; palm"),
        ("Chone body", "chone-body", "chone", "Chone body; Chone"),
        ("Chone thumb", "chone-thumb", "outside-thumb", "Chone thumb and Cuff; Chone"),
        ("Cuff", "chone-cuff", "cuff", "Chone thumb and Cuff; Chone")]


def size(rings, turn=0):
    """(width, height) in mm of the biggest outline."""
    g = max((Polygon(rot(r, math.radians(turn))).buffer(0) for r in rings), key=lambda p: p.area)
    x0, y0, x1, y1 = g.bounds
    return x1 - x0, y1 - y0


def measure(f, turn=0):
    return size([mm(e) for e in ezdxf.readfile(f).modelspace()], turn)


def item(oz, name):
    a, b = (measure(f"dxf/{oz}/{hand}/cutting-machine/items/{name}.dxf", s * TURN[oz].get(name, 0)) for hand, s in (("left", 1), ("right", -1)))
    assert max(abs(u - v) for u, v in zip(a, b)) < 0.05, f"{oz} {name}: left {a} and right {b} differ"
    return a


def cells(s):
    w, h = s
    return f"{w:.1f} × {h:.1f} | {w / MM:.2f} × {h / MM:.2f}"


def main():
    out = [f"""# Size chart

Every current piece, measured from the DXFs on {date.today()}. Width × height of the cut line, with the piece standing upright as in [`../images/`](../images/). Left and right hands are the same size.

These are the **cutting-machine sizes**, which are also the sizes of the prints in [`../print/`](../print/). On the 14 oz, the pieces on the regular-printer sheet are smaller.
"""]
    got = {oz: {} for oz in ("14oz", "16oz")}
    for i, oz in enumerate(got):
        out += [f"## {oz[:2]} oz\n", "| Piece | File in `items/` | Leather colour | mm | inches |", "| --- | --- | --- | --- | --- |"]
        for label, *files, colour in ROWS:
            got[oz][label] = s = item(oz, files[i])
            out.append(f"| {label} | `{files[i]}.dxf` | {colour.split('; ')[i]} | {cells(s)} |")
        out.append("")
        listed = {r[1 + i] for r in ROWS}
        there = {f.stem for f in Path(f"dxf/{oz}/left/cutting-machine/items").glob("*.dxf")}
        assert listed == there, f"{oz}: items not in the chart {listed ^ there}"
    out += ["## 14 oz against 16 oz\n", "How much bigger the 14 oz piece is, in mm. A minus means the 16 oz is bigger.\n",
            "| Piece | Width | Height |", "| --- | --- | --- |"]
    for label in ("Palm", "Chone body", "Cuff", "Thumb strap"):
        d = [round(a, 1) - round(b, 1) for a, b in zip(got["14oz"][label], got["16oz"][label])]
        out.append(f"| {label} | " + " | ".join("0" if abs(v) < 0.05 else f"{v:+.1f}".replace("-", "−") for v in d) + " |")
    out += ["\nThe Thumb and Chone thumb are left out: they're drawn at different angles in the two sizes, so their width and height don't compare. [`../images/14oz-vs-16oz.png`](../images/14oz-vs-16oz.png) shows them lined up.\n",
            "## Cardboard patterns\n", "| Card | mm | inches |", "| --- | --- | --- |"]
    for oz in got:
        for c in CARD_TURN[oz]:
            out.append(f"| {oz[:2]} oz {c.replace('-', ' ')} | {cells(measure(f'dxf/{oz}/cardboard_patterns/{c}-cardboard-pattern.dxf', CARD_TURN[oz][c]))} |")
    out += ["\n## Foam moulds\n", "Sized to go with the cutting-machine leather. The 14 oz `cuff-mould.dxf` is the Cuff's outline moved in 5 mm all round. The 16 oz one's top edge is as long as Mould 1's bottom edge.\n"]
    db = ezdxf.readfile(MOULDS).entitydb
    out += ["| Mould | mm | inches |", "| --- | --- | --- |"]
    for n in ("Mould 1", "Mould 2", "Cuff Mould"):
        label = "Cuff Mould, older one in `left-foam-moulds.dxf`" if n == "Cuff Mould" else n
        out.append(f"| 14 oz {label} | {cells(size([[(x * MM, y * MM) for x, y in poly(db[PIECES[n][0]])]]))} |")
    out.append(f"| 16 oz Mould 1 | {cells(measure('dxf/16oz/cardboard_patterns/mould-1-cardboard-pattern.dxf'))} |")
    out += [f"| {oz[:2]} oz Cuff Mould, `cuff-mould.dxf` | {cells(measure(f'dxf/{oz}/foam_moulds/cuff-mould.dxf'))} |" for oz in got]
    out += ["\n## Remaking this chart\n", "After the current DXFs change, from the repo's root:\n", "```",
            "uv run --with ezdxf --with shapely --with matplotlib python scripts/make_size_chart.py", "```", ""]
    Path("docs/size-chart.md").write_text("\n".join(out))


if __name__ == "__main__":
    main()
