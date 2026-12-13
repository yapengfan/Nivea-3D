from pathlib import Path
import bpy,sys,math,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
cam=scene.camera
render=scene.render
render.engine='CYCLES'
scene.cycles.use_denoising=True
render.use_persistent_data=True
render.resolution_percentage=100
render.use_border=False
render.image_settings.media_type='IMAGE'
render.image_settings.file_format='PNG'
render.image_settings.color_mode='RGB'
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        for d in prefs.devices:d.use=d.type=='OPTIX'
        scene.cycles.device='GPU'
except (RuntimeError,TypeError):pass
cam.data.type='ORTHO'
def shoot(path,ang=0,frame=1,width=.16,size=860,samples=12,center=(.126,-.01222,.371),hz=1):
    scene.frame_set(frame)
    scene.cycles.samples=samples
    a=math.radians(ang)
    cam.location=Vector(center)+Vector((math.cos(a), math.sin(a),0))*3.
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    render.resolution_x=size
    render.resolution_y=int(size*hz)
    render.filepath=str(root/'renders'/(path+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for a in args[1:]:
        if a=='map':shoot(args[0]+'/map',0,1,.120,960,10,(.126,-.01222,.360))
        else:shoot(args[0]+'/'+a,int(a))

