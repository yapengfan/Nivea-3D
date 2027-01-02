"""Six representative stills from the final timeline, using the saved studio lights."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector,Matrix
argv=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
folder=Path(argv[0]);folder.mkdir(parents=True,exist_ok=True)
code=(Path(__file__).parent/'render615.py').read_text(encoding='utf8')
exec(code[code.index('def render('):code.index('want=lambda')])
tag='Nivea'
for o in s.objects:
    if o.type=='CURVE' and o.name.startswith('600 |'):o.hide_render=True
for frame,angle in [(60,0),(170,27),(251,-8),(350,9),(454,0),(567,-26)]:
    if len(argv)>1 and str(frame) not in argv[1:]:continue
    s.frame_set(frame)
    render(s,'pose_'+str(frame).zfill(3),(.066,-.013,.012),angle,1.14,854 if frame==350 else 744,950,10,.031)
