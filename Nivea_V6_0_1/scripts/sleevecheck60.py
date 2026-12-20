"""Nivea V6.0. Right elbow, in/out of the deep fold. Load Blender -b asset.blend -P sleevecheck60.py -- out.json"""
import sys,json,bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree

def xyz(o):
    a=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',a.ravel())
    m=np.asarray(o.matrix_world)
    return a@m[:3,:3].T+m[:3,3]
def tri(o):
    a=np.empty((len(o.data.loop_triangles),3),'i')
    o.data.loop_triangles.foreach_get('vertices',a.ravel())
    return a
def collider(f):
    i,j=np.unique(f,return_inverse=True)
    ids=j.reshape(-1,3).tolist()
    return lambda p: BVHTree.FromPolygons(p[i].tolist(),ids,all_triangles=True)
def scan():
    s=bpy.context.scene
    o=s.objects['GPT_Body_Hair_Costume']
    r=s.objects['417 | Piping • cascade.R']
    s.frame_set(1)
    p=xyz(o)*1000.
    x,y,z=p.T
    keep=(y<-86.2)&(z>36)&(z<161)
    faces=tri(o)
    mats=np.array([t.material_index for t in o.data.loop_triangles])
    skin=faces[mats==11];arm=skin[keep[skin].all(1)]
    panel=faces[mats==6]
    sewn=np.intersect1d(panel,faces[mats!=6])
    assert len(sewn)==35
    tube=tri(r)
    ids=np.array([v.value for v in r.data.attributes['417 | Rail index'].data])
    bvh=collider(arm)
    tests=[(o,collider(panel),np.isin(panel,sewn).any(1)),(r,collider(tube),np.isin(ids[tube],sewn).any(1))]
    dg=bpy.context.evaluated_depsgraph_get()
    result={}
    frames=np.r_[np.arange(236.,244.,.125),np.arange(288.,296.1,.125)]
    for f in frames:
        s.frame_set(int(f),subframe=float(f%1))
        fore=bvh(xyz(o.evaluated_get(dg)))
        count=[sum(not mask[j] for _,j in fore.overlap(tree(xyz(obj.evaluated_get(dg))))) for obj,tree,mask in tests]
        if sum(count):result[str(f)]=count
    return dict(file=Path(bpy.data.filepath).name,frames=len(frames),step=.125,windows=[[236.,243.875],[288.,296.]],sewn=35,
        meaning='Free panel and free piping triangle pairs against right forearm. Faces incident to shared attachment points excluded.',
        hits=result,affected=len(result))
if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1])
    result=scan()
    print(result)
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
