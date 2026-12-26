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
import hand64,inventory
folder=base/'checks'
import assets,release68
assert s['Nivea Version']=='6.8' and 'Optimization sample' not in s
assets.verify(base)
assert json.loads((folder/'approved.json').read_text('utf8'))==release68.state()
assert '00 · Nivea V6.8' in bpy.data.texts
ref=json.loads((folder/'source.json').read_text('utf8'))
mods=json.loads((folder/'progress_B.json').read_text('utf8'))
rig=s.objects['Dragon Girl | Rig']
assert ref['actions']=={a.name:action_hash(a) for a in bpy.data.actions}
assert ref['maps']==sorted(sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file)
assert ref['nla']==[[a.action.name,a.frame_start,a.frame_end] for a in rig.animation_data.nla_tracks[0].strips]
assert ref['bones']==[[b.name,b.parent.name if b.parent else None,list(b.head_local),list(b.tail_local)] for b in rig.data.bones]
assert len(ref['nla'])==6 and len(ref['maps'])==50 and len(ref['bones'])==199
rows=inventory.inventory()
visible=[r for r in rows if r['kind']=='MESH' and r['view']]
st=inventory.counts(visible)
props=[r for r in rows if r['kind']=='CURVE']
print('character',st,'stage',len(props),sum(r['tris'] for r in props),sum(r['view'] for r in props),sum(r['render'] for r in props))
assert st['tris']==170387 and len(visible)==95
assert len(props)==63 and not any(r['view'] for r in props) and all(r['render'] for r in props)
targets=[x for stage in mods.values() for x in stage['changed']]
assert len(set(targets))==21
assert all(not x.startswith(('Lid','Head and hair','Mouth','Wing','Tail')) for x in targets)
bindings=[(o.name,m.name,m.is_bound) for o in s.objects for m in o.modifiers if m.type=='SURFACE_DEFORM' and (o.name.startswith(('Hand | rose nails','Couture | rolled sleeve')))]
assert len(bindings)==4 and all(r[-1] for r in bindings)
report=dict(version=s.get('Nivea Version'),count=st,base=255233,mesh_count=len(visible),stage_count=len(props),stage_view=sum(r['view'] for r in props),stage_render=sum(r['render'] for r in props),strips=ref['nla'],actions=len(ref['actions']),packed=len(ref['maps']),bones=len(ref['bones']),binding=bindings,samples={})
for f in [1,57,166,267,365,466,568,616]:
    s.frame_set(f)
    for name in targets:
        o=s.objects[name].evaluated_get(dg)
        co=np.array([o.matrix_world@Vector(x) for x in o.bound_box])
        assert len(o.data.vertices)>0 and np.isfinite(co).all() and abs(co).max()<.9,(name,f)
    sample={}
    for side in 'LR':
        h=s.objects['Hand.'+side]
        n=s.objects['Hand | rose nails.'+side]
        T=hand64.shell(h,dg)
        P=hand64.coords(n,dg)
        distances=hand64.compare(T,P)[0]*1000
        sample[side]=np.round(np.percentile(distances,[0,50,100]),4).tolist()
        assert abs(distances).max()<.4
    report['samples'][f]=sample
report['sha256']=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(folder/'visible_meshes.json').write_text(json.dumps(visible,ensure_ascii=False,indent=1),'utf8')
(folder/'checked.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('PASS',bindings,'frames',list(report['samples']))
