"""Mercedes L-1113 cavalo 4x2 - modelo procedural. X=direita, Y=frente, Z=cima, metros.
Origem no chao, sob o eixo dianteiro. Uso: python modelo.py [pasta_saida] [--render]"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
args=[a for a in sys.argv[1:] if not a.startswith('--')]
OUT=os.path.abspath(args[0]) if args else os.getcwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
pi=math.pi; R=0.51; REAR=-3.6
MAT={}
def mat(n,c,rough=.5,metal=0,alpha=1,emit=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    def s(keys,v):
        for k in keys:
            if k in b.inputs: b.inputs[k].default_value=v; return
    s(['Base Color'],(*c,1)); s(['Roughness'],rough); s(['Metallic'],metal); s(['Alpha'],alpha)
    s(['Coat Weight','Clearcoat'],coat); m.diffuse_color=(*c,alpha); MAT[n]=m
mat('pintura',(.012,.10,.32),.28,0,1,0,.8); mat('pintura_branca',(.75,.73,.66),.35,0,1,0,.5)
mat('cromo',(.8,.8,.8),.12,1); mat('vidro',(.03,.05,.05),.03,0,.35); mat('borracha',(.012,.012,.012),.7)
mat('pneu',(.018,.018,.018),.85); mat('roda',(.62,.61,.57),.4); mat('chassi',(.02,.02,.022),.55)
mat('lente',(.85,.88,.9),.08,.3); mat('laranja',(.9,.22,.01),.2); mat('vermelho',(.5,.005,.005),.2)
mat('interior',(.16,.14,.11),.8); mat('banco',(.09,.035,.015),.6); mat('metal',(.35,.35,.36),.35,.9)
mat('preto',(.004,.004,.004),.9)
COL={}
def col(n):
    if n not in COL:
        COL[n]=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(COL[n])
    return COL[n]
def obj(name,bm,mats,c,smooth=True,sub=0,bevel=0):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(MAT[m])
    for p in me.polygons: p.use_smooth=smooth
    o=bpy.data.objects.new(name,me); col(c).objects.link(o)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(40)
    if sub:
        s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def grid(bm,rows,closed=False,mi=0):
    vs=[[bm.verts.new(p) for p in r] for r in rows]; F={}
    n=len(rows[0])
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            k=(j+1)%n
            f=bm.faces.new((vs[i][j],vs[i][k],vs[i+1][k],vs[i+1][j])); f.material_index=mi; F[i,j]=f
    return vs,F
def box(name,cx,cy,cz,sx,sy,sz,m,c,bevel=.008,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    M=Matrix.Translation((cx,cy,cz))@(rot or Matrix())@Matrix.Diagonal((sx,sy,sz,1))
    bm.transform(M); return obj(name,bm,[m],c,False,0,bevel)
def lathe(name,prof,center,axis,m,c,seg=40,mats=None,sharp=False):
    """prof: lista (raio, deslocamento no eixo[, indice material])"""
    bm=bmesh.new(); rows=[]
    ax=Vector(axis).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); C=Vector(center)
    for p in prof:
        r=max(p[0],.0004); rows.append([C+ax*p[1]+(u*math.cos(2*pi*k/seg)+w*math.sin(2*pi*k/seg))*r for k in range(seg)])
    vs,F=grid(bm,rows,True)
    for (i,j),f in F.items():
        if len(prof[i])>2: f.material_index=prof[i][2]
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0009)
    o=obj(name,bm,mats or [m],c,True)
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(35); return o
def tube(name,pts,r,m,c,seg=12,sharp=False):
    """tubo ao longo de pontos (suavizado por Catmull-Rom)"""
    P=[Vector(p) for p in pts]
    if len(P)>2 and not sharp:
        Q=[]; E=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
        for i in range(1,len(E)-2):
            for t in (0,.2,.4,.6,.8):
                a,b,d,e=E[i-1:i+3]
                Q.append(.5*((2*b)+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t**3))
        P=Q+[P[-1]]
    bm=bmesh.new(); rows=[]; n=None
    for i,p in enumerate(P):
        T=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        n=T.orthogonal().normalized() if n is None else (n-T*n.dot(T)).normalized()
        b=T.cross(n); rows.append([p+(n*math.cos(2*pi*k/seg)+b*math.sin(2*pi*k/seg))*r for k in range(seg)])
    vs,_=grid(bm,rows,True); bm.faces.new(vs[0]); bm.faces.new(vs[-1]); return obj(name,bm,[m],c)
def lerp(a,b,t): return a+(b-a)*t

# ---------------- CABINE ----------------
#   z, meia-largura, frente y, traseira y, raio canto diant., raio tras., curvatura do para-brisa
RW=[(.93,.96,-.44,-1.80,.10,.10,.02),(.98,1.02,-.42,-1.83,.12,.12,.03),(1.22,1.07,-.41,-1.85,.15,.14,.05),
    (1.45,1.08,-.42,-1.86,.18,.15,.07),(1.60,1.065,-.45,-1.86,.21,.16,.09),(1.67,1.045,-.475,-1.855,.23,.17,.10),
    (1.86,1.01,-.54,-1.84,.25,.18,.11),(2.06,.97,-.615,-1.82,.26,.19,.11),(2.20,.935,-.675,-1.80,.27,.20,.11),
    (2.29,.89,-.735,-1.77,.28,.21,.11),(2.36,.80,-.83,-1.70,.28,.22,.10),(2.405,.62,-1.0,-1.56,.25,.20,.06),(2.42,.32,-1.17,-1.40,.1,.1,.0)]
def ring(r):
    z,W,yf,yr,rf,rr,bow=r; h=[]
    for t in (0,.3,.6,.85): h.append(((W-rf)*t,yf-bow*.55*t*t))
    y0=yf-bow*.55
    for a in (0,22,45,68): h.append((W-rf+rf*math.sin(math.radians(a)),y0-rf*(1-math.cos(math.radians(a)))))
    ys=y0-rf; ye=yr+rr
    for t in (0,.07,.42,.85,.93): h.append((W,lerp(ys,ye,t)))
    for a in (0,30,60,90): h.append((W-rr+rr*math.cos(math.radians(a)),ye-rr*math.sin(math.radians(a))))
    for t in (.62,.3,0): h.append(((W-rr)*t,yr))
    L=[(-x,y,z) for x,y in h[1:-1]][::-1]
    return [(x,y,z) for x,y in h]+L
rows=[ring(r) for r in RW]; NC=len(rows[0]); HALF=(NC+2)//2
bm=bmesh.new(); vs,F=grid(bm,rows,True); bm.faces.new(vs[-1])
def sym(js): return list(js)+[NC-1-j for j in js]
glass=[[F[i,j] for i in (5,6,7) for j in sym(range(0,6))],
       [F[i,j] for i in (5,6,7) for j in range(9,11)],[F[i,j] for i in (5,6,7) for j in sym(range(9,11))[2:]],
       [F[i,j] for i in (5,6,7) for j in sym(range(17,19))]]
doors=[[F[i,j] for i in range(1,8) for j in range(8,12)],[F[i,j] for i in range(1,8) for j in sym(range(8,12))[4:]]]
white=[f for (i,j),f in F.items() if i>=8]+[f for f in bm.faces if len(f.verts)>4]
for f in white: f.material_index=3
def inset(fs,th,dp,mi):
    r=bmesh.ops.inset_region(bm,faces=fs,thickness=th,depth=dp,use_even_offset=True)
    for f in r['faces']: f.material_index=mi
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
for d in doors: inset(d,.0035,-.004,2)
for g in glass:
    for f in g: f.material_index=1
    inset(g,.022,.004,2); inset(g,.008,-.010,2)
cab=obj('cabine',bm,['pintura','vidro','borracha','pintura_branca'],'cabine',True,2)
# forro interno
bm=bmesh.new(); inner=[[(x*.965,-1.13+(y+1.13)*.955,z-.02) for x,y,z in r] for r in rows]
vs,F2=grid(bm,inner,True); bm.faces.new(vs[-1]); bm.faces.new(vs[0])
kill=[F2[i,j] for i in (5,6,7) for j in sym(range(0,6))+sym(range(9,11))+sym(range(17,19))]
bmesh.ops.delete(bm,geom=kill,context='FACES')
o=obj('forro',bm,['interior'],'interior',True)
for p in o.data.polygons: p.flip()   # visivel por dentro da cabine

# ---------------- CAPO ----------------
def hoodsec(y,w,top,bot,n=2.7,k=18):
    s=[]
    for i in range(k+1):
        a=pi*i/k; c,sn=math.cos(a),math.sin(a)
        s.append((w*math.copysign(abs(c)**(2/n),c),y,bot+(top-bot)*abs(sn)**(2/n)))
    return s
H=[(-.52,.80,1.665,.9),(-.40,.765,1.66,.9),(-.2,.715,1.645,.9),(.05,.665,1.62,.9),(.3,.625,1.585,.9),(.48,.60,1.545,.9),(.58,.585,1.505,.9),(.645,.565,1.46,.92),(.665,.53,1.41,.95)]
bm=bmesh.new(); vs,_=grid(bm,[hoodsec(*h) for h in H]); bm.faces.new(vs[-1])
obj('capo',bm,['pintura'],'cabine',True,1)
tube('friso_capo',[(0,y,hoodsec(y,w,t,b)[9][2]+.003) for y,w,t,b in H[1:-1]],.008,'cromo','cabine')
for s in (-1,1):
    for k in range(7): box('grelha_lat',s*(.688-.0098*k),-.10+.045*k,1.27,.012,.018,.20,'borracha','cabine',.003)
    pts=[]
    for y,w,t,b in H[1:-1]: pts.append((s*(w+.004),y,1.10))
    tube('friso_lat',pts,.007,'cromo','cabine')

# ---------------- GRADE ----------------
def rrect(w,h,r,y,z,seg=6):
    p=[]
    for cx,cz,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for k in range(seg+1):
            a=math.radians(a0+90*k/seg); p.append((cx+r*math.cos(a),y,z+cz+r*math.sin(a)))
    return p
bm=bmesh.new(); vs,_=grid(bm,[rrect(.60,.245,.12,.60,1.13),rrect(.60,.245,.12,.735,1.13),rrect(.575,.22,.10,.76,1.13),rrect(.545,.19,.08,.755,1.13),rrect(.54,.185,.08,.70,1.13)],True)
bm.faces.new(vs[-1]).material_index=1
obj('moldura_grade',bm,['pintura','preto'],'cabine',True)
for k in range(6):
    z=.985+.058*k; hw=.535 if 0<k<5 else .50
    box('friso_grade',0,.742,z,hw*2,.026,.020,'cromo','cabine',.006)
bm=bmesh.new(); vs,_=grid(bm,[rrect(.556,.201,.09,.748,1.13),rrect(.563,.208,.095,.772,1.13),rrect(.572,.217,.10,.765,1.13)],True); obj('aro_grade',bm,['cromo'],'cabine')
# emblema
lathe('emblema_aro',[(.098,0),(.098,.016),(.112,.016),(.112,0),(.098,0)],(0,.758,1.13),(0,1,0),'cromo','cabine')
bm=bmesh.new(); c0=bm.verts.new((0,.782,1.13)); O=[]
for k in range(6):
    a=pi/2+k*pi/3; r=.102 if k%2==0 else .017; O.append(bm.verts.new((r*math.cos(a),.764,1.13+r*math.sin(a))))
for k in range(6): bm.faces.new((c0,O[k],O[(k+1)%6]))
obj('emblema',bm,['cromo'],'cabine',False)

# ---------------- PARA-LAMAS / FAROIS ----------------
def fender(s):
    path=[(.80,.70),(.825,.86),(.82,1.02),(.77,1.15),(.66,1.235),(.48,1.285),(.27,1.30),(.05,1.285),(-.16,1.235),(-.34,1.15),(-.48,1.03),(-.58,.88),(-.66,.72),(-.76,.62)]
    C=Vector((0,.62)); prof=[(.605,.0),(.74,.0),(.90,-.012),(1.02,-.045),(1.10,-.105),(1.135,-.18),(1.135,-.225),(1.11,-.225)]
    rows=[]
    for i,p in enumerate(path):
        a=Vector(path[max(i-1,0)]); b=Vector(path[min(i+1,len(path)-1)]); t=(b-a).normalized(); n=Vector((t.y,-t.x))
        if n.dot(Vector(p)-Vector((0,.6)))<0: n=-n
        k=1 if i<11 else (.75,.45,.25)[i-11]
        rows.append([(s*x,p[0]+n.x*d*k,p[1]+n.y*d*k) for x,d in prof])
    bm=bmesh.new(); grid(bm,rows); o=obj('para_lama',bm,['pintura'],'cabine',True,2)
    m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.012; m.offset=-1
    # farol
    c=(s*.845,.80,1.03); d=(0,1,0)
    lathe('farol',[(.155,-.12),(.152,.0),(.142,.028),(.128,.036),(.120,.026)],c,d,'cromo','cabine')
    lathe('lente_farol',[(.122,.024),(.10,.042),(.06,.054),(0,.058)],c,d,'lente','cabine')
    lathe('pisca',[(.05,-.03),(.052,.02),(.044,.032)],(s*.85,.60,1.265),(0,.25,1),'cromo','cabine',24)
    lathe('lente_pisca',[(.046,.02),(.042,.055),(.025,.075),(0,.08)],(s*.85,.60,1.265),(0,.25,1),'laranja','cabine',24)
    # estribo
    box('estribo',s*.99,-.98,.60,.27,.62,.035,'chassi','cabine',.01)
    box('estribo_saia',s*.93,-1.06,.77,.05,.82,.33,'pintura','cabine',.02)
    for k in range(5): box('frisos_estribo',s*.99,-1.2+.11*k,.622,.24,.03,.012,'metal','cabine',.003)
    # macaneta, dobradicas, espelho, limpador
    tube('macaneta',[(s*1.075,-1.50,1.52),(s*1.115,-1.49,1.52),(s*1.115,-1.36,1.52)],.011,'cromo','cabine')
    for z in (1.12,1.50): box('dobradica',s*1.083,-.735,z,.03,.05,.07,'pintura','cabine',.01)
    tube('braco_esp',[(s*1.04,-.70,1.62),(s*1.24,-.60,1.66),(s*1.27,-.58,1.80),(s*1.27,-.58,2.08),(s*1.14,-.70,2.17),(s*.93,-.92,2.13)],.010,'metal','cabine')
    box('espelho',s*1.29,-.595,1.90,.17,.035,.32,'chassi','cabine',.016)
    box('espelho_vidro',s*1.29,-.614,1.90,.145,.004,.29,'lente','cabine',.002)
    tube('limpador',[(s*.12,-.445,1.665),(s*.26,-.49,1.78),(s*.42,-.555,1.93)],.007,'chassi','cabine')
for s in (-1,1): fender(s)
box('saia_frontal',0,.735,.80,1.5,.05,.18,'pintura','cabine',.02)
# para-choque
bm=bmesh.new(); rows=[]
for x in [-1.16,-1.15,-1.08,-.9,-.5,0,.5,.9,1.08,1.15,1.16]:
    y=.97-.10*(abs(x)/1.16)**4-(.07 if abs(x)>1.155 else 0)
    rows.append([(x,y-.05,.56),(x,y-.006,.565),(x,y,.59),(x,y,.76),(x,y-.006,.785),(x,y-.05,.79)])
grid(bm,rows); o=obj('para_choque',bm,['pintura_branca'],'chassi',True); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.01
box('placa',0,.978,.67,.40,.008,.13,'lente','chassi',.003)
for s in (-1,1):
    box('sup_parachoque',s*.42,.80,.68,.07,.30,.14,'chassi','chassi')
    lathe('gancho',[(.0,.0),(.035,.0),(.035,.02),(0,.02)],(s*.42,.965,.67),(0,1,0),'metal','chassi',16)
for x in (-.55,-.0,.55): lathe('luz_teto',[(.035,-.03),(.036,.02),(.02,.04),(0,.045)],(x,-.92+.06*(x==0),2.365+.018*(x==0)),(0,.3,1),'laranja','cabine',20)

# ---------------- INTERIOR ----------------
box('painel',0,-.80,1.49,1.80,.24,.24,'interior','interior',.04)
box('assoalho',0,-1.12,.96,1.90,1.30,.03,'borracha','interior')
for x,w in ((-.50,.55),(.42,.95)):
    box('banco',x,-1.35,1.28,w,.50,.16,'banco','interior',.05)
    box('encosto',x,-1.62,1.62,w,.13,.60,'banco','interior',.05,Matrix.Rotation(-.12,4,'X'))
    box('base_banco',x,-1.35,1.08,w*.8,.42,.24,'chassi','interior')
W=Vector((-.50,-1.06,1.62)); ax=Vector((0,-.62,.78)).normalized(); u=Vector((1,0,0)); v=ax.cross(u)
bm=bmesh.new(); rows=[]
for i in range(40):
    a=2*pi*i/40; d=u*math.cos(a)+v*math.sin(a); rows.append([W+d*(.235+.014*math.cos(2*pi*k/10))+ax*.014*math.sin(2*pi*k/10) for k in range(10)])
rows.append(rows[0]); grid(bm,rows,True); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); obj('volante',bm,['preto'],'volante')
for a in (0,pi): tube('raio',[W,W+(u*math.cos(a)+v*math.sin(a))*.235],.012,'preto','volante')
lathe('miolo',[(.0,-.03),(.05,-.03),(.05,.02),(0,.03)],W,ax,'preto','volante',24)
tube('coluna',[W-ax*.02,W-ax*.5],.025,'chassi','interior')
for x in (-.62,-.38): lathe('relogio',[(.0,0),(.068,0),(.068,.014),(.076,.014),(.076,0)],(x,-.922,1.52),(0,-1,0),'lente','interior',28)
tube('alavanca',[(-.08,-.75,.98),(-.09,-.85,1.25),(-.10,-.95,1.42)],.011,'metal','interior')
lathe('bola',[(0,-.03),(.022,-.02),(.03,0),(.022,.02),(0,.03)],(-.10,-.955,1.44),(0,0,1),'preto','interior',16)

# ---------------- CHASSI ----------------
for s in (-1,1):
    box('longarina',s*.42,-1.78,.80,.07,5.05,.22,'chassi','chassi',.012)
    # feixes de mola
    for y0 in (0,REAR):
        for k in range(5):
            L=1.30-.2*k; tube('mola',[(s*.50,y0-L/2,.72-.03*k+.0),(s*.50,y0,.60-.022*k),(s*.50,y0+L/2,.72-.03*k)],.013,'chassi','chassi',6)
for y in (-.9,-1.9,-2.8,-4.25): box('travessa',0,y,.80,.80,.09,.15,'chassi','chassi')
tube('eixo_diant',[(-.92,0,R),(-.55,0,.47),(0,0,.43),(.55,0,.47),(.92,0,R)],.05,'chassi','chassi')
tube('eixo_tras',[(-.95,REAR,R),(0,REAR,R),(.95,REAR,R)],.085,'chassi','chassi',16)
lathe('diferencial',[(0,-.19),(.13,-.17),(.21,-.07),(.21,.07),(.13,.17),(0,.19)],(0,REAR,R),(0,1,0),'chassi','chassi',28)
tube('carda',[(0,-1.1,.72),(0,REAR+.2,.54)],.045,'metal','chassi')
box('motor',0,-.02,.93,.55,1.05,.55,'chassi','chassi',.05); box('cambio',0,-.82,.78,.36,.6,.34,'metal','chassi',.05)
box('radiador',0,.56,1.05,.9,.08,.5,'preto','chassi')
# tanque cilindrico, baterias, ar
lathe('tanque',[(0,-.50),(.23,-.50),(.265,-.47),(.265,.47),(.23,.50),(0,.50)],(-.80,-2.33,.68),(0,1,0),'pintura_branca','chassi',40)
for y in (-2.62,-2.04): lathe('cinta',[(.270,-.025),(.274,-.025),(.274,.025),(.270,.025)],(-.80,y,.68),(0,1,0),'chassi','chassi',40)
lathe('tampa',[(.055,0),(.055,.05),(0,.055)],(-.86,-2.2,.93),(-.15,0,1),'cromo','chassi',24)
box('baterias',.78,-2.08,.70,.44,.50,.38,'chassi','chassi',.02)
for y in (-2.62,-2.92): lathe('reservatorio',[(0,-.24),(.10,-.23),(.125,-.19),(.125,.19),(.10,.23),(0,.24)],(.76,y,.76),(1,0,0),'chassi','chassi',28)
tube('escape',[(.38,-.4,.72),(.55,-1.2,.62),(.62,-1.85,.60),(.72,-1.92,.95),(.72,-1.96,1.4),(.72,-1.96,2.55)],.045,'metal','chassi',16)
lathe('silencioso',[(.05,-.42),(.10,-.38),(.10,.38),(.05,.42)],(.72,-1.96,1.62),(0,0,1),'metal','chassi',28)
# quinta roda
box('mesa',0,REAR+.12,.955,.98,.92,.05,'chassi','chassi')
bm=bmesh.new(); prof=[(.44,-.32),(.44,.12),(.36,.30),(.20,.38),(-.20,.38),(-.36,.30),(-.44,.12),(-.44,-.32),(-.30,-.52),(-.10,-.44),(-.04,-.06),(.04,-.06),(.10,-.44),(.30,-.52)]
a=[bm.verts.new((x,REAR+.15+y,1.07)) for x,y in prof]; f=bm.faces.new(a)
e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)],vec=(0,0,.05))
obj('quinta_roda',bm,['metal'],'chassi',False,0,.01)
for s in (-1,1): box('sup_quinta',s*.34,REAR+.15,1.02,.06,.34,.10,'chassi','chassi')
# para-lamas traseiros
for s in (-1,1):
    bm=bmesh.new(); rows=[]
    for k in range(17):
        a=math.radians(8+164*k/16); r=.625
        rows.append([(s*x,REAR+math.cos(a)*(r+d),R+.03+math.sin(a)*(r+d)) for x,d in ((.60,-.03),(.61,0),(1.15,0),(1.17,-.012),(1.17,-.05))])
    grid(bm,rows); o=obj('para_lama_tras',bm,['chassi'],'chassi'); m=o.modifiers.new('sol','SOLIDIFY'); m.thickness=.008
    tube('sup_plama',[(s*.45,REAR+.0,.88),(s*.62,REAR,1.13),(s*1.1,REAR,1.13)],.016,'chassi','chassi',8)
    box('parabarro',s*.88,REAR-.63,.42,.52,.012,.42,'borracha','chassi',.004)
    box('lanterna',s*.78,-4.33,.72,.36,.06,.13,'chassi','chassi',.012)
    box('lanterna_v',s*.71,-4.363,.72,.17,.02,.10,'vermelho','chassi',.008)
    box('lanterna_l',s*.87,-4.363,.72,.12,.02,.10,'laranja','chassi',.008)
box('travessa_tras',0,-4.31,.78,1.3,.07,.17,'chassi','chassi')
# mangueiras
for x,m in ((-.12,'vermelho'),(0,'preto'),(.12,'laranja')): tube('mangueira',[(x,-1.92,1.45),(x,-2.15,1.25),(x*1.3,-2.45,1.10),(x*1.5,-2.75,1.18),(x,-2.95,1.02)],.013,m,'chassi',8)

# ---------------- RODAS ----------------
def wheel(name,x,y,s,rear,c):
    def one(xc,face):
        w=.125; t=[(.262,-w*.85),(.30,-w),(.40,-w*1.06),(.475,-w*.95),(.502,-w*.80)]
        for g in (-.045,.0,.045): t+=[(.508,g-.012),(.496,g-.008),(.496,g+.008),(.508,g+.012)]
        t+=[(.502,w*.80),(.475,w*.95),(.40,w*1.06),(.30,w),(.262,w*.85)]
        lathe(name+'_pneu',t,(xc,y,R),(s,0,0),'pneu',c+'_pneu',56)
        f=face
        lathe(name+'_aro',[(.262,-.115),(.275,-.12),(.275,-.105),(.245,-.09),(.235,0),(.245,.09),(.275,.105),(.275,.12),(.262,.115)],(xc,y,R),(s,0,0),'roda',c+'_disco',48)
        lathe(name+'_disco',[(.238,f*.02),(.21,f*.055),(.165,f*.085),(.12,f*.085),(0,f*.085)],(xc,y,R),(s,0,0),'roda',c+'_disco',48)
        for k in range(8):
            a=2*pi*k/8; lathe(name+'_furo',[(.026,f*.0),(.026,f*.004),(0,f*.004)],(xc+s*f*.066,y+.193*math.cos(a),R+.193*math.sin(a)),(s,0,0),'preto',c+'_disco',16)
    if rear:
        one(x,-1); one(x-s*.30,1); f=-.085
    else: one(x,1); f=.085
    hx=x+s*f
    for k in range(8):
        a=2*pi*(k+.5)/8; lathe(name+'_porca',[(.015,0),(.015,.028),(.009,.04),(0,.04)],(hx,y+.14*math.cos(a),R+.14*math.sin(a)),(s,0,0),'metal',c+'_porcas',6)
    d=.16 if rear else .07
    lathe(name+'_cubo',[(.095,0),(.09,d*.7),(.075,d),(0,d+.005)],(hx,y,R),(s,0,0),'roda',c+'_cubo',28)
for s,l in ((-1,'esq'),(1,'dir')):
    wheel('roda_diant_'+l,s*.97,0,s,False,'roda_diant_'+l)
    wheel('roda_tras_'+l,s*1.03,REAR,s,True,'roda_tras_'+l)

# ---------------- FINALIZACAO: aplica modificadores, UV cubica, junta por grupo ----------------
dg=bpy.context.evaluated_depsgraph_get(); tot=0
for cn,c in COL.items():
    bmj=bmesh.new(); names=[]; 
    for o in list(c.objects):
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev)
        ms=[m.name for m in me.materials]
        for m in ms:
            if m not in names: names.append(m)
        rm=[names.index(m) for m in ms]
        idx=[0]*len(me.polygons); me.polygons.foreach_get('material_index',idx); me.polygons.foreach_set('material_index',[rm[i] for i in idx])
        bmj.from_mesh(me); bpy.data.objects.remove(o)
    bmesh.ops.triangulate(bmj,faces=[f for f in bmj.faces if len(f.verts)>4])
    uv=bmj.loops.layers.uv.new('UV')
    for f in bmj.faces:
        n=f.normal; k=max(range(3),key=lambda i:abs(n[i])); a,b=[(1,2),(0,2),(0,1)][k]
        for l in f.loops: l[uv].uv=(l.vert.co[a]*.5,l.vert.co[b]*.5)
    piv=Vector((0,0,0))
    if cn.startswith('roda'): piv=Vector(((-1 if 'esq' in cn else 1)*(.97 if 'diant' in cn else 1.03),0 if 'diant' in cn else REAR,R))
    if cn=='volante': piv=W
    bmesh.ops.translate(bmj,verts=bmj.verts,vec=-piv)
    me=bpy.data.meshes.new(cn); bmj.to_mesh(me); bmj.free()
    for m in names: me.materials.append(MAT[m])
    o=bpy.data.objects.new(cn,me); o.location=piv; c.objects.link(o)
    t=sum(len(p.vertices)-2 for p in me.polygons); tot+=t; print('%-18s %7d tris'%(cn,t))
print('TOTAL',tot)
os.makedirs(OUT,exist_ok=True)
bpy.context.view_layer.update()
co=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]
print('dimensoes (L,C,A): %.2f %.2f %.2f  z min %.3f'%(*[max(v[i] for v in co)-min(v[i] for v in co) for i in range(3)],min(v.z for v in co)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'mercedes_l1113.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'mercedes_l1113.glb'))

if '--render' in sys.argv:
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
    sc.render.resolution_x,sc.render.resolution_y=1280,720
    try: sc.view_settings.view_transform='AgX'
    except Exception: pass
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    bm=bmesh.new(); bmesh.ops.create_grid(bm,size=60,x_segments=1,y_segments=1); mat('chao',(.22,.21,.20),.9); obj('chao',bm,['chao'],'cena')
    L=bpy.data.lights.new('sol','SUN'); L.energy=3.5; L.angle=.05; lo=bpy.data.objects.new('sol',L); lo.rotation_euler=(math.radians(48),0,math.radians(145)); sc.collection.objects.link(lo)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
    for n,p,t,f in (('frente34',(4.6,5.2,1.9),(0,-1.25,1.1),42),('lateral',(-11,-1.7,1.6),(0,-1.7,1.2),58),('traseira34',(-4.8,-8.2,2.8),(0,-1.9,1.0),45),('frente',(0,8,1.4),(0,0,1.25),70)):
        cam.location=p; cam.data.lens=f; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(OUT,'render',n+'.png'); bpy.ops.render.render(write_still=True)
