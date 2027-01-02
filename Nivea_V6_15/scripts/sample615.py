"""Capture full evaluated pose streams and the evaluated skin for checking the transfer."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from layout615 import *
from mathutils.kdtree import KDTree
work=Path(args[0]);p=json.loads((work/'binding.json').read_text('utf8'))
a=np.load(work/'bind.npz')
rest()
targets=[int(i) for i in p['objects']]
times=np.arange(1,p['clips'][-1][-1]+1)
B=p['bones'];mat=np.empty((len(times),len(B),4,4),dtype='f')
take={};snap={};ixs={}
b=h.data.shape_keys.key_blocks
dr=[next(n for n in bpy.data.materials['540 | Fixed iris.'+j].node_tree.nodes if n.type=='GROUP') for j in 'LR']
def eye():
    return np.array([[b['Stretch | Blink.'+c].value,*[g.inputs[i].default_value for i in [1,2]]] for g,c in zip(dr,'LR')])
def ev(o):return o.evaluated_get(dg)
for i in targets:
    o=s.objects[NAMES[i]];e=ev(o);xyz=world(e)
    q=a['q'+str(i)]*1000
    if xyz.shape==q.shape and abs(xyz-q).max()<.0002:ixs[i]=slice(None)
    else:
        kd=KDTree(len(xyz))
        for j,r in enumerate(xyz):kd.insert(r,j)
        kd.balance();ixs[i]=np.array([kd.find(v)[1] for v in q])
        print('map',i,len(xyz),len(q),'error',abs(xyz[ixs[i]]-q).max(),flush=True)
        assert abs(xyz[ixs[i]]-q).max()<.001
    take[i]=o
    snap['q'+str(i)]=np.empty((len(times),len(q),3),dtype='f')
pose();t=time.time();eyes=[]
for j,fr in enumerate(times):
    s.frame_set(int(fr))
    r=ev(rig);bones=r.pose.bones
    mat[j]=np.array([r.matrix_world@bones[k].matrix for k in B])
    eyes.append(eye())
    for i,o in take.items():
        snap['q'+str(i)][j]=world(ev(o))[ixs[i]]*.001
    if j%100==0:print('frame',fr,'eye',eyes[-1].ravel().round(3),'s',round(time.time()-t,1),flush=True)
    if j==0:
        print('mesh counts',len(take),sum(len(k[0]) for k in snap.values()),flush=True)
eyes=np.array(eyes)
np.savez(work/'transforms.npz',matrix=mat,eyes=eyes,frames=times)
np.savez(work/'evaluated.npz',**snap)
print('eyes',eyes.min(0),eyes.max(0))
print('done',round(time.time()-t,1),flush=True)
