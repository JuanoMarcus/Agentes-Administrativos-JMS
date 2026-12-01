import ezdxf, math
from ezdxf.math import Vec2
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import Polygon
from jmsdraw import Sheet, F, rect, zig_pts, zig_pts_v, TH
doc=ezdxf.readfile("PLANO_BASE.dxf"); S=Sheet(doc); msp=S.msp
DY=-31000.0
# ---------- lámina 002: formato + timbre ----------
for e in list(msp.query('INSERT[name=="FORMATO JMS"]'))+list(msp.query('INSERT[name=="timbre-jms"]')):
    c=e.copy(); c.translate(0,DY,0); msp.add_entity(c)
    for a in c.attribs:
        t=a.dxf.tag
        if e.dxf.name=="FORMATO JMS":
            if t=="TITULO1": a.dxf.text="   DETALLES DE UNIONES      "
            elif t=="TITULO2": a.dxf.text="   ESTRUCTURA METALICA      "
            elif t=="#-###-###-###": a.dxf.text="C-CAA-1927-002"
            elif t=="NOMBRE": a.dxf.text="C-CAA-1927-002 rev A.dwg"
            elif t=="ESCALA": a.dxf.text="INDICADA"
            elif t=="##-##-##" and a.dxf.text.strip(): a.dxf.text="01/12/26"
        elif t=="04-08-08": a.dxf.text="01-DICIEMBRE-2026"
K20,K10=5.0,10.0
def cadena(f,x0,x1,h=350,brk=("bottom",),ytop=0):
    S.HATCH(f.pts(rect(x0,ytop-h,x1,ytop)),"AR-CONC",scale=30)
    # contorno existente segmentado
    if "left" not in brk: S.L(f(x0,ytop),f(x0,ytop-h),"forma","HIDDEN")
    if "right" not in brk: S.L(f(x1,ytop),f(x1,ytop-h),"forma","HIDDEN")
    S.L(f(x0,ytop),f(x1,ytop),"forma","HIDDEN")
    if "bottom" in brk: S.PL(f.pts(zig_pts(x0,x1,ytop-h,min(40,(x1-x0)*0.15))),"forma",close=False)
    else: S.L(f(x0,ytop-h),f(x1,ytop-h),"forma","HIDDEN")
    if "left" in brk: S.PL(f.pts(zig_pts_v(x0,ytop-h,ytop,40)),"forma",close=False)
    if "right" in brk: S.PL(f.pts(zig_pts_v(x1,ytop-h,ytop,40)),"forma",close=False)
def grout_plate(f,x0,x1):
    S.PL(f.pts(rect(x0,0,x1,20))); S.HATCH(f.pts(rect(x0,0,x1,20)),"AR-CONC",scale=8)
    S.PL(f.pts(rect(x0,20,x1,30)))
def tube_v(f,x0,x1,y0,y1,t=4,brk_top=True):
    S.L(f(x0,y0),f(x0,y1)); S.L(f(x1,y0),f(x1,y1)); S.L(f(x0,y0),f(x1,y0))
    S.L(f(x0+t,y0),f(x0+t,y1),"forma","HIDDEN"); S.L(f(x1-t,y0),f(x1-t,y1),"forma","HIDDEN")
    if brk_top: S.PL(f.pts(zig_pts(x0,x1,y1,(x1-x0)*0.12+5)),"forma",close=False)
def anchor(f,x,d=12.7):
    S.PL(f.pts(rect(x-d/2,-61,x+d/2,50)))
    S.PL(f.pts(rect(x-11,30,x+11,32))); S.PL(f.pts(rect(x-10,32,x+10,44)))   # golilla + tuerca
    S.L(f(x-d/2-3,-61),f(x-d/2-3,-2),"forma","HIDDEN"); S.L(f(x+d/2+3,-61),f(x+d/2+3,-2),"forma","HIDDEN")
