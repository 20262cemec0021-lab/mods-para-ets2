"""Exporta mercedes_l1113.blend para o formato intermediario da SCS (.pim/.pit/.pic) + definicoes do mod.
Uso: python exportar_scs.py   (gera a pasta mod_fonte/, que ainda precisa passar pelo SCS Conversion Tools)"""
import bpy, os, struct, shutil
from mathutils import Vector
BASE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(BASE,'mod_fonte')
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,'mercedes_l1113.blend'))
if os.path.isdir(OUT): shutil.rmtree(OUT)
V='/vehicle/truck/mercedes_l1113'; D='/def/vehicle/truck/mercedes.l1113'; SRC='Source: "mercedes_l1113 exportar_scs.py"'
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

O=bpy.data.objects; R=.51; Y2=-3.6; EYE=Vector((-.50,-1.38,1.98))   # cabeca do motorista
L=[('chs','wheel_f_0_0','',(-.97,0,R)),('chs','wheel_f_1_0','',(.97,0,R)),
   ('chs','wheel_r_0_0','',(-1.03,Y2,R)),('chs','wheel_r_1_0','',(1.03,Y2,R)),
   ('chs','hook_t_0','',(0,Y2+.09,1.12)),('chs','cabin','',(0,-1.12,.95)),
   ('chs','ml0','license.plate',(0,.985,.67)),('chs','ml1','license.plate_rear',(0,-4.36,.62))]
for i,s in enumerate((-1,1)):
    b='lblinkerl' if s<0 else 'rblinkerl'; q='lbl' if s<0 else 'rbl'
    L+=[('cab','light_h_%d'%i,'flare.vehicle.headl',(s*.845,.86,1.03)),('cab','light_h_%d'%(i+2),'flare.vehicle.high_beam',(s*.845,.86,1.03)),('cab','light_h_%d'%(i+4),'flare.vehicle.parkl',(s*.845,.86,1.03)),
        ('cab','light_%s_0'%q,'flare.vehicle.'+b,(s*.85,.63,1.34)),('chs','light_%s_1'%q,'flare.vehicle.'+b,(s*.87,-4.38,.72)),
        ('chs','light_rear_%d'%i,'flare.vehicle.rearl',(s*.71,-4.38,.72)),('chs','light_br_%d'%i,'flare.vehicle.brakel',(s*.71,-4.38,.74)),('chs','light_rev_%d'%i,'flare.vehicle.reversel',(s*.60,-4.36,.72)),
        ('cab','driver' if s<0 else 'driver1','',(s*.50,-1.35,1.36))]
L+=[('cab','ext_interior','',(0,0,0)),('cab','swheel','',(-.50,-1.06,1.62)),('cab','interior','',EYE),('cab','cam_cabin','',(0,-.9,2.75))]
model(V,'truck',{'chs':[O['chassi']],'cab':[O['cabine']]},L,{'chs_4x2':['chs'],'cabine':['cab']})
coll(V,'truck',[('chs',(0,-1.72,.80),(2.2,5.3,.45)),('cab',(0,-1.12,1.70),(2.1,1.45,1.45)),('cab',(0,.15,1.25),(2.1,1.15,.60))],['chs','cab'])
model(V+'/interior','ext',{'defaultpart':[O['interior'],O['volante']]},[],{'default':['defaultpart']})
# interior visto pelo motorista: origem = cabeca do motorista
for n in ('interior','volante','cabine'): O[n].location-=EYE
bpy.context.view_layer.update()
model(V+'/interior','int',{'defaultpart':[O['interior'],O['volante'],O['cabine']]},[],{'default':['defaultpart']})
coll(V+'/interior','int',[('defaultpart',(.5,.55,-.45),(1.8,.24,.20))],['defaultpart'])
# rodas proprias: variantes left/right; 'bb' define o raio
PECAS={'pneu':'tire','disco':'disc','cubo':'hub','porcas':'nuts'}
for ax in ('diant','tras'):
    for pt,en in PECAS.items():
        for l in ('esq','dir'): O['roda_%s_%s_%s'%(ax,l,pt)].location=(0,0,0)
        bpy.context.view_layer.update()
        lc=[('left','bb','',(-.13,0,R)),('right','bb','',(.13,0,R))] if pt=='pneu' else []
        model(V+'/rodas',ax+'_'+en,{'left':[O['roda_%s_esq_%s'%(ax,pt)]],'right':[O['roda_%s_dir_%s'%(ax,pt)]]},lc,{'left':['left'],'right':['right']})
def tga(name,rgba):
    r,g,b,a=rgba; w(V+'/%s.tga'%name,struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,16,16,32,8)+bytes((b,g,r,a))*256,'wb'); w(V+'/%s.tobj'%name,'map\t2d\t%s.tga\naddr\trepeat\trepeat\n'%name)
