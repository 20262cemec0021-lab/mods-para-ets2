"""VW Constellation 24.250 6x2 "Bob" - modelo procedural (medidas aproximadas).
Origem no chao, sob o eixo dianteiro. Uso: python modelo.py [--render]"""
import sys, os
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'..','comum'))
from realista import *
R=.505; E2=-3.70; E3=-4.95; XF=1.02; XT=1.04
for a in (('pintura',(.88,.55,.01),.24,0,.9,.55,.02),('plastico',(.028,.028,.030),.55,0,.35,.55),('preto',(.006,.006,.006),.7,0,.15,.4),('borracha',(.014,.014,.014),.75,0,.12,.5),
    ('pneu',(.026,.025,.024),.88,0,.06,.95,.12),('roda',(.60,.60,.58),.38,.15,.55,.85),('chassi',(.026,.026,.028),.6,0,.25,.95,.12),('metal',(.33,.32,.31),.42,.85,.6,.8,.15),('aluminio',(.60,.61,.62),.28,.9,.85,.5,.05),
    ('cromo',(.80,.80,.80),.08,1,1,.25,.02),('refletor',(.88,.88,.88),.32,.7,1,0,.02),('lente',(.78,.80,.82),.1,.2,.8,.15),('laranja',(.85,.20,.01),.15,0,.8,.15),('vermelho',(.45,.006,.006),.15,0,.8,.2),
    ('vidro',(.03,.05,.05),.03,0,1,0),('vidro_claro',(.10,.11,.12),.01,0,1,0),('fresta',(.006,.006,.006),.8,0,.1,0,0),('interior',(.30,.28,.245),.8,0,.1,.12,.05),('painel',(.085,.085,.088),.7,0,.15,.12,.05),('banco',(.13,.135,.15),.9,0,.04,.25,.18),('branco',(.8,.8,.8),.5,0,.2,0,0)): acab(*a)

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
    for t in (0,.05,.32,.60,.70,.725): h.append((W,lerp(ys,ye,t)))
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
for d in doors: inset(bm,d,.004,-.006,3); inset(bm,d,.018,0,0)
for q in glass:
    for f in q: f.material_index=1
    inset(bm,q,.024,.004,2); inset(bm,q,.008,-.010,2)
obj('cabine',bm,['pintura','vidro','borracha','fresta'],'cabine',True,2)
bm=bmesh.new(); inner=[[(x*.968,.32+(y-.32)*.962,z-.02) for x,y,z in r] for r in rows]
vs,F2=grid(bm,inner,True); bm.faces.new(vs[-1]); bm.faces.new(vs[0])
bmesh.ops.delete(bm,geom=[F2[i,j] for i in (5,6,7) for j in sym(range(0,6))+sym(range(9,11))],context='FACES')
virar(obj('forro',bm,['interior'],'interior',True))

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
for k in range(-22,23):
    x=k*.036
    if abs(x)<.86: z0=max(1.08,1.07+(abs(x)+.02-.70)/.20*.40); tube('tela',[(x,cabsurf(x,z)+.018,z) for z in (z0,1.46)],.0035,'plastico','cabine',4)
for z in (1.13,1.215,1.30,1.385): patch('friso',cabsurf,[z,z+.042],lambda q:-gw(z)+.03,lambda q:gw(z)-.03,.034,'plastico',th=.03)
for s in (-1,1): tube('moldura_g',[(s*gw(z),cabsurf(gw(z),z)+.014,z) for z in zr(1.07,1.47,4)],.010,'cromo','cabine')
tube('moldura_t',[(x,cabsurf(x,1.475)+.014,1.475) for x in [gw(1.47)*k/6 for k in range(-6,7)]],.010,'cromo','cabine')
# emblema VW
EY=cabsurf(0,1.60)+.012; EM=(0,EY,1.60)
lathe('emb_fundo',[(.108,-.02),(.108,.004),(0,.004)],EM,(0,1,0),'preto','cabine')
lathe('emb_aro',[(.100,0),(.100,.014),(.116,.014),(.116,-.01)],EM,(0,1,0),'cromo','cabine')
for pts in ([(-.036,.090),(0,.022),(.036,.090)],[(-.080,.055),(-.042,-.078),(0,-.010),(.042,-.078),(.080,.055)]):
    tube('emb',[(x,EY+.010,1.60+z) for x,z in pts],.0095,'cromo','cabine',8,True)
