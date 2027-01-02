"""Transfer one UV0 set in a temporary bind-space scene. Blender Cycles."""
import sys,bpy,json,time
from pathlib import Path
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0]).resolve()
pkg=Path(args[1]).resolve()
s=bpy.context.scene
s.frame_set(1)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout615 import *
pkg.mkdir(parents=True,exist_ok=True)
group=args[2];res=SIZES[group]
ix=lambda ob:int(ob.name[4:6])
objs=sorted([o for o in s.objects if o.type=='MESH' and o.name.startswith('UV0_') and ix(o) in ATLAS[group]],key=ix)
assert objs and Path(bpy.data.filepath).stem=='stage'
rig=s.objects['Dragon Girl | Rig']
assert rig.data.pose_position=='REST'
bpy.ops.object.select_all(action='DESELECT')
meshes=np.load(work/'bind.npz')
uvs=np.load(work/('pack'+group+'.npz'))
origuv=next(o.data.uv_layers[0].name for o in objs if o.data.uv_layers)
delivery='Delivery'
used=set()
restore_uv={}
for ob in objs:
    i=ix(ob)
    m=ob.data
    assert len(m.uv_layers)<8
    if not len(m.uv_layers):m.uv_layers.new(name='Reference')
    uv_active=next((a.name for a in m.uv_layers if a.active_render),m.uv_layers[0].name)
    for k in set(p.material_index for p in m.polygons):restore_uv.setdefault(m.materials[k].node_tree,uv_active)
    vi=np.empty(len(m.loops),dtype='i')
    m.loops.foreach_get('vertex_index',vi)
    assert np.array_equal(vi,meshes['f'+str(i)].ravel())
    a=uvs['uv'+str(i)].astype('f').ravel()
    k=m.uv_layers.new(name=delivery,do_init=False)
    k.uv.foreach_set('vector',a)
    m.uv_layers.active_index=len(m.uv_layers)-1
    k.active_render=True
    m.update()
    used.update(m.materials[j] for j in set(int(p.material_index) for p in m.polygons))
    ob.hide_set(False);ob.hide_viewport=ob.hide_render=False;ob.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.context.view_layer.update()
# Flatten the actual illustration graphs to light-independent dye and ORM passes.
# Keep jacquard masks, bound edges, instep correction and skin transitions.
# Strip only the view-/normal-dependent lighting and high-frequency grain.
def link(g,k,v):
    if isinstance(v,bpy.types.NodeSocket):g.links.new(v,k)
    else:
        if k.is_linked:g.links.remove(k.links[0])
        k.default_value=v
def get(k):
    if k.is_linked:return k.links[0].from_socket
    if k.type in {'RGBA','VECTOR'}:return tuple(k.default_value)
    return float(k.default_value)
def rgb(g,c):
    n=g.nodes.new('ShaderNodeRGB');n.outputs[0].default_value=c
    return n.outputs[0]
def mix(g,t,a,b):
    q=g.nodes.new('ShaderNodeMixRGB');link(g,q.inputs[0],t);link(g,q.inputs[1],a);link(g,q.inputs[2],b)
    return q.outputs[0]
def emitorm(g,r,m,alpha=1.):
    q=g.nodes.new('ShaderNodeCombineColor')
    for k,v in enumerate([alpha,r,m]):link(g,q.inputs[k],v)
    return q.outputs[0]
def calc(g,op,x,y):
    a=g.nodes.new('ShaderNodeMath');a.operation=op;link(g,a.inputs[0],x);link(g,a.inputs[1],y)
    return a.outputs[0]
