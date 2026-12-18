"""Run once on an unchanged copy of Nivea V5.0, in Blender 5.3."""
from pathlib import Path
import sys
import bpy

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'scripts'))
sys.dont_write_bytecode = True

def build():
    import assets, eyes, fore, lids, motion, seam, sleeves, reach
    scene = bpy.context.scene
    if Path(bpy.data.filepath).name != 'Nivea_V5.0_Nivea.blend':
        raise ValueError('Use Nivea_V5.0_Nivea.blend as the source')
    target = root / 'Nivea_V5.1_Silk.blend'
    if target.exists() and '--rebuild' not in sys.argv:
        raise FileExistsError(target)
    scene.frame_set(1)
    sleeves.apply()
    seam.apply()
    motion.apply()
    fore.apply()
    reach.apply()
    eyes.apply()
    lids.apply()
    assets.package(root)
    bpy.data.texts.new('Nivea · V5.1').write(
        '510 | 袖窿、袖里与手腕联动。上袖口内沿可用 Armlet lining 调整。'
        '袖口收拢由 Forearm 局部角度驱动。双眼沿用原坐标和眨眼动作。头部对象的 LidRest 控制上下睑静态遮盖，默认 0.12。')
    scene.frame_set(1)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)

if __name__=='__main__':
    build()

