"""Assemble the complete rendered PNG sequence inside Blender. Do not alter the asset."""
import bpy,sys,struct
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]).resolve()
path=Path(args[1]).resolve()
frame_count=int(args[2]) if len(args)>2 else 616
files=[folder/f'nivea_{n:04d}.png' for n in range(1,frame_count+1)]
def dims(path):
    with path.open('rb') as f:
        header=f.read(24);f.seek(-8,2);end=f.read(8)
        assert header[:8]==b'\x89PNG\r\n\x1a\n' and end[:4]==b'IEND',path
        return struct.unpack('>II',header[-8:])
sizes=set(dims(f) for f in files)
assert len(sizes)==1,sizes
w,h=next(iter(sizes))
if path.exists():raise FileExistsError(path)
s=bpy.data.scenes.new('Assembly')
bpy.context.window.scene=s
s.view_settings.view_transform='Standard';s.view_settings.look='None'
r=s.render
r.resolution_percentage=100;r.resolution_x=w;r.resolution_y=h
r.fps=24;r.fps_base=1.;r.use_sequencer=True
s.frame_start=1;s.frame_end=frame_count
s.sequencer_colorspace_settings.name='sRGB'
ed=s.sequence_editor_create()
strip=ed.strips.new_image('Six gestures',str(files[0]),1,1)
for f in files[1:]:strip.elements.append(f.name)
strip.frame_final_duration=frame_count
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='HIGH';r.ffmpeg.audio_codec='NONE'
r.filepath=str(path)
s.frame_set(1)
bpy.ops.render.render(animation=True,scene=s.name)
assert path.stat().st_size>0
print(path,frame_count,w,h,r.fps)

