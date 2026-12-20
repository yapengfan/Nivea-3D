"""From the saved 5.9 baseline, without any external code at playback."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import motion60,feet60,heels60,sleeve60,stage60,assets
def build():
    s=bpy.context.scene
    assert s['Nivea Version']=='5.9'
    motion60.apply()
    feet60.apply()
    heels60.apply()
    sleeve60.apply()
    stage60.camera_track(*stage60.create())
    s['Nivea Version']='6.0'
    s.frame_set(1)
    bpy.data.texts.new('Nivea · V6.0').write("""Nivea V6.0   月廊
第 1 至 616 帧，24 fps。数字键盘 0 进入展示相机，使用 Cycles 查看材质。
六段动作在 Dragon Girl | Rig 的 NLA 轨道 600 | Six gestures。600 前缀表示本版副本。
无前缀的原始六段动作已保留，完整回退请打开独立的 V5.9。
鞋跟接地键、右袖与滚边的屈肘校正在 GPT_Body_Hair_Costume 和 417 | Piping • cascade.R。
双翼尺寸、V5.8 长发与 V5.9 眼型、眨眼、视线和表情系统保留。
隐藏集合 00  Nivea V6.0 • 月廊 即可移除布景。如需旧机位，在场景属性中选 500 | Nivea • six gestures。
""")
    for screen in bpy.data.screens:
        if screen.name!='Layout':continue
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active
                sp.overlay.show_overlays=False
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=10.
                sp.region_3d.view_camera_offset=(0,0)
                sp.camera=s.camera
    bpy.context.view_layer.update()
if __name__=='__main__':
    dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    path=dest/'Nivea_V6.0.blend'
    if path.exists():raise FileExistsError(path)
    build()
    dest.mkdir(exist_ok=True,parents=True)
    assets.package(dest)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)
    print('Saved',path.name,len(bpy.data.actions),'Actions')
