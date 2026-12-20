"""The 3D view of thumb_stitched_3d.py for the 16 oz: Palm, Inside Thumb and Outside Thumb
(Chone thumb) sewn 5 mm in, with the current Thumb and one scaled to fit, to switch between.

The current Thumb is too short. It is not stretched: it starts at the wrist corner and the
page shows the gap at the finger corner in red. The scaled Thumb is only drawn; no DXF is
written. The gather start (8 cm) is the 14 oz Thumb card's: the 16 oz has no mark of its own.

Usage: python scripts/thumb_stitched_3d_16oz.py viewer/thumb-stitched-3d-16oz.html
Template: thumb_stitched_3d.html. Needs ezdxf, shapely, matplotlib.
"""
import sys
from pathlib import Path

from compare_palm_over_chone import seam_edge
from thumb_seam_page_16oz import fitted
from thumb_stitched_3d import glove, page


def main(out):
    g, palm, notch, now, bigger, k = fitted()
    # glove16() has the back as it lies under the palm; mirrored, it is the left hand's piece
    chone = [(-float(x), float(y)) for x, y in g["chone thumb"]]
    sets = [dict(glove(palm, notch, t, seam_edge(t), chone, wrist=(0, 0)), label=label)
            for t, label in ((now, "Current 16 oz"), (bigger, f"Proposed, {(k - 1) * 100:.1f}% bigger"))]
    html = Path(__file__).with_name("thumb_stitched_3d.html").read_text()
    for a, b in (("<title>Thumb stitched to palm</title>", "<title>16 oz thumb stitched to palm</title>"),
                 ("A 3D model of part of a boxing glove:", "A 3D model of part of a 16 oz boxing glove, with the current Thumb or a bigger one:"),
                 ("Sizes come from the cutting files.", "Sizes come from the 16 oz cutting files; the bigger Thumb is only a proposal, with no cutting file yet.")):
        assert html.count(a) == 1, a
        html = html.replace(a, b)
    Path(out).write_text(page({"title": "16 oz: the thumb, sewn and turned right side out", "sets": sets}, html))


if __name__ == "__main__":
    main(sys.argv[1])
