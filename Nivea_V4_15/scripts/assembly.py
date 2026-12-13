from pathlib import Path
import sys,bpy
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import couture,pearl,insignia,braid,clasp,rose,binding
def run():
    assert Path(bpy.data.filepath).name=='Nivea_V4.14_Reunion.blend'
    s=bpy.context.scene;s.frame_set(1)
    for mod in [couture,pearl,insignia,braid,clasp,rose,binding]:
        mod.apply()
    # Keep the tiny existing diamond studs in a satin finish; the displaced old
    # chains remain solely as three-point animation mounts under archived slots.
    stud=bpy.data.materials['Bridal | Silver • cool bezel'].copy()
    stud.name='415 | Hem diamonds • frosted silver'
    for n in stud.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            n.inputs['Roughness'].default_value=.44
            n.inputs['Metallic'].default_value=.41
            n.inputs['Emission Strength'].default_value=.23
    for title in ('Dress | lower hem motifs.R','Dress | diagonal hem motifs.L'):
        me=s.objects[title].data
        me.materials[0]=stud
    for n in bpy.data.materials['Bridal | Silver • cool bezel'].node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            n.inputs['Roughness'].default_value=.29
            n.inputs['Metallic'].default_value=.63
    u=bpy.data.texts.new('Nivea · V4.15 使用说明')
    u.write("""V4.15  /  Perle
请用材质预览或渲染查看。六段动作在第 1—616 帧。原有眨眼和口型操作见 V4.14 说明。
头部对象 Head and hair | connected shell 的自定义属性
LowerFlicks  下睫毛    LidWash  眼影    RoseCheek  腮红
形态键 415 | Soft jaw • 颊线微收 控制本次收束，0 为 V4.14。眼宽、口型与鼻尖不变。
06  GPT blossom insignia 集合保留 12 个原有挂点。Blossom | Occipital 为后发扣，独立绑定。
编线的斜纹使用 415 | Six plaits 材质和专用坐标。旧支点以透明材质保留供动画使用。
""")
    s.frame_set(1);bpy.context.view_layer.update()
    h=s.objects['Head and hair | connected shell']
    h.active_shape_key_index=h.data.shape_keys.key_blocks.find('415 | Soft jaw • 颊线微收')
    s.render.filepath='//renders/Render_'
    bpy.context.preferences.filepaths.save_version=0
    dest=root/'Nivea_V4.15_Perle.blend'
    if dest.exists() and '--rebuild' not in sys.argv:raise FileExistsError(dest)
    for im in bpy.data.images:
        if im.source=='FILE' and im.users:assert im.packed_file,im.name
    print('Assets',len(s.objects),'images',len(bpy.data.images),'actions',len(bpy.data.actions))
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
if __name__=='__main__':run()
