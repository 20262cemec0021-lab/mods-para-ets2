"""VW Constellation 24.250 6x2 "Bob" - modelo procedural (medidas aproximadas).
Origem no chao, sob o eixo dianteiro. Uso: python modelo.py [--render]"""
import sys, os
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'..','comum'))
from malha import *
R=.505; E2=-3.70; E3=-4.95; XF=1.02; XT=1.04
mat('pintura',(.88,.55,.01),.28,0,1,0,.8); mat('plastico',(.022,.022,.024),.6); mat('aluminio',(.62,.63,.65),.3,.85); mat('roda',(.72,.72,.70),.35)

# ---------------- CABINE ----------------
#   z, meia-largura, frente y, traseira y, raio diant., raio tras., curvatura
RW=[(1.02,1.12,1.41,-.76,.20,.08,.06),(1.07,1.165,1.425,-.78,.22,.09,.07),(1.28,1.18,1.42,-.79,.23,.10,.08),(1.52,1.18,1.405,-.79,.24,.10,.09),
    (1.67,1.175,1.385,-.79,.25,.10,.10),(1.74,1.17,1.37,-.79,.25,.10,.10),(2.02,1.145,1.295,-.78,.26,.10,.11),(2.30,1.115,1.205,-.77,.27,.11,.11),
    (2.50,1.09,1.13,-.755,.28,.12,.11),(2.60,1.055,1.06,-.73,.28,.14,.10),(2.68,.98,.94,-.67,.28,.16,.09),(2.735,.80,.72,-.52,.25,.16,.05),(2.75,.45,.45,-.25,.1,.1,.0)]
def half(r):
    z,W,yf,yr,rf,rr,bow=r; h=[]
    for t in (0,.3,.6,.85): h.append(((W-rf)*t,yf-bow*.55*t*t))
    y0=yf-bow*.55
    for a in (0,22,45,68): h.append((W-rf+rf*math.sin(math.radians(a)),y0-rf*(1-math.cos(math.radians(a)))))
    ys=y0-rf; ye=yr+rr
    for t in (0,.05,.32,.60,.70): h.append((W,lerp(ys,ye,t)))
    for a in (0,30,60,90): h.append((W-rr+rr*math.cos(math.radians(a)),ye-rr*math.sin(math.radians(a))))
    for t in (.62,.3,0): h.append(((W-rr)*t,yr))
    return h
def ring(r):
    h=half(r); z=r[0]; return [(x,y,z) for x,y in h]+[(-x,y,z) for x,y in h[1:-1]][::-1]
rows=[ring(r) for r in RW]; NC=len(rows[0])
def sym(js): return list(js)+[NC-1-j for j in js]
bm=bmesh.new(); vs,F=grid(bm,rows,True); bm.faces.new(vs[-1]); bm.faces.new(vs[0])
g=lambda js:[F[i,j] for i in (5,6,7) for j in js]
glass=[g(sym(range(0,6))),g(range(9,11)),g([NC-1-j for j in range(9,11)])]
doors=[[F[i,j] for i in range(1,8) for j in js] for js in (range(8,12),[NC-1-j for j in range(8,12)])]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
for d in doors: inset(bm,d,.0035,-.004,2)
for q in glass:
    for f in q: f.material_index=1
    inset(bm,q,.024,.004,2); inset(bm,q,.008,-.010,2)
obj('cabine',bm,['pintura','vidro','borracha'],'cabine',True,2)
bm=bmesh.new(); inner=[[(x*.968,.32+(y-.32)*.962,z-.02) for x,y,z in r] for r in rows]
vs,F2=grid(bm,inner,True); bm.faces.new(vs[-1]); bm.faces.new(vs[0])
bmesh.ops.delete(bm,geom=[F2[i,j] for i in (5,6,7) for j in sym(range(0,6))+sym(range(9,11))],context='FACES')
obj('forro',bm,['interior'],'interior',True)

