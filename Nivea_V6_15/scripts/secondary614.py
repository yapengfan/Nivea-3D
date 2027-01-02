"""Nivea 6.14 — deterministic additive response for original or retargeted actions.
Run in Blender's Text Editor after editing the source motion, in Object/Pose mode.
Select a preview range for an isolated action. Requires XYZ eulers on the secondary channels.
Existing source keys are never replaced. Toggle the upper NLA track to compare.
This file is self-contained. No handler, add-on, network or trusted auto-exec is needed for playback.
"""
import bpy,numpy as np,time,math,json
from mathutils import Euler,Quaternion,Vector,Matrix
from collections import defaultdict
RIG='Dragon Girl | Rig'
PREFIX='614 | '
TRACK=PREFIX+'Secondary • Inertia'
# Local angular allowance, frequency in Hz, damping ratio, animated acceleration gain, drag, tip travel in mm
PROFILES={
 'locks': (5.1,2.15,.66,.62,3.14,14.),
 'fringe': (2.3,3.1,.74,.45,1.99,4.2),
 'skirt': (3.1,1.89,.78,.58,3.11,14.),
 'sleeves': (4.8,2.21,.76,.66,3.96,18.),
 'tail': (3.6,1.88,.69,.71,4.05,22.),
 'tips': (3.7,2.14,.70,.57,3.21,19.),
 'pendants': (8.7,2.62,.56,.83,4.31,10.),
}
def category(n):
    if n.startswith(('HairFace','Bangs')):return 'fringe'
    if n.startswith('Hair'):return 'locks'
    if n.startswith('Tail.'):return 'tail'
    if n.startswith('Skirt.'):return 'skirt'
    if n.startswith('Sleeve.'):return 'sleeves'
    if n.startswith('WingTip.'):return 'tips'
    if n.startswith(('WaistDrop','WristDrop')):return 'pendants'
    return None
def prop(r,key,value,lo,hi,hint):
    if key not in r:r[key]=float(value)
    r.id_properties_ui(key).update(default=float(value),min=float(lo),max=float(hi),description=hint)
    return max(lo,min(hi,float(r[key])))
