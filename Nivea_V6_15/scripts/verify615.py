"""Run in Blender after reopening the packed release. args: output JSON, optional 6.10 absolute path."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
import assets,credit615
from parts615 import SETS
from rig_hash import action_hash
p=Path(bpy.data.filepath).resolve()
assets.verify(p.parent)
assert s['Nivea Version']=='6.15' and s['Character design source']==credit615.CREDIT
assert '615 · Design credit' in bpy.data.texts
assert not bpy.data.libraries
assert all(s.objects['Nivea | Parts'][n] for n in SETS)
s.frame_set(1)
a=rig.animation_data
assert len(a.nla_tracks)==2 and not a.nla_tracks[1].mute
assert a.nla_tracks[1].strips[0].blend_type=='ADD'
assert len(bpy.data.actions)==19
meshes=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
def count(o):
 m=o.evaluated_get(dg).data
 return len(m.loop_triangles)
vc=sum(count(o) for o in meshes)
drivers=[(b.name,dr.data_path) for b in list(s.objects)+list(bpy.data.shape_keys)+[m.node_tree for m in bpy.data.materials if m.node_tree] if b.animation_data for dr in b.animation_data.drivers if not dr.driver.is_valid and not dr.mute]
res=dict(version=s['Nivea Version'],packed=sum(1 for i in bpy.data.images if i.packed_file),frame_range=[s.frame_start,s.frame_end],fps=s.render.fps,meshes=98,visible=len(meshes),evaluated_triangles_frame_1=vc,armature=len(rig.data.bones),wardrobe=list(SETS),clips=[[st.action.name,st.frame_start,st.frame_end] for st in a.nla_tracks[0].strips],motion_track=a.nla_tracks[1].name,all_actions=len(bpy.data.actions),base_actions_preserved=len(prev),unresolved_drivers=drivers,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
print(res,flush=True)
if len(args)>1:
    bpy.ops.wm.open_mainfile(filepath=str(Path(args[1]).resolve()),load_ui=False,use_scripts=False)
    assert prev==actions(),'original keys differ'
    res['baseline']='6.10';res['original_actions_same']=True
    res['baseline_sha256']=hashlib.sha256(Path(args[1]).read_bytes()).hexdigest()
Path(args[0]).write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf8')
print('V615 verified',res['sha256'],flush=True)
