"""Promote the complete, fitted B-prime character without remeshing or rebinding."""
from pathlib import Path
import sys
import bpy

here = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(here))
import assets

target = here.parent / 'Nivea_V5.4.blend'
if target.exists():
    raise FileExistsError(target)
if Path(bpy.data.filepath).name != 'Nivea_V5.3_B_Preview.blend':
    raise ValueError('Use the complete Nivea_V5.3_B_Preview.blend as input.')

scene = bpy.context.scene
scene.frame_set(1)
collection = bpy.data.collections['Lookdev | 01 Long • orbit']
assert len(collection.objects) == 8
assert len(scene.timeline_markers) == 6
assert all(ob.name.startswith('Lid | ') and ob.find_armature() == scene.objects['Dragon Girl | Rig'] for ob in collection.objects)
collection.name = '07  Eyes | B′'
for side in 'LR':
    bpy.data.materials['Preview | Fixed iris.'+side].name = '540 | Fixed iris.'+side
    bpy.data.materials['01 Long | Liner.'+side].name = '540 | Liner.'+side
info = bpy.data.texts['Nivea • Preview B']
info.name = 'Nivea · V5.4'
info.clear()
info.write("""Nivea V5.4 · B′ 正式版
角色已包含 B′ 眼眶与睫线，沿用 V5.3 紫色虹膜、原骨架和六段动作。
眼部集合 07  Eyes | B′。头部形态键 Stretch | Blink.L 和 Stretch | Blink.R 分别控制左右眼。
原有眨眼动画位于 411 | Original eyelid timing。第 1 帧睁眼，41 帧过渡，42 帧闭眼，465 帧回眸。
请使用 Cycles 查看透明睫线及虹膜效果。
眼眶边界与睫线素材取自 VRoid おんなのこ１ロング（原资产标注 CC0）。
https://github.com/GY19A/jev-stage/tree/14168affb0c187441c0fe5fe3e67fbaaa4b6d2cb/static/vrm
""")
scene['Nivea Version'] = '5.4'
scene['Nivea Eyes'] = 'B′'
assets.package(target.parent)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, copy=True, relative_remap=False)