PERNOS=["2 PERNOS HILTI HAS V36","ø 1/2\"   L= 111mm","APLICAR HIT-RE 500V3","ADHESIVO EPOXICO"]
# ===================== DETALLE (vista transversal al muro) =====================
def detalle_apoyo(o,num,post_d,plB,cad_b,sec,title_tag):
    f=F(o,K20)
    cadena(f,-cad_b/2,cad_b/2,350)
    grout_plate(f,-plB/2,plB/2)
    tube_v(f,-post_d/2,post_d/2,30,650)
    S.PL(f.pts(rect(-5,30,5,130)))                 # atiezador de canto
    anchor(f,0)
    S.TUBE_LABEL(f"{post_d}x50x4",f(-post_d/2-30,330),rot=90)
    S.NOTE(f(-5,110),f(-post_d/2-170,190),["PL ATIEZADOR","e = 10mm"],right=False)
    S.WELD(f(post_d/2,30),f(post_d/2+90,330))
    S.NOTE(f(plB/2-10,25),f(post_d/2+140,240),[f"PL BASE 250x{plB}x10"])
    S.NOTE(f(plB/2-15,10),f(post_d/2+140,180),["GROUTING DE NIVELACION"])
    S.NOTE(f(6,-20),f(post_d/2+140,120),PERNOS)
    S.NOTE(f(-cad_b/2+20,-250),f(-cad_b/2-160,-310),["CADENA HORMIGON","EXISTENTE"],right=False)
    S.DIM(f(-plB/2-0.001,130),f(-plB/2,30),f(-cad_b/2-90,0),angle=90)
    S.DIM(f(-cad_b/2,-350),f(0,-350),f(0,-420)); S.DIM(f(0,-350),f(cad_b/2,-350),f(0,-420))
    S.DIM(f(-cad_b/2,0),f(-plB/2,0),f(0,-180)) if cad_b!=plB else None
    for y,v in ((720,"left"),(-470,"left")): S.SECT(f(cad_b/2+140,y),sec,v)
    S.TITLE(f"%%UDETALLE {num}",o+Vec2(-1600,-2900),"Esc. 1:10")
def seccion_long(o,post_d,plB,sec,secB):
    f=F(o,K20)
    cadena(f,-450,450,350,brk=("left","right","bottom"))
    grout_plate(f,-125,125)
    tube_v(f,-25,25,30,650)
    for sg in (-1,1):
        S.PL(f.pts([(sg*25,30),(sg*105,30),(sg*105,45),(sg*40,130),(sg*25,130)]))
        anchor(f,sg*75)
    S.TUBE_LABEL(f"{post_d}x50x4",f(-55,330),rot=90)
    S.NOTE(f(-60,90),f(-190,200),["PL ATIEZADOR","e = 10mm"],right=False)
    S.WELD(f(25,130),f(110,330))
    S.NOTE(f(115,25),f(160,240),[f"PL BASE 250x{plB}x10"])
    S.NOTE(f(120,10),f(160,180),["GROUTING DE NIVELACION"])
    S.NOTE(f(81,-30),f(490,-120),PERNOS)
    S.NOTE(f(-300,-250),f(-330,-420),["CADENA HORMIGON","EXISTENTE"],right=False)
    S.DIM(f(-140,130),f(-140,30),f(-160,0),angle=90)
    S.DIM(f(-75,-61),f(0,-61),f(0,-120)); S.DIM(f(0,-61),f(75,-61),f(0,-120))
    S.DIM(f(-125,-61),f(125,-61),f(0,-170))
    if secB:
        for sg,v in ((-1,"down"),(1,"down")): S.SECT(f(sg*520,25),secB,v)
    S.TITLE(f"%%USECCION {sec}-{sec}",o+Vec2(-2000,-2900),"Esc. 1:10")
