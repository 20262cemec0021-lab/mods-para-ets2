"""Exporta vw_24250.blend para o formato intermediario da SCS e cria as definicoes do mod (pasta mod_fonte/)."""
import sys, os
BASE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(BASE,'..','comum'))
import exportador as X
from exportador import *
V='/vehicle/truck/vw_24250'; N='volkswagen.vw24250'; D='/def/vehicle/truck/'+N; OUT=os.path.join(BASE,'mod_fonte')
X.iniciar(os.path.join(BASE,'vw_24250.blend'),OUT,V,D)
O=bpy.data.objects; R=.505; E2=-3.70; E3=-4.95; EYE=Vector((-.62,.16,2.30)); COR='(0.88, 0.55, 0.01)'
def material(m):
    """nome__grupo -> efeito SCS com a textura assada do grupo (alfa = brilho)"""
    n,g=m.name.split('__'); refl=('texture[1]:texture_reflection','/material/environment/vehicle_reflection'); tx=('texture[0]:texture_base',V+'/'+g)
    def at(d,s,sh): return [('FLOAT3','diffuse',*d),('FLOAT3','specular',s,s,s),('FLOAT','shininess',sh),('FLOAT','add_ambient',0)]
    env=lambda f:[('FLOAT3','env_factor',f,f,f),('FLOAT2','fresnel',.2,.9)]
    if n=='pintura': return 'eut2.truckpaint',at((1,1,1),1.5,250)+env(.3),[tx,refl]
    if n in('vidro','vidro_claro'): return 'eut2.glass',at((1,1,1),.5,95)+env(3 if n=='vidro' else 1)+[('FLOAT3','tint',.776,.8,.789) if n=='vidro' else ('FLOAT3','tint',.97,.98,.98),('FLOAT','tint_opacity',-.01)],[('texture[0]:texture_base',V+'/'+n),refl]
    if n=='fresta': return 'eut2.dif.spec',at((.006,.006,.006),.05,10)+[('FLOAT','reflection',0)],[('texture[0]:texture_base',V+'/branco')]
    f={'cromo':.9,'refletor':.8,'aluminio':.45,'metal':.25,'lente':.3,'laranja':.25,'vermelho':.25}.get(n)
    if f: return 'eut2.dif.spec.add.env',at((1,1,1),1,90)+[('FLOAT','reflection',0)]+env(f),[tx,refl]
    return 'eut2.dif.spec',at((1,1,1),.6,30)+[('FLOAT','reflection',0)],[tx]
X.material=material
L=[('chs','wheel_f_0_0','',(-1.02,0,R)),('chs','wheel_f_1_0','',(1.02,0,R)),
   # eixos traseiros sao contados de tras para a frente: 0/1 = truque, 2/3 = tracao
   ('chs','wheel_r_0_0','',(-1.04,E3,R)),('chs','wheel_r_1_0','',(1.04,E3,R)),('chs','wheel_r_2_0','',(-1.04,E2,R)),('chs','wheel_r_3_0','',(1.04,E2,R)),
   ('chs','hook_t_0','',(0,-3.93,1.14)),('chs','cabin','',(0,.30,1.10)),('chs','ml1','license.plate_rear',(0,-5.84,.62)),
   ('cab','ml0','license.plate',(0,1.53,.835)),('cab','ext_interior','',(0,0,0)),('cab','swheel','',(-.62,.62,1.87)),('cab','interior','',EYE),('cab','cam_cabin','',(0,.6,3.1))]