# limpadores e painel preto sob o vidro
patch('defletor',cabsurf,[1.685,1.735],lambda z:-1.0,lambda z:1.0,.016,'plastico')
def cs(x,z): return cabsurf(max(-1.0,min(1.0,x)),z)
for x in (-.72,.14):
    tube('limpador',[(x,cs(x,1.715)+.035,1.715),(x+.22,cs(x+.22,1.765)+.040,1.765),(x+.42,cs(x+.42,1.815)+.032,1.815)],.008,'plastico','cabine')
    tube('palheta',[(x+.42+q,cs(x+.42+q,1.80+q*.06)+.016,1.80+q*.06) for q in (-.36,-.18,0,.18,.36)],.007,'borracha','cabine',6); lathe('pino',[(.018,-.02),(.018,.02),(0,.024)],(x,cs(x,1.715)+.03,1.715),(0,1,0),'plastico','cabine',14)
# quebra-sol
patch('quebra_sol',lambda x,z:cabsurf(x,2.50)+.02+(2.60-z)*.75,zr(2.44,2.60,3),lambda z:-.98,lambda z:.98,0,'plastico',th=.012)
for x in (-.75,-.25,0,.25,.75): lathe('luz_teto',[(.034,-.04),(.036,.018),(.02,.036),(0,.04)],(x,.88-.10*x*x,2.70-.05*x*x),(0,.35,1),'laranja','cabine',20)

texto('letreiro','CONSTELLATION',.060,(0,1.503,.970),(pi/2,0,pi),'cromo','cabine',.007)
for s in (-1,1):
    texto('modelo','24.250',.085,(s*1.189,.72,1.42),(pi/2,0,s*pi/2),'cromo','cabine',.003)
    for z in (1.05,2.58): tube('vinco',[(s*interp([(1.02,1.12),(1.07,1.166),(2.50,1.092),(2.60,1.057)],z),y,z) for y in (-.62,0,.66)],.004,'borracha','cabine',6)
    for k in range(5): box('grelha_col',s*1.178,-.46,1.90+.045*k,.012,.20,.016,'plastico','cabine',.004)
for z in (1.35,1.75,2.15): box('nervura',0,-.795,z,1.7,.02,.035,'pintura','cabine',.008)
box('tomada_ar',-.92,-.90,2.05,.30,.18,1.10,'plastico','cabine',.03)
for k in range(9): box('aleta',-.92,-.995,2.20+.045*k,.24,.012,.018,'preto','cabine',.003)
tube('duto',[(-.92,-.90,1.52),(-.86,-.90,1.20),(-.70,-.90,1.0)],.075,'plastico','cabine',18)