# superficie frontal da cabine e do para-choque: y em funcao de (x,z)
def interp(pts,x):
    for (a,ya),(b,yb) in zip(pts,pts[1:]):
        if x<=b: return lerp(ya,yb,(x-a)/max(b-a,1e-6))
    return pts[-1][1]
def cabsurf(x,z):
    i=max(0,min(len(RW)-2,sum(r[0]<=z for r in RW)-1)); t=(z-RW[i][0])/(RW[i+1][0]-RW[i][0])
    return interp(half([lerp(a,b,t) for a,b in zip(RW[i],RW[i+1])])[:8],abs(x))
BP=[(0,1.50),(.35,1.495),(.65,1.47),(.90,1.415),(1.05,1.34),(1.16,1.22),(1.21,1.05)]
def bumpsurf(x,z): return interp(BP,abs(x))
def patch(name,surf,zs,x0,x1,off,m,c='cabine',nx=14,th=.03):
    """chapa que acompanha a superficie; x0/x1: funcoes de z"""
    bm=bmesh.new(); f=[]; 
    for z in zs: f.append([(lerp(x0(z),x1(z),k/nx),surf(lerp(x0(z),x1(z),k/nx),z)+off,z) for k in range(nx+1)])
    grid(bm,f); o=obj(name,bm,[m],c,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=-1 if bm_front(o) else 1
    b=o.modifiers.new('b','BEVEL'); b.width=.006; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); return o
def bm_front(o): return sum(p.normal.y*p.area for p in o.data.polygons)>0
def zr(a,b,n=6): return [lerp(a,b,i/n) for i in range(n+1)]
# grade trapezoidal preta com frisos
gw=lambda z:lerp(.70,.90,(z-1.07)/(1.47-1.07))
patch('grade',cabsurf,zr(1.07,1.47),lambda z:-gw(z),gw,.012,'preto')
for z in (1.13,1.215,1.30,1.385): patch('friso',cabsurf,[z,z+.042],lambda q:-gw(z)+.03,lambda q:gw(z)-.03,.034,'plastico',th=.03)
for s in (-1,1): tube('moldura_g',[(s*gw(z),cabsurf(gw(z),z)+.014,z) for z in zr(1.07,1.47,4)],.011,'plastico','cabine')
tube('moldura_t',[(x,cabsurf(x,1.475)+.014,1.475) for x in [gw(1.47)*k/6 for k in range(-6,7)]],.011,'plastico','cabine')
# emblema VW
EY=cabsurf(0,1.60)+.012; EM=(0,EY,1.60)
lathe('emb_fundo',[(.108,-.02),(.108,.004),(0,.004)],EM,(0,1,0),'preto','cabine')
lathe('emb_aro',[(.100,0),(.100,.014),(.116,.014),(.116,-.01)],EM,(0,1,0),'cromo','cabine')
for pts in ([(-.036,.090),(0,.022),(.036,.090)],[(-.080,.055),(-.042,-.078),(0,-.010),(.042,-.078),(.080,.055)]):
    tube('emb',[(x,EY+.010,1.60+z) for x,z in pts],.0095,'cromo','cabine',8,True)
# limpadores e painel preto sob o vidro
patch('defletor',cabsurf,[1.685,1.735],lambda z:-1.0,lambda z:1.0,.016,'plastico')
for x in (-.55,.25): tube('limpador',[(x,cabsurf(x,1.72)+.04,1.72),(x+.18,cabsurf(x+.18,1.90)+.03,1.90),(x+.40,cabsurf(x+.40,2.13)+.028,2.13)],.008,'plastico','cabine')
# quebra-sol
patch('quebra_sol',lambda x,z:cabsurf(x,2.50)+.02+(2.60-z)*.75,zr(2.44,2.60,3),lambda z:-.98,lambda z:.98,0,'plastico',th=.012)
for x in (-.75,-.25,0,.25,.75): lathe('luz_teto',[(.034,-.04),(.036,.018),(.02,.036),(0,.04)],(x,.88-.10*x*x,2.70-.05*x*x),(0,.35,1),'laranja','cabine',20)

