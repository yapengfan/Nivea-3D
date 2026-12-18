import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
def main():
    assert Path(bpy.data.filepath).name=='Nivea_V4.22_Motion.blend'
    target=root/'Nivea_V5.0_Nivea.blend'
    if target.exists() and '--rebuild' not in sys.argv:raise FileExistsError(target)
    s=bpy.context.scene;s.frame_set(1)
    import reel
    reel.apply()
    bpy.context.view_layer.update()

    import assets
    assets.package(root)
    bpy.data.texts.new('Nivea · V5.0').write('主相机展示六段原有动作。保留静态相机；选择 421 | Light controls 可调着色参数。')
    s.render.filepath='//renders/Render_'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
if __name__=='__main__':main()

