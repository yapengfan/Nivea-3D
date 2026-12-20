"""V5.7 | evaluated character hair and dragon appendages, read only.
Blender -b model.blend --disable-autoexec --python-exit-code 1 -P check57.py -- out.json
Optional --step .5 for frames and half frames, --frames 1,131,169,285.5,460,616,
--start 254 --end 290, --sample, --verbose or --indices for vertex lists.
"""
from pathlib import Path
from collections import defaultdict,Counter
from mathutils.bvhtree import BVHTree
import bpy,sys,time,argparse,json,numpy as np

HEAD='Head and hair | connected shell'
SOLIDS=['Wing_L','Wing_R','Wing_L_Root','Wing_R_Root','Tail | scales']
EXPECT=[HEAD]+['Silver filaments | '+k for k in ('Back','Temple','Fringe')]+['V48 | '+k for k in ('Crown fringe','Left framing locks','Right framing locks')]+['V410 | '+k+'.'+lr for k in ('Wind tip','Turned tip','Part','Mantle','Crown','Temple','Fall','Turn') for lr in 'LR']
def is_hair(o):
    # All V5.6 hair pieces, and V5.7 hair/lock/strand parts if present.
    if o.type!='MESH' or o.name in SOLIDS:return False
    if o.name in EXPECT or o.name.startswith(('V410 |','V48 |','Silver filaments |','570 |','V57 |')):return True
    if o.name=='GPT_Body_Hair_Costume':return False
    semantic=' '.join([o.name]+[m.name for m in o.data.materials if m]).lower()
    return any(k in semantic for k in ('hair','lock.','locks','filament','silver underlayers','layered silver','tapered highlights','fringe','wind tip','turned tip','发丝','发束','后发'))

def rest_weights(o):
    weights=[]
    for g in o.vertex_groups:
        name,_,suffix=g.name.partition('.')
        weights.append(float(suffix) if name=='Tail' and suffix.isdigit() else {'WingRoot':1,'WingMid':2,'WingTip':3}.get(name,0))
    return np.array([sum(weights[g.group]*g.weight for g in v.groups) for v in o.data.vertices])

def label(x):
    return int(x) if abs(x-round(x))<1.e-7 else float(round(x,6))
def key(x):
    return str(label(x))
def compact(frames):
    if not frames:return []
    result=[];start=prev=frames[0]
    for fr in frames[1:]:
        if fr-prev!=1:result.append([start,prev]);start=fr
        prev=fr
    result.append([start,prev]);return result

class Mesh:
    def __init__(self,obj):
        m=obj.data;self.data=m
        self.p=np.empty((len(m.vertices),3),np.float32)
        m.vertices.foreach_get('co',self.p.ravel())
        mat=np.asarray(obj.matrix_world)
        self.p=self.p@mat[:3,:3].T+mat[:3,3]
        self.empty=not len(self.p)
        if not self.empty:
            self.lo=self.p.min(0);self.hi=self.p.max(0)
        self.bvh=None
    def overlaps(self,other):
        return (not self.empty and not other.empty
                and not ((self.lo>other.hi)|(other.lo>self.hi)).any())
    def generate(self,other=None):
        if self.bvh is not None:return
        t=self.data.loop_triangles
        self.f=np.empty((len(t),3),np.int32)
        t.foreach_get('vertices',self.f.ravel())
        # Never reuse rest tessellation. Live quads and masks may vary.
        self.bvh=BVHTree.FromPolygons(self.p.tolist(),self.f.tolist(),all_triangles=True)
    def material(self):
        t=self.data.loop_triangles
        self.mat=np.empty(len(t),np.int32)
        t.foreach_get('material_index',self.mat)
        return self.mat