def solve(g,n,orm=False):
    if n.type in {'EMISSION','BSDF_TRANSLUCENT','BSDF_DIFFUSE'}:
        if orm:return (1.,.51,0.,1.)
        return get(n.inputs[0])
    if n.type=='BSDF_PRINCIPLED':
        if not orm:return get(n.inputs[0])
        # No specular grain on skin in a realtime application.
        if n.label in ('Shoulder tone','Rose porcelain','Instep above the binding'):return (1.,.585,0.,1.)
        return emitorm(g,get(n.inputs['Roughness']),get(n.inputs['Metallic']),get(n.inputs['Alpha']))
    if n.type=='GROUP':
        if n.node_tree.name.startswith('510 | Bias'):
            base=solve(g,n.inputs[0].links[0].from_node,orm)
            return mix(g,n.outputs['Region'],base,n.outputs['BRDF' if orm else 'Dye'])
        if n.node_tree.name.startswith('421 |'):
            return solve(g,n.inputs[0].links[0].from_node,orm)
        if n.node_tree.name.startswith('6100 |'):
            uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map='6100 | Dorsal silk'
            tex=g.nodes.new('ShaderNodeTexImage');tex.extension='EXTEND'
            tex.image=bpy.data.images['Back_Height_Skin_Silver.png' if orm else 'Back_Pearl_and_Petal.png']
            link(g,tex.inputs['Vector'],uv.outputs[0])
            if not orm:return tex.outputs[0]
            sep=g.nodes.new('ShaderNodeSeparateColor');link(g,sep.inputs[0],tex.outputs[0])
            rough=calc(g,'SUBTRACT',calc(g,'ADD',.444,calc(g,'MULTIPLY',.125,sep.outputs[1])),calc(g,'MULTIPLY',.12,sep.outputs[2]))
            return emitorm(g,rough,calc(g,'MULTIPLY',.21,sep.outputs[2]))
    if n.type=='MIX_SHADER':
        src=n.inputs[1].links[0].from_node
        col=solve(g,src,orm)
        if not n.inputs[0].is_linked or n.inputs[2].links[0].from_node.type in {'EMISSION','BSDF_TRANSLUCENT'}:return col
        fac=get(n.inputs[0])
        if fac.name=='Backfacing':return col
        if n.name.startswith('6100 |'):
            a=g.nodes.new('ShaderNodeAttribute');a.attribute_name='6100 | Back coverage'
            fac=a.outputs['Fac']
        return mix(g,fac,col,solve(g,n.inputs[2].links[0].from_node,orm))
    raise RuntimeError((n.name,n.type,n.label))
def unlight(g):
    uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=restore_uv.get(g,origuv)
    for n in list(g.nodes):
        if n.type=='TEX_IMAGE' and not n.inputs['Vector'].is_linked:link(g,n.inputs['Vector'],uv.outputs[0])
        if n.type=='TEX_COORD':
            for line in list(n.outputs['UV'].links):link(g,line.to_socket,uv.outputs[0])
        if n.type=='UVMAP' and not n.uv_map:n.uv_map=restore_uv.get(g,origuv)
        if n.type!='GROUP':continue
        nm=n.node_tree.name.removeprefix('630 | ')
        if nm.startswith('530 | Moonlight'):
            val=get(n.inputs[0])
            for l in list(n.outputs['Tint'].links):link(g,l.to_socket,val)
        if nm.startswith(('530 | Pearl','530 | Silver','530 | Lavender')):
            link(g,n.inputs[1],0.);link(g,n.inputs[2],0.)
        if nm.startswith('530 | Camellia'):
            link(g,n.inputs[2],0.)
            # Neutralize dark ambient stains inherited on exposed skin, without dissolving garment edges.
            if n.inputs[0].is_linked and g!=arm and '611 | Brow ink' not in g.nodes:
                dye=get(n.inputs[0])
                sep=g.nodes.new('ShaderNodeSeparateColor');link(g,sep.inputs[0],dye)
                f=g.nodes.new('ShaderNodeMapRange');f.interpolation_type='SMOOTHSTEP';f.clamp=True
                link(g,f.inputs[0],sep.outputs[0])
                for ii,val in enumerate([.46,.923,.74,.048],1):link(g,f.inputs[ii],val)
                link(g,n.inputs[0],mix(g,f.outputs[0],dye,(.926,.727,.722,1.)))
        if nm.startswith('580 | Silk'):
            for key in ('Violet','Satin'):
                if n.inputs.get(key):link(g,n.inputs[key],0.)
        if nm.startswith('580 | Sterling'):
            # Feed chased metal pigment, without the painted viewing-angle highlight.
            val=get(n.inputs[0])
            for l in list(n.outputs[0].links):link(g,l.to_socket,val)
