import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
def main():
    assert Path(bpy.data.filepath).name=='Nivea_V4.21_Aurora.blend'
    target=root/'Nivea_V4.22_Motion.blend'
    if target.exists() and '--rebuild' not in sys.argv:raise FileExistsError(target)
    s=bpy.context.scene;s.frame_set(1)
    import fix
    fix.apply()
    bpy.context.view_layer.update()

    for im in bpy.data.images:
        if im.name.startswith('422 |') and im.packed_file:
            path=root/'textures';path.mkdir(exist_ok=True)
            tag=im.name.split(' | ')[-1].split(' ·')[0].split(' •')[0].replace(' ','_')+'.png'
            if im.packed_file.data.startswith(b'\x89PNG'):
                (path/tag).write_bytes(im.packed_file.data)
                im.filepath_raw='//textures/'+tag
                im.packed_files[0].filepath=im.filepath_raw
    bpy.data.texts.new('Nivea · V4.22').write('保留六段动作与形态键。袖片避让详见 README。')
    s.render.filepath='//renders/Render_'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
if __name__=='__main__':main()
