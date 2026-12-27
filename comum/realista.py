"""Acabamento realista: junta as pecas, abre UV, assa textura (cor, sujeira, sombra de contato) e monta a cena."""
from malha import *
from mathutils import Euler
# por material: (cor, rugosidade, metal, brilho 0-1 (canal alfa), sujeira 0-1, variacao)
ACAB={}
def acab(n,c,rough,metal,spec,suj,var=.06):
    mat(n,c,rough,metal,.35 if n=='vidro' else .10 if n=='vidro_claro' else 1); ACAB[n]=(c,rough,metal,spec,suj,var)
def texto(name,s,size,pos,rot,m,c,ext=.004):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=2; cu.offset=size*.012
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(Matrix.Translation(pos)@Euler(rot).to_matrix().to_4x4()); bm=bmesh.new(); bm.from_mesh(me); return obj(name,bm,[m],c,False)
def virar(o):
    for p in o.data.polygons: p.flip()
    return o
def frente(o,d):
    """garante que a face visivel aponta para d"""
    return virar(o) if sum(p.normal.dot(Vector(d))*p.area for p in o.data.polygons)<0 else o
def _assar(o,img,modo,forca):
    """modo 'cor' ou 'brilho'; grava em img via emissao"""
    sc=bpy.context.scene; tmp=[]
    for slot in o.material_slots:
        n=slot.material.name.split('__')[0]; c,ro,me,sp,suj,var=ACAB[n]
        m=bpy.data.materials.new('assar'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; K=t.links.new
        def math_(op,a,b=None,cl=False):
            q=N('ShaderNodeMath'); q.operation=op; q.use_clamp=cl
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: K(v,q.inputs[i])
            return q.outputs[0]
        geo=N('ShaderNodeNewGeometry'); sep=N('ShaderNodeSeparateXYZ'); K(geo.outputs['Position'],sep.inputs[0])
        def ruido(esc,det=6):
            q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=esc; q.inputs['Detail'].default_value=det; K(geo.outputs['Position'],q.inputs['Vector']); return q.outputs[0]
        ao=N('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.22; a=ao.outputs['AO']
        if n in('refletor','lente','cromo'): v1=N('ShaderNodeValue'); v1.outputs[0].default_value=1; a=v1.outputs[0]   # ficam sob a lente: sem sombra assada
        canto=math_('SUBTRACT',1,a)
        # sujeira: baixa altura + cantos + manchas
        baixo=math_('SUBTRACT',1,math_('DIVIDE',sep.outputs['Z'],1.35),True)
        man=math_('MULTIPLY',math_('SUBTRACT',ruido(3.2),.36,True),2.4,True); fino=math_('MULTIPLY',math_('SUBTRACT',ruido(26),.40,True),2.6,True)
        d=math_('ADD',math_('MULTIPLY',baixo,.75 if forca else 0),math_('MULTIPLY',canto,.75))
        d=math_('MULTIPLY',d,math_('ADD',math_('MULTIPLY',man,.7),math_('MULTIPLY',fino,.5)),True); d=math_('MULTIPLY',d,suj,True)
        em=N('ShaderNodeEmission'); out=N('ShaderNodeOutputMaterial'); K(em.outputs[0],out.inputs[0])
        if modo=='cor':
            v=math_('ADD',1-var,math_('MULTIPLY',ruido(9),2*var)); som=math_('POWER',a,.9 if n!='pintura' else .7)
            base=N('ShaderNodeCombineColor'); mul=math_('MULTIPLY',v,som)
            cc=(1,1,1) if n=='pintura' else c
            for i in range(3): K(math_('MULTIPLY',mul,cc[i]),base.inputs[i])
            mx=N('ShaderNodeMix'); mx.data_type='RGBA'; K(d,mx.inputs[0]); K(base.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.14,.105,.07,1) if n!='pintura' else (.22,.20,.17,1); K(mx.outputs[2],em.inputs[0])
        else:
            q=math_('MULTIPLY',math_('MULTIPLY',math_('SUBTRACT',1,math_('MULTIPLY',d,.85)),sp),math_('ADD',.82,math_('MULTIPLY',ruido(14),.32)),True); cb=N('ShaderNodeCombineColor')
            for i in range(3): K(q,cb.inputs[i])
            K(cb.outputs[0],em.inputs[0])
        im=N('ShaderNodeTexImage'); im.image=img; t.nodes.active=im; im.select=True
        tmp.append((slot,slot.material)); slot.material=m
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; sc.cycles.samples=6
    bpy.ops.object.bake(type='EMIT',margin=6)
    for s,m in tmp: b=s.material; s.material=m; bpy.data.materials.remove(b)
def finalizar(OUT,nome,pivos,tamanhos,espelhar):
    """tamanhos: {prefixo da colecao:(grupo de textura, resolucao)}; espelhar: {destino: origem} (copia espelhada em X, mesma UV)"""
    import numpy as np
    if '--rascunho' in sys.argv: tamanhos={k:(g,max(128,r//4)) for k,(g,r) in tamanhos.items()}
    dg=bpy.context.evaluated_depsgraph_get(); tot=0; TX=os.path.join(OUT,'texturas'); os.makedirs(TX,exist_ok=True); feito=[]
    for cn,c in COL.items():
        b=bmesh.new(); names=[]
        for o in list(c.objects):
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); ms=[m.name for m in me.materials]
            names+=[m for m in ms if m not in names]; idx=[0]*len(me.polygons); me.polygons.foreach_get('material_index',idx); me.polygons.foreach_set('material_index',[names.index(ms[i]) for i in idx]); b.from_mesh(me)
        for o in list(c.objects): bpy.data.objects.remove(o)
        bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
        piv=Vector(next((p for k,p in pivos.items() if cn.startswith(k)),(0,0,0))); bmesh.ops.translate(b,verts=b.verts,vec=-piv)
        me=bpy.data.meshes.new(cn); b.to_mesh(me); b.free(); g,res=tamanhos[cn]
        for m in names:
            k=m+'__'+g
            if k not in bpy.data.materials: q=MAT[m].copy(); q.name=k
            me.materials.append(bpy.data.materials[k])
        me.uv_layers.new(name='UV'); o=bpy.data.objects.new(cn,me); o.location=piv; c.objects.link(o); feito.append((o,g,res))
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.use_denoising=False
    for o,g,res in feito:
        bpy.context.view_layer.objects.active=o
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=3/res,area_weight=0,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
        roda=g.split('_')[0] in('diant','tras')
        for x,_,_ in feito: x.hide_render=x is not o if roda else x.name.startswith('roda')
        so=[a[8:].split(',') for a in sys.argv if a.startswith('--assar=')]; arq=os.path.join(TX,g+'.png')
        if so and g not in so[0] and os.path.exists(arq):   # reaproveita a textura pronta
            fi=bpy.data.images.load(arq); fi.name=g; fi.alpha_mode='CHANNEL_PACKED'; fi.filepath='//texturas/'+g+'.png'
            for m in o.data.materials: preview(m,fi)
            tot+=sum(len(p.vertices)-2 for p in o.data.polygons); continue
        ims=[]
        for modo in ('cor','brilho'):
            im=bpy.data.images.new(g+'_'+modo,res,res,float_buffer=True); _assar(o,im,modo,not roda and g!='interior'); a=np.empty(res*res*4,'f'); im.pixels.foreach_get(a); ims.append(a.reshape(-1,4))
        srgb=np.clip(ims[0][:,:3],0,1); srgb=np.where(srgb<=.0031308,srgb*12.92,1.055*srgb**(1/2.4)-.055)
        px=np.concatenate([srgb,np.clip(ims[1][:,:1],.02,1)],1).astype('f').ravel()
        fi=bpy.data.images.new(g,res,res,alpha=True); fi.alpha_mode='CHANNEL_PACKED'; fi.pixels.foreach_set(px); fi.filepath_raw=os.path.join(TX,g+'.png'); fi.file_format='PNG'; fi.save()
        fi.source='FILE'; fi.filepath='//texturas/'+g+'.png'
        for m in o.data.materials: preview(m,fi)
        t=sum(len(p.vertices)-2 for p in o.data.polygons); tot+=t; print('%-20s %6d tris  textura %s %d'%(o.name,t,g,res),flush=True)
    for x,_,_ in feito: x.hide_render=False
    for d,s in espelhar.items():
        for o,g,_ in list(feito):
            if o.name.startswith(s):
                me=o.data.copy(); esp=d.endswith('esq')
                if esp: me.transform(Matrix.Scale(-1,4,(1,0,0))); me.flip_normals()
                n=o.name.replace(s,d); q=bpy.data.objects.new(n,me); q.location=next(p for k,p in pivos.items() if n.startswith(k)); col(n).objects.link(q); tot+=sum(len(p.vertices)-2 for p in me.polygons)
    print('TOTAL',tot); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,nome+'.blend'))
def preview(m,img):
    n=m.name.split('__')[0]; c,ro,me,sp,suj,var=ACAB[n]; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    if n in('vidro','vidro_claro','fresta'): return
    i=t.nodes.new('ShaderNodeTexImage'); i.image=img; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    t.links.new(i.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*c,1) if n=='pintura' else (1,1,1,1); t.links.new(mx.outputs[2],b.inputs['Base Color'])
    r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=max(sp,.01); r.inputs[3].default_value=min(1,ro+.35); r.inputs[4].default_value=ro; t.links.new(i.outputs[1],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness'])
    if n=='pintura' and 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.06
def cena(blend,OUT,cameras,amostras=32):
    bpy.ops.wm.open_mainfile(filepath=blend); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=amostras; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1280,720
    w=bpy.data.worlds.new('ceu'); sc.world=w; w.use_nodes=True; t=w.node_tree; sky=t.nodes.new('ShaderNodeTexSky'); sky.sun_elevation=math.radians(32); sky.sun_rotation=math.radians(38); sky.sun_intensity=.55
    if hasattr(sky,'sun_size'): sky.sun_size=math.radians(1.6)
    t.links.new(sky.outputs[0],t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=.16; sc.view_settings.exposure=-1.35
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    m=bpy.data.materials.new('asfalto'); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); g=t.nodes.new('ShaderNodeNewGeometry')
    n1=t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=90; n2=t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=3.5; n2.inputs['Detail'].default_value=8
    for n in (n1,n2): t.links.new(g.outputs['Position'],n.inputs['Vector'])
    r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.045,.045,.047,1); r.color_ramp.elements[1].color=(.105,.102,.10,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; t.links.new(n2.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.01; t.links.new(n1.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    me=bpy.data.meshes.new('chao'); me.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('chao',me))
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.clip_start=.03; sc.collection.objects.link(cam); sc.camera=cam
    for n,p,q,f in cameras:
        cam.location=p; cam.data.lens=f; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.view_settings.exposure=.6 if n in('painel','motorista') else -1.35; sc.render.filepath=os.path.join(OUT,'render',n+'.png'); bpy.ops.render.render(write_still=True)
