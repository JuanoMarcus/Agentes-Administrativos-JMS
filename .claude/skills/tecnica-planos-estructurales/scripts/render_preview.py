import ezdxf, sys, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
from ezdxf import bbox
doc=ezdxf.readfile(sys.argv[1]); msp=doc.modelspace()
x0,y0,x1,y1=map(float,sys.argv[3:7])
def inside(e):
    try:
        b=bbox.extents([e],fast=True); return b.has_data and b.extmax.x>x0 and b.extmin.x<x1 and b.extmax.y>y0 and b.extmin.y<y1
    except Exception: return False
ents=[e for e in msp if inside(e)]
W=float(os.environ.get("FW","20")); fig=plt.figure(figsize=(W,W*(y1-y0)/(x1-x0))); ax=fig.add_axes([0,0,1,1])
cfg=Configuration(background_policy=BackgroundPolicy.WHITE,color_policy=ColorPolicy.BLACK)
Frontend(RenderContext(doc),MatplotlibBackend(ax),config=cfg).draw_entities(ents)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect("equal")
fig.savefig(sys.argv[2],dpi=int(os.environ.get("DPI","80"))); print(len(ents))