arm=bpy.data.node_groups['510 | Bias binding • armhole']
unlight(arm)
out=next(n for n in arm.nodes if n.type=='GROUP_OUTPUT')
last=out.inputs[0].links[0].from_node
f=get(last.inputs[0]); detail=last.inputs[2].links[0].from_node
for name,kind,val in [('Dye','Color',solve(arm,detail)),('BRDF','Color',solve(arm,detail,True)),('Region','Float',f)]:
    arm.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+kind)
    link(arm,out.inputs[name],val)
passes={}
for mt in sorted(used,key=lambda k:k.name):
    g=mt.node_tree
    unlight(g)
    main=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL' and n.target in {'CYCLES','ALL'})
    graph=main.inputs['Surface'].links[0].from_node
    albedo=solve(g,graph);orm=solve(g,graph,True)
    if mt.name.startswith(('Petal | Knuckles','Petal | Knee','Petal | Under')):orm=(1.,.585,0.,1.)
    if mt.name.startswith('Face |'):
        albedo=g.nodes['611 | Brow ink'].outputs[0];orm=(1.,.626,0.,1.)
    em=g.nodes.new('ShaderNodeEmission')
    link(g,main.inputs['Surface'],em.outputs[0])
    for n in g.nodes:n.select=False
    dst=g.nodes.new('ShaderNodeTexImage')
    dst.select=True;g.nodes.active=dst
    passes[mt]=(albedo,orm,em,dst)
    print('PASS',mt.name,flush=True)
s.render.engine='CYCLES'
s.cycles.samples=1
s.cycles.device='CPU'
if '--optix' in args:
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    for gpu in prefs.devices:gpu.use=gpu.type=='OPTIX'
    if any(gpu.use for gpu in prefs.devices):s.cycles.device='GPU'
s.render.use_persistent_data=True
s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=False
s.cycles.bake_type='EMIT'
s.render.bake.target='IMAGE_TEXTURES'
s.render.bake.use_cage=False
s.render.bake.use_selected_to_active=False
s.render.bake.use_clear=True
s.render.bake.margin_type='EXTEND';s.render.bake.margin=5
for ob in s.objects:
    if ob not in objs and ob.type in {'MESH','CURVE','LIGHT'}:
        if ob.animation_data:
            for d in ob.animation_data.drivers:
                if d.data_path=='hide_render':d.mute=True
        ob.hide_render=True
# Entries need to exist even in unused slots on some Cycles versions.
for ob in objs:
    for k in ob.material_slots:
        if k.material not in used:k.material=next(iter(used))
bpy.context.view_layer.update()
# Join only staging subsets whose shaders don't read Object or Generated and which share UV layer names.
# This prevents clearing a 4K destination dozens of times for tiny jewel pieces.
if group in ('Jewel','Dragon','Pearl'):
    from collections import defaultdict
    buckets=defaultdict(list)
    for o in objs:
        key=tuple(layer.name for layer in o.data.uv_layers)
        buckets[key].append(o)
    objs=[]
    for batch in buckets.values():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in batch:ob.select_set(True)
        bpy.context.view_layer.objects.active=batch[0]
        if len(batch)>1:assert bpy.ops.object.join()=={'FINISHED'}
        objs.append(batch[0])
    for ob in objs:ob.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.context.view_layer.update()
print('Bake target',len(objs),len(passes),flush=True)
for k,layer in enumerate(['BaseColor','RMA']):
    name='Nivea_'+group+'_'+layer
    t=time.time()
    if len(args)>3 and str(k) not in args[3:]:continue
    im=bpy.data.images.new(name,width=res,height=res,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color' if k else 'sRGB'
    im.file_format='PNG'
    im.filepath_raw=str(pkg/(name+'.png'))
    for mt,p in passes.items():
        link(mt.node_tree,p[2].inputs[0],p[k])
        p[3].image=im
        mt.node_tree.nodes.active=p[3]
    bpy.context.view_layer.update()
    print('BAKING',name,flush=True)
    assert bpy.ops.object.bake(type='EMIT',use_clear=True,margin=5,margin_type='EXTEND',uv_layer=delivery,use_selected_to_active=False,target='IMAGE_TEXTURES')=={'FINISHED'}
    im.save()
    print('WROTE',im.filepath_raw,'elapsed',round(time.time()-t,2),flush=True)
