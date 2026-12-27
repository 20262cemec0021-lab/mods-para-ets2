"""Ferramentas de modelagem compartilhadas. X=direita, Y=frente, Z=cima, metros."""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
pi=math.pi
MAT={}
def mat(n,c,rough=.5,metal=0,alpha=1,emit=0,coat=0):
    if n in MAT: bpy.data.materials.remove(MAT[n])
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

def rrect(w,h,r,y,z,seg=6):
    p=[]
    for cx,cz,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for k in range(seg+1):
            a=math.radians(a0+90*k/seg); p.append((cx+r*math.cos(a),y,z+cz+r*math.sin(a)))
    return p
def inset(bm,fs,th,dp,mi):
    for f in bmesh.ops.inset_region(bm,faces=fs,thickness=th,depth=dp,use_even_offset=True)['faces']: f.material_index=mi
def finalizar(OUT,nome,pivos,cameras):
    """aplica modificadores, UV cubica, junta por grupo, salva e (com --render) renderiza"""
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
        piv=Vector(next((p for k,p in pivos.items() if cn.startswith(k)),(0,0,0)))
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,nome+'.blend'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,nome+'.glb'))

    if '--render' in sys.argv:
        sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
        sc.render.resolution_x,sc.render.resolution_y=1280,720
        try: sc.view_settings.view_transform='AgX'
        except Exception: pass
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
        bm=bmesh.new(); bmesh.ops.create_grid(bm,size=60,x_segments=1,y_segments=1); mat('chao',(.22,.21,.20),.9); obj('chao',bm,['chao'],'cena')
        L=bpy.data.lights.new('sol','SUN'); L.energy=3.5; L.angle=.05; lo=bpy.data.objects.new('sol',L); lo.rotation_euler=(math.radians(48),0,math.radians(145)); sc.collection.objects.link(lo)
        cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
        for n,p,t,f in cameras:
            cam.location=p; cam.data.lens=f; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=os.path.join(OUT,'render',n+'.png'); bpy.ops.render.render(write_still=True)
