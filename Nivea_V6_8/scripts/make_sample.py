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
from rig_hash import action_hash
import hand64,knot65,piping66,locks67,fit68
modules={'64':hand64,'65':knot65,'66':piping66,'67':locks67,'68':fit68}
src=Path(bpy.data.filepath)
assert src.name=='Nivea_V6.3.blend' and sha256(src.read_bytes()).hexdigest()=='17db7bd50a957ee12051497c928e231e64a23ded4ffd788adffc88ca33b7563e'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert set(args)<=set(modules)
selection=[k for k in modules if not args or k in args]
label='B' if len(selection)==5 else '_'.join(selection)
target=base/('Nivea_Optimization_'+label+'.blend')
def stamp():
    return dict(actions={a.name:action_hash(a) for a in bpy.data.actions},nla=[[a.action.name,a.frame_start,a.frame_end] for a in s.objects['Dragon Girl | Rig'].animation_data.nla_tracks[0].strips],maps=sorted(sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file),bones=[(b.name,b.parent.name if b.parent else None,b.head_local[:],b.tail_local[:]) for b in s.objects['Dragon Girl | Rig'].data.bones])
def counts():
    bpy.context.view_layer.update()
    return {o.name:len(o.evaluated_get(dg).data.loop_triangles) for o in s.objects if o.type=='MESH' and o.visible_get()}
summary={}
prev=counts()
assert sum(prev.values())==255233
before=stamp()
for key in selection:
    s.frame_set(1)
    info=modules[key].apply()
    s.frame_set(1)
    after=counts()
    summary[key]=dict(stats=info,delta=sum(prev.values())-sum(after.values()),total=sum(after.values()),changed={n:[prev[n],after[n]] for n in prev if prev[n]!=after[n]})
    prev=after
    print(key,summary[key]['delta'],summary[key]['total'],flush=True)
assert stamp()==before
if len(selection)==5:assert sum(prev.values())==170387
s['Optimization sample']='Non-release B, base 6.3. Modules '+','.join(selection)
note=bpy.data.texts.new('00 · 仅供对比 · OPTIMIZATION B')
note.write('独立评审样片，基线 V6.3。模块 '+', '.join(selection)+'。未替换正式版。\n64 双手一级细分与甲片重绑。65 实体结饰。66 袖口和裙边。67 细丝和刘海高光。68 腿环与腰饰，并在视口隐藏舞台，最终渲染仍保留舞台。\n按空格查看动作。试样对比与修改记录见同目录。')
s.render.filepath='//renders/Review_'+label+'_'
s.frame_set(1);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False,copy=True)
(base/'checks'/('progress_'+label+'.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
(base/'checks'/'source.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
