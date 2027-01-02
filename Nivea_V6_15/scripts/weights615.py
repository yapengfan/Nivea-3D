"""Reduce skin influences for portable four-joint runtimes, minimizing trajectory error over six motions."""
from pathlib import Path
import sys,json,numpy as np
from itertools import combinations
from layout615 import *
U=Path(sys.argv[1])
p=json.loads((U/'binding.json').read_text('utf8'))
a=np.load(U/'bind.npz');rec=np.load(U/'evaluated.npz');an=np.load(U/'transforms.npz')
motion=an['matrix'].astype('f8')@np.linalg.inv(a['bind'])
take=np.unique(np.r_[np.arange(0,len(motion),11),[41,148,181,265,329,453,565]])
m=motion[take]
def solve4(q,source,j0,w0):
    # Approximate the full skin, not surface-constraint residuals.
    J=j0.copy();W=w0.copy()
    for n in range(5,int((source>1e-6).sum(1).max())+1):
        ids=np.where((source>1.e-6).sum(1)==n)[0]
        if not len(ids):continue
        cv=np.array(list(combinations(range(n),4)))
        for start in range(0,len(ids),250):
            ii=ids[start:start+250]
            jt=np.argsort(-source[ii],kind='stable')[:,:n]
            wt=np.take_along_axis(source[ii],jt,axis=1)
            pt=np.c_[q[ii],np.ones(len(ii))]
            part=m[:,jt,:3]
            near=(part@pt[None,:,None,:,None])[...,0]*1000.
            pos=near.transpose(1,2,0,3).reshape(len(ii),n,-1)
            residual=pos-(wt[:,None,:]@pos)
            G=(residual@residual.transpose(0,2,1))/pos.shape[-1]+(np.eye(n)*.026**2)
            A=G[:,cv[:,:,None],cv[:,None,:]]
            b=np.ones(A.shape[:-1]+(1,))
            fw=np.linalg.solve(A,b)[...,0]
            fw=np.maximum(fw,0.);fw/=fw.sum(2,keepdims=True)
            cost=(fw[...,None,:]@A@fw[...,None])[...,0,0]
            best=cost.argmin(1)
            J[ii]=np.take_along_axis(jt,cv[best],axis=1)
            W[ii]=fw[np.arange(len(ii)),best]
    J[W==0]=0
    return J,W
def apply4(q,J,W):
    qp=np.c_[q,np.ones(len(q))];ret=np.zeros((len(m),len(q),3))
    for j in range(4):
        ret+=((m[:,J[:,j],:3,:]@qp[None,:,:,None])[...,0])*W[None,:,j,None]
    return ret
allw={};metrics={}
for k,o in p['objects'].items():
    i=int(k)
    q=a['q'+k];J=a['j'+k];W=a['w'+k]
    tgt=rec['q'+k][take].astype('f8')
    def error(X):return np.linalg.norm(X-tgt,axis=-1)*1000
    before=error(apply4(q,J,W))
    if 'all'+k in a:
        j,w=solve4(q,a['all'+k].astype('f8'),J,W)
        aft=error(apply4(q,j,w))
        keep=((aft**2).mean(0)<(before**2).mean(0))&(aft.max(0)<=before.max(0)+.05)
        J[keep]=j[keep];W[keep]=w[keep]
    val=error(apply4(q,J,W))
    assert (np.abs(W.sum(1)-1)<2e-6).all() and W.min()>=0
    allw['j'+k]=J;allw['w'+k]=W
    metrics[k]=[round(float(r),5) for r in [before.max(),np.mean(val),np.quantile(val,.99),val.max()]]
    if val.max()>.10:print(k,o['name'],metrics[k],flush=True)
np.savez_compressed(U/'weights.npz',**allw)
(U/'influences.json').write_text(json.dumps(metrics,indent=1),'utf8')
