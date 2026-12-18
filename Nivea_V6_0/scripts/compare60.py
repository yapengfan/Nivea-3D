"""Match the shoe contact camera for V5.9 or 6.0. All changes are in-memory."""
import bpy,sys,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage60,footcheck60
s=bpy.context.scene
version=s['Nivea Version']
assert version in ('5.9','6.0')
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
d.mkdir(parents=True,exist_ok=True)
if version=='5.9':
    root,cam=stage60.create()
else:
    root,cam=s.objects[stage60.ROOT],s.camera
    for item in (cam,cam.data,root):item.animation_data_clear()
stage60.quality(s,18)
s.render.resolution_x=1050
s.render.resolution_y=600
s.render.resolution_percentage=100
ob=s.objects['GPT_Body_Hair_Costume']
dg=bpy.context.evaluated_depsgraph_get()
for f in (121,169):
    s.frame_set(f)
    path=d/('shoe_'+version.replace('.','')+'_'+str(f)+'.png')
    if path.exists():continue
    print('Shoe',f,footcheck60.points(ob,dg)[[5038,4775,368,273]].round(6),flush=True)
    stage60.pose(root,cam,-42,5.,.315,(.093,-.036,-.444))
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