for i,s in enumerate((-1,1)):
    q,b=('lbl','lblinkerl') if s<0 else ('rbl','rblinkerl')
    L+=[('cab','light_h_%d'%i,'flare.vehicle.headl',(s*.945,1.46,.845)),('cab','light_h_%d'%(i+2),'flare.vehicle.high_beam',(s*.745,1.50,.845)),('cab','light_h_%d'%(i+4),'flare.vehicle.parkl',(s*.945,1.46,.845)),
        ('cab','light_%s_0'%q,'flare.vehicle.'+b,(s*1.10,1.36,.85)),('cab','light_%s_2'%q,'flare.vehicle.'+b,(s*1.20,1.02,1.36)),('chs','light_%s_1'%q,'flare.vehicle.'+b,(s*.92,-5.85,.74)),
        ('chs','light_rear_%d'%i,'flare.vehicle.rearl',(s*.73,-5.85,.74)),('chs','light_br_%d'%i,'flare.vehicle.brakel',(s*.73,-5.85,.76)),('chs','light_rev_%d'%i,'flare.vehicle.reversel',(s*.60,-5.83,.74)),
        ('cab','driver' if s<0 else 'driver1','',(s*.62,.12,1.68))]
model(V,'truck',{'chs':[O['chassi']],'cab':[O['cabine']]},L,{'chs_6x2':['chs'],'cabine':['cab']})
coll(V,'truck',[('chs',(0,-2.45,.80),(2.4,6.8,.50)),('cab',(0,.32,1.88),(2.35,2.2,1.72)),('cab',(0,1.05,.70),(2.42,.90,.68))],['chs','cab'])
model(V+'/interior','ext',{'defaultpart':[O['interior'],O['volante']]},[],{'default':['defaultpart']})
for n in ('interior','volante','cabine'): O[n].location-=EYE
bpy.context.view_layer.update()
model(V+'/interior','int',{'defaultpart':[O['interior'],O['volante'],O['cabine']]},[],{'default':['defaultpart']})
coll(V+'/interior','int',[('defaultpart',(.62,.82,-.62),(2.1,.42,.26))],['defaultpart'])
PECAS={'pneu':'tire','disco':'disc','cubo':'hub','porcas':'nuts'}
for ax in ('diant','tras'):
    for pt,en in PECAS.items():
        for l in ('esq','dir'): O['roda_%s_%s_%s'%(ax,l,pt)].location=(0,0,0)
        bpy.context.view_layer.update()
        model(V+'/rodas',ax+'_'+en,{'left':[O['roda_%s_esq_%s'%(ax,pt)]],'right':[O['roda_%s_dir_%s'%(ax,pt)]]},[('left','bb','',(-.142,0,R)),('right','bb','',(.142,0,R))] if pt=='pneu' else [],{'left':['left'],'right':['right']})
tga('branco',(255,255,255,255)); tga('vidro',(150,165,160,90)); tga('vidro_claro',(235,240,240,18))
import numpy as np
for f in sorted(os.listdir(os.path.join(BASE,'texturas'))):   # o conversor so aceita TGA
    n=f[:-4]; im=bpy.data.images.load(os.path.join(BASE,'texturas',f)); im.alpha_mode='CHANNEL_PACKED'; W_,H_=im.size
    a=np.empty(W_*H_*4,'f'); im.pixels.foreach_get(a); a=(a.reshape(-1,4)*255+.5).astype('u1')[:,[2,1,0,3]]
    w(V+'/%s.tga'%n,struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,W_,H_,32,8)+a.tobytes(),'wb'); w(V+'/%s.tobj'%n,'map\t2d\t%s.tga\naddr\trepeat\trepeat\n'%n)

