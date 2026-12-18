"""Build on the preceding Nivea .blend. No dependency on an interactive session."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import assets,hands52,elbows52
dst=root/'Nivea_V5.2_Drape.blend'
if Path(bpy.data.filepath).name!='Nivea_V5.1_Silk.blend':raise ValueError('Start with Nivea V5.1')
if dst.exists() and '--rebuild' not in sys.argv:raise FileExistsError(dst)
s=bpy.context.scene
s.frame_set(1)
elbows52.apply()
hands52.apply()
bpy.data.texts.new('Nivea · V5.2').write('姿态模式 → Hand.L 或 Hand.R → 骨骼属性。Relax 放松，Grip 收握。双零沿用原动作。袖片与指尖修正在 520 | 形态键中。')
s.frame_set(1)
bpy.context.view_layer.update()
assets.package(root)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)

