"""Retime editable copies of Nivea's six NLA actions. Leave the rest pose and source actions intact."""
import bpy,numpy as np,math
from math import pi, sin, exp
RIG='Dragon Girl | Rig'
def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def pulse(u,c,w):
    return np.exp(-.5*((u-c)/w)**2)
def layer(n,k):
    # lag in frames, softening radius in frames, overshoot strength
    intensity=[.73,.94,.79,1.,.82,1.][k]
    side=(1 if n.endswith('.L') else -1)
    if n in ['Pelvis','Thigh.L','Thigh.R','Shin.L','Shin.R','Foot.L','Foot.R','Toe.L','Toe.R','Root']:return None
    if n in ['Head','Neck']:return (0.,.72,0.)
    if n in ['Spine','Chest']:
        return ((-.72 if n=='Spine' else -.19)*intensity,.98,0.)
    if n.startswith(('Shoulder','UpperArm','Forearm','Hand')):
        if (k==2 and side<0) or (k==4 and side>0):return (0.,.39,0.)
        lag={'Shoulder':-.84,'UpperArm':-.10,'Forearm':.55,'Hand':1.35}[n.split('.')[0]]
        if k in [3,5]:lag-=side*.66
        return (lag*intensity,1.15,.035 if n.startswith('Hand') else 0.)
    if n.startswith(('Index','Ring','Thumb','Middle','Pinky')):
        order={'Thumb':0,'Index':1,'Middle':2,'Ring':3,'Pinky':4}[n.split('.')[0]]
        return ((.55+order*.21+.24*int(n.split('.')[1]))*intensity,1.15,.055)
    if n.startswith('Wing'):
        return ({'WingRoot':.56,'WingMid':1.74,'WingTip':3.17}[n.split('.')[0]]*intensity,1.22,.075)
    if n.startswith('Tail'):
        f=int(n.split('.')[1])/12.
        return (2.56*f**1.6*intensity,1.55,.078*f)
    if n.startswith(('Hair','Bangs')):
        f=int(n.split('.')[1])/5.
        return ((.14+.67*f**2)*intensity,1.06,.035*f)
    if n.startswith('Sleeve.'):
        f=int(n.split('.')[1])/4.
        if k==2 and side<0:return (0.,.38,0.)
        return ((.24+1.31*f*f)*intensity,1.26,.04*f)
    if n.startswith('Skirt.'):
        f=int(n.split('.')[2])/4.
        return (.48*f*f*intensity,1.35,.02)
    if 'Drop' in n:
        return ((.84 if 'Waist' in n else 1.6)*intensity,1.45,.061)
    return None

def retime(fc,k,duration,name):
    cfg=layer(name,k)
    if cfg is None or not fc.data_path.endswith('rotation_euler'):return False
    keys=fc.keyframe_points
    a=np.empty((len(keys),2),'f');keys.foreach_get('co',a.ravel())
    if len(a)<5 or np.ptp(a[:,1])<1.e-6:return False
    t=a[:,0].astype(float); end=duration+1
    assert t[0]>=1. and t[-1]<=end and np.all(np.diff(t)>0),(name,t[0],t[-1],end)
    u=(t-1.)/duration
    delay,radius,echo=cfg
    # Ease timing offsets to zero at each clip boundary. Keep close-clearance
    # poses aligned with the garment's existing corrective shape keys.
    envelope=ease((t-t[0])/13.)*ease((t[-1]-t)/13.)
    if k==3 and name.startswith(('Wing','Hair','Tail')):
        envelope*=1.-.995*pulse(u,.51,.091)
    if k==4 and name.startswith(('Wing','Hair')):
        envelope*=1.-.57*pulse(u,.36,.11)
    if k==5 and name.startswith(('Shoulder','UpperArm','Forearm','Hand','Sleeve','Wrist')):
        delay=delay+.65*np.sin(2.*pi*u+(.5 if name.endswith('.L') else -.5))
    at=t-delay*envelope
    # Evaluate the artist's Bezier paths before changing any handles.
    def sample(ts):
        return np.array([fc.evaluate(float(x)) for x in ts])
    y0=sample(at)
    out=(sample(at-1.5*radius)+sample(at+1.5*radius)+2.5*y0)/4.5
    if echo:out+=echo*envelope*(y0-sample(at-5))
    if name.startswith('Wing') and fc.array_index==0:
        amp={'WingRoot':.008,'WingMid':.012,'WingTip':.022}[name.split('.')[0]]
        peak=[.47,.58,.56,.49,.60,.43][k]
        out+=amp*np.sign(np.mean(a[:,1]))*envelope*(pulse(u,peak+float(delay)/duration,.107)-.48*pulse(u,peak+.207,.09))
    out[0]=float(a[0,1]);out[-1]=float(a[-1,1])
    # Cubic interpolation with a shared tangent at each key. Resolve
    # second derivatives together, with zero speed at the musical rests.
    h=np.diff(t);n=len(t)
    A=np.eye(n);b=np.zeros(n);ii=np.arange(1,n-1)
    A[ii,ii-1]=h[1:];A[ii,ii]=2*(h[1:]+h[:-1]);A[ii,ii+1]=h[:-1]
    v=np.diff(out)/h
    b[ii]=3*(v[:-1]*h[1:]+v[1:]*h[:-1])
    m=np.linalg.solve(A,b)
    for p in keys:
        p.interpolation='BEZIER'
        p.handle_left_type=p.handle_right_type='FREE'
    for field,d in [('co',np.zeros(n)),('handle_left',-np.r_[h[0],h]/3),('handle_right',np.r_[h,h[-1]]/3)]:
        keys.foreach_set(field,np.stack([t+d,out+m*d],axis=1).astype('f').ravel())
    fc.update()
    return True

def apply():
    s=bpy.context.scene;s.frame_set(1)
    r=s.objects[RIG]; tr=r.animation_data.nla_tracks[0]
    assert len(tr.strips)==6
    for k,st in enumerate(tr.strips):
        old=st.action;old.use_fake_user=True
        action=old.copy();action.name='600 | '+old.name
        slot=action.slots[0]
        st.action=action;st.action_slot=slot
        st.name=action.name
        bag=action.layers[0].strips[0].channelbags[0]
        duration=int(st.frame_end-st.frame_start)
        count=sum(retime(f,k,duration,f.data_path.split('"')[1]) for f in bag.fcurves if f.data_path.startswith('pose.bones['))
        print(action.name,count,'timed curves',st.frame_start,st.frame_end,flush=True)
        action.update_tag()
    tr.name='600 | Six gestures'
    r.update_tag();s.frame_set(2);s.frame_set(1)
if __name__=='__main__':apply()