# ---------------- DEFINICOES ----------------
RODAS=['tire','disc','hub','nuts']
sii('data.sii','accessory_truck_data','vehicle.'+N,['info[]: "Volkswagen"','info[]: "Constellation 24.250 Bob"','behind_camera: camera.behind.basic','interior_camera: camera.interior.man.tgx','bumper_camera: camera.bumper.basic','window_camera: camera.window.basic','cabin_camera: camera.cabin.basic','wheel_camera: camera.wheel.basic','top_camera: camera.top.basic','tv_camera: camera.tv.basic','wander_camera: camera.wander','debug_camera: camera.debug']+['fallback[]: "%s"'%x for x in ['chassis|6x2.sii','cabin|padrao.sii','interior|padrao.sii','engine|250cv.sii','transmission|6_marchas.sii','paint_job|color0.sii','head_light|standard.sii']+['%s_%s|vw24250.sii'%(x,y) for x in 'fr' for y in RODAS]])
ps='defaults[]: "%s/paint_job/color0.sii"'%D
sii('chassis/6x2.sii','accessory_chassis_data','6x2.%s.chassis'%N,['name: "@@chassis@@ 6x2"','price: 28000','unlock: 0','info[]: "6x2"','icon: "chassis_man_tgx_4x2"','model: "%s/truck.pmd"'%V,'collision: "%s/truck.pmc"'%V,'variant: chs_6x2','look: default','tank_size: 420','adblue_tank_size: 0']+['residual_travel[]: %s'%x for x in ('0.10','0.08','0.08')]+['powered_axle[]: %s'%x for x in ('false','true','false')]+['kerb_weight[]: %s'%x for x in ('3400.0','1900.0','1500.0')]+[ps])
sii('cabin/padrao.sii','accessory_cabin_data','padrao.%s.cabin'%N,['name: "Constellation"','price: 14000','unlock: 0','icon: "cab_man_tgx_c"','model: "%s/truck.pmd"'%V,'collision: "%s/truck.pmc"'%V,'variant: cabine','look: default',ps,'defaults[]: "%s/head_light/standard.sii"'%D,'defaults[]: "%s/interior/padrao.sii"'%D])
sii('interior/padrao.sii','accessory_interior_data','padrao.%s.interior'%N,['name: "@@standard@@"','price: 5000','unlock: 0','icon: "interior_man_tgx_std"','model: "%s/interior/int.pmd"'%V,'collision: "%s/interior/int.pmc"'%V,'look: default','variant: default','ext_model: "%s/interior/ext.pmd"'%V,'ext_variant: default','ext_look: default'])
for f,n,p,cv,kw,nm,ex in (('250cv','24.250',9000,250,184,950,['rpm_limit: 2700','rpm_limit_neutral: 2700','rpm_range_power: (1600, 2500)']+['torque_curve[]: (%d, %.2f)'%x for x in ((300,0),(600,.55),(1200,1),(1700,1),(2500,.74),(2800,0))]),('bob_prep','Bob Preparado',18000,435,321,2100,[])):
    sii('engine/%s.sii'%f,'accessory_engine_data','%s.%s.engine'%(f,N),['name: "%s"'%n,'price: %d'%p,'unlock: 0','info[]: "%d @@hp@@ (%d@@kw@@)"'%(cv,kw),'info[]: "%d @@nm@@"'%nm,'icon: "engine_01"','torque: %d'%nm,'volume: 5.9','adblue_consumption: 0.0']+ex)
for f,n,dif,rev,g in (('6_marchas','6 marchas',4.10,7.70,(8.03,5.06,3.09,1.96,1.31,1.0)),('12_marchas','12 marchas',4.10,10.4,(10.9,8.8,7.1,5.7,4.6,3.7,3.0,2.4,1.95,1.56,1.25,1.0))):
    g=sorted(g,reverse=True)
    sii('transmission/%s.sii'%f,'accessory_transmission_data','%s.%s.transmission'%(f,N),['name: "%s"'%n,'price: 6000','unlock: 0','icon: "transmission_generic"','# 1a marcha e re da ficha tecnica; demais relacoes aproximadas' if f[0]=='6' else '# relacoes ficticias','differential_ratio: %.2f'%dif,'ratios_reverse[0]: -%.2f'%rev]+['ratios_forward[%d]: %.2f'%x for x in enumerate(g)])
