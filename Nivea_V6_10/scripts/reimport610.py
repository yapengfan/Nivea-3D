from pathlib import Path
import bpy, sys, math, json
import numpy as np
from collections import Counter,defaultdict
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
h=s.objects['Head and hair | connected shell']
rig=s.objects['Dragon Girl | Rig']
lids=[o for o in s.objects if o.name.startswith("Lid | ")]
dg=bpy.context.evaluated_depsgraph_get()
def getco(k):
    box=k.data if not hasattr(k,"foreach_get") else k
    a=np.empty(len(box)*3,np.float32);box.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def co(o,ev=True):
    ob=o.evaluated_get(dg) if ev else o
    M=np.array(ob.matrix_world)
    return (getco(ob.data.vertices)@M[:3,:3].T+M[:3,3])*1000
def surf(points,me,mat=0):
    return BVHTree.FromPolygons(points,[p.vertices[:] for p in me.polygons if mat==None or p.material_index==mat])
def at(t,y,z):
    p,_,_,_=t.ray_cast((210.,float(y),float(z)),(-1,0,0),120.)
    return p.x if p else float('nan')
keys=h.data.shape_keys.key_blocks
def restcoords(obj=h):
    ks=obj.data.shape_keys.key_blocks
    a=getco(ks[0])
    for k in list(ks)[1:]:
        if not k.mute and k.value!=0.:a+=k.value*(getco(k)-getco(k.relative_key))
    M=np.array(obj.matrix_world)
    return (a@M[:3,:3].T+M[:3,3])*1000
def sample(t,pts):
    return np.array([at(t,y,z) for x,y,z in pts])
def stats(x):
    return np.round(np.nanpercentile(x,[0,10,50,90,100]),4)
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]); folder.mkdir(parents=True,exist_ok=True)
tag=args[1]
def render(v,name,center,angle,scale,w=700,height=700,samples=8,tilt=0):
    v.render.engine='CYCLES';v.cycles.samples=samples;v.cycles.use_denoising=True;v.cycles.use_adaptive_sampling=False
    v.cycles.device='GPU' if gpu else 'CPU'
    v.render.use_persistent_data=True
    v.render.image_settings.file_format='PNG';v.render.image_settings.color_mode='RGB';v.render.image_settings.color_depth='8'
    v.render.resolution_percentage=100;v.render.resolution_x=w;v.render.resolution_y=height
    v.render.use_border=False;v.render.use_stamp=False
    cam=v.camera
    if not cam or not cam.name.startswith('Inspection'):
        cam=bpy.data.objects.new('Inspection '+name,bpy.data.cameras.new('Inspection camera'))
        v.collection.objects.link(cam)
        v.camera=cam
    for mr in v.timeline_markers: mr.camera=None
    cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.data.clip_start=.001;cam.data.clip_end=5
    a=math.radians(angle);axis=Vector((math.cos(a),math.sin(a),tilt)).normalized()
    cam.location=Vector(center)+axis*.53
    cam.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
    v.render.filepath=str(folder/(tag+'_'+name+'.png'))
    bpy.ops.render.render(scene=v.name,write_still=True)
gpu=False
try:
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
    for d in p.devices:
        d.use=d.type=='OPTIX'
        if d.use:gpu=True
except Exception as e:print(e)
print('GPU',gpu,flush=True)

print('device GPU',gpu)
want=lambda a: len(args)<3 or a in args[2:]

for ob in s.objects:
    if ob.type in {'MESH','CURVE','ARMATURE'}:ob.hide_render=True
existing=set(ob.as_pointer() for ob in bpy.data.objects)
file=Path(bpy.data.filepath).parent/'transfer'/'Nivea_Body_UV0.glb'
imp=bpy.ops.import_scene.gltf(filepath=str(file),import_pack_images=True,merge_vertices=False)
bpy.context.view_layer.update()
assert imp=={'FINISHED'}
imports=[ob for ob in bpy.data.objects if ob.as_pointer() not in existing]
print('ADDED',[(x.name,x.type) for x in imports][:15],flush=True)
for ob in imports:
    if ob.type=='MESH' and not ob.name.startswith('UV0_'):
        ob.hide_render=True
        continue
    if ob.name not in s.objects:s.collection.objects.link(ob)
bpy.context.window.scene=s
bpy.context.view_layer.update()
skin=sorted([ob for ob in imports if ob.type=='MESH' and ob.name.startswith('UV0_')],key=lambda ob:ob.name)
arm=[ob for ob in imports if ob.type=='ARMATURE']
assert len(skin)==14 and len(arm)==1
dg=bpy.context.evaluated_depsgraph_get()
mt=skin[0].active_material
ims=[n.image for n in mt.node_tree.nodes if n.type=='TEX_IMAGE']
print('reimported',[(im.name,im.colorspace_settings.name,im.size[:]) for im in ims],flush=True)
for im in ims:im.pixels[0]
assert len(ims)==2 and all(tuple(im.size)==(4096,4096) and im.has_data for im in ims)
assert all(ob.active_material==mt and len(ob.data.uv_layers)==1 and ob.find_armature()==arm[0] for ob in skin)
print('IMPORTED',len(arm[0].data.bones),'bones',flush=True)
check=dict(joints=len(arm[0].data.bones),images=[(im.name,im.colorspace_settings.name) for im in ims],diagnosis=[])
for ob in skin:
    xyz=co(ob,True)*.001
    ident=ob.name
    print(ident,len(ob.data.polygons),xyz.min(0).round(6),xyz.max(0).round(6),flush=True)
    check['diagnosis'].append([ident,len(ob.data.polygons),xyz.min(0).tolist(),xyz.max(0).tolist()])
(folder/(tag+'_validation.json')).write_text(json.dumps(check,indent=2),'utf-8')
for key,view in {
 'skin':((.058,-.013,.196),180,.336,1024,948,10,.07),
 'collar':((.118,-.013,.202),0,.358,880,874,9,.0),
 'body':((.055,-.013,.183),136,.318,904,911,9,.04),
 'front':((.080,-.012,-.084),0,.865,730,1140,12,.01),
 'rear':((.080,-.012,-.084),168,.88,752,1120,10,.035),
 'right':((.080,-.012,-.084),64,.88,745,1130,9,.015),
}.items():
    if want(key):render(s,key,*view)
