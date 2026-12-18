"""Nivea | World-space contact screening in the evaluated Blender clip (incl. original knee corrections).
Run with blender -b FILE --disable-autoexec --python-exit-code 1 -P clearance.py -- result.json [--sample]
Single-frame starts with --frame 169. Reports triangle contacts, not necessarily visible penetration.
"""
import bpy, numpy as np, sys, json
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
BODY='GPT_Body_Hair_Costume'
MESHES={'body':BODY,'tail':'Tail | scales','cascade.L':'Dress | side cascade.L',
        'hand.L':'Hand.L','hand.R':'Hand.R','garter':'Garter | fitted clasps.R',
        'train.edge':'417 | Piping • train',
        'edge.L':'417 | Piping • cascade.L','edge.R':'417 | Piping • cascade.R',
        'chain':'418 | Waist • interlocked oval links','bezels':'418 | Waist • chased bezels and crystal drops'}
for side,key in (('L','Waist | left knot and lariat'),('R','Waist | right knot and drops')):
    MESHES['drop.'+side]=key
    MESHES['silk.'+side]='418 | Silk trim • '+key
PAIRS=[('skirt','legs'),('train.edge','legs'),('tail','skirt'),('tail','legs'),('tail','train.edge'),
       ('garter','skirt'),('garter','train.edge')]
for side in ['L','R']:
    c='cascade.'+side;e='edge.'+side;h='hand.'+side
    PAIRS.extend([('tail',c),('tail',e),(h,c),(h,e),(h,'bodice'),(h,'tail')])
    PAIRS.extend((x,y) for x in (h,e,c,'drop.'+side,'silk.'+side) for y in ('skirt','legs'))
PAIRS.extend((x,y) for x in ('chain','bezels') for y in ('skirt','legs'))
def positions(o):
    p=np.empty((len(o.data.vertices),3),np.float32)
    o.data.vertices.foreach_get('co',p.ravel())
    m=np.array(o.matrix_world)
    return p@m[:3,:3].T+m[:3,3]
def triangles(o):
    ts=o.data.loop_triangles
    f=np.empty((len(ts),3),np.int32)
    ts.foreach_get('vertices',f.ravel())
    return f
def mask(o,ids):
    return np.isin(np.array([t.material_index for t in o.data.loop_triangles]),ids)
def get(s,dg,reg,rest):
    out={}
    def add(n,p,f):
        vv=p[np.unique(f)]
        out[n]=(p,f,vv.min(axis=0),vv.max(axis=0))
    for name,k in MESHES.items():
        o=s.objects[k].evaluated_get(dg)
        p,f=positions(o),triangles(o)
        if name=='body':
            assert len(p)==len(reg)==7022
            labels=reg[f]
            add('legs',p,f[((labels==2)|(labels==3)).all(1)])
            add('skirt',p,f[(labels==1).all(1)])
            add('cascade.R',p,f[(labels==6).all(1)])
            add('bodice',p,f[mask(o,[8])])
            continue
        if name.startswith('drop.'):
            f=f[~mask(o,[i for i,m in enumerate(o.data.materials) if m and 'Retired waist' in m.name])]
        # Exclude intentional attachment faces at root and upper ties.
        z={'tail':-.120,'drop.L':.029,'drop.R':.070,'silk.L':.029,'silk.R':.070}.get(name)
        if z is not None:f=f[rest[name][f,2].mean(axis=1)<z]
        add(name,p,f)
    return out
def scan(frames,debug=False):
    s=bpy.context.scene
    s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    reg=np.load(ROOT/'cloth_regions.npz')['regions']
    ref={n:positions(s.objects[k]) for n,k in MESHES.items()}
    hits={a+' / '+b:{} for a,b in PAIRS}
    for i,fr in enumerate(frames):
        s.frame_set(fr)
        data=get(s,dg,reg,ref)
        cache={}
        def bvh(key):
            if key not in cache:
                p,f,*_=data[key]
                cache[key]=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
            return cache[key]
        for a,b in PAIRS:
            p,fa,alo,ahi=data[a]
            q,fb,blo,bhi=data[b]
            if np.any((alo>bhi)|(blo>ahi)):continue
            inter=bvh(a).overlap(bvh(b))
            if inter:
                k=a+' / '+b
                hits[k][fr]=len(inter)
                if debug:
                    jj,kk=np.asarray(inter).T
                    xyz=p[fa[jj]].mean(1)*1000
                    print(fr,k,len(inter),np.round(xyz.mean(0),2),np.unique(fa[jj])[:10],np.unique(fb[kk])[:8],flush=True)
        if i%100==99:print('Frame',fr,[(k,len(v)) for k,v in hits.items() if v],flush=True)
    report={'file':Path(bpy.data.filepath).name,'frames':len(frames),'range':[min(frames),max(frames)],
            'tests':len(PAIRS),'definitions':'World-space evaluated triangle overlap, excludes root, upper ties, mixed-region seam triangles and archived waist faces. Contacts may be hidden or intentional.',
            'pairs':{k:{'contact_frames':len(v),'peak_pairs':max(v.values(),default=0),'detail':v} for k,v in hits.items()}}
    print('Summary',report['frames'],report['tests'],[(k,len(v),min(v),max(v),max(v,key=v.get),max(v.values())) for k,v in hits.items() if v],flush=True)
    return report
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    s=bpy.context.scene
    frames=range(s.frame_start,s.frame_end+1)
    if '--sample' in args:frames=(1,42,132,151,169,181,209,245,279,361,465,556,616)
    if '--frame' in args:frames=[int(args[args.index('--frame')+1])]
    result=scan(frames,len(frames)<20)
    Path(args[0]).resolve().write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')

