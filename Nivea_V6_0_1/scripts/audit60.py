"""Check key poses, joint trajectories and projected framing on animated meshes."""
import bpy,sys,math,numpy as np,hashlib,json
from pathlib import Path
names=['Head','Pelvis','Spine','Chest','Forearm.L','Forearm.R','Hand.L','Hand.R','Middle.03.R','WingTip.L','WingTip.R','HairOuter.05.L','Tail.12','Skirt.03.04.R','Sleeve.04.L','Sleeve.04.R','WristDrop.01.L']
def scan(full):
    s=bpy.context.scene;r=s.objects['Dragon Girl | Rig']
    pos=[];thumb=[];margin=[];iris=hashlib.sha256()
    eyes=[bpy.data.materials['540 | Fixed iris.'+side].node_tree.nodes['590 | Gaze.'+side] for side in 'LR']
    sample=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.visible_get()]
    dg=bpy.context.evaluated_depsgraph_get()
    for i in range(1,617):
        s.frame_set(i)
        pos.append([tuple(r.pose.bones[n].tail) for n in names])
        iris.update(np.asarray([j.default_value for eye in eyes for j in eye.inputs[1:]]+[s.objects['Head and hair | connected shell']['BlinkTrack']],dtype='f').tobytes())
        if not full:continue
        if 217<=i<=312 or 417<=i<=520:continue
        cam=s.camera;view=cam.matrix_world.inverted()
        scale=np.array([1.25,1.])/cam.data.ortho_scale
        lo=np.ones(2)*100;hi=-lo
        for ob in sample:
            o=ob.evaluated_get(dg)
            t=np.asarray(view@o.matrix_world)
            if not len(o.data.vertices):continue
            a=np.empty(len(o.data.vertices)*3,'f')
            o.data.vertices.foreach_get('co',a)
            xy=(a.reshape(-1,3)@t[:2,:3].T+t[:2,3])*scale
            lo=np.minimum(lo,xy.min(axis=0));hi=np.maximum(hi,xy.max(axis=0))
        margin.append([i,*list(.5+lo),*list(.5-hi)])
    print('Evaluated',len(pos),'frames',len(margin),'full length')
    return np.asarray(pos)*1.e3,np.array(margin),iris.hexdigest()
if __name__=='__main__':
    old,folder=sys.argv[sys.argv.index('--')+1:]
    d=Path(folder).resolve();d.mkdir(parents=True,exist_ok=True)
    after,margin,x=scan(True)
    np.savetxt(d/'safe_frame.csv',margin,delimiter=',',fmt=['%d']+['%.5f']*4,header='frame,left,bottom,right,top',comments='')
    print('tightest frame',margin[margin[:,1:].min(1).argmin()],flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(Path(old).resolve()),load_ui=False,use_scripts=False)
    before,_,y=scan(False)
    assert x==y,'gaze/blink driver drift'
    def measure(p):
        j=np.linalg.norm(np.diff(p,n=3,axis=0),axis=-1)
        return dict(rms=float(np.sqrt(np.mean(j**2))),peak=float(j.max()))
    metrics={name:dict(before=measure(before[:,i]),after=measure(after[:,i])) for i,name in enumerate(names)}
    for name,value in metrics.items():print(name,*(round(val['rms'],4) for val in value.values()))
    (d/'motion.json').write_text(json.dumps(dict(gaze_blink_sha256=x,units='world position x 1000, third frame difference at 24 fps',values=metrics),indent=2),encoding='utf8')
