from pathlib import Path
import numpy as np
from collections import Counter
import sys,json
base=Path(sys.argv[1])
def cover(t,n):
    cnt=np.zeros((n,n),dtype=np.uint16)
    for a,b,c in t*n-.5:
        low=np.ceil(np.minimum(a,np.minimum(b,c))).astype(int).clip(0,n)
        high=np.floor(np.maximum(a,np.maximum(b,c))+1).astype(int).clip(0,n)
        if not(low<high).all():continue
        y=np.arange(low[1],high[1])[:,None]-a[1]
        x=np.arange(low[0],high[0])[None,:]-a[0]
        u=b-a;v=c-a
        det=u[0]*v[1]-u[1]*v[0]
        if abs(det)<1e-8:continue
        s=(x*v[1]-y*v[0])/det;l=(y*u[0]-x*u[1])/det
        cnt[low[1]:high[1],low[0]:high[0]]+=((s>0.0000001)&(l>0.0000001)&((s+l)<0.9999999))
    return cnt
from layout615 import SIZES
for group,n in SIZES.items():
    print(group,flush=True)
    pack=np.load(base/('pack'+group+'.npz'))
    data=np.load(base/'bind.npz')
    t=np.concatenate([v for v in pack.values()]).astype('f8')
    cnt=cover(t,n)
    pts=(cnt>0).sum()
    a=t[:,1,:]-t[:,0,:];b=t[:,2,:]-t[:,0,:]
    size=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5*n*n
    print('UV complete, range',np.round([np.min(t),np.max(t)],5),'masked pixels',pts,'duplicate interior pixels',int((cnt>1).sum()),'zero area',int((size<.0000005).sum()),'of',len(size),'triangles')
    print('Pixel areas',np.percentile(size,[0,.1,5,50,95,99,100]))
    np.save(base/('mask'+group+'.npy'),cnt>0,allow_pickle=False)
    stats=json.loads((base/('pack'+group+'.json')).read_text('utf8'))
    stats.update(active_texels=int(pts),interior_overlap_pixels=int((cnt>1).sum()),tri_count=len(t),zero_uv_count=int((size<.0000005).sum()))
    (base/('pack'+group+'.json')).write_text(json.dumps(stats,indent=2),'utf8')
