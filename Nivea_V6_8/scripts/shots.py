import bpy, numpy as np, sys, os, math, json
from collections import Counter, defaultdict
from mathutils import Vector, Matrix
from pathlib import Path
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'scripts'))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()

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
    cam.location=Vector(center)+axis*.91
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


views={
 'hand':(1,(.115,-.230,.006),-72,.115,860,738,20,.44),
 'handL':(1,(.117,.215,.009),71,.115,860,738,20,.52),
 'greet':(267,(.218,-.043,.278),-10,.145,880,675,18,.12),
 'facehand':(466,(.199,.066,.352),7,.237,860,724,18,.15),
 'fitting':(1,(.183,.057,.013),21,.137,815,784,20,.04),
 'garter':(1,(.159,-.065,-.084),-11,.103,840,610,18,.06),
 'sleeve':(1,(.138,-.117,.143),-22,.087,860,616,18,.15),
 'seam':(1,(.208,-.008,-.302),4,.115,820,726,19,.04),
 'frontlock':(1,(.151,-.012,.378),-7,.195,840,740,18,.08),
 'temple':(1,(.152,.042,.389),27,.073,820,680,22,.045),
 'knot':(1,(.175,-.074,.089),-23,.093,845,697,22,.07),
 'edge':(1,(.175,-.074,.089),24,.093,845,697,22,.18),
 'back':(1,(-.042,-.01,.250),163,.482,840,925,16,.04),
 'filaments':(1,(-.038,-.019,.311),164,.196,874,716,18,.06),
 'full':(1,(.081,-.013,.012),0,1.145,860,1250,14,0),
 'bow':(166,(.081,-.013,.008),-31,1.16,794,1010,12,.07),
 'welcome':(365,(.081,-.013,.008),26,1.16,794,1010,12,.07),
}
for name,p in views.items():
    if len(args)>=3 and name not in args[2:]:continue
    s.frame_set(p[0])
    for o in s.objects:
        if o.type=='CURVE' and o.name.startswith('600 |'):o.hide_render=name in ('back','filaments')
    render(s,name,*p[1:])