tga('branco',(255,255,255,255)); tga('vidro',(150,165,160,90))

# ---------------- DEFINICOES ----------------
def sii(p,typ,name,body): w(D+'/'+p,'SiiNunit\n{\n%s : %s\n{\n%s}\n}\n'%(typ,name,''.join('\t%s\n'%x for x in body)))
N='mercedes.l1113'
sii('data.sii','accessory_truck_data','vehicle.'+N,['info[]: "Mercedes-Benz"','info[]: "L-1113"','','behind_camera: camera.behind.basic','interior_camera: camera.interior.man.tgx','bumper_camera: camera.bumper.basic','window_camera: camera.window.basic','cabin_camera: camera.cabin.basic','wheel_camera: camera.wheel.basic','top_camera: camera.top.basic','tv_camera: camera.tv.basic','wander_camera: camera.wander','debug_camera: camera.debug','']+['fallback[]: "%s"'%x for x in ('chassis|4x2.sii','cabin|padrao.sii','interior|padrao.sii','engine|om352.sii','transmission|5_marchas.sii',*['%s_%s|l1113.sii'%(x,y) for x in 'fr' for y in ('tire','disc','hub','nuts')],'paint_job|color0.sii','head_light|standard.sii')])
sii('chassis/4x2.sii','accessory_chassis_data','4x2.%s.chassis'%N,['name: "@@chassis@@ 4x2"','price: 18000','unlock: 0','info[]: "4x2"','icon: "chassis_man_tgx_4x2"','model: "%s/truck.pmd"'%V,'collision: "%s/truck.pmc"'%V,'variant: chs_4x2','look: default','tank_size: 300','residual_travel[]: 0.10','residual_travel[]: 0.08','air_resistance: -1.0','powered_axle[]: false','powered_axle[]: true','adblue_tank_size: 0','kerb_weight[0]: 2300.0','kerb_weight[1]: 1700.0','defaults[]: "%s/paint_job/color0.sii"'%D])
sii('cabin/padrao.sii','accessory_cabin_data','padrao.%s.cabin'%N,['name: "L-1113"','price: 9000','unlock: 0','icon: "cab_man_tgx_c"','model: "%s/truck.pmd"'%V,'collision: "%s/truck.pmc"'%V,'variant: cabine','look: default','defaults[]: "%s/paint_job/color0.sii"'%D,'defaults[]: "%s/head_light/standard.sii"'%D,'defaults[]: "%s/interior/padrao.sii"'%D])
sii('interior/padrao.sii','accessory_interior_data','padrao.%s.interior'%N,['name: "@@standard@@"','price: 4000','unlock: 0','icon: "interior_man_tgx_std"','model: "%s/interior/int.pmd"'%V,'collision: "%s/interior/int.pmc"'%V,'look: default','variant: default','ext_model: "%s/interior/ext.pmd"'%V,'ext_variant: default','ext_look: default','seat_left_limit: -0.15','seat_right_limit: 0.15','seat_up_limit: 0.15','seat_down_limit: -0.15','seat_front_limit: -0.1','seat_back_limit: 0.1'])
for f,n,p,cv,kw,nm,vol in (('om352','OM 352',6000,130,96,363,5.7),('om352_prep','OM 352 Preparado',14000,375,276,1800,5.7)):
    sii('engine/%s.sii'%f,'accessory_engine_data','%s.%s.engine'%(f,N),['name: "%s"'%n,'price: %d'%p,'unlock: 0','info[]: "%d @@hp@@ (%d@@kw@@)"'%(cv,kw),'info[]: "%d @@nm@@"'%nm,'icon: "engine_01"','torque: %d'%nm,'volume: %.1f'%vol,'adblue_consumption: 0.0','no_adblue_power_limit: 1.0']+(['engine_aspiration: natural','rpm_idle: 600','rpm_limit: 2800','rpm_limit_neutral: 2800','rpm_range_low_gear: (1100, 2500)','rpm_range_high_gear: (1300, 2400)','rpm_range_power: (1700, 2700)']+['torque_curve[]: (%d, %.2f)'%x for x in ((300,0),(600,.6),(1200,.92),(1800,1),(2200,.98),(2800,.90),(3000,0))] if nm<500 else []))
for f,n,dif,g in (('5_marchas','5 marchas',4.88,(8.02,4.77,2.75,1.66,1.0)),('10_marchas','5 marchas + reduzida',4.88,(10.9,8.02,6.49,4.77,3.74,2.75,2.26,1.66,1.36,1.0))):
    sii('transmission/%s.sii'%f,'accessory_transmission_data','%s.%s.transmission'%(f,N),['name: "%s"'%n,'price: 5000','unlock: 0','icon: "transmission_generic"','# relacoes aproximadas','differential_ratio: %.2f'%dif,'ratios_reverse[0]: -7.50']+['ratios_forward[%d]: %.2f'%x for x in enumerate(g)])