# ---------------- PARA-CHOQUE / FAROIS / DEGRAUS ----------------
path=BP+[(1.22,.85),(1.22,.66)]; full=[(-x,y) for x,y in path[1:]][::-1]+path
bm=bmesh.new(); rows=[]
for z,k in ((.36,.955),(.40,.985),(.55,1),(.80,1),(1.00,1),(1.035,.985),(1.045,.95)): rows.append([(x*k,.3+(y-.3)*k,z) for x,y in full])
grid(bm,rows); o=obj('para_choque',bm,['pintura'],'cabine',True,1); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.012
patch('entrada_ar',bumpsurf,zr(.45,.70),lambda z:-.52,lambda z:.52,.008,'preto')
for z in (.51,.575,.64): patch('friso_pc',bumpsurf,[z-.012,z+.012],lambda q:-.50,lambda q:.50,.022,'plastico')
patch('placa',bumpsurf,[.77,.90],lambda z:-.20,lambda z:.20,.014,'lente',nx=2,th=.01)
for s in (-1,1):
    fx0=lambda z:.60+(.95-z)*.18; fx1=lambda z:1.085
    patch('farol_fundo',bumpsurf,zr(.725,.965),(lambda z:-fx1(z)) if s<0 else fx0,(lambda z:-fx0(z)) if s<0 else fx1,.006,'preto')
    for x,r in ((.745,.088),(.945,.078)):
        d=(s*(.10 if x<.8 else .42),1,0); lathe('farol',[(r*.9,-.06),(r,.018),(r*.92,.026),(r*.86,.012)],(s*x,bumpsurf(x,0)+.004,.845),d,'cromo','cabine',36)
        lathe('farol_l',[(r*.88,.012),(r*.6,.030),(0,.038)],(s*x,bumpsurf(x,0)+.004,.845),d,'lente','cabine',36)
    lathe('pisca',[(.036,-.03),(.036,.012),(.02,.022),(0,.024)],(s*1.075,bumpsurf(1.075,0)+.004,.85),(s*.8,1,0),'laranja','cabine',24)
    lathe('milha',[(.062,-.03),(.066,.012),(.056,.016),(.05,.010),(0,.018)],(s*.76,bumpsurf(.76,0)+.002,.55),(s*.15,1,0),'lente','cabine',28)
    for z in (.44,.70): 
        box('degrau_vao',s*1.212,.86,z+.075,.03,.34,.15,'preto','cabine',.02); box('degrau',s*1.20,.86,z,.09,.34,.025,'aluminio','cabine',.005)
    # caixa de roda
    bm=bmesh.new(); rows=[]
    for k in range(19):
        a=math.radians(6+168*k/18); rows.append([(s*x,math.cos(a)*(.60+d),R+.04+math.sin(a)*(.56+d)) for x,d in ((.80,0),(1.15,0),(1.215,.0),(1.225,.015),(1.225,.075),(1.17,.085))])
    grid(bm,rows); o=obj('caixa_roda',bm,['plastico'],'cabine'); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.008
    # portas, espelhos
    box('macaneta',s*1.185,.16,1.60,.03,.17,.035,'plastico','cabine',.010); box('macaneta_f',s*1.175,.16,1.60,.012,.21,.075,'preto','cabine',.005)
    box('repetidor',s*1.18,1.02,1.36,.02,.10,.045,'laranja','cabine',.008)
    tube('friso_lat',[(s*1.186,-.66,1.20),(s*1.188,.2,1.20),(s*1.186,.98,1.20)],.012,'plastico','cabine',8)
    for z in (1.66,2.30): tube('braco',[(s*1.12,.93,z),(s*1.26,1.06,z+.02),(s*1.38,1.10,z+.01)],.016,'plastico','cabine')
    box('espelho',s*1.40,1.10,1.98,.24,.10,.70,'plastico','cabine',.04)
    box('espelho_g',s*1.40,1.048,2.06,.20,.005,.44,'lente','cabine',.002); box('espelho_p',s*1.40,1.048,1.73,.20,.005,.15,'lente','cabine',.002)
