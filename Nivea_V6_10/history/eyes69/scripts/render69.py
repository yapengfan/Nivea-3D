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
def clay_scene():
    v=bpy.data.scenes.new('Surface check')
    v.view_settings.view_transform=s.view_settings.view_transform
    v.view_settings.look=s.view_settings.look
    v.world=bpy.data.worlds.new('Stone');v.world.color=(.25,.245,.29)
    for name,direction,power,color in [('Top',(-.66,-.38,-.82),3.7,(1,.96,.92)),('Side',(.27,.77,-.35),2.,(.88,.88,1.))]:
        l=bpy.data.lights.new(name,'SUN');l.energy=power;l.angle=.16;l.color=color
        ob=bpy.data.objects.new(name,l);v.collection.objects.link(ob);ob.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
    me=bpy.data.meshes.new('surface')
    points=restcoords(h)*.001
    m=h.data
    # Material 0 has two separate brow islands, excluded from relief check.
    brow=m.attributes['621 | Brow shells'].data
    polys=[p.vertices[:] for p in m.polygons if p.material_index==0 and not brow[p.vertices[0]].value]
    me.from_pydata(points,[],polys);me.update()
    for f in me.polygons:f.use_smooth=True
    ob=bpy.data.objects.new('Surface',me);v.collection.objects.link(ob)
    return v
if any(want(n) for n in ['clay','ridge','shell','reverse','surface']):
    v=clay_scene()
    for key,view in {
        'clay':((.153,-.01343,.363),0,.091,1050,538,7,0.),
        'ridge':((.154,-.03545,.363),-65,.052,840,591,8,.06),
        'shell':((.154,.00859,.363),51,.055,840,590,8,.09),
        'reverse':((.151,.008,.364),74,.065,860,606,8,-.12),
        'surface':((.154,-.01343,.356),-24,.117,820,731,7,.02),
    }.items():
        if want(key):render(v,key,*view)
s.frame_set(1);bpy.context.view_layer.update()
for key,view in {
    'full':((.081,-.013,.012),0,1.145,860,1250,16,0),
    'front':((.155,-.01343,.3545),0,.147,980,860,16,0),
    'angle':((.150,-.01343,.3565),-40,.146,950,838,16,0.04),
    'side':((.155,.007,.36),65,.088,820,655,15,.01),
    'eyes':((.155,-.01343,.362),0,.094,1120,480,22,0),
    'tilt':((.155,-.01343,.362),24,.113,914,563,15,-.14)
}.items():
    if want(key):render(s,key,*view)
for key,f,yaw in [('half',41,-13),('blink',42,0),('blinkSide',43,48),('turn',465,-12),('motion',371,0)]:
    if not want(key):continue
    s.frame_set(f);bpy.context.view_layer.update()
    head=rig.evaluated_get(dg).pose.bones['Head']
    A=rig.matrix_world@head.matrix@head.bone.matrix_local.inverted()@rig.matrix_world.inverted()
    pt=A@Vector((.154,-.01343,.3555))
    angle=math.degrees(math.atan2(A[1][0],A[0][0]))+yaw
    render(s,key,pt,angle,.142,856,766,14,.015)
