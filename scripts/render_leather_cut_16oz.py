"""Picture of the 16 oz leather cut: each piece's cut line over the pattern's outer line (grey dashed),
the 5 mm strips shaded. Usage: python scripts/render_leather_cut_16oz.py PATTERN.dxf LEATHER_CUT.dxf OUT.png
"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__))
import ezdxf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from leather_cut_16oz import BOXES
from compare_thumb_seam_16oz import outer_loop
src=ezdxf.readfile(sys.argv[1]).modelspace(); cut=ezdxf.readfile(sys.argv[2]).modelspace()
fig,axs=plt.subplots(1,2,figsize=(16,11),gridspec_kw={"width_ratios":[1.6,1]})
col={"chone":"#222","outside-thumb":"#1a9e3a","cuff":"#1f4fd6","palm":"#c33","inside-thumb":"#a5c","thumb-panel":"#c80"}
for ax,names,title in ((axs[0],["chone","outside-thumb","cuff"],"Chone colour: 5 mm strips added (dark), Cuff bottom cut to the Palm"),
                       (axs[1],["palm","inside-thumb","thumb-panel"],"Palm colour: unchanged (outer cut line only)")):
    for e in cut:
        n=e.dxf.layer
        if n not in names: continue
        new=Polygon([(x,y) for x,y,*_ in e.get_points()]); old=Polygon(outer_loop(src,BOXES[n])).buffer(0)
        ax.fill(*new.exterior.xy,color=col[n],alpha=0.10)
        g=new.difference(old)
        for p in getattr(g,"geoms",[g]):
            if p.area>1e-4: ax.fill(*p.exterior.xy,color=col[n],alpha=0.55)
        ax.plot(*old.exterior.xy,color="#999",lw=0.8,ls=(0,(3,2)))
        ax.plot(*new.exterior.xy,color=col[n],lw=1.2)
        b=new.bounds; ax.text((b[0]+b[2])/2,(b[1]+b[3])/2,f'{n}\n{b[2]-b[0]:.2f}" x {b[3]-b[1]:.2f}"',ha="center",color=col[n],fontsize=10)
    ax.set_aspect("equal"); ax.grid(alpha=.2); ax.set_title(title,fontsize=11)
fig.suptitle("16 oz leather cut (sheet positions). Grey dashed = pattern's outer line; solid = cut line",fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[3],dpi=90,facecolor="white")
