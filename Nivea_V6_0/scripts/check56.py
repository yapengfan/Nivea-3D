"""V5.6 world-space checks. Run with blender -b FILE --disable-autoexec -P check56.py -- out.json [--sample | --frames 1,169,239 | --step 5]
Evaluates the actual mesh per frame, including shape keys, drivers, armature and modifiers.
No scene edits except frame selection. All lengths in world Blender units.
"""
from pathlib import Path
import bpy, numpy as np, argparse, json, sys, time
from mathutils.bvhtree import BVHTree
from collections import defaultdict, Counter

T='Tail'
W=['Wing.L','Wing.R']
NAMES={T:'Tail | scales',W[0]:'Wing_L',W[1]:'Wing_R','Body':'GPT_Body_Hair_Costume','Train.trim':'417 | Piping • train','Cascade.L':'Dress | side cascade.L','Hair':'Head and hair | connected shell','Filaments':'Silver filaments | Back'}
for side in 'LR':
    NAMES.update({'Trim.'+side:'417 | Piping • cascade.'+side,'Sleeve.'+side:'Sleeve | upper flounce.'+side,'Petal.'+side:'550 | Organza petal.'+side,'Seam.'+side:'Couture | rolled sleeve hem.'+side, 'Root.'+side:'Wing_'+side+'_Root','Hand.'+side:'Hand.'+side})
    for group in ['Wind tip','Turned tip','Turn','Fall','Mantle']:
        NAMES[group+'.'+side]='V410 | '+group+'.'+side
TARGETS=[T]+W
TESTS=[(x,y) for i,x in enumerate(TARGETS) for y in TARGETS[i:]]
TESTS.extend((x,y) for x in TARGETS for y in NAMES if y not in TARGETS)
BODY={5:'Train',6:'Cascade.R',4:'Legs',7:'Shoes',8:'Bodice',11:'Skin',12:'Knee',13:'Hip',0:'Other',14:'Cuffs',15:'Strap'}
def stage(o):
    # Use the original skin groups rather than deformed coordinates to stratify contacts.
    weights=[]
    for g in o.vertex_groups:
        name=g.name.split('.')[0]
        weights.append(float(g.name.partition('.')[2]) if name=='Tail' else {'WingRoot':1,'WingMid':2,'WingTip':3}.get(name,0))
    return np.array([sum(weights[w.group]*w.weight for w in v.groups) for v in o.data.vertices])
class Mesh:
    def __init__(self,o):
        self.o=o;self.bvh=None
        pos=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',pos.ravel())
        m=np.asarray(o.matrix_world)
        self.p=pos@m[:3,:3].T+m[:3,3]
        self.lo=self.p.min(0);self.hi=self.p.max(0)
    def tree(self):
        if self.bvh is None:
            tri=self.o.data.loop_triangles
            self.f=np.empty((len(tri),3),np.int32)
            tri.foreach_get('vertices', self.f.ravel())
            self.bvh=BVHTree.FromPolygons(self.p.tolist(),self.f.tolist(),all_triangles=True)
        return self.bvh
def run(frames,verbose=False):
    start=time.perf_counter()
    sc=bpy.context.scene
    sc.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    objs={k:sc.objects[name] for k,name in NAMES.items()}
    weights={key:stage(objs[key]) for key in TARGETS}
    by_pair=defaultdict(dict); examples={}; floor={};zones={}
    for n,fr in enumerate(frames):
        sc.frame_set(fr)
        data={k:Mesh(o.evaluated_get(dg)) for k,o in objs.items()}
        floor[fr]=float(data[T].lo[2])
        for key in TARGETS:
            q=data[key];q.tree()
            assert len(q.p)==len(weights[key]),(key,'Topology or index order changed, cannot classify with rest weights')
            q.stages=weights[key][q.f].mean(axis=1)
            q.root=q.stages<1.5
            zones[key]={'proximal':int(q.root.sum()),'distal':int((~q.root).sum())}
        body=data['Body'].o.data.loop_triangles
        mats=np.empty(len(body),np.int32);body.foreach_get('material_index',mats)
        for x,y in TESTS:
            a,b=data[x],data[y]
            if (a.lo>b.hi).any() or (a.hi<b.lo).any():continue
            pairs=a.tree().overlap(b.tree())
            if not pairs:continue
            i,j=np.asarray(pairs,dtype=np.int32).T
            if x==y:
                keep=(i<j)&~(a.f[i,:,None]==a.f[j,None,:]).any((1,2))
                i,j=i[keep],j[keep]
                if not len(i):continue
            sub=defaultdict(list)
            for k in range(len(i)):
                dest='self' if x==y else y if y!='Body' else 'Body.'+BODY.get(int(mats[j[k]]),str(mats[j[k]]))
                sub[x+('.base' if a.root[i[k]] else '.outer')+' / '+dest].append(k)
            for label,ids in sub.items():
                count=len(ids);by_pair[label][fr]=count
                if label not in examples or count>examples[label]['peak_pairs']:
                    si=i[ids]
                    ctr=a.p[a.f[si]].mean(1)
                    examples[label]={'peak_pairs':count,'peak_frame':int(fr),
                        'first_triangle_centroid_bbox':[ctr.min(0).round(6).tolist(),ctr.max(0).round(6).tolist()],
                        'first_object_station_range':a.stages[si][[a.stages[si].argmin(),a.stages[si].argmax()]].round(3).tolist(),
                        'example_vertex_indices':[a.f[si[0]].tolist(),b.f[j[ids[0]]].tolist()]}
                if verbose:
                    print(fr,label,count,np.round(a.p[a.f[i[ids]]].mean((0,1)),4),flush=True)
        if n%100==99:print('frame',fr,'elapsed',round(time.perf_counter()-start,1),'s',flush=True)
    stats={label:{'contact_frames':len(vals),'cumulative_pairs':sum(vals.values()),**examples[label],'per_frame':vals} for label,vals in sorted(by_pair.items())}
    for k,v in stats.items():print(k,v['contact_frames'],v['cumulative_pairs'],v['peak_pairs'],'at',v['peak_frame'])
    print('Min tail Z',min(floor.values()),'frame',min(floor,key=floor.get), 'elapsed',round(time.perf_counter()-start,1),'s')
    return {'file':Path(bpy.data.filepath).name,'frames':len(frames),'range':[min(frames),max(frames)],'evaluated_frames':list(frames),
        'method':'World-space BVH overlap of evaluated triangles on specified integer frames. Self tests exclude triangles sharing vertices and duplicate unordered pairs. Base = mean skin joint number < 1.5 on first triangle (Tail.01 or WingRoot = 1, pelvis/chest = 0), outer = all remaining triangles. All zones reported. Body split by material slot. No clearance margin. Contact pairs include attachments and concealed layers. Only nonzero outcomes are listed. No coverage outside listed object pairs.',
        'objects':NAMES,'tests':len(TESTS),'pairs':[' / '.join(t) for t in TESTS],'triangles_frame_last':zones,'tail_z_min':min(floor.values()),'tail_z_min_frame':min(floor,key=floor.get),'tail_below_stage':[f for f,z in floor.items() if z<-.50001],'contacts':stats}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    grp=p.add_mutually_exclusive_group()
    grp.add_argument('--frames',type=lambda x:list(map(int,x.split(','))))
    grp.add_argument('--sample',action='store_true')
    grp.add_argument('--step',type=int,default=1)
    p.add_argument('--verbose',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    frames=[1,42,132,151,169,181,209,239,245,279,361,465,556,616] if args.sample else args.frames or range(1,617,args.step)
    result=run(frames,args.verbose)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