box('esp_frontal',.98,1.36,2.44,.24,.06,.14,'plastico','cabine',.025); tube('braco_fr',[(.98,1.36,2.50),(.92,1.18,2.56),(.88,1.02,2.60)],.012,'plastico','cabine')
for x in (-.45,.45): lathe('buzina',[(.018,-.35),(.022,-.05),(.05,.10),(.062,.12),(.05,.11),(0,.02)],(x,.20,2.80),(0,1,0),'cromo','cabine',24); box('sup_buz',x,.05,2.765,.03,.05,.05,'plastico','cabine')

# ---------------- INTERIOR ----------------
box('painel',0,.98,1.68,2.12,.42,.26,'plastico','interior',.05); box('painel_inst',-.62,.86,1.80,.56,.22,.13,'interior','interior',.04)
box('console',.0,.72,1.50,.42,.30,.40,'interior','interior',.04); box('assoalho',0,.30,1.10,2.16,1.95,.03,'borracha','interior'); box('tunel',0,.0,1.24,.62,1.3,.28,'interior','interior',.05)
for x in (-.62,.62):
    box('banco',x,.12,1.60,.52,.50,.15,'banco','interior',.05); box('encosto',x,-.15,1.93,.50,.13,.62,'banco','interior',.05,Matrix.Rotation(-.12,4,'X'))
    box('apoio',x,-.20,2.32,.28,.10,.18,'banco','interior',.04); box('base_banco',x,.12,1.33,.40,.42,.42,'chassi','interior')
box('cama',0,-.52,1.52,2.10,.44,.14,'banco','interior',.04)
W=Vector((-.62,.62,1.87)); ax=Vector((0,-.42,.91)).normalized(); u=Vector((1,0,0)); v=ax.cross(u)
bm=bmesh.new(); rows=[]
for i in range(41):
    d=u*math.cos(2*pi*i/40)+v*math.sin(2*pi*i/40); rows.append([W+d*(.225+.014*math.cos(2*pi*k/10))+ax*.014*math.sin(2*pi*k/10) for k in range(10)])
grid(bm,rows,True); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); obj('volante',bm,['preto'],'volante')
for a in (0,pi,-pi/2): tube('raio',[W,W+(u*math.cos(a)+v*math.sin(a))*.225],.015,'preto','volante')
lathe('miolo',[(0,-.03),(.07,-.03),(.07,.012),(0,.02)],W,ax,'preto','volante',28); tube('coluna',[W-ax*.02,W-ax*.45],.035,'plastico','interior')
for x in (-.71,-.53): lathe('relogio',[(0,0),(.055,0),(.055,.008),(.062,.008),(.062,0)],(x,.748,1.81),(0,-1,0),'lente','interior',28)
tube('alavanca',[(-.22,.36,1.36),(-.23,.32,1.62)],.011,'metal','interior'); lathe('bola',[(0,-.03),(.024,-.02),(.032,0),(.024,.02),(0,.03)],(-.23,.318,1.64),(0,0,1),'preto','interior',16)

# ---------------- CHASSI ----------------
for s in (-1,1):
    box('longarina',s*.42,-2.32,.82,.075,6.95,.26,'chassi','chassi',.012)
    for y0 in (0,E2,E3):
        for k in range(5): L=1.10-.17*k; tube('mola',[(s*.52,y0-L/2,.72-.02*k),(s*.52,y0,.62-.02*k),(s*.52,y0+L/2,.72-.02*k)],.013,'chassi','chassi',6)