# ---------------- PARA-CHOQUE / FAROIS / DEGRAUS ----------------
path=BP+[(1.22,.85),(1.22,.66)]; full=[(-x,y) for x,y in path[1:]][::-1]+path
bm=bmesh.new(); rows=[]
for z,k in ((.36,.955),(.40,.985),(.55,1),(.80,1),(1.00,1),(1.035,.985),(1.045,.95)): rows.append([(x*k,.3+(y-.3)*k,z) for x,y in full])
grid(bm,rows); o=obj('para_choque',bm,['pintura'],'cabine',True,1); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.012
patch('entrada_ar',bumpsurf,zr(.45,.70),lambda z:-.52,lambda z:.52,.008,'preto')
patch('saia',bumpsurf,zr(.355,.415,2),lambda z:-1.12,lambda z:1.12,.004,'plastico',nx=20)
for x in (-.36,.36): patch('tampa_rebo',bumpsurf,[.74,.83],(lambda z,x=x:x-.045),(lambda z,x=x:x+.045),.008,'plastico',nx=3,th=.012)
for z in (.51,.575,.64): patch('friso_pc',bumpsurf,[z-.012,z+.012],lambda q:-.50,lambda q:.50,.022,'plastico')
patch('placa',bumpsurf,[.77,.90],lambda z:-.20,lambda z:.20,.014,'lente',nx=2,th=.01)
for s in (-1,1):
    fx0=lambda z:.60+(.95-z)*.18; fx1=lambda z:1.085
    patch('farol_fundo',bumpsurf,zr(.725,.965),(lambda z:-fx1(z)) if s<0 else fx0,(lambda z:-fx0(z)) if s<0 else fx1,.006,'preto')
    for x,r in ((.745,.088),(.945,.078)):
        d=(s*(.10 if x<.8 else .42),1,0); C=(s*x,bumpsurf(x,0)+.004,.845)
        lathe('farol',[(r,.004),(r*1.02,.016),(r*.95,.018),(r*.90,.010)],C,d,'cromo','cabine',40)
        frente(lathe('farol_r',[(r*.93,.022),(r*.78,.014),(r*.55,.009),(r*.25,.006),(0,.0055)],C,d,'refletor','cabine',32),d)
        lathe('lampada',[(.016,.005),(.016,.016),(.010,.021),(0,.022)],C,d,'lente','cabine',14)
    patch('farol_lente',bumpsurf,zr(.73,.96),(lambda z:-fx1(z)+.006) if s<0 else (lambda z:fx0(z)+.006),(lambda z:-fx0(z)-.006) if s<0 else (lambda z:fx1(z)-.006),.030,'vidro_claro',th=.004)
    for z in (.727,.963): tube('mold_f',[(s*x,bumpsurf(x,z)+.016,z) for x in [lerp(fx0(z),fx1(z),k/6) for k in range(7)]],.007,'plastico','cabine',8)
    lathe('pisca',[(.036,-.03),(.036,.012),(.02,.022),(0,.024)],(s*1.075,bumpsurf(1.075,0)+.004,.85),(s*.8,1,0),'laranja','cabine',24)
    MC=(s*.76,bumpsurf(.76,0)+.002,.55); lathe('milha',[(.062,-.03),(.066,.012),(.056,.018),(.054,.010)],MC,(s*.15,1,0),'plastico','cabine',28); frente(lathe('milha_r',[(.054,.012),(.044,.007),(.02,.004),(0,.0035)],MC,(s*.15,1,0),'refletor','cabine',24),(0,1,0)); lathe('milha_l',[(.055,.016),(.03,.020),(0,.021)],MC,(s*.15,1,0),'vidro_claro','cabine',24)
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
    o=box('espelho',s*1.40,1.10,1.98,.24,.13,.72,'plastico','cabine',.05); o.modifiers['b'].segments=5; [setattr(p,'use_smooth',True) for p in o.data.polygons]
    box('espelho_g',s*1.40,1.033,2.06,.20,.005,.44,'cromo','cabine',.002); box('espelho_p',s*1.40,1.033,1.73,.20,.005,.15,'cromo','cabine',.002)
box('esp_frontal',.98,1.36,2.44,.24,.06,.14,'plastico','cabine',.025); tube('braco_fr',[(.98,1.36,2.50),(.92,1.18,2.56),(.88,1.02,2.60)],.012,'plastico','cabine')
for x in (-.45,.45): lathe('buzina',[(.018,-.35),(.022,-.05),(.05,.10),(.062,.12),(.05,.11),(0,.02)],(x,.20,2.80),(0,1,0),'cromo','cabine',24); box('sup_buz',x,.05,2.765,.03,.05,.05,'plastico','cabine')

