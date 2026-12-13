"""Picture of a whole DXF sheet, drawn in black on white with ezdxf's drawing add-on.
Usage: python scripts/render_sheet.py SHEET.dxf OUT.png
"""
import sys, ezdxf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
doc = ezdxf.readfile(sys.argv[1])
fig = plt.figure(figsize=(6, 15.5)); ax = fig.add_axes([0,0,1,1])
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
ax.set_aspect("equal"); ax.axis("off"); fig.savefig(sys.argv[2], dpi=80, facecolor="white")
