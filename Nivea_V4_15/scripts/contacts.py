import bpy,sys
from collections import Counter
from mathutils.bvhtree import BVHTree
import numpy as np
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def obj(o):
    e=o.evaluated_get(dg)
    p=np.array([v.co[:] for v in e.data.vertices])
    M=np.array(e.matrix_world);p=p@M[:3,:3].T+M[:3,3]
    faces=[list(f.vertices) for f in e.data.polygons if not e.data.materials[f.material_index].name.startswith(('V415 | Archived','415 | Clasp /'))]
    if len(faces)==0:return None
    return BVHTree.FromPolygons(p.tolist(),faces),p.min(0),p.max(0),faces,p
for f in [int(v) for v in sys.argv[sys.argv.index('--')+1:]]:
 s.frame_set(f);dg.update()
 cache={o.name:obj(o) for o in s.objects if o.type=='MESH' and (f==1 or any(v in o.name for v in ('Occipital','head','Head','Silver filaments','V410','Clasp','Tail')))}
 for name,r in cache.items():
    if not name.startswith('Blossom |'):continue
    tree,a,b,faces,p=r
    pairs=Counter()
    top=Counter()
    for target,res in cache.items():
        if target==name or res is None:continue
        bt,c,d,_,_=res
        if ((a>d)|(c>b)).any():continue
        hit=tree.overlap(bt)
        if hit:
            pairs[target]=len(hit)
            count=sum(2<=i%470%13<=5 for i,j in hit)
            if count:top[target]=count
    if pairs or f!=1:print(f,name,'all',dict(pairs),'front',dict(top),flush=True)