# ---------------- INTERIOR ----------------
def fofo(*a,**k):
    o=box(*a,**k); o.modifiers['b'].segments=4
    for p in o.data.polygons: p.use_smooth=True
    return o
fofo('painel',0,.98,1.66,2.12,.44,.26,'painel','interior',.06); fofo('capuz',-.62,.955,1.838,.60,.26,.04,'painel','interior',.022); fofo('painel_inst',-.62,.90,1.76,.56,.20,.13,'painel','interior',.03)
fofo('console',.0,.70,1.50,.44,.30,.42,'painel','interior',.05); box('assoalho',0,.30,1.10,2.16,1.95,.03,'borracha','interior'); fofo('tunel',0,.0,1.24,.62,1.3,.28,'interior','interior',.07)
for x in (-.95,-.22,.22,.62,.95):
    lathe('difusor',[(.045,.0),(.052,.006),(.045,.010),(.040,-.004),(0,-.006)],(x,.758,1.70),(0,-1,0),'plastico','interior',24)
    for k in (-1,0,1): box('aleta',x,.752,1.70+.02*k,.07,.006,.004,'preto','interior',.001)
fofo('radio',0,.548,1.62,.20,.012,.06,'preto','interior',.004); box('visor',0,.541,1.628,.10,.004,.022,'lente','interior',.001)
for i in range(4):
    for j in range(2): box('botao',-.09+.06*i,.548,1.55-.035*j,.045,.014,.024,'plastico','interior',.004)
fofo('porta_luvas',.66,.757,1.60,.50,.012,.10,'painel','interior',.004)
for s in (-1,1):
    fofo('porta_int',s*1.10,.30,1.38,.05,1.05,.46,'interior','interior',.02); fofo('apoio_braco',s*1.05,.30,1.52,.09,.55,.06,'painel','interior',.025); tube('puxador',[(s*1.05,.62,1.46),(s*1.01,.66,1.50),(s*1.05,.70,1.54)],.010,'plastico','interior',8)
    fofo('peitoril',s*1.092,.31,1.728,.115,1.36,.085,'painel','interior',.018)
    fofo('parassol',s*.55,.78,2.535,.70,.022,.17,'interior','interior',.010,Matrix.Rotation(-1.25,4,'X'))
    x=s*.62
    fofo('banco',x,.12,1.60,.36,.50,.13,'banco','interior',.05); fofo('encosto',x,-.15,1.93,.34,.11,.60,'banco','interior',.05,Matrix.Rotation(-.12,4,'X'))
    for q in (-1,1): fofo('aba',x+q*.21,.12,1.625,.11,.48,.15,'banco','interior',.045); fofo('aba_e',x+q*.20,-.12,1.90,.10,.15,.52,'banco','interior',.045,Matrix.Rotation(-.12,4,'X'))
    fofo('apoio',x,-.205,2.32,.27,.10,.17,'banco','interior',.04); box('base_banco',x,.12,1.33,.40,.42,.40,'plastico','interior',.03)
    for q in (-1,1): tube('haste',[(x+q*.06,-.19,2.16),(x+q*.06,-.20,2.27)],.008,'metal','interior',8)
    tube('cinto',[(x+s*.30,-.28,2.35),(x+s*.27,-.22,1.95),(x+s*.27,-.02,1.50)],.014,'preto','interior',6)