for y in (1.0,-1.2,-2.2,-3.1,-4.3,-5.6): box('travessa',0,y,.82,.80,.09,.17,'chassi','chassi')
tube('eixo_d',[(-.98,0,R),(-.6,0,.46),(0,0,.41),(.6,0,.46),(.98,0,R)],.05,'chassi','chassi')
for y in (E2,E3): tube('eixo_t',[(-.98,y,R),(0,y,R),(.98,y,R)],.085,'chassi','chassi',16)
lathe('dif',[(0,-.19),(.13,-.17),(.21,-.07),(.21,.07),(.13,.17),(0,.19)],(0,E2,R),(0,1,0),'chassi','chassi',28)
tube('carda',[(0,-1.2,.74),(0,E2+.2,.54)],.05,'metal','chassi'); box('motor',0,.30,.80,.60,1.2,.55,'chassi','chassi',.05); box('cambio',0,-.75,.76,.40,.9,.38,'metal','chassi',.05); box('radiador',0,1.18,.85,.85,.10,.60,'preto','chassi')
bm=bmesh.new(); vs,_=grid(bm,[[(-.86+x*k,y,z) for x,_,z in rrect(.30,.29,.10,0,.70)] for y,k in ((-1.32,.97),(-1.35,1),(-2.65,1),(-2.68,.97))],True); bm.faces.new(vs[0]); bm.faces.new(vs[-1]); obj('tanque',bm,['aluminio'],'chassi').modifiers.new('e','EDGE_SPLIT').split_angle=.6
for y in (-1.65,-2.35):
    bm=bmesh.new(); grid(bm,[[(-.86+x,q,z) for x,_,z in rrect(.306,.296,.10,0,.70)] for q in (y-.025,y+.025)],True); obj('cinta',bm,['chassi'],'chassi')
lathe('tampa',[(.055,0),(.055,.05),(0,.055)],(-.92,-1.50,.985),(0,0,1),'cromo','chassi',24)
box('baterias',.84,-1.45,.72,.50,.55,.42,'plastico','chassi',.03)
for y in (-1.92,-2.22): lathe('reserv',[(0,-.26),(.10,-.25),(.125,-.2),(.125,.2),(.10,.25),(0,.26)],(.82,y,.72),(1,0,0),'chassi','chassi',28)
lathe('silencioso',[(.05,-.34),(.13,-.30),(.13,.30),(.05,.34)],(.80,-2.72,.66),(1,0,0),'metal','chassi',28); tube('escape',[(.62,-1.1,.62),(.60,-2.3,.55),(.66,-2.68,.62)],.045,'metal','chassi',12)
Q=-4.02
box('mesa',0,Q,.975,.98,1.0,.05,'chassi','chassi')
prof=[(.44,-.32),(.44,.12),(.36,.30),(.20,.38),(-.20,.38),(-.36,.30),(-.44,.12),(-.44,-.32),(-.30,-.52),(-.10,-.44),(-.04,-.06),(.04,-.06),(.10,-.44),(.30,-.52)]
bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,Q+y,1.09)) for x,y in prof]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[q for q in e['geom'] if isinstance(q,bmesh.types.BMVert)],vec=(0,0,.05)); obj('quinta_roda',bm,['metal'],'chassi',False,0,.01)
for s in (-1,1):
    box('sup_quinta',s*.34,Q,1.045,.06,.34,.10,'chassi','chassi')
    for y0 in (E2,E3):
        bm=bmesh.new(); rows=[]
        for k in range(17):
            a=math.radians(20+140*k/16); rows.append([(s*x,y0+math.cos(a)*(.60+d),R+.02+math.sin(a)*(.60+d)) for x,d in ((.62,-.03),(.63,0),(1.19,0),(1.21,-.012),(1.21,-.05))])
        grid(bm,rows); o=obj('para_lama',bm,['plastico'],'chassi'); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.008
        tube('sup_pl',[(s*.45,y0,.92),(s*.64,y0,1.11),(s*1.12,y0,1.11)],.016,'chassi','chassi',8)
    box('parabarro',s*.91,E3-.60,.42,.56,.012,.44,'borracha','chassi',.004)
    box('lanterna',s*.82,-5.80,.74,.42,.06,.14,'chassi','chassi',.012); box('lant_v',s*.73,-5.833,.74,.18,.02,.11,'vermelho','chassi',.008); box('lant_l',s*.92,-5.833,.74,.14,.02,.11,'laranja','chassi',.008)