def seccion_planta(o,post_d,plB,cad_b,sec):
    f=F(o,K10)
    S.HATCH(f.pts(rect(-330,-cad_b/2,330,cad_b/2)),"AR-CONC",scale=40)
    S.L(f(-330,cad_b/2),f(330,cad_b/2),"forma","HIDDEN"); S.L(f(-330,-cad_b/2),f(330,-cad_b/2),"forma","HIDDEN")
    for x in (-330,330): S.PL(f.pts(zig_pts_v(x,-cad_b/2,cad_b/2,20)),"forma",close=False)
    S.PL(f.pts(rect(-125,-plB/2,125,plB/2)))
    S.PL(f.pts(rect(-25,-post_d/2,25,post_d/2))); S.PL(f.pts(rect(-21,-post_d/2+4,21,post_d/2-4)))
    for sg in (-1,1):
        S.PL(f.pts(rect(sg*25,-5,sg*105,5)))
        c=f(sg*75,0); msp.add_circle(tuple(c),7*K10,dxfattribs={"layer":"forma"}); msp.add_circle(tuple(c),11*K10,dxfattribs={"layer":"forma"})
        S.L(f(sg*75-18,0),f(sg*75+18,0),"ejes"); S.L(f(sg*75,-18),f(sg*75,18),"ejes")
    S.NOTE(f(-150,cad_b/2-20),f(-200,cad_b/2+70),["CADENA HORMIGON","EXISTENTE"],right=False)
    S.TUBE_LABEL(f"{post_d}x50x4",f(-60,cad_b/2+50))
    S.NOTE(f(10,post_d/2-2),f(10,cad_b/2+50),[]) if False else S.L(f(0,post_d/2),f(-20,cad_b/2+45),"tx")
    S.NOTE(f(100,plB/2-5),f(150,cad_b/2+70),[f"PL BASE 250x{plB}x10"])
    S.NOTE(f(90,3),f(150,cad_b/2+30),["PL ATIEZADOR","e = 10mm"])
    S.NOTE(f(-75,-11),f(150,-cad_b/2-50),PERNOS)
    S.DIM(f(-125,-plB/2),f(-75,-plB/2),f(0,-cad_b/2-40),style="JMS 1-5 mm")
    S.DIM(f(-75,-plB/2),f(75,-plB/2),f(0,-cad_b/2-40),style="JMS 1-5 mm")
    S.DIM(f(75,-plB/2),f(125,-plB/2),f(0,-cad_b/2-40),style="JMS 1-5 mm")
    S.DIM(f(-125,-plB/2),f(125,-plB/2),f(0,-cad_b/2-80),style="JMS 1-5 mm")
    S.DIM(f(125,-plB/2),f(125,plB/2),f(160,0),angle=90,style="JMS 1-5 mm")
    S.DIM(f(-330,-cad_b/2),f(-330,0),f(-370,0),angle=90,style="JMS 1-5 mm"); S.DIM(f(-330,0),f(-330,cad_b/2),f(-370,0),angle=90,style="JMS 1-5 mm")
    S.TITLE(f"%%USECCION {sec}-{sec}",o+Vec2(-2200,-2400),"Esc. 1:5")
# ---- fila 1: apoyo pilar 150x50x4 en cadena (borde de marcos)
detalle_apoyo(Vec2(-224300,-13000),1,150,150,220,"A","")
seccion_long(Vec2(-213800,-13000),150,150,"A","B")
seccion_planta(Vec2(-201000,-11900),150,150,220,"B")
# ---- fila 2: apoyo pilar 100x50x4 (marco tipo 3)
detalle_apoyo(Vec2(-224300,-21300),2,100,100,150,"C","")
seccion_long(Vec2(-213800,-21300),100,100,"C",None)
# ---- detalle anclaje columna de borde
def anclaje_borde(o):
    f=F(o,K20)
    cadena(f,0,600,350,brk=("right","bottom"))
    grout_plate(f,0,150)
    tube_v(f,0,50,30,650)
    S.PL(f.pts([(50,30),(130,30),(130,45),(65,130),(50,130)]))
    anchor(f,75)
    S.TUBE_LABEL("150x50x4",f(-30,330),rot=90)
    S.NOTE(f(52,100),f(-80,210),["PL ATIEZADOR","e = 10mm"],right=False)
    S.WELD(f(50,130),f(140,330))
    S.NOTE(f(140,25),f(200,240),["PL BASE 250x150x10"])
    S.NOTE(f(145,10),f(200,180),["GROUTING DE NIVELACION"])
    S.NOTE(f(81,-30),f(640,-120),PERNOS)
    S.NOTE(f(300,-250),f(330,-420),["CADENA HORMIGON","EXISTENTE"])
    S.DIM(f(-40,130),f(-40,30),f(-60,0),angle=90)
    S.DIM(f(0,-61),f(75,-61),f(0,-120)); S.DIM(f(0,-61),f(150,-61),f(0,-170))
    S.TITLE("%%UDETALLE ANCLAJE COLUMNA DE BORDE",o+Vec2(-800,-2900),"Esc. 1:10")
