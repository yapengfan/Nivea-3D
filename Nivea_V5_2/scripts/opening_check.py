"""Check intersections of original sleeve lining, lower ruffle and rolled edge against the arms."""
import sys,json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion_check import vertices,faces

def run(sample=False):
    s=bpy.context.scene
    s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    body=s.objects['GPT_Body_Hair_Costume']
    obj=body.evaluated_get(dg)
    f=faces(obj)
    seg=np.array([t.material_index for t in obj.data.loop_triangles])
    x,y,z=vertices(obj).T*1000.
    refs={}
    hits={}
    for side in 'LR':
        select=(z>37)&(z<254)&((y+12.22)*(1 if side=='L' else -1)>56)
        arm=f[select[f].all(1)&np.isin(seg,[0,11])]
        ids,indices=np.unique(arm,return_inverse=True)
        sleeve=s.objects['Sleeve | upper flounce.'+side]
        trim=s.objects['Couture | rolled sleeve hem.'+side]
        tri=faces(sleeve)
        high=vertices(sleeve)[tri,2].mean(axis=1)>.195
        refs[side]=(ids,indices.reshape(-1,3),sleeve,trim,tri,high,faces(trim))
        for label in ['band','flare','piping']:
            hits[label+'.'+side]={}
    frames=range(1,617)
    if sample:frames=[1,169,*range(231,256,2),266,361,*range(432,456,2),465,560]
    for fr in frames:
        s.frame_set(fr)
        p=vertices(body.evaluated_get(dg))
        for side,(ids,indices,sleeve,trim,tri,high,rail) in refs.items():
            def tree(pts,idx):
                return BVHTree.FromPolygons(pts.tolist(),idx.tolist(),all_triangles=True)
            arm=tree(p[ids],indices)
            q=vertices(sleeve.evaluated_get(dg))
            pairs=arm.overlap(tree(q,tri))
            upper=sum(int(high[k]) for i,k in pairs)
            piping=arm.overlap(tree(vertices(trim.evaluated_get(dg)),rail))
            for label,num in [('band',upper),('flare',len(pairs)-upper),('piping',len(piping))]:
                if num:hits[label+'.'+side][fr]=num
            if sample and (fr in (1,169,266,361,465,560) or (len(pairs)!=upper or len(piping))):
                print(fr,side,upper,len(pairs)-upper,len(piping), sorted({int(i) for j,k in pairs for i in tri[k]})[:14],flush=True)
    print([(k,len(v),max(v.values(),default=0)) for k,v in hits.items()])
    return dict(frames=len(frames),contacts=hits)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if '--apply' in args:
        import sleeves
        sleeves.apply()
    data=run('--sample' in args)
    Path(args[0]).write_text(json.dumps(data,indent=2),encoding='utf8')
