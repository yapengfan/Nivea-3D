"""Render the same curtsy, sweep and turn, with the evaluated mesh of either input."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import shots
s=bpy.context.scene
target=Path(sys.argv[-1]).resolve()
target.mkdir(exist_ok=True,parents=True)
original=shots.prepare
for f,angle in [(169,6),(266,26),(465,-35)]:
    name='arm'+str(f)
    def prepare(scene):
        original(scene)
        scene.frame_set(f)
    shots.prepare=prepare
    shots.VIEWS[name]=((.103,0,.04),angle,.094,.68,780,808)
    shots.render_folder(target,[name])