sii('paint_job/color0.sii','accessory_paint_job_data','color0.%s.paint_job'%N,['name: "@@custom_color@@"','price: 3000','unlock: 0','icon: "color_custom_icon"','base_color: '+COR,'base_color_locked: false','stock: false'])
hl=[]
for b,c,rg,an,m in (('low','(2.82, 2.64, 1.77)',90,80,'norm'),('hi','(5.58, 5.22, 3.48)',200,70,'high')): hl+=['%s_beam_color: %s'%(b,c),'%s_beam_color_specular: (0.0129, 0.0129, 0.0129)'%b,'%s_beam_color_ambient: (0.2158, 0.2158, 0.2158)'%b,'%s_beam_range: %.1f'%(b,rg),'%s_beam_angle: %.1f'%(b,an),'%s_beam_aspect: 2'%b,'%s_beam_mask: "/material/custom/trucklight_mask_%s.tobj"'%(b,m)]
sii('head_light/standard.sii','accessory_head_lights_data','std.%s.head_lights'%N,['name: "@@halogen@@"','price: 180','unlock: 0','icon: "lamp_standard_01"','reflectors_offset: (0.0, 0.85, -1.5)','reflectors_distance: 1.8','left_rot: (-2.5, 0.0, 0.0)','right_rot: (-2.5, 0.0, 0.0)']+hl)
for x,ax,nome in (('f','diant','dianteiro'),('r','tras','traseiro')):
    for y in RODAS: w('/def/vehicle/%s_%s/vw24250.sii'%(x,y),'SiiNunit\n{\n%s : vw24250.%s%s\n{\n\tname: "24.250 %s"\n\tprice: 100\n\tunlock: 0\n\ticon: "tire_generic"\n\tmodel: "%s/rodas/%s_%s.pmd"\n\tlook: default\n\tsuitable_for[]: "vehicle.%s"\n}\n}\n'%('accessory_wheel_data' if y=='tire' else 'accessory_rim_data',x,y,nome,V,ax,y,N))
acc=[(k,'vehicle_accessory','%s/%s'%(D,f),'') for k,f in (('data','data.sii'),('chassis','chassis/6x2.sii'),('cabin','cabin/padrao.sii'),('interior','interior/padrao.sii'),('engine','engine/250cv.sii'),('transmission','transmission/6_marchas.sii'),('head_light','head_light/standard.sii'))]
acc+=[('%s%s%d'%(x,y,i),'vehicle_wheel_accessory','/def/vehicle/%s_%s/vw24250.sii'%(x,y),'\toffset: %d\n'%i) for x,n in (('f',1),('r',2)) for i in range(n) for y in RODAS]
acc+=[('paint_job','vehicle_paint_job_accessory',D+'/paint_job/color0.sii','\tbase_color: %s\n'%COR)]
s='SiiNunit\n{\nvehicle : .tdealer.vw24250\n{\n\tfuel_relative: 0.5\n'+''.join('\taccessories[]: .vw24250.%s\n'%a[0] for a in acc)+'}\n'
for k,t,f,x in acc: s+='\n%s : .vw24250.%s\n{\n%s\twear: 0\n\tdata_path: "%s"\n}\n'%(t,k,x,f)
w('/def/vehicle/truck_dealer/man/vw24250.sii',s+'}\n')   # o jogo base nao tem concessionaria VW
w('/manifest.sii','SiiNunit\n{\nmod_package : .package_name\n{\n\tpackage_version: "0.2.1"\n\tdisplay_name: "VW Constellation 24.250 Bob (teste)"\n\tauthor: "mods-para-ets2"\n\tcategory[]: "truck"\n\ticon: "icon.jpg"\n\tdescription_file: "mod_description.txt"\n}\n}\n')
w('/mod_description.txt','Volkswagen Constellation 24.250 6x2 "Bob", modelado do zero.\nVersao de teste 0.2.1. Vendido na concessionaria MAN.\n')
im=bpy.data.images.load(os.path.join(BASE,'render','frente34.png')); im.scale(288,162); px=list(im.pixels)
ic=bpy.data.images.new('ic',276,162); ic.pixels=[px[(y*288+x+6)*4+c] for y in range(162) for x in range(276) for c in range(4)]
ic.file_format='JPEG'; ic.filepath_raw=OUT+'/icon.jpg'; ic.save()
