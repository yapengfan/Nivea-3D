"""Render real Cycles frames in resumable ranges. Arguments after -- are the directory, first and last frame, and optional sample count / width."""
from pathlib import Path
import sys,bpy
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.engine='CYCLES'
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        for d in prefs.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU'
        s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
except (ValueError,RuntimeError,TypeError):pass
s.render.use_persistent_data=True
s.cycles.samples=int(args[3]) if len(args)>3 else 6
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=2
s.cycles.transmission_bounces=2
s.cycles.transparent_max_bounces=32
s.cycles.use_adaptive_sampling=False
s.render.resolution_x=int(args[4]) if len(args)>4 else 720
s.render.resolution_y=int(s.render.resolution_x*4/3)
s.render.resolution_percentage=100
s.render.image_settings.media_type='IMAGE'
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=12
s.render.image_settings.color_mode='RGB'
s.render.use_overwrite=False
s.render.filepath=str(folder/'nivea_####')
s.frame_start=int(args[1]);s.frame_end=int(args[2]);s.frame_step=1
s.frame_set(s.frame_start)
bpy.ops.render.render(animation=True)