anclaje_borde(Vec2(-203600,-21300))
# ===================== DETALLE 3: CUMBRERA =====================
ang=math.atan2(1880,3760); ca,sa=math.cos(ang),math.sin(ang); hv=150/ca
def cumbrera(o):
    f=F(o,K20); Lr=480
    for sg in (-1,1):
        d=Vec2(sg*ca,-sa); n=Vec2(sg*sa,ca)   # n hacia arriba/afuera
        top0=Vec2(0,0); bot0=Vec2(0,-hv)
        S.PL(f.pts([top0,top0+d*Lr,top0+d*Lr-n*150,bot0]),close=False)
        S.L(f(*(top0)),f(*(bot0)))
        S.L(f(*(top0-n*4/1)),f(*(top0+d*Lr-n*4)),"forma","HIDDEN"); S.L(f(*(top0+d*Lr-n*146)),f(*(bot0+Vec2(0,4/ca))),"forma","HIDDEN")
        e=top0+d*Lr; S.PL(f.pts([e+n*10,e-n*160]),"forma",close=False)
        # gusset PL6 (inset 15 de bordes) hasta 150 desde cumbrera
        g=[Vec2(0,-15/ca),top0+d*150-n*15,top0+d*150-n*135,Vec2(0,-hv+15/ca)]
        S.PL(f.pts(g))
        S.TUBE_LABEL("150x50x4",f(*(top0+d*300-n*120+Vec2(0,0))),rot=math.degrees(math.atan2(d.y,d.x)) if sg>0 else math.degrees(math.atan2(-d.y,-d.x)))
    tube_v(f,-75,75,-600,-hv,brk_top=False); S.PL(f.pts(zig_pts(-75,75,-600,15)),"forma",close=False)
    S.TUBE_LABEL("150x50x4",f(-105,-520),rot=90)
    S.DIM(f(0,0),f(150*ca,-150*sa),f(0,90),angle=0,text="150")
    S.DIM(f(-150*ca,-150*sa),f(0,0),f(0,90),angle=0,text="150")
    S.NOTE(f(90*ca,-90*sa-60),f(260,120),["PL e = 6mm (AMBAS CARAS)"])
    S.WELD(f(-100*ca,-100*sa-80),f(-330,-40),right=False)
    S.WELD(f(70,-hv-20),f(230,-330))
    d=Vec2(ca,-sa); n=Vec2(sa,ca); p=Vec2(0,0)+d*230
    S.SECT(f(*(p+n*60)),"D","down"); S.SECT(f(*(p-n*210)),"D","down")
    S.TITLE("%%UDETALLE 3",o+Vec2(-1400,-4300),"Esc. 1:10")
cumbrera(Vec2(-222800,-26300))
def seccion_dd(o):
    f=F(o,K10)
    S.PL(f.pts(rect(-25,-75,25,75))); S.PL(f.pts(rect(-21,-71,21,71)),"forma","HIDDEN")
    for sg in (-1,1): S.PL(f.pts(rect(sg*25,-60,sg*31,60)))
    S.TUBE_LABEL("150x50x4",f(-200,-20))
    S.L(f(-25,-10),f(-120,0),"tx")
    S.NOTE(f(31,50),f(70,140),["PL e = 6mm"]); S.L(f(-31,40),f(70,140),"tx")
    S.WELD(f(-31,-60),f(-110,-130),right=False)
    S.DIM(f(31,75),f(31,60),f(90,0),angle=90,style="JMS 1-5 mm"); S.DIM(f(31,60),f(31,-60),f(90,0),angle=90,style="JMS 1-5 mm"); S.DIM(f(31,-60),f(31,-75),f(90,0),angle=90,style="JMS 1-5 mm")
    S.TITLE("%%USECCION D-D",o+Vec2(-1400,-2100),"Esc. 1:5")