for x,ax,nome in (('f','diant','dianteiro'),('r','tras','traseiro')):
    for y in ('tire','disc','hub','nuts'):
        b=['name: "L-1113 %s"'%nome,'price: 100','unlock: 0','icon: "tire_generic"','model: "%s/rodas/%s_%s.pmd"'%(V,ax,y),'look: default','suitable_for[]: "vehicle.%s"'%N]
        w('/def/vehicle/%s_%s/l1113.sii'%(x,y),'SiiNunit\n{\n%s : l1113.%s%s\n{\n%s}\n}\n'%('accessory_wheel_data' if y=='tire' else 'accessory_rim_data',x,y,''.join('\t%s\n'%q for q in b)))
sii('paint_job/color0.sii','accessory_paint_job_data','color0.%s.paint_job'%N,['name: "@@custom_color@@"','price: 3000','unlock: 0','icon: "color_custom_icon"','base_color: (0.012, 0.10, 0.32)','base_color_locked: false','stock: false'])
hl=[]
for b,rg,an,m in (('low',90,80,'norm'),('hi',160,70,'high')):
    c='(2.82, 2.64, 1.77)' if b=='low' else '(5.58, 5.22, 3.48)'
    hl+=['%s_beam_color: %s'%(b,c),'%s_beam_color_specular: (0.0129, 0.0129, 0.0129)'%b,'%s_beam_color_ambient: (0.2158, 0.2158, 0.2158)'%b,'%s_beam_range: %.1f'%(b,rg),'%s_beam_angle: %.1f'%(b,an),'%s_beam_aspect: 2'%b,'%s_beam_mask: "/material/custom/trucklight_mask_%s.tobj"'%(b,m)]
sii('head_light/standard.sii','accessory_head_lights_data','std.%s.head_lights'%N,['name: "@@halogen@@"','price: 180','unlock: 0','icon: "lamp_standard_01"','reflectors_offset: (0.0, 1.0, -0.9)','reflectors_distance: 1.7','left_rot: (-2.5, 0.0, 0.0)','right_rot: (-2.5, 0.0, 0.0)']+hl)
acc=[('data','vehicle_accessory',D+'/data.sii')]+[(k,'vehicle_accessory','%s/%s'%(D,f)) for k,f in (('chassis','chassis/4x2.sii'),('cabin','cabin/padrao.sii'),('interior','interior/padrao.sii'),('engine','engine/om352.sii'),('transmission','transmission/5_marchas.sii'),('head_light','head_light/standard.sii'))]+[(k,'vehicle_wheel_accessory','/def/vehicle/'+f) for k,f in [(x+y,'%s_%s/l1113.sii'%(x,y)) for x in 'fr' for y in ('tire','disc','hub','nuts')]]+[('paint_job','vehicle_paint_job_accessory',D+'/paint_job/color0.sii')]
s='SiiNunit\n{\nvehicle : .tdealer.l1113\n{\n\tfuel_relative: 0.5\n'+''.join('\taccessories[]: .l1113.%s\n'%a[0] for a in acc)+'}\n'
for k,t,f in acc: s+='\n%s : .l1113.%s\n{\n%s%s\twear: 0\n\tdata_path: "%s"\n}\n'%(t,k,'\toffset: 0\n' if 'wheel' in t else '','\tbase_color: (0.012, 0.10, 0.32)\n' if 'paint' in t else '',f)
w('/def/vehicle/truck_dealer/mercedes/l1113.sii',s+'}\n')
w('/manifest.sii','SiiNunit\n{\nmod_package : .package_name\n{\n\tpackage_version: "0.1.1"\n\tdisplay_name: "Mercedes-Benz L-1113 (teste)"\n\tauthor: "L1113 BR"\n\tcategory[]: "truck"\n\ticon: "icon.jpg"\n\tdescription_file: "mod_description.txt"\n}\n}\n')
w('/mod_description.txt','Mercedes-Benz L-1113 cavalo 4x2, modelado do zero.\nVersao de teste 0.1.1.\n')
im=bpy.data.images.load(os.path.join(BASE,'render','frente34.png')); im.scale(288,162); px=list(im.pixels)
ic=bpy.data.images.new('ic',276,162); ic.pixels=[px[(y*288+x+6)*4+c] for y in range(162) for x in range(276) for c in range(4)]
ic.file_format='JPEG'; ic.filepath_raw=OUT+'/icon.jpg'; ic.save()
