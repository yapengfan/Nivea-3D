"""Portable body / 14 parts. Run only in the temporary stage610 scene."""
import sys,bpy,json,time
from pathlib import Path
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0]).resolve()
pkg=Path(args[1]).resolve()
s=bpy.context.scene
s.frame_set(1)
objs=sorted([o for o in s.objects if o.type=='MESH' and o.name.startswith('UV0_')],key=lambda ob:ob.name)
assert len(objs)==14 and Path(bpy.data.filepath).stem=='stage'
rig=s.objects['Dragon Girl | Rig']
assert rig.data.pose_position=='REST'
bpy.ops.object.select_all(action='DESELECT')
meshes=np.load(work/'bind.npz')
uvs=np.load(work/'pack.npz')
origuv=objs[0].data.uv_layers[0].name
delivery='Delivery'
used=set()
restore_uv={}
for i,ob in enumerate(objs):
    m=ob.data
    assert 0<len(m.uv_layers)<8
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
# This GLB is an interchange body subset. The production scene remains untouched.
sm=bpy.data.materials.new('Nivea_Body_Pearl')
sm.use_nodes=True;sm.use_backface_culling=False
g=sm.node_tree
p=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
p.location=(210,80)
def tex(name,space,y):
    node=g.nodes.new('ShaderNodeTexImage')
    node.location=(-490,y)
    node.width=240
    node.image=bpy.data.images.load(str(pkg/name),check_existing=False)
    node.image.colorspace_settings.name=space
    node.name=node.label=node.image.name
    node.interpolation='Linear';node.extension='EXTEND'
    assert node.image.size[0]==node.image.size[1]==4096
    return node.outputs[0]
albedo=tex('Nivea_Body_BaseColor_4K.png','sRGB',330)
orm=tex('Nivea_Body_ORM_4K.png','Non-Color',-40)
split=g.nodes.new('ShaderNodeSeparateColor');split.location=(-160,-20)
g.links.new(orm,split.inputs[0]);g.links.new(albedo,p.inputs['Base Color'])
g.links.new(split.outputs[1],p.inputs['Roughness']);g.links.new(split.outputs[2],p.inputs['Metallic'])
g.nodes.get('Material Output').location=(600,70)
stats=[]
bgeo={}
for i,ob in enumerate(objs):
    m=ob.data
    while len(m.uv_layers)>1:m.uv_layers.remove(m.uv_layers[0])
    m.uv_layers[0].name='UV0'
    m.uv_layers[0].active_render=True
    assert len(m.uv_layers)==1
    a=np.empty(len(m.loops)*2,'f')
    m.uv_layers[0].uv.foreach_get('vector',a)
    assert np.max(abs(a-uvs[f'uv{i}'].ravel()))<1e-6
    for n in [a.name for a in m.color_attributes]:m.color_attributes.remove(m.color_attributes[n])
    m.materials.clear();m.materials.append(sm)
    m.polygons.foreach_set('material_index',np.zeros(len(m.polygons),'i'))
    m.update()
    am=ob.modifiers.new('Skin','ARMATURE');am.object=rig;am.use_vertex_groups=True
    names={vg.index:vg.name for vg in ob.vertex_groups}
    weights=[sum(e.weight for e in v.groups if names[e.group] in rig.data.bones and rig.data.bones[names[e.group]].use_deform) for v in m.vertices]
    assert min(weights)>.998
    geo=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',geo)
    mat=np.array(ob.matrix_world)
    world=geo.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    bgeo[ob.name]=world
    stats.append(dict(name=ob.name,vertices=len(m.vertices),triangles=len(m.polygons),bounds=[world.min(0).tolist(),world.max(0).tolist()],unweighted=0))
np.savez_compressed(work/'reference_vertices.npz',**bgeo)
rig.hide_viewport=False;rig.hide_set(False);rig.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.context.view_layer.update()
assert set(bpy.context.selected_objects)==set(objs+[rig])
glb=pkg/'Nivea_Body_UV0.glb'
opts=dict(filepath=str(glb),use_selection=True,export_format='GLB',export_image_format='AUTO',
          export_skins=True,export_all_influences=True,export_rest_position_armature=True,export_animations=False,
          export_leaf_bone=False,export_def_bones=False,export_yup=True,export_morph=False,
          export_apply=False,export_vertex_color='NONE',export_attributes=False,export_normals=True,
          export_texcoords=True,export_materials='EXPORT')
assert bpy.ops.export_scene.gltf(**opts)=={'FINISHED'}
b=glb.read_bytes()
d=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
pbr=d['materials'][0]['pbrMetallicRoughness']
print('Material',pbr,flush=True)
fields=[list(p['attributes']) for me in d['meshes'] for p in me['primitives']]
report=dict(components=stats,materials=[m['name'] for m in d['materials']],embedded_images=d['images'],pbr=pbr,attributes=fields,
            skins=[len(a['joints']) for a in d['skins']],skinned_nodes=sum('skin' in n for n in d['nodes']),uv='TEXCOORD_0',
            triangles=sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives']))
print('glTF 2.0',len(d['meshes']),'meshes',len(d['materials']),'material(s)',len(d['images']),'images',report['skins'],report['triangles'],'triangles')
assert len(d['meshes'])==14 and len(d['materials'])==1 and report['skinned_nodes']==14
assert all('TEXCOORD_0' in l and 'TEXCOORD_1' not in l and 'COLOR_0' not in l and 'JOINTS_0' in l and 'WEIGHTS_0' in l for l in fields)
assert len(d['images'])==2 and all(i['mimeType']=='image/png' and 'bufferView' in i for i in d['images'])
assert 'baseColorTexture' in pbr and 'metallicRoughnessTexture' in pbr
assert report['triangles']==sum(o['triangles'] for o in stats)
(work/'portable.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
