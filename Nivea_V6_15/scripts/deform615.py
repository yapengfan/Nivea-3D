"""Reduce bind-space residuals to skin correction shapes for glTF. No change to native actions."""
from pathlib import Path
import sys,numpy as np,json
from layout615 import *
from outline611 import A,B,I,C,Z,frame,smooth
U=Path(sys.argv[1]);p=json.loads((U/'binding.json').read_text('utf8'))
w=np.load(U/'weights.npz')
a=np.load(U/'bind.npz');rec=np.load(U/'evaluated.npz');an=np.load(U/'transforms.npz')
M=an['matrix'].astype('f8')@np.linalg.inv(a['bind'])
T=len(M);morph={};info={}
def unskin(k):
    dst=rec['q'+k];q=a['q'+k];J=w['j'+k];W=w['w'+k]
    v=np.zeros_like(dst)
    for r in range(0,len(q),256):
        block=slice(r,r+256)
        part=sum(M[:,ii,:3]*ww[None,:,None,None] for ii,ww in zip(J[block].T,W[block].T))
        pt=dst[:,block]-part[...,3]
        mat=part[...,:3]
        v[:,block]=np.linalg.solve(mat,pt[...,None])[...,0]
    return v
def eye_surface(k,tgt):
    # Keep the UV field in head-space. Eyelids move over a full sized iris.
    # A row above/below the open eye supplies the colour when gaze travels vertically.
    side=0 if k=='90' else 1;sg=1-2*side
    t=an['eyes'][:,side,0,None,None];gx=an['eyes'][:,side,1,None,None];gy=an['eyes'][:,side,2,None,None]
    chart=tgt.reshape(T,30,105,3)*1000
    u=np.linspace(A,B,105)[None,None,:]
    r=(u-A)/(B-A)
    u1=u+sg*3.12*gx*np.minimum(np.minimum(r/.18,(1-r)/.19),1.)
    g=(u1-A)*104/(B-A);col=np.clip(np.floor(g).astype(int),0,103)
    d=g-col
    # At every frame use the actual evaluated open/closed coordinates to find the surface.
    n=np.arange(T)[:,None,None]
    lo=(1-d)*chart[n,0,col,2]+d*chart[n,0,col+1,2]-Z
    hi=(1-d)*chart[n,-1,col,2]+d*chart[n,-1,col+1,2]-Z
    z=np.linspace(-8.57,6.83,30)[None,:,None]
    z1=z+gy*2.08
    v=(z1-lo)/np.maximum(hi-lo,.0001)
    # Small monotonic padding at the rim keeps the outgoing rows well-defined.
    row=29*(.998*np.clip(v,0,1)+.002*np.linspace(0,1,30)[None,:,None])
    row[:,0]=0;row[:,-1]=29
    j=np.clip(np.floor(row).astype(int),0,28);sy=row-j
    def interp(r):
        return (1-d[...,None])*chart[n,r,col]+d[...,None]*chart[n,r,col+1]
    tar=(1-sy[...,None])*interp(j)+sy[...,None]*interp(j+1)
    # Last hundredths of a blink are hidden directly behind the two liner strips.
    tar[...,0]-=smooth(.94,1.,t)*.031
    uv=np.stack(np.broadcast_arrays((40+sg*(20+u-I))/80.,.5+z/32.),-1)
    morph['uv'+k]=uv.reshape(-1,2).astype('f')
    return tar.reshape(T,-1,3).astype('f')*.001
def pca(k,delta,cap,limit,peak):
    # Relative targets. Set small coefficients to zero for compact glTF sparse accessors.
    v=delta.reshape(T,-1).astype('f8')
    norms=np.linalg.norm(delta,axis=2)
    mx=norms.max()
    if mx<limit:return [],[],mx,mx
    vals,vec=np.linalg.eigh(v@v.T)
    w=vec[:,::-1][:,:cap];b=w.T@v
    residual=v.copy()
    used=0
    for j in range(len(b)):
        residual-=w[:,j,None]*b[j]
        used+=1
        if used%2==0 or used in (1,cap):
            err=(residual.reshape(T,-1,3)**2).sum(2).max()
            if err<limit**2:break
            if err<peak**2 and (residual**2).mean()<.000007:break
    b=b[:used];w=w[:,:used]
    factor=np.maximum(np.max(abs(w),axis=0),1.e-10)
    b=(b*factor[:,None]).reshape(used,-1,3);w=w/factor
    b[np.linalg.norm(b,axis=2)<min(limit/20,.0012)]=0
    er=((v-w@b.reshape(used,-1)).reshape(T,-1,3)**2).sum(2)
    return b,w,mx,np.sqrt(er.max())
for k,ob in p['objects'].items():
    i=int(k);src=a['q'+k].astype('f8');t=unskin(k)
    if i in [90,94]:
        t=eye_surface(k,t)
        src=t[0].copy();morph['q'+k]=src
    val=(t-src)*1000
    if i>=90 and i not in (90,94):
        # Two inherited upper and lower eyelash poses are sufficient.
        j=0 if i<94 else 1
        c=an['eyes'][:,j,0]
        coeff=np.stack([np.minimum(2*c,2.-2*c),np.maximum(0,2*c-1)],1)
        target=np.array([a['pos'+k+'_'+str(n)]-src for n in (1,2)])*1000
        before=np.linalg.norm(val,axis=2).max()
        after=np.linalg.norm(val-(coeff@target.reshape(2,-1)).reshape(T,-1,3),axis=2).max()
    else:
        if i in (90,94):settings=(24,.016,.023)
        elif i>=88:settings=(16,.013,.025)
        elif i==19:settings=(38,.13,.17)
        elif i in (18,0,3,11,12):settings=(30,.125,.18)
        else:settings=(16,.12,.21)
        target,coeff,before,after=pca(k,val,*settings)
    info[k]={'count':len(target),'peak_before_mm':round(float(before),5),'peak_after_mm':round(float(after),5)}
    if len(target):
        morph['d'+k]=(target/1000.).astype('f')
        morph['c'+k]=coeff.astype('f')
        print(k,ob['name'],len(target),round(float(before),3),round(float(after),3),flush=True)
np.savez_compressed(U/'correctives.npz',**morph)
(U/'correctives.json').write_text(json.dumps(info,indent=1),'utf8')
print('shapes',sum(e['count'] for e in info.values()),'worst',max(e['peak_after_mm'] for e in info.values()))