seccion_dd(Vec2(-213300,-27600))
# ===================== DETALLE 4: CRUCE DIAGONALES =====================
def cruce(o):
    f=F(o,K20); a=math.atan2(1880,2960); L_=700; w=50
    u1=Vec2(math.cos(a),math.sin(a)); n1=Vec2(-u1.y,u1.x)
    u2=Vec2(math.cos(a),-math.sin(a)); n2=Vec2(-u2.y,u2.x)
    b1=[-u1*L_+n1*w,u1*L_+n1*w,u1*L_-n1*w,-u1*L_-n1*w]
    b2=[-u2*L_+n2*w,u2*L_+n2*w,u2*L_-n2*w,-u2*L_-n2*w]
    P1=Polygon([(p.x,p.y) for p in b1]); P2=Polygon([(p.x,p.y) for p in b2]).difference(P1)
    S.PL(f.pts([(p.x,p.y) for p in b1]))
    for g in getattr(P2,"geoms",[P2]): S.PL(f.pts(list(g.exterior.coords)[:-1]))
    for sg in (-1,1):
        e=u1*L_*sg; S.PL(f.pts([(q.x,q.y) for q in (e+n1*(w+20),e-n1*(w+20))]),"forma",close=False)
        e=u2*L_*sg; S.PL(f.pts([(q.x,q.y) for q in (e+n2*(w+20),e-n2*(w+20))]),"forma",close=False)
    for u,n,sg in ((u1,n1,1),(u2,n2,-1)):
        S.TUBE_LABEL("100x50x4",f(*(u*450*sg+n*70)),rot=math.degrees(math.atan2(u.y,u.x)))
    S.WELD(f(-60,40),f(-420,260),right=False); S.WELD(f(60,-40),f(300,-330))
    S.TITLE("%%UDETALLE 4",o+Vec2(-1400,-3000),"Esc. 1:10")
cruce(Vec2(-205200,-27700))
# ===================== ESPECIFICACIONES DE UNIONES =====================
nx,ny=-227000,-32600
S.T("%%UESPECIFICACIONES DE UNIONES",(nx,ny),150,"tx2",style="ROMAND")
esp=["1.- DIMENSIONES EN mm. S.I.C.",
"2.- ACERO ESTRUCTURAL, PLANCHAS E INSERTOS DE ANCLAJE A36 O A270ES.",
"3.- SOLDADURA E70XX AWS. EN CONEXIONES NO ESPECIFICADAS, CONSIDERAR FILETE DE",
"      SOLDADURA DE 5mm EN TODO EL CONTORNO (TIP).",
"4.- PERNOS DE ANCLAJE HILTI HAS V36 ø 1/2\" L=111mm CON ADHESIVO EPOXICO HIT-RE 500V3,",
"      INSTALADOS SEGUN INSTRUCCIONES DEL FABRICANTE.",
"5.- ANTES DE PERFORAR, DETECTAR ARMADURAS DE LA CADENA EXISTENTE. NO CORTAR BARRAS.",
"6.- EL NIVEL DE PLACA BASE DE LOS MARCOS SE DEBE DEFINIR EN TERRENO Y USAR GROUTING",
"      DE NIVELACION PARA ASEGURAR QUE TODAS LAS PLACAS ESTEN A UNA MISMA COTA Y NIVELADAS.",
"7.- VERIFICAR EN TERRENO DIMENSIONES DE CADENAS EXISTENTES ANTES DE FABRICAR.",
"8.- PROTECCION: ANTICORROSIVO EPOXICO 2 MANOS + ESMALTE DE TERMINACION, S.I.C."]
for i,s_ in enumerate(esp): S.T(s_,(nx,ny-350-i*230),TH)
# ---------- lámina 001: referencias de detalles a lámina 002 ----------
for e in msp.query('INSERT[name=="DETALLE"]'):
    if e.dxf.insert.y>-6000:
        for a in e.attribs:
            if a.dxf.tag=="-": a.dxf.text="002"
S.T("DETALLES DE UNIONES: VER PLANO C-CAA-1927-002",(-214000,-3800),150,"tx2",style="ROMAND")
doc.saveas("C-CAA-1927-001_002_rev_A.dxf"); print("ok")
