"""Matched Cycles views for the Nivea 5.4 revision, using the fixed studio camera."""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector
VIEWS={
    'cross':(235,(.124,-.144,.159),-24,.05,.221,590,580),
    'heart2':(239,(.133,-.149,.172),-24,.04,.205,590,580),
    'turn2':(435,(.1,.131,.141),18,-.05,.204,590,580),
    'turn3':(438,(.112,.132,.168),22,-.08,.204,590,580),
    'back':(1,(.036,-.011,-.001),171,.043,1.115,1040,1500),
    'bodice':(1,(.123,-.016,.176),-16,.057,.337,1100,1060),
    'waist':(1,(.139,-.016,.037),8,.128,.265,1100,720),
    'curl':(1,(.146,-.018,.02),22,.04,1.2,1080,1500),
    'rest':(1,(.053,-.011,-.001),2,.024,1.115,1040,1500),
    'glance':(465,(.111,-.008,.329),26,.021,.311,1000,1160),
    'fall':(266,(.107,.14,.041),12,.12,.165,640,668),
    'fallR':(465,(.14,-.15,.046),-15,.12,.165,640,668),
    'half':(41,(.161,-.012,.349),0,.012,.131,1100,514),
    'greeting':(361,(.060,-.006,.000),7,.028,1.325,1020,1280),
    'right': (1,(.115,-.092,.235),-34,.15,.152,800,820),
    'left': (1,(.115,.068,.235),34,.12,.152,800,820),
    'front': (1,(.130,-.012,.237),0,.03,.275,1050,600),
    'raised': (361,(.103,-.094,.238),-21,-.24,.183,850,690),
    'turn': (465,(.108,.089,.246),27,-.17,.179,850,690),
    'heart': (266,(.116,-.101,.236),-42,-.13,.172,850,690),
    'head': (1,(.139,-.013,.362),7,.025,.210,950,990),
    'eyes': (1,(.161,-.012,.349),0,.012,.131,1100,514),
    'blink': (42,(.161,-.012,.349),0,.012,.131,1100,514),
    'portrait': (465,(.129,-.010,.355),-9,.02,.246,900,1020),
}
def render(folder,names):
    folder.mkdir(exist_ok=True,parents=True)
    s=bpy.context.scene
    s.camera=cam=s.objects['Camera']
    s.render.engine='CYCLES'
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    s.cycles.samples=18
    s.cycles.use_denoising=True
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for d in prefs.devices:d.use=d.type=='OPTIX'
            s.cycles.device='GPU'
    except (ValueError,RuntimeError,TypeError):pass
    for name in names:
        frame,center,azimuth,elev,span,w,h=VIEWS[name]
        s.frame_set(frame)
        yaw=math.radians(azimuth)
        direction=Vector((math.cos(yaw),math.sin(yaw),elev)).normalized()
        cam.location=Vector(center)+direction*3.
        cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
        cam.data.type='ORTHO'
        cam.data.ortho_scale=span
        s.render.resolution_x=w
        s.render.resolution_y=h
        s.render.filepath=str(folder/(name+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    dest,*names=sys.argv[sys.argv.index('--')+1:]
    render(Path(dest).resolve(),names or list(VIEWS))




