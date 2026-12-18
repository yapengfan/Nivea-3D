"""Build on the preceding Nivea .blend. No dependency on an interactive session."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import assets,skin53,silk53,light53
dst=root/'Nivea_V5.3_Iris.blend'
if Path(bpy.data.filepath).name!='Nivea_V5.2_Drape.blend':raise ValueError('Start with Nivea V5.2')
if dst.exists() and '--rebuild' not in sys.argv:raise FileExistsError(dst)
s=bpy.context.scene
s.frame_set(1)
skin53.apply()
silk53.apply()
light53.apply()
bpy.data.texts.new('Nivea · V5.3').write('保留原相机和六段动作。在材质节点搜索 530 | 。Camellia 控制肤色，Moonlight 控制发束与龙族材质，Pearl satin 控制布料。')
s.frame_set(1)
bpy.context.view_layer.update()
assets.package(root)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)