box('trav_tras',0,-5.79,.80,1.3,.07,.20,'chassi','chassi')
for x,m in ((-.12,'vermelho'),(0,'preto'),(.12,'laranja')): tube('mang',[(x,-.80,1.65),(x,-1.1,1.40),(x*1.3,-1.7,1.20),(x*1.5,-2.5,1.22),(x,-3.2,1.06)],.013,m,'chassi',8)

# ---------------- RODAS ----------------
def wheel(x,y,s,rear,c):
    def one(xc,f):
        w=.135; t=[(.292,-w*.85),(.33,-w),(.41,-w*1.05),(.472,-w*.95),(.497,-w*.82)]
        for q in (-.06,-.02,.02,.06): t+=[(.504,q-.011),(.493,q-.007),(.493,q+.007),(.504,q+.011)]
        t+=[(.497,w*.82),(.472,w*.95),(.41,w*1.05),(.33,w),(.292,w*.85)]
        lathe('pneu',t,(xc,y,R),(s,0,0),'pneu',c+'_pneu',56)
        lathe('aro',[(.292,-.12),(.304,-.125),(.304,-.11),(.272,-.095),(.262,0),(.272,.095),(.304,.11),(.304,.125),(.292,.12)],(xc,y,R),(s,0,0),'roda',c+'_disco',48)
        lathe('disco',[(.268,f*.01),(.235,f*.05),(.185,f*.09),(.14,f*.09),(0,f*.09)],(xc,y,R),(s,0,0),'roda',c+'_disco',48)
        for k in range(10):
            a=2*pi*k/10; lathe('furo',[(.024,0),(.024,f*.004),(0,f*.004)],(xc+s*f*.071,y+.212*math.cos(a),R+.212*math.sin(a)),(s,0,0),'preto',c+'_disco',14)
    if rear: one(x,-1); one(x-s*.32,1); f=-.09
    else: one(x,1); f=.09
    hx=x+s*f; d=.17 if rear else .07
    for k in range(10):
        a=2*pi*(k+.5)/10; lathe('porca',[(.015,0),(.015,.028),(.009,.04),(0,.04)],(hx,y+.160*math.cos(a),R+.160*math.sin(a)),(s,0,0),'metal',c+'_porcas',6)
    lathe('cubo',[(.115,0),(.11,d*.7),(.09,d),(0,d+.005)],(hx,y,R),(s,0,0),'metal' if not rear else 'chassi',c+'_cubo',28)
piv={'volante':W}
for s,l in ((-1,'esq'),(1,'dir')):
    for n,x,y in (('diant',XF,0),('tras',XT,E2),('truque',XT,E3)):
        wheel(s*x,y,s,n!='diant','roda_%s_%s'%(n,l)); piv['roda_%s_%s'%(n,l)]=(s*x,y,R)
if __name__=='__main__':
    EYE=(-.62,.16,2.30)
    finalizar(AQUI,'vw_24250',piv,(('frente34',(5.0,6.4,2.0),(0,-1.2,1.25),40),('lateral',(-12.5,-2.1,1.7),(0,-2.1,1.35),55),('traseira34',(-5.2,-10.2,3.2),(0,-2.6,1.1),45),('frente',(0,9.5,1.6),(0,0,1.45),70),('motorista',EYE,(-.55,3,2.0),22)))
