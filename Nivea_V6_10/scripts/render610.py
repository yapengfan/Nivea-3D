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
for o in s.objects:
    if o.type=='CURVE' and o.name.startswith('600 |'):o.hide_render=True
for key,view in {
    'back':((.018,-.013,.013),180,1.123,922,1290,12,.018),
    'upper':((.061,-.014,.244),180,.545,1096,938,13,.0),
    'turn':((.035,-.016,.194),137,.658,965,1014,12,.065),
    'train':((.043,-.014,-.215),201,.617,1090,1030,12,.06),
    'wing':((.04,.131,.186),-157,.42,982,869,14,.07),
    'nape':((.026,-.013,.239),156,.309,1048,917,12,.31),
    'head':((.06,-.015,.310),187,.328,941,883,13,.08),
    'waist':((.04,-.015,.047),180,.498,980,836,14,.075),
    'front':((.081,-.013,.012),0,1.145,860,1250,14,0),
    'face':((.155,-.01343,.3545),0,.147,980,860,14,0)
}.items():
    if want(key):render(s,key,*view)

for o in s.objects:
    if o.type=='CURVE' and o.name.startswith('600 |'):o.hide_render=True
    if o.type!='MESH':continue
    if o==h or o.name.startswith(('Lid |','Mouth |','V410 |','V48 |','Silver filaments','Wing_','Blossom | Occipital','Clasp | Silk foundation','Horn.', 'Temple |','Tail |','418 | Silk trim • Temple')):o.hide_render=True
for key,view in {
    'frontbody':((.118,-.013,.202),0,.327,980,952,10,.0),
    'lateral':((.074,-.013,.196),100,.349,1010,943,10,.018),
    'skin':((.058,-.013,.196),180,.336,1024,948,12,.07),
    'body':((.055,-.013,.183),136,.318,954,959,12,.04),
    'right':((.053,-.013,.19),-134,.339,957,944,12,.02),
}.items():
    if want(key):render(s,key,*view)
