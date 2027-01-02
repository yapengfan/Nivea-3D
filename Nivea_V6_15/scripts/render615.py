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
    if name in ("match","matchHD","rest","cameo"):cam.rotation_euler=(cam.rotation_euler.to_quaternion()@Matrix.Rotation(math.radians(7.8),4,'Z').to_quaternion()).to_euler()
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
ctrl=s.objects['Face | Animator']
neutral=ctrl.get('Breath',0.)
for key,view in {
    'portrait':((.155,-.01343,.360),0,.178,1180,864,16,0.00),
    'test':((.155,-.01343,.360),0,.164,880,647,8,0.00),
    'match':((.155,-.01343,.358),-6,.178,1068,668,11,.024),
    'angle':((.142,-.01343,.359),35,.181,940,750,12,.031),
    'profile':((.133,-.01343,.358),-57,.191,884,700,10,0),
    'blink':((.155,-.01343,.359),0,.163,890,580,11,0),
    'partial':((.151,-.01343,.357),-22,.159,862,613,10,.034),
    'smile':((.155,-.01343,.36),0,.168,864,664,11,0),
    'voice':((.155,-.01343,.352),21,.182,900,742,13,.016),
    'matchHD':((.155,-.01343,.358),-6,.178,1620,1024,24,.024),
    'front':((.081,-.013,.012),0,1.145,994,1450,16,0),
    'back':((.018,-.013,.013),180,1.123,922,1290,13,.018),
    'upper':((.081,-.013,.191),0,.757,1650,1470,16,0.00),
    'panel':((.118,-.013,.199),0,.290,1080,1030,16,0.00),
    'membrane':((.072,.170,.148),0,.317,990,890,16,.02),
    'neck':((.147,-.013,.247),14,.222,1030,846,15,.09),
    'shoulder':((.089,-.013,.273),-18,.48,1280,905,16,.079),
    'tress':((-.012,-.013,.257),158,.522,1014,1096,13,.02),
    'tresses':((.018,-.013,.209),192,.675,1100,1152,15,.06),
    'veil':((.076,-.013,.365),23,.345,1090,890,14,.036),
    'sash':((.088,-.013,.069),-28,.464,1214,1033,14,.092),
    'train':((.043,-.014,-.215),201,.617,1090,1030,12,.06),
    'dress':((.079,-.013,-.078),-12,.883,910,1230,13,.03),
    'cameo':((.125,-.01343,.340),-7,.291,1296,1296,24,.03),
}.items():
    if want(key):
        if key in ['blink','partial','smile','voice']:
            h['Blink.L']=1. if key=='blink' else (.46 if key=='partial' else 0.)
            h['Blink.R']=h['Blink.L'];h.update_tag()
            if 'Breath' in ctrl:ctrl['Breath']=0. if key=='smile' else neutral
            ctrl['A']=.59 if key=='voice' else 0.
            ctrl.update_tag();bpy.context.view_layer.update()
        render(s,key,*view)
        if key in ['blink','partial','smile','voice']:
            h['Blink.L']=h['Blink.R']=0.;ctrl['Breath']=neutral;ctrl['A']=0.;h.update_tag();ctrl.update_tag();bpy.context.view_layer.update()