fofo('cama',0,-.52,1.50,2.10,.44,.16,'banco','interior',.06); fofo('travesseiro',-.75,-.52,1.62,.45,.32,.10,'interior','interior',.045)
for x,z in ((-.80,1.28),(-.66,1.28),(-.50,1.26)): box('pedal',x,.98,z,.07,.02,.10,'metal','interior',.006,Matrix.Rotation(.5,4,'X'))
W=Vector((-.62,.62,1.87)); ax=Vector((0,-.42,.91)).normalized(); u=Vector((1,0,0)); v=ax.cross(u)
bm=bmesh.new(); rows=[]
for i in range(41):
    d=u*math.cos(2*pi*i/40)+v*math.sin(2*pi*i/40); rows.append([W+d*(.225+.014*math.cos(2*pi*k/10))+ax*.014*math.sin(2*pi*k/10) for k in range(10)])
grid(bm,rows,True); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); obj('volante',bm,['preto'],'volante')
for a in (0,pi,-pi/2): tube('raio',[W,W+(u*math.cos(a)+v*math.sin(a))*.225],.015,'preto','volante')
lathe('miolo',[(0,-.03),(.07,-.03),(.07,.012),(0,.02)],W,ax,'preto','volante',28); tube('coluna',[W-ax*.02,W-ax*.45],.035,'plastico','interior')
for x,maxi in ((-.72,12),(-.52,6)):
    y=.796; lathe('relogio',[(0,0),(.062,0),(.062,.008),(.069,.008),(.069,-.01)],(x,y,1.765),(0,-1,0),'preto','interior',32); lathe('aro_rel',[(.066,.007),(.069,.011),(.072,.007)],(x,y,1.765),(0,-1,0),'cromo','interior',32)
    for k in range(maxi*2+1):
        a=math.radians(220-260*k/(maxi*2)); L=.012 if k%2==0 else .006; q=.056-L/2
        box('traco',x+q*math.cos(a),y-.002,1.765+q*math.sin(a),L,.002,.0022,'branco','interior',0,Matrix.Rotation(-a,4,'Y'))
        if k%2==0 and (maxi<10 or k%4==0): texto('num',str(k//2*(10 if maxi>10 else 5)),.0125,(x+.037*math.cos(a),y-.0025,1.765+.037*math.sin(a)),(pi/2,0,0),'branco','interior',.0003)
    tube('ponteiro',[(x,y-.006,1.765),(x-.036,y-.006,1.735)],.0016,'vermelho','interior',6); lathe('eixo_p',[(.007,0),(.007,.008),(0,.009)],(x,y,1.765),(0,-1,0),'plastico','interior',14)
box('visor_c',-.62,.797,1.735,.045,.003,.05,'lente','interior',.002)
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
for i,m in enumerate(('vermelho','preto','laranja')):
    x=-.16+.16*i; pts=[(x,-.80,1.62),(x,-.92,1.60)]
    for k in range(12*7+1): t=k/84; a=2*pi*k/7; pts.append((x+.034*math.cos(a),-1.0-1.15*t,1.52-.28*math.sin(pi*t)-.10*t+.034*math.sin(a)))
    pts+=[(x,-2.30,1.36),(x,-2.9,1.10),(x,-3.3,1.0)]; tube('espiral',pts,.0085,m,'chassi',6,True); lathe('engate',[(0,-.03),(.024,-.03),(.024,.03),(0,.03)],(x,-.80,1.62),(0,1,0),'metal','cabine',12)
for s in (-1,1):
    for k in range(26):
        for z in (.76,.88): lathe('paraf',[(.014,0),(.014,.010),(0,.012)],(s*.458,1.0-.26*k,z),(s,0,0),'metal','chassi',6)
    for y0 in (0,E2,E3): lathe('camara',[(0,-.09),(.07,-.09),(.085,-.05),(.085,-.01),(.092,0),(.085,.01),(.085,.05),(.06,.10),(0,.10)],(s*.66,y0-.20,.60),(0,1,.25),'chassi','chassi',18)
    for y0 in (E2,E3): lathe('tambor',[(0,-.10),(.20,-.10),(.205,.08),(0,.08)],(s*.60,y0,R),(s,0,0),'metal','chassi',32)
    for y in (-3.0,-5.45): lathe('reflet',[(.03,0),(.03,.008),(0,.010)],(s*.459,y,.82),(s,0,0),'laranja','chassi',16)
box('plataforma',0,-1.55,.965,.86,1.35,.012,'aluminio','chassi',.003)
for i in range(13):
    for j in range(20): box('xadrez',-.39+.065*i,-2.18+.066*j,.973,.034,.007,.004,'aluminio','chassi',0,Matrix.Rotation(.78 if (i+j)%2 else -.78,4,'Z'))

# ---------------- RODAS ----------------
def wheel(x,y,s,rear,c):
    def one(xc,f):
        w=.135; t=[(.292,-w*.85),(.33,-w*1.02),(.41,-w*1.05),(.472,-w*.95),(.497,-w*.82)]
        for q in (-.06,-.02,.02,.06): t+=[(.504,q-.011),(.493,q-.007),(.493,q+.007),(.504,q+.011)]
        t+=[(.497,w*.82),(.472,w*.95),(.41,w*1.05),(.33,w*1.02),(.292,w*.85)]
        bm=bmesh.new(); SG=108; rows=[]
        for i,(rr,off) in enumerate(t):
            ln=[]
            for k in range(SG):
                rad=rr
                if rr>.4965 and abs(off)>.09 and k%3==0: rad-=.014                       # ombro
                if rear and rr>.500 and abs(off)<.08 and (k+(2 if off>0 else 0))%4==0: rad-=.010  # blocos de tracao
                a=2*pi*(k+(off*14 if rr>.49 else 0))/SG; ln.append((xc+s*off,y+rad*math.cos(a),R+rad*math.sin(a)))
            rows.append(ln)
        grid(bm,rows,True); o=obj('pneu',bm,['pneu'],c+'_pneu',True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(38)
        for f2 in (-1,1): lathe('filete',[(.352,f2*w*1.035),(.356,f2*w*1.062),(.360,f2*w*1.045)],(xc,y,R),(s,0,0),'pneu',c+'_pneu',56)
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
piv={'volante':W}; TAM={'cabine':('cabine',2048),'interior':('interior',2048),'volante':('volante',256),'chassi':('chassi',2048)}
for n,x,y in (('diant',XF,0),('tras',XT,E2),('truque',XT,E3)):
    for q,l in ((1,'dir'),(-1,'esq')): piv['roda_%s_%s'%(n,l)]=(q*x,y,R)
for n,x,y in (('diant',XF,0),('tras',XT,E2)):
    wheel(x,y,1,n!='diant','roda_%s_dir'%n)
    for pt,res in (('pneu',1024),('disco',512),('cubo',256),('porcas',256)): TAM['roda_%s_dir_%s'%(n,pt)]=('%s_%s'%(n,pt),res)
EYE=(-.62,.16,2.30)
CAM={'frente34':((4.4,5.9,1.75),(.1,-.9,1.30),38),'lateral':((-12.5,-2.1,1.5),(0,-2.1,1.35),55),'traseira34':((-5.0,-9.6,2.9),(0,-2.7,1.05),45),'frente':((.6,8.5,1.5),(0,0,1.45),65),'motorista':(EYE,(-.50,3,1.72),20),'painel':((-.25,-.10,2.22),(-.52,.9,1.70),20),'detalhe':((2.6,3.3,1.15),(.75,1.0,.95),42)}
if __name__=='__main__':
    if '--so-render' not in sys.argv: finalizar(AQUI,'vw_24250',piv,TAM,{'roda_diant_esq':'roda_diant_dir','roda_tras_esq':'roda_tras_dir','roda_truque_dir':'roda_tras_dir','roda_truque_esq':'roda_tras_dir'})
    quais=[a[9:] for a in sys.argv if a.startswith('--render=')]
    if quais: cena(os.path.join(AQUI,'vw_24250.blend'),AQUI,[(n,*CAM[n]) for n in quais[0].split(',')])