def scan(frames,verbose=False,indices=False,extra=()):
    sc=bpy.context.scene
    orig=(sc.frame_current,sc.frame_subframe)
    sc.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    hairs=[o.name for o in sc.objects if is_hair(o)]
    hairs=sorted(set(hairs).union(extra))
    assert set(EXPECT).issubset(hairs),list(set(EXPECT)-set(hairs))
    objects={k:sc.objects[k] for k in SOLIDS+hairs}
    weights={k:rest_weights(objects[k]) for k in SOLIDS if '_Root' not in k}
    frames=sorted(set(label(x) for x in frames))
    if not frames or min(frames)<sc.frame_start or max(frames)>sc.frame_end:raise ValueError('Frame outside scene')
    by_pair=defaultdict(dict);by_hair=defaultdict(Counter);by_source=defaultdict(Counter)
    peaks={};zones={};touch=defaultdict(lambda:defaultdict(set));start=time.perf_counter()
    for n,fr in enumerate(frames):
        sc.frame_set(int(fr),subframe=fr-int(fr))
        src={k:Mesh(objects[k].evaluated_get(dg)) for k in SOLIDS}
        for k,a in src.items():
            a.generate()
            if k in weights:
                assert len(a.p)==len(weights[k]),(k,'Re-evaluate station masks for updated topology')
                a.stage=weights[k][a.f].mean(1);a.base=a.stage<1.5
                zones[k]=dict(base=int(a.base.sum()),outer=int((~a.base).sum()))
            else:
                zones[k]=dict(root=len(a.f))
        for dest in hairs:
            b=Mesh(objects[dest].evaluated_get(dg))
            for k,a in src.items():
                if not a.overlaps(b):continue
                b.generate()
                pairs=a.bvh.overlap(b.bvh)
                if not pairs:continue
                ii,jj=np.asarray(pairs,dtype=np.int32).T
                if dest==HEAD:
                    if not hasattr(b,'mat'):b.material()
                    slots=b.mat[jj]
                else:slots=np.full(len(ii),4)
                zone=a.base[ii] if k in weights else np.full(len(ii),2)
                for code in np.unique(zone*128+slots):
                    z,m=divmod(int(code),128)
                    u=(zone*128+slots)==code
                    source=k+('.outer' if z==0 else '.base' if z==1 else '')
                    h=dest if m==4 else dest+' [non-hair slot %d]'%m
                    pair=source+' / '+h
                    count=int(u.sum());by_pair[pair][fr]=count
                    by_hair[h][fr]+=count;by_source[source][fr]+=count
                    tri_a=a.f[ii[u]];tri_b=b.f[jj[u]]
                    if pair not in peaks or count>peaks[pair]['peak_pairs']:
                        peaks[pair]=dict(peak_pairs=count,peak_frame=fr,
                            appendage_vertices=np.unique(tri_a).tolist(),hair_vertices=np.unique(tri_b).tolist(),
                            hair_triangle_centroid_bounds=np.round(np.array([b.p[tri_b].mean(1).min(0),b.p[tri_b].mean(1).max(0)]),6).tolist())
                    if indices:
                        touch[pair]['hair'].update(np.unique(tri_b).tolist())
                        touch[pair]['appendage'].update(np.unique(tri_a).tolist())
                    if verbose:print(fr,pair,count,'centroid mm',np.round(b.p[tri_b].mean((0,1))*1000.,1),flush=True)
        if n%100==99:print('Frame',fr,'elapsed',round(time.perf_counter()-start,1),'s',flush=True)
    def stats(a):
        peak=max(a,key=a.get,default=None)
        return {'contact_frames':len(a),'cumulative_pairs':int(sum(a.values())),'peak_frame':peak,'peak_pairs':int(a.get(peak,0)),
                'integer_contact_ranges':compact([f for f in sorted(a) if isinstance(f,int)])}
    contacts={}
    for k,v in sorted(by_pair.items()):
        contacts[k]={**stats(v),'per_frame':{key(f):int(val) for f,val in v.items()},'peak_details':peaks[k]}
        if indices:contacts[k]['touched_indices']={name:sorted(vals) for name,vals in touch[k].items()}
        print(k,len(v),sum(v.values()),'peak',peaks[k]['peak_pairs'],'at',peaks[k]['peak_frame'],flush=True)
    print('Inspected',len(frames),'samples x',len(hairs),'hair meshes x',len(SOLIDS),'appendages. Elapsed',round(time.perf_counter()-start,1),'s')
    sc.frame_set(orig[0],subframe=orig[1])
    return dict(file=Path(bpy.data.filepath).name,frames=len(frames),range=[min(frames),max(frames)],evaluated_frames=frames,
      method='World-space BVH overlap of live Blender triangles. Wing and tail zones use original mean skin station <1.5 for base, >=1.5 for outer. Root objects reported separately. All triangles retained. Slot 4 identifies the hair region in the connected head shell. Other slots are labelled separately. No clearance margin or visibility filtering. Only nonzero pairs listed under contacts. Integer ranges exclude subframes. Samples are discrete.',
      tests=len(hairs)*len(SOLIDS),appendage_objects=SOLIDS,hair_objects=hairs,triangle_zones_last=zones,
      by_hair={x:stats(by_hair[x]) for x in sorted(set(hairs)|set(by_hair))},
      by_appendage_zone={k+('' if z=='root' else '.'+z):stats(by_source[k+('' if z=='root' else '.'+z)]) for k,zz in zones.items() for z in zz},
      contacts=contacts)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    grp=p.add_mutually_exclusive_group()
    grp.add_argument('--frames',type=lambda s:[float(x) for x in s.split(',')])
    grp.add_argument('--sample',action='store_true')
    grp.add_argument('--step',type=float,default=1.)
    p.add_argument('--start',type=float,default=1.);p.add_argument('--end',type=float,default=616.)
    p.add_argument('--verbose',action='store_true');p.add_argument('--indices',action='store_true')
    p.add_argument('--extra',action='append',default=[])
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.step<=0:p.error('step must be positive')
    frames=[1,42,121,169,239,254,285,290,361,390,444,460,465,483,530,577,616] if a.sample else a.frames or np.arange(a.start,a.end+1.e-8,a.step).tolist()
    out=scan(frames,a.verbose,a.indices,a.extra)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