def smooth(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def norm(x):return np.sqrt(np.sum(x*x,axis=-1))
def bound(x,limit):
    return x*np.minimum(1.,np.asarray(limit)/np.maximum(norm(x),1.e-9))[...,None]
def vectorize(v):
    return np.array(v,dtype=float)
def sample(s,rig,names,fr,fast):
    # Simple rigs can be evaluated in an isolated dependency graph for fast sampling.
    # Rigs with external constraints are sampled in the full scene by setting fast=False.
    f0=s.frame_current;mock=None;t0=time.perf_counter()
    P=len(names);F=len(fr)
    heads=np.empty((F,P,3));tails=heads.copy();angles=heads.copy();basis=np.empty((F,P,3,3))
    try:
        sim=s
        if fast:
            mock=bpy.data.scenes.new('614 sampling • volatile')
            mock.collection.objects.link(rig)
            mock.render.fps=s.render.fps;mock.render.fps_base=s.render.fps_base
            sim=mock
        view=sim.view_layers[0]
        if sim==s:view=bpy.context.view_layer
        with bpy.context.temp_override(scene=sim,view_layer=view):
            dg=bpy.context.evaluated_depsgraph_get()
            for fi,frame in enumerate(fr):
                sim.frame_set(int(frame))
                e=rig.evaluated_get(dg);P=e.pose.bones;W=e.matrix_world
                p=[P[n] for n in names]
                heads[fi]=np.array([tuple(W@b.head) for b in p])*1000
                tails[fi]=np.array([tuple(W@b.tail) for b in p])*1000
                angles[fi]=np.array([tuple(b.rotation_euler) for b in p])
                basis[fi]=np.array([tuple((W@b.matrix).to_3x3().normalized()) for b in p])
                if fi%200==0:print('motion',fi+1,'/',F,'time',round(time.perf_counter()-t0,2),flush=True)
    finally:
        if mock:bpy.data.scenes.remove(mock)
        s.frame_set(f0)
    if not all(np.isfinite(v).all() for v in (heads,tails,basis,angles)):raise ValueError('Non-finite transform')
    return heads,tails,angles,basis
def soft(sigma,n):
    r=int(sigma*2.8+.5);t=np.arange(-r,r+1)
    return r, np.exp(-.5*(t/sigma)**2)/np.exp(-.5*(t/sigma)**2).sum()
def filter_time(seq,sigma):
    if sigma<=0:return seq
    r,k=soft(sigma,len(seq));v=np.pad(seq,((r,r),(0,0),(0,0)),mode='edge')
    return sum(v[i:i+len(seq)]*t for i,t in enumerate(k))
def delay(X,pars,weight,fps,strength,drift):
    # Relative spring in the moving frame. Integrate the second derivative of the original
    # world-space motion. Do not replace authored wing beats or tail curves.
    F=len(X);dt=1./fps
    w=2*np.pi*pars[:,1,None];damp=2*w*pars[:,2,None]
    sm=filter_time(X,.70*fps/24)
    v=np.gradient(sm,dt,axis=0);acc=np.gradient(v,dt,axis=0)
    drive=-(acc*pars[None,:,3,None]+v*pars[None,:,4,None])*strength
    delta=np.zeros_like(X);offset=np.zeros_like(X[0]);velocity=offset.copy()
    sub=max(3,int(np.ceil(120./fps)));step=dt/sub
    for i in range(1,F):
        for _ in range(sub):
            velocity+=(drive[i]-w*w*offset-damp*velocity)*step
            offset+=velocity*step
        delta[i]=bound(offset,pars[:,5]*drift)*weight[:,None]
    return delta
def capsule_frame(p,A,B):
    d=B-A
    f=np.clip(np.sum((p-A)*d,-1)/np.maximum(1.e-7,np.sum(d*d,-1)),0.,1.)
    return A+d*f[...,None]
def guard(H,T,D,roles,names,index,options):
    """Project moving endpoints away from tapered body, shin, arm and spar capsules.
    A resting overlap in an attachment is kept, increasing penetration is not.
    Soft guards do not turn unavoidable baseline seam contact into a large corrective jump."""
    radius=options['radius']
    pos=T[:,:len(names)]+D
    collisions=defaultdict(int);pairs=[];checks=[]
    hair=['locks','fringe'];cloth=['skirt','sleeves']
    specs=[('Spine',52.,hair+['sleeves','pendants']),('Chest',63.,hair+['sleeves']),('Neck',40.,hair)]
    for side in ['L','R']:
        specs.extend([(b+'.'+side,k,v) for b,k,v in [
          ('Thigh',51.,cloth+['pendants','tail']),('Shin',40.,cloth+['tail']),('Foot',39.,cloth+['tail']),
          ('UpperArm',30.,hair),('Forearm',26.,hair+['sleeves']),('WingRoot',19.,['locks']),('WingMid',15.,['locks']),('WingTip',13.,['locks'])]])
    specs.extend([('Tail.'+str(i).zfill(2),r,['locks','sleeves','skirt']) for i,r in [(2,49.),(3,50.),(4,49.),(5,45.),(6,41.),(7,35.),(8,27.)]])
    # Exclude a bone's own attached seam when evaluating contacts.
    for collider,base,allowed in specs:
        col=index[collider];ids=[i for i,n in enumerate(names) if roles[i] in allowed and not (collider.startswith('Tail.') and n.startswith(('Skirt.06.01','Skirt.05.01')))]
        if not ids:continue
        p0=T[:,ids];A=H[:,None,col];B=T[:,None,col]
        d0=p0-capsule_frame(p0,A,B)
        r0=norm(d0);rad=np.array([(base+{'locks':5.5,'fringe':1.8,'pendants':2.,'tail':30.,'sleeves':6.,'skirt':3.}[roles[i]])*radius for i in ids])
        active=(r0.min(0)<rad+28.)
        if not active.any():continue
        cols=np.asarray(ids)[active]
        r0=r0[:,active];d0=d0[:,active];rad=rad[active]
        # Use the seam clearance of the captured pose. For thin wing spars avoid cross-overs.
        goal=np.minimum(rad[None],np.minimum(r0+(9.0 if not collider.startswith('Tail.') else 8.),np.maximum(.8,r0[:1]-.8)))
        pairs.append((collider,cols,A,B,goal,d0,r0))
    for _ in range(2):
        for collider,ids,A,B,goal,d0,r0 in pairs:
            p=pos[:,ids];q=capsule_frame(p,A,B);d=p-q;length=norm(d)
            n=d/np.maximum(length[...,None],.0001)
            wrong=np.sum(d*d0,-1)<0.
            n0=d0/np.maximum(r0[...,None],.0001)
            n[wrong]=n0[wrong]
            depth=np.maximum(0,goal-np.sum(d*n,-1))
            collisions[collider]+=int(np.count_nonzero(depth>.1)) if _==0 else 0
            pos[:,ids]+=n*np.minimum(depth,7.)[...,None]*.91
    ground=options['ground']
    for j,r in enumerate(roles):
        if r in ('tail','skirt','sleeves'):
            level=ground+{'tail':19.,'skirt':8.,'sleeves':10.}[r]
            pos[:,j,2]=np.maximum(pos[:,j,2],np.minimum(T[:,j,2]+5.,level))
    return pos-T[:,:len(names)],dict(collisions),pairs
def clearance(x,pairs):
    out={}
    for name,cols,a,b,goal,_,_ in pairs:
        p=x[:,cols];gap=norm(p-capsule_frame(p,a,b))-goal
        out[name]=[int(np.sum(gap<-.20)),round(float(np.maximum(-gap,0.).sum()),3)]
    return out
def solve(rig,keys,XH,XT,Q,B,target,limits):
    # Work in global space, restore segment lengths by rotation only. Convert each residual
    # to local pose space about its own rolled axes so parent motion is not added twice.
    n=len(keys);F=len(XH);delta=np.zeros((F,n,3));J=delta.copy()
    parent=[keys.index(rig.data.bones[nm].parent.name) if rig.data.bones[nm].parent and rig.data.bones[nm].parent.name in keys else -1 for nm in keys]
    eye=Quaternion((1,0,0,0))
    for f in range(F):
        offsets=[];tips=[]
        for i,name in enumerate(keys):
            j=parent[i]
            R=offsets[j] if j!=-1 else eye
            begin=tips[j]+R@Vector(XH[f,i]-XT[f,j]) if j!=-1 else Vector(XH[f,i])
            vec=R@Vector(XT[f,i]-XH[f,i])
            aim=Vector(target[f,i])-begin
            corr=vec.rotation_difference(aim)
            if corr.angle>limits[i]:corr=Quaternion(corr.axis,limits[i])
            chain=corr@R
            end=begin+corr@vec
            J[f,i]=end;tips.append(end);offsets.append(chain)
            orient=R@Matrix(B[f,i]).to_quaternion()
            E=Euler(Q[f,i],'XYZ')
            result=(E.to_quaternion()@orient.inverted()@corr@orient).to_euler('XYZ',E)
            delta[f,i]=[result[k]-E[k] for k in range(3)]
    return delta,J
def compact(y,eps):
    # Bounded linear approximation. Preserve extrema and strip endpoints.
    keep={0,len(y)-1};stack=[(0,len(y)-1)]
    while stack:
        a,b=stack.pop()
        if b<=a+1:continue
        k=np.arange(a+1,b)
        error=abs(y[k]-y[a]-(y[b]-y[a])*(k-a)/(b-a))
        pick=int(np.argmax(error))
        if error[pick]>eps:
            m=a+1+pick;keep.add(m);stack.extend([(a,m),(m,b)])
    return sorted(keep)

def put_curve(bag,path,axis,frames,y,edges):
    seq=set()
    for j,k in zip(edges,edges[1:]):
        if k<=j:continue
        seq.update(j+p for p in compact(y[j:k+1],.000091))
    keep=sorted(seq)
    f=bag.fcurves.new(path,index=axis);f.keyframe_points.add(len(keep))
    f.keyframe_points.foreach_set('co',np.asarray([[frames[i],y[i]] for i in keep],dtype='f').ravel())
    for x in f.keyframe_points:x.interpolation='LINEAR'
    f.update()
    return len(keep)
def bake(s,quick=True,save=None):
    r=s.objects[RIG];a=r.animation_data_create();f0=s.frame_current
    if r.data.pose_position!='POSE':raise RuntimeError('Switch the rig to Pose Position first.')
    if a.use_tweak_mode:raise RuntimeError('Exit NLA tweak mode before baking.')
    names=[b.name for b in r.data.bones if category(b.name) and b.use_deform]
    names.sort(key=lambda n:len(r.data.bones[n].parent_recursive))
    if any(r.pose.bones[n].rotation_mode!='XYZ' for n in names):raise RuntimeError('This solver expects the original XYZ angles.')
    roles=[category(n) for n in names]
    fps=s.render.fps/s.render.fps_base
    source=a.action;old=[t for t in a.nla_tracks if t.name.startswith(TRACK)]
    old_state=[(t,t.mute) for t in old]
    if source:
        first,last=[round(x) for x in source.frame_range]
    elif s.use_preview_range:first,last=s.frame_preview_start,s.frame_preview_end
    else:
        first,last=s.frame_start,s.frame_end
        if any(abs(z.frame_end-(last+1))<.05 for trk in a.nla_tracks if not trk.mute and trk not in old for z in trk.strips):last+=1
    if last-first<4:raise RuntimeError('Need at least five animation frames.')
    edges=[first,last]
    if not source:
        for t in a.nla_tracks:
            if t in old or t.mute:continue
            for strip in t.strips:
                for f in (strip.frame_start,strip.frame_end):
                    if first+3<f<last-3:edges.append(round(f))
    edges=sorted(set(edges));frames=np.arange(first,last+1);ends=[i-first for i in edges]
    more=[n for n in r.data.bones.keys() if n not in names];index={n:i for i,n in enumerate(names+more)}
    count=len(names);F=len(frames)
    print('Secondary solver',count,'bones',F,'frames',edges,flush=True)
    opts={'inertia':prop(r,'614 Inertia',1.,0.,2.,'Rebake • 动态惯性强度'),
        'radius':prop(r,'614 Radius',1.,.7,1.25,'Rebake • 碰撞体半径比例'),
        'clear':prop(r,'614 Clearance',1.,0.,1.,'Rebake • 避让强度'),
        'ground':prop(r,'614 Ground',-500.,-3000.,1000.,'Rebake • 地面世界高度 mm')}
    weights={k:prop(r,'614 '+k,1.,0.,1.65,'Rebake • '+k+' 响应强度') for k in PROFILES}
    tstart=time.perf_counter()
    for t in old:t.mute=True
    try:
        H,T,A,R=sample(s,r,names+more,frames,quick)
        if np.max(np.ptp(T,axis=0))<.02:raise RuntimeError('Static animation range.')
        pars=np.array([PROFILES[q] for q in roles],float)
        levels=np.zeros(count)
        for i,n in enumerate(names):
            p=r.data.bones[n].parent
            if p and p.name in names:levels[i]=levels[index[p.name]]+1
        strength=np.array([weights[v] for v in roles])
        ratio=np.minimum(1.,.52+.19*levels)
        ratio[np.array([s=='tips' for s in roles])]=1.
        gain=np.ones(F)
        shape=[F,count,3]
        raw=np.zeros(shape)
        for j,k in zip(ends,ends[1:]):
            if k-j<2:continue
            span=slice(j,k+1);tt=np.arange(k-j+1)
            gain[span]=smooth(np.minimum(tt,(k-j)-tt)/min((k-j)*.26,max(3.,.31*fps)))
            raw[span]=delay(T[span,:count],pars,ratio,fps,opts['inertia'],1.)
        # Adjacent gores share the fabric. Only the added response is filtered.
        temp=raw.copy()
        for col,n in enumerate(names):
            if not n.startswith('Skirt.'):continue
            _,lane,level,side=n.split('.')
            siblings=[index['Skirt.%02d.%s.%s'%(j,level,side)] for j in [int(lane)-1,int(lane)+1] if 1<=j<=6]
            raw[:,col]=.57*temp[:,col]+.43*np.mean(temp[:,siblings],axis=1)
        base=T[:,:count];raw*=strength[None,:,None]
        cleared,coll,pairs=guard(H,T,raw,roles,names,index,opts)
        corrected=raw+opts['clear']*(cleared-raw)*np.minimum(1,strength)[None,:,None]
        corrected=filter_time(corrected,.68*fps/24.)*gain[:,None,None]
        corrected=bound(corrected,pars[:,5]*np.maximum(.25,strength))
        X=base+corrected
        angles,pred=solve(r,names,H,T,A,R,X,np.deg2rad(pars[:,0])*np.minimum(1.4,strength))
        angles[ends]=0.
        assert np.max(abs(angles))<.51 and np.isfinite(angles).all()
        data={}
        for cat in PROFILES:
            mask=np.array(roles)==cat
            if not mask.any():continue
            disp=norm(pred[:,mask]-base[:,mask])
            data[cat]={'chains':int(mask.sum()),'peak_mm':round(float(disp.max()),3),'p90_mm':round(float(np.percentile(disp,90)),3),'peak_frame':int(frames[np.argmax(disp.max(axis=1))]),'peak_deg':round(float(np.rad2deg(np.abs(angles[:,mask]).max())),3)}
        info=dict(fps=fps,bones=count,ranges=edges,groups=data,parameters=opts,contacts=coll,source=clearance(base,pairs),inertia_only=clearance(base+raw*gain[:,None,None],pairs),estimated_result=clearance(pred,pairs))
        print('Motion',data,flush=True)
        if save:
            np.savez_compressed(str(save)+'.npz',names=names,frames=frames,base=base,predicted=pred,raw=raw,angles=angles,heads=H,tails=T,all_names=names+more)
        # A non-destructive single layer of XYZ offsets on top of the existing six strips.
        action=bpy.data.actions.new(PREFIX+'Contact and drift')
        slot=action.slots.new('OBJECT',r.name)
        strip=action.layers.new('Spring response').strips.new(type='KEYFRAME')
        bag=strip.channelbags.new(slot)
        total=0
        for i,n in enumerate(names):
            for axis in range(3):
                y=angles[:,i,axis]
                if np.max(abs(y))<.000088:continue
                total+=put_curve(bag,'pose.bones["'+n+'"].rotation_euler',axis,frames,y,ends)
        if not total:raise ValueError('No moving secondary channels in this range.')
        action.use_frame_range=True;action.frame_start=first;action.frame_end=last
        action['614 response']=json.dumps(info,ensure_ascii=False)
        if source:
            # Preserve and push down a user's active action before adding the offsets.
            ss=a.action_slot;a.action=None
            track=a.nla_tracks.new(prev=a.nla_tracks[-1]) if a.nla_tracks else a.nla_tracks.new()
            track.name='Source | '+source.name
            bs=track.strips.new(source.name,first,source)
            if ss:bs.action_slot=ss
            bs.blend_type='REPLACE';bs.extrapolation='HOLD'
        layer=a.nla_tracks.new(prev=a.nla_tracks[-1]) if a.nla_tracks else a.nla_tracks.new()
        layer.name=TRACK
        st=layer.strips.new('614 response',first,action);st.action_slot=slot
        st.blend_type='ADD';st.extrapolation='NOTHING';st.blend_in=0;st.blend_out=0
        st.influence=1.;st.use_auto_blend=False
        info['keys']=total;info['fcurves']=len(bag.fcurves)
        info['elapsed']=round(time.perf_counter()-tstart,2)
        if save:
            with open(str(save)+'.json','w',encoding='utf8') as f:json.dump(info,f,ensure_ascii=False,indent=2)
        print('NLA',layer.name,st.frame_start,st.frame_end,'keys',total,flush=True)
        return info
    except Exception:
        for t,m in old_state:t.mute=m
        raise
    finally:s.frame_set(f0)
if __name__=='__main__':bake(bpy.context.scene,quick=False)
