"""Copy cutting-mat DXFs into a folder with every hole (the small dots) removed,
so only each piece's outer cut line is left. Nothing else is moved or changed.

Usage: python scripts/outer_edge_only.py "dxf/<folder>" "dxf/<mat 1>.dxf" "dxf/<mat 2>.dxf" ...
Each file is written to the folder as "<name> - outer edge only.dxf". Refuses to overwrite.
"""
import sys
from collections import Counter
from pathlib import Path

import ezdxf

from leather_cut import is_hole


def main(folder, *srcs):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for src in srcs:
        dst = folder / (Path(src).stem + " - outer edge only.dxf")
        if dst.exists():
            sys.exit(f"{dst} exists, not overwriting")
        doc = ezdxf.readfile(src)
        msp = doc.modelspace()
        holes = [e for e in msp if is_hole(e)]
        for e in holes:
            msp.delete_entity(e)
        left = Counter(e.dxf.layer for e in msp)
        assert all(n == 1 for n in left.values()), left  # one outline per piece
        doc.saveas(dst)
        print(f"{dst.name}: {len(holes)} holes removed; left: {', '.join(sorted(left))}")


if __name__ == "__main__":
    main(*sys.argv[1:])
