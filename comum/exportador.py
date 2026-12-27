"""Exportador para o formato intermediario da SCS (.pim/.pit/.pic) e definicoes .sii"""
import bpy, os, struct, shutil
from mathutils import Vector
OUT=V=D=SRC=None
def iniciar(blend,saida,v,d):
    global OUT,V,D,SRC
    bpy.ops.wm.open_mainfile(filepath=blend); OUT,V,D=saida,v,d; SRC='Source: "mods-para-ets2 exportador"'
    if os.path.isdir(OUT): shutil.rmtree(OUT)
def w(path,txt,mode='w'):
    p=OUT+path; os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,mode,**({} if 'b' in mode else {'encoding':'utf-8','newline':'\n'})) as f: f.write(txt)
def h(x): return '&'+struct.pack('>f',x+0.0).hex()
def scs(v): return (v[0],v[2],-v[1])
def vec(v): return '( '+'  '.join(h(x) for x in v)+' )'
def A(fmt,tag,*v): return '        Attribute {\n            Format: %s\n            Tag: "%s"\n            Value: ( %s )\n        }\n'%(fmt,tag,' '.join('%.6f'%x for x in v))
def material(m):
    c=tuple(m.diffuse_color)[:3]; n=m.name; b=V+'/branco'; env=[('texture[1]:texture_reflection','/material/environment/vehicle_reflection')]
    if n=='pintura':
        e='eut2.truckpaint'; a=[('FLOAT3','diffuse',1,1,1),('FLOAT3','specular',1.5,1.5,1.5),('FLOAT','shininess',250),('FLOAT','add_ambient',0),('FLOAT3','env_factor',.3,.3,.3),('FLOAT2','fresnel',.2,.9)]; t=env
    elif n=='vidro':
        e='eut2.glass'; a=[('FLOAT3','diffuse',1,1,1),('FLOAT3','specular',.5,.5,.5),('FLOAT','shininess',95),('FLOAT','add_ambient',0),('FLOAT3','env_factor',3,3,3),('FLOAT2','fresnel',.2,.9),('FLOAT3','tint',.776,.8,.789),('FLOAT','tint_opacity',-.01)]; b=V+'/vidro'; t=env
    elif n in('cromo','lente','pintura_branca'):
        e='eut2.dif.spec.add.env'; f=.9 if n=='cromo' else .3
        a=[('FLOAT3','diffuse',*c),('FLOAT3','specular',1,1,1),('FLOAT','shininess',90),('FLOAT','add_ambient',0),('FLOAT','reflection',0),('FLOAT3','env_factor',f,f,f),('FLOAT2','fresnel',.2,.9)]; t=env
    else:
        s={'metal':.8,'pneu':.05,'borracha':.08,'interior':.08,'preto':.05}.get(n,.3)
        e='eut2.dif.spec'; a=[('FLOAT3','diffuse',*c),('FLOAT3','specular',s,s,s),('FLOAT','shininess',30),('FLOAT','add_ambient',0),('FLOAT','reflection',0)]; t=[]
    return e,a,[('texture[0]:texture_base',b)]+t
def pieces(objs):
    """junta por material -> (posicoes, normais, uvs, triangulos)"""
    P={}
    for o in objs:
        me=o.data; me.calc_loop_triangles(); uv=me.uv_layers.active.data; M=o.matrix_world; cn=me.corner_normals
        for t in me.loop_triangles:
            if t.area<1e-9: continue
            key=me.materials[t.material_index].name; d=P.setdefault(key,({},[]))
            tri=[]
            for li,vi in zip(t.loops,t.vertices):
                k=(tuple(round(x,5) for x in scs(M@me.vertices[vi].co)),tuple(round(x,4) for x in scs(cn[li].vector)),(round(uv[li].uv[0],4),round(1-uv[li].uv[1],4)))
                tri.append(d[0].setdefault(k,len(d[0])))
            if len(set(tri))==3: d[1].append(tri[::-1])   # SCS usa ordem invertida
    out=[]
    for k,(vs,ts) in P.items():
        vs=list(vs); assert len(vs)<65536,(k,len(vs)); out.append((k,vs,ts))
    return out
