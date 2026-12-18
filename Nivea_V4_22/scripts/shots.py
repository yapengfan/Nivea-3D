"""Matched camera, exposure and lighting for base and refined accessories."""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {
    'macro': ((.191,.046,.012), 18,.021,.132,1100,1150),
    'ankle': ((.088,-.064,-.366),-24,.046,.115,990,920),
    'cuff': ((.085,-.198,.019),-83,.07,.130,915,975),
    'waist': ((.183, .010, .020), -9, .055, .295, 1100, 950),
    'garter': ((.153, -.057, -.090), -9, .024, .092, 900, 790),
    'shoe': ((.115, -.015, -.420), -7, .082, .228, 1100, 850),
    'temple': ((.159, .044, .363), 20, -.004, .140, 860, 1000),
    'wrist': ((.114, -.194, .026), -27, .04, .128, 880, 940),
    'bodice': ((.180, -.012, .196), 7, .018, .105, 875, 950),
    'full': ((.010, .002, 0.), 6, .013, 1.10, 1080, 1624),
    'oblique': ((.010, .002, 0.), -35, .045, 1.10, 1060, 1580),
}
def prepare(scene):
    scene.frame_set(1)
    scene.render.engine = 'CYCLES'
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.resolution_percentage = 100
    scene.render.use_border = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .11
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.refresh_devices()
        if os.environ.get('NIVEA_CPU'):
            scene.cycles.device = 'CPU'
            scene.cycles.denoiser = 'OPENIMAGEDENOISE'
            scene.cycles.denoising_use_gpu = False
        elif any(device.type == 'OPTIX' for device in prefs.devices):
            for device in prefs.devices:
                device.use = device.type == 'OPTIX'
            scene.cycles.device = 'GPU'
    except (RuntimeError, TypeError):
        pass
def render_folder(folder, names):
    scene = bpy.context.scene
    prepare(scene)
    camera = scene.camera
    camera.data.type = 'ORTHO'
    for name in names:
        center, azimuth, height, scale, width, rows = VIEWS[name]
        center = Vector(center)
        theta = math.radians(azimuth)
        direction = Vector((math.cos(theta), math.sin(theta), height))
        camera.location = center + direction.normalized() * 3
        camera.rotation_euler = (center-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.data.ortho_scale = scale
        scene.render.resolution_x = width
        scene.render.resolution_y = rows
        scene.cycles.samples = 24 if name in ('waist','garter','shoe','temple','macro','ankle') else 18
        scene.render.filepath = str(folder / (name+'.png'))
        bpy.ops.render.render(write_still=True)
VIEWS.update({
    'skirt': ((.158, .020, -.229), 6, .038, .592, 1160, 1440),
    'border': ((.226,.026,-.316), 4,.023,.180,1024,1030),
    'rear': ((-.02,0,0), 160, .045, 1.10, 1060, 1580),
    'sleeve': ((.142, -.160, .061), -20, .045, .315, 980,1260),
    'portrait': ((.160, -.012, .162), -9, .052, .379, 1150,1300),
    'lace': ((.176, -.010,.217), 8,.032,.183,1070,1140),
    'chain': ((.174, -.012, .051), -3, .048, .220, 1320, 970),
    'drops': ((.183, .050, -.008), 15, .022, .167, 940,1170)
})

VIEWS.update(dict(
    profile=((.133,-.013,.304),-23,.055,.429,960,1152),
    head=((.139,-.013,.362),7,.025,.210,922,972),
    wing= ((-.021,.158,.142),39.,.010,.314,920,880),
    wing_back= ((-.015,.158,.142),171.,.010,.314,920,880),
    horn=((.088,-.074,.447),-14,.12,.134,754,905),
    tail= ((-.16,.17,-.14),151,.074,.432,868,1000),
    scales= ((-.157,.154,-.15),127,.04,.188,800,850),
    crown=((.093,-.018,.391),6,.085,.27,850,927),
    handR=((.116,-.224,.003),-66,.45,.133,720,720),
    handL=((.117,.206,.004),68,.50,.138,720,720),
    nails=((.127,-.243,-.015),-64,.64,.069,750,620),
    shoulder=((.115,-.092,.235),-34,.15,.152,680,760),
    knee=((.148,-.056,-.164),8,.012,.14,610,810),
))
if __name__ == '__main__':
    dest, *views = sys.argv[sys.argv.index('--') + 1:]
    folder = Path(dest).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    render_folder(folder, views)


