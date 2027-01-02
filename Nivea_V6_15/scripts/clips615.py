"""Measure the round trip in Blender, activating the same animation slot on both bones and shape keys."""
from pathlib import Path
import sys
exec((Path(__file__).parent/'readback615.py').read_text(encoding='utf8').split("if len(argv)>1:")[0])
meta=json.loads((U/'binding.json').read_text('utf8'))
ids=np.load(U/'export-ids.npz');rec=np.load(U/'evaluated.npz')
enter=[root]+[o.data.shape_keys for o in meshes if o.data.shape_keys]
lookup={}
for t in meta['objects']:
    i=int(t)
    ob=next((o for o in meshes if o.name==NAMES[i]),None)
    if not ob:ob=next((o for o in meshes if o.get('part')==i or o.name.startswith(NAMES[i]+'.')),None)
    if ob:lookup[i]=ob
print('Matched',len(lookup),set(map(int,meta['objects']))-lookup.keys(),flush=True)
def play(name):
    for x in enter:
        data=x.animation_data;st=next(t for t in data.nla_tracks if t.name==name).strips[0]
        data.action=st.action;data.action_slot=st.action_slot
def worldpos(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M=np.array(e.matrix_world)
    buf=np.empty(len(e.data.vertices)*3,'f');e.data.vertices.foreach_get('co',buf)
    return buf.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def mapping(i):
    return np.concatenate([ids[q] for q in ids.files if q.partition('_')[0]==str(i)])
def err(t,fr):
    ob=lookup[int(t)]
    z=worldpos(ob);target=rec['q'+t][fr-1][mapping(int(t))]
    if len(z)!=len(target):
        print('Different splits',t,len(z),len(target));return -1
    return float(np.linalg.norm(z-target,axis=1).max()*1000)
report={}
for ii,(nm,start,end) in enumerate(meta['clips']):
    name=nm.partition(' | ')[-1];play(name)
    f=[42,164,251,330,454,567][ii]
    s.frame_set(f-start)
    ks=[0,3,4,10,11,12,18,19,31,43,45,55,62,65,72,75,88,89,91,92,93]
    ds={str(j):round(err(str(j),f),5) for j in ks if j in lookup}
    report[name]={'sample_frame':f,'max_error_mm_by_part':ds}
    print('CHECK',name,f,sorted(ds.items(),key=lambda x:-x[1])[:5],flush=True)
(U/'compared.json').write_text(json.dumps(report,indent=1),'utf8')