def model(path,name,parts,locs,variants):
    """parts: {nome:[objetos]}; locs: [(parte,nome,hookup,(x,y,z) Blender)]"""
    allp=[]; pidx={}
    for pn,objs in parts.items():
        q=pieces(objs); pidx[pn]=list(range(len(allp),len(allp)+len(q))); allp+=q
    mats=sorted({p[0] for p in allp}); T=sum(len(p[2]) for p in allp); N=sum(len(p[1]) for p in allp)
    s='Header {\n    FormatVersion: 5\n    %s\n    Type: "Model"\n    Name: "%s"\n}\n'%(SRC,name)
    s+='Global {\n    VertexCount: %d\n    TriangleCount: %d\n    MaterialCount: %d\n    PieceCount: %d\n    PartCount: %d\n    BoneCount: 0\n    LocatorCount: %d\n    Skeleton: "%s.pis"\n}\n'%(N,T,len(mats),len(allp),len(parts),len(locs),name)
    for m in mats: s+='Material {\n    Alias: "%s"\n    Effect: "%s"\n}\n'%(m,material(bpy.data.materials[m])[0])
    L=[s]
    def stream(fmt,tag,vals,al=False):
        L.append('    Stream {\n        Format: %s\n        Tag: "%s"\n'%(fmt,tag)+('        AliasCount: 1\n        Aliases: "_TEXCOORD0"\n' if al else ''))
        L.extend('        %-5d%s\n'%(i,vec(v)) for i,v in enumerate(vals)); L.append('    }\n')
    for i,(m,vs,ts) in enumerate(allp):
        L.append('Piece {\n    Index: %d\n    Material: %d\n    VertexCount: %d\n    TriangleCount: %d\n    StreamCount: 4\n'%(i,mats.index(m),len(vs),len(ts)))
        stream('FLOAT3','_POSITION',[v[0] for v in vs]); stream('FLOAT3','_NORMAL',[v[1] for v in vs]); stream('FLOAT2','_UV0',[v[2] for v in vs],True); stream('FLOAT4','_RGBA',[(1,1,1,1)]*len(vs))
        L.append('    Triangles {\n'); L.extend('        %-5d( %-5d %-5d %-5d )\n'%(k,*t) for k,t in enumerate(ts)); L.append('    }\n}\n')
    for pn in parts:
        li=[i for i,l in enumerate(locs) if l[0]==pn]
        L.append('Part {\n    Name: "%s"\n    PieceCount: %d\n    LocatorCount: %d\n    Pieces: %s\n    Locators: %s\n}\n'%(pn,len(pidx[pn]),len(li),' '.join(map(str,pidx[pn])),' '.join(map(str,li))))
    for i,(pn,n,hk,p) in enumerate(locs):
        L.append('Locator {\n    Name: "%s"\n%s    Index: %d\n    Position: %s\n    Rotation: %s\n    Scale: %s\n}\n'%(n,'    Hookup: "%s"\n'%hk if hk else '',i,vec(scs(p)),vec((1,0,0,0)),vec((1,1,1))))
    w(path+'/'+name+'.pim',''.join(L))
    t='Header {\n    FormatVersion: 1\n    %s\n    Type: "Trait"\n    Name: "%s"\n}\nGlobal {\n    LookCount: 1\n    VariantCount: %d\n    PartCount: %d\n    MaterialCount: %d\n}\nLook {\n    Name: "default"\n'%(SRC,name,len(variants),len(parts),len(mats))
    for m in mats:
        e,a,tx=material(bpy.data.materials[m])
        t+='    Material {\n        Alias: "%s"\n        Effect: "%s"\n        Flags: 0\n        AttributeCount: %d\n        TextureCount: %d\n'%(m,e,len(a),len(tx))
        t+=''.join(A(*x) for x in a)+''.join('        Texture {\n            Tag: "%s"\n            Value: "%s"\n        }\n'%x for x in tx)+'    }\n'
    t+='}\n'
    for vn,on in variants.items():
        t+='Variant {\n    Name: "%s"\n'%vn
        for pn in parts: t+='    Part {\n        Name: "%s"\n        AttributeCount: 1\n        Attribute {\n            Format: INT\n            Tag: "visible"\n            Value: ( %d )\n        }\n    }\n'%(pn,pn in on)
        t+='}\n'
    w(path+'/'+name+'.pit',t); print('%-10s %6d vertices %6d triangulos %2d materiais %2d locators'%(name,N,T,len(mats),len(locs)))
def coll(path,name,boxes,parts):
    s='Header {\n    FormatVersion: 2\n    %s\n    Type: "Collision"\n    Name: "%s"\n}\nGlobal {\n    VertexCount: 0\n    TriangleCount: 0\n    MaterialCount: 0\n    PieceCount: 0\n    PartCount: %d\n    LocatorCount: %d\n}\n'%(SRC,name,len(parts),len(boxes))
    for pn in parts:
        li=[i for i,b in enumerate(boxes) if b[0]==pn]; s+='Part {\n    Name: "%s"\n    PieceCount: 0\n    LocatorCount: %d\n    Pieces:\n    Locators: %s\n}\n'%(pn,len(li),' '.join(map(str,li)))
    for i,(pn,c,d) in enumerate(boxes):
        s+='Locator {\n    Name: "cl%d"\n    Index: %d\n    Position: %s\n    Rotation: %s\n    Alias: ""\n    Weight: &3f800000\n    Type: "Box"\n    Parameters: %s\n}\n'%(i,i,vec(scs(c)),vec((1,0,0,0)),vec((d[0],d[2],d[1],0)))
    w(path+'/'+name+'.pic',s)

def tga(name,rgba):
    r,g,b,a=rgba; w(V+'/%s.tga'%name,struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,16,16,32,8)+bytes((b,g,r,a))*256,'wb'); w(V+'/%s.tobj'%name,'map\t2d\t%s.tga\naddr\trepeat\trepeat\n'%name)
def sii(p,typ,name,body): w(D+'/'+p,'SiiNunit\n{\n%s : %s\n{\n%s}\n}\n'%(typ,name,''.join('\t%s\n'%x for x in body)))
