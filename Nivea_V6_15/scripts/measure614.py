import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from secondary614 import sample,clearance,guard,category,TRACK
d=np.load(str(args[0])+'.npz');names=d['names'].tolist()
a=rig.animation_data;tr=next(t for t in a.nla_tracks if t.name==TRACK)
more=[n for n in rig.data.bones.keys() if n not in names];index={n:i for i,n in enumerate(names+more)}
frames=d['frames']
H,T,_,_=sample(s,rig,names+more,frames,True)
c=len(names);error=np.linalg.norm(T[:,:c]-d['predicted'],axis=-1)
dist=np.linalg.norm(T[:,:c]-d['base'],axis=-1)
print('error',np.percentile(error,[50,99,100]),'dist',np.percentile(dist,[50,99,100]))
info=json.load(open(str(args[0])+'.json',encoding='utf8'))
_,_,pairs=guard(d['heads'],d['tails'],np.zeros_like(T[:,:c]),[category(n) for n in names],names,index,info['parameters'])
measured=[(n,ids,H[:,None,index[n]],T[:,None,index[n]],goal,base,raw) for n,ids,a,b,goal,base,raw in pairs]
info.update(measured=clearance(T[:,:c],measured),key_max_error_mm=round(float(error.max()),4),boundary_mm=round(float(np.max(dist[np.array(info['ranges'])-1])),5))
for x in ['source','inertia_only','estimated_result','measured']:
 print(x,np.array(list(info[x].values())).sum(0))
direct=[];r=rig
for frame in (1,41,121,149,170,248,330,373,465,566,585,616):
 s.frame_set(frame);p=r.evaluated_get(bpy.context.evaluated_depsgraph_get())
 direct.append(np.max(np.linalg.norm(T[frame-1,:c]-np.array([p.matrix_world@p.pose.bones[k].tail for k in names])*1000,axis=1)))
info['graph_error_mm']=float(max(direct))
print('full graph',max(direct),'seams',info['boundary_mm'])
tr.mute=True
H,T,_,_=sample(s,rig,names,[1,69,161,222,361,491,566],True)
info['mute_vs_base_mm']=float(np.linalg.norm(T-d['base'][[0,68,160,221,360,490,565]],axis=-1).max());print('muted',info['mute_vs_base_mm'])
tr.mute=False
Path(str(args[0])+'_playback.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
