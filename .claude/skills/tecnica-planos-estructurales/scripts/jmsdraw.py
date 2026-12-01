"""Librería de dibujo estándar JMS para láminas estructurales en DXF (ezdxf).
Modelo en mm a escala real; lámina con FORMATO JMS a 1:50. Detalles a 1:20 (x2.5) y 1:10 (x5)."""
import ezdxf, math
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.math import Vec2
TH=100  # texto 2 mm en lámina 1:50
class Sheet:
    def __init__(s,doc):
        s.doc=doc; s.msp=doc.modelspace()
        for name,lf in (("JMS 1-20 mm",0.4),("JMS 1-10 mm",0.2),("JMS 1-5 mm",0.1)):
            if name not in doc.dimstyles:
                ds=doc.dimstyles.duplicate_entry("1 ES A 10",name); ds.dxf.dimlfac=lf; ds.dxf.dimdec=0
    # ---- primitivas
    def L(s,p,q,layer="forma",lt=None):
        a={"layer":layer}
        if lt: a["linetype"]=lt
        return s.msp.add_line(tuple(p),tuple(q),dxfattribs=a)
    def PL(s,pts,layer="forma",close=True,lt=None,width=0):
        a={"layer":layer}
        if lt: a["linetype"]=lt
        p=s.msp.add_lwpolyline([tuple(x) for x in pts],close=close,dxfattribs=a)
        if width: p.dxf.const_width=width
        return p
    def HATCH(s,pts,pattern="AR-CONC",scale=40,color=256,layer="ach"):
        h=s.msp.add_hatch(color=color,dxfattribs={"layer":layer})
        if pattern=="SOLID": h.set_solid_fill(color=color)
        else: h.set_pattern_fill(pattern,scale=scale)
        h.paths.add_polyline_path([tuple(x) for x in pts],is_closed=True); return h
    def T(s,txt,p,h=TH,layer="tx",al=TA.BOTTOM_LEFT,rot=0,style="romans"):
        t=s.msp.add_text(txt,height=h,rotation=rot,dxfattribs={"layer":layer,"style":style}); t.set_placement(tuple(p),align=al); return t
    def TUBESYM(s,p,h=TH,rot=0):
        """símbolo de perfil tubular (cuadrado con diagonal) antes del texto"""
        c,sn=math.cos(math.radians(rot)),math.sin(math.radians(rot))
        P=lambda x,y: Vec2(p)+Vec2(x*c-y*sn,x*sn+y*c)
        s.PL([P(0,0),P(h,0),P(h,h),P(0,h)],"tx"); s.L(P(0,0),P(h,h),"tx")
    def TUBE_LABEL(s,txt,p,h=TH,rot=0):
        s.TUBESYM(p,h,rot); c,sn=math.cos(math.radians(rot)),math.sin(math.radians(rot))
        s.T(txt,Vec2(p)+Vec2(1.4*h*c,1.4*h*sn),h,rot=rot)
    def NOTE(s,target,tp,lines,h=TH,right=True,arrow=True):
        """llamada estándar: flecha al elemento, primera línea sobre línea de referencia, resto debajo"""
        tp=Vec2(tp); tg=Vec2(target)
        w=max(len(x) for x in lines)*h*0.72
        s.L(tg,tp,"tx"); end=tp+Vec2(w if right else -w,0); s.L(tp,end,"tx")
        if arrow:
            d=(tg-tp).normalize(); n=Vec2(-d.y,d.x)
            s.HATCH([tg,tg-d*h*1.2+n*h*0.3,tg-d*h*1.2-n*h*0.3],"SOLID",color=256,layer="tx")
        x0=tp.x if right else tp.x-w
        for i,ln in enumerate(lines):
            y=tp.y+h*0.3 if i==0 else tp.y-h*1.3-(i-1)*h*1.5
            s.T(ln,(x0+h*0.2,y),h)
    def WELD(s,target,knee,right=True,txt="TIP",h=TH):
        """símbolo de soldadura JMS: flecha, círculo todo-contorno, filete y cola con TIP"""
        tg=Vec2(target); kn=Vec2(knee); sg=1 if right else -1
        s.L(tg,kn,"tx"); d=(tg-kn).normalize(); n=Vec2(-d.y,d.x)
        s.HATCH([tg,tg-d*h*1.2+n*h*0.3,tg-d*h*1.2-n*h*0.3],"SOLID",layer="tx")
        s.msp.add_circle(tuple(kn),h*0.6,dxfattribs={"layer":"tx"})
        e=kn+Vec2(sg*h*7,0); s.L(kn+Vec2(sg*h*0.6,0),e,"tx")
        m=kn+Vec2(sg*h*2.6,0); s.PL([m,m+Vec2(sg*h*1.2,0),m+Vec2(0,-h*1.2)],"tx")  # filete bajo la línea
        s.L(e,e+Vec2(sg*h*1.0,h*0.8),"tx"); s.L(e,e+Vec2(sg*h*1.0,-h*0.8),"tx")
        s.T(txt,e+Vec2(sg*h*1.2,0),h,al=TA.MIDDLE_LEFT if right else TA.MIDDLE_RIGHT)
    def SECT(s,p,letter,view="right",h=TH):
        """marca de corte: trazo grueso + flecha sólida + letra"""
        p=Vec2(p); dx={"right":Vec2(1,0),"left":Vec2(-1,0),"up":Vec2(0,1),"down":Vec2(0,-1)}[view]
        n=Vec2(-dx.y,dx.x)
        s.PL([p-n*h*2.5,p+n*h*2.5],"tx",close=False,width=h*0.25)
        s.HATCH([p,p+dx*h*2.2,p+n*h*1.6],"SOLID",layer="tx")
        s.T(letter,p+dx*h*0.4+n*h*1.8,h*2.2,"tx2",style="ROMAND")
    def TITLE(s,title,p,scale_txt,dims_txt="(DIMENSIONES EN mm.)",w=None):
        p=Vec2(p); h=250
        t=s.T(title,p,h,"tx2",style="ROMAND")
        w=w or len(title)*h*0.82
        s.PL([p+Vec2(-150,-80),p+Vec2(w+150,-80)],"tx",close=False,width=40)
        s.T(dims_txt,p+Vec2(0,-260),TH); s.T(scale_txt,p+Vec2(0,-420),TH)
    def DIM(s,p1,p2,base,angle=0,style="JMS 1-10 mm",text="<>"):
        d=s.msp.add_linear_dim(base=tuple(base),p1=tuple(p1),p2=tuple(p2),angle=angle,dimstyle=style,dxfattribs={"layer":"cotas"},text=text); d.render()
class F:
    """transformación local (mm reales) -> modelo: origen, escala, rotación"""
    def __init__(s,o,k,rot=0.0): s.o=Vec2(o); s.k=k; s.c=math.cos(rot); s.s=math.sin(rot)
    def __call__(s,x,y): return s.o+Vec2(s.k*(x*s.c-y*s.s),s.k*(x*s.s+y*s.c))
    def pts(s,ps): return [s(*p) for p in ps]
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def zig_pts(x0,x1,y,amp):
    m=(x0+x1)/2
    return [(x0-10,y),(m-amp,y),(m-amp/2,y+amp*1.2),(m+amp/2,y-amp*1.2),(m+amp,y),(x1+10,y)]
def zig_pts_v(x,y0,y1,amp):
    m=(y0+y1)/2
    return [(x,y0-10),(x,m-amp),(x+amp*1.2,m-amp/2),(x-amp*1.2,m+amp/2),(x,m+amp),(x,y1+10)]
