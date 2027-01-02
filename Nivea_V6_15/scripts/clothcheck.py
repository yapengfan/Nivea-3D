"""Pair comparisons on evaluated triangles. Counts include legitimate contact and open edges."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from collections import defaultdict
track=next(t for t in rig.animation_data.nla_tracks if t.name.startswith("614 | Secondary"))
def select(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;m.calc_loop_triangles()
 x=world(e);f=get(m.loop_triangles,'vertices',3,'i').astype('i')
 m0=get(m.polygons,'material_index',1,'i')[get(m.loop_triangles,'polygon_index',1,'i')]
 return x,f,m0
def tree(chunks):
 p=[];t=[];n=0
 for x,f in chunks:
    t.append(f+n);p.append(x);n+=len(x)
 return BVHTree.FromPolygons(np.concatenate(p),np.concatenate(t),all_triangles=True)
def whole(n):
 return select(s.objects[n])[:2]
def pair(a,b):
 return len(a.overlap(b))
def measure(f):
 s.frame_set(f)
 x,t,m=select(body)
 # Upper thighs only, using deform weights to distinguish cuffs from leg skin.
 ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());names={g.index for g in ev.vertex_groups if g.name.startswith(('Thigh','Shin'))}
 leg=np.array([sum(g.weight for g in v.groups if g.group in names) for v in ev.data.vertices])
 legs=tree([(x,t[np.isin(m,[4,11,12])&(leg[t].mean(1)>.42)])])
 skirt=tree([(x,t[np.isin(m,[5,13])])]);casc=tree([(x,t[m==6]),whole('Dress | side cascade.L')])
 wings=tree([whole('Wing_L'),whole('Wing_R')]);q,r,u=select(h)
 hair=tree([(q,r[u==4])]+[select(o)[:2] for o in s.objects if o.name.startswith(('V410 | ','V48 | ')) and o.type=='MESH' and not o.hide_render])
 tail=tree([whole('Tail | scales')])
 return [pair(legs,skirt),pair(legs,casc),pair(hair,wings),pair(tail,casc)]
report={'metrics':['leg_train','leg_flounce','locks_wings','tail_flounce'],'pairs':{}}
for f in [1,42,78,115,135,149,164,182,199,240,266,298,331,350,378,404,437,465,499,543,567,595,616]:
 row=[]
 for off in [True,False]:
    track.mute=off
    row.append(measure(f))
 print(f,*row,flush=True);report['pairs'][f]=row
print('sums',np.sum(list(report['pairs'].values()),axis=0))
Path(args[0]).write_text(json.dumps(report,indent=2),encoding='utf8')
