"""Blender 5.3.1: promote the approved B study, retaining packed bytes."""
import bpy, numpy as np, sys, os, math, json
from collections import Counter, defaultdict
from mathutils import Vector, Matrix
from pathlib import Path
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'scripts'))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()

from hashlib import sha256
import assets
from rig_hash import action_hash,raw
def write(fname,obj):
    (base/'checks'/fname).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def state():
    rig=s.objects['Dragon Girl | Rig']
    meshes={}
    for ob in s.objects:
        if ob.type!='MESH':continue
        me=ob.data
        vals=[raw(me.vertices,'co',3),raw(me.loops,'vertex_index',1,'i'),raw(me.polygons,'material_index',1,'i')]
        vals.extend(raw(u.uv,'vector',2) for u in me.uv_layers)
        if me.shape_keys:vals.extend(raw(k.data,'co',3) for k in me.shape_keys.key_blocks)
        meshes[ob.name]=sha256(b''.join(vals)).hexdigest()
    return dict(actions={a.name:action_hash(a) for a in bpy.data.actions},
        bones={b.name:[b.parent.name if b.parent else '',list(b.head_local),list(b.tail_local)] for b in rig.data.bones},
        strips=[[a.name,a.action.name,a.frame_start,a.frame_end] for a in rig.animation_data.nla_tracks[0].strips],
        markers=[[m.name,m.frame] for m in s.timeline_markers],
        playback=[s.frame_start,s.frame_end,s.render.fps],meshes=meshes,
        maps=sorted(sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file))
def main():
    src=Path(bpy.data.filepath)
    assert sha256(src.read_bytes()).hexdigest()=='22788b72982b8b020dba9fe2393377c25a215f12a617bf55ddfe3779bf1d1f2a'
    assert s['Optimization sample'].endswith('64,65,66,67,68')
    path=base/'Nivea_V6.8.blend'
    if path.exists():raise FileExistsError(path)
    before=state()
    assert len(before['maps'])==50 and len(before['meshes'])==98
    write('approved.json',before)
    del s['Optimization sample']
    s['Nivea Version']='6.8'
    s['680 | Geometry']='64 Hands & nails, 65 woven knots, 66 piping, 67 hair accents, 68 fittings. 170387 visible character triangles at frame 1.'
    prev=bpy.data.texts.get('00 · Nivea V6.3')
    if prev:prev.name='Nivea · V6.3'
    note=bpy.data.texts['00 · 仅供对比 · OPTIMIZATION B']
    note.name='00 · Nivea V6.8'
    note.clear()
    note.write("""NIVEA   /   V6.8
角色轻量化正式版   ·   24 fps   ·   1–616 帧

用空格播放六段动作。50 张贴图均已打包，另有同目录 textures 副本。
V6.4  双手细分调为一级，指甲重新贴合并绑定。
V6.5  六处立体编结均保留镂空，含鬓角结饰。
V6.6  精简袖口和裙缘的滚边。
V6.7  优化六组发丝和刘海高光，保留主发束。
V6.8  精简腿环及腰间镶座。舞台曲线默认在视口隐藏，最终渲染保留。
查看舞台时，可在大纲视图中搜索 600 | 并打开所需曲线的眼睛图标。

第 1 帧可见角色共 170,387 个三角面，较 V6.3 减少 84,846 个，未计舞台。""")
    assets.package(base)
    assert before==state()
    s.render.filepath='//renders/Nivea_V6.8_'
    s.frame_set(1)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.use_preferences_save=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)
if __name__=='__main__':main()
