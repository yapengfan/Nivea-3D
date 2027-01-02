import numpy as np,sys,json
from pathlib import Path
from collections import Counter
work=Path(sys.argv[1])
sys.path.insert(0,str(work/'uvlib'))
import shapely as sh
a=np.load(work/'bind.npz')
for group in sys.argv[2:] or ['Satin','Jewel','Pearl','Dragon']:
    print(group,flush=True)
    pack=np.load(work/('pack'+group+'.npz'))
    ids=[int(k[2:]) for k in pack.files]
    if 'microcharts' in json.loads((work/('pack'+group+'.json')).read_text('utf8')):continue
    a=np.load(work/'bind.npz')
    q=np.concatenate([a[f'q{i}'][a[f'f{i}']] for i in ids]).astype('f8')
    obj=np.concatenate([np.full(len(a[f'f{i}']),i) for i in ids])
    mt=np.concatenate([a[f'm{i}'] for i in ids])
    areas=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5
    uv=np.concatenate([v for v in pack.values()]).astype('f8')*4096.
    def measure(uv):
        polys=sh.polygons(uv)
        areas2=sh.area(polys)
        ix,iy=sh.STRtree(polys).query(polys,predicate='intersects')
        mask=(ix<iy)&(areas2[ix]>1e-6)&(areas2[iy]>1e-6)
        ix=ix[mask];iy=iy[mask]
        intr=sh.area(sh.intersection(polys[ix],polys[iy]))
        mask=intr>.00001
        ix=ix[mask];iy=iy[mask]
        return areas2,ix,iy,intr[mask]
    a2,ix,iy,intr=measure(uv)
    # Isolate folds where a 3D near-degeneracy caused a partly inverted projected chart.
    def pick(uv,a2,ix,iy):
        # Separate small slivers and areas thinner than a texel, which tend to go missing on downsampling.
        edges=np.linalg.norm(uv-np.roll(uv,1,axis=1),axis=-1).max(1)
        alt=2*a2/(edges+1e-10)
        chosen=set(np.flatnonzero((alt<.20)|(a2<.35)).tolist())
        for x,y in zip(ix,iy):
            if x not in chosen and y not in chosen:chosen.add(int(x if a2[x]<a2[y] else y))
        return chosen
    chosen=pick(uv,a2,ix,iy)
    rect=[]
    for ti in chosen:
        a,b,c=q[ti]
        ds=np.linalg.norm(q[ti]-np.roll(q[ti],-1,axis=0),axis=1)
        p=int(np.argmax(ds))
        a,b,c=np.roll(q[ti],-p,axis=0)
        ds[p]=max(ds[p],1e-9)
        e=(b-a)/ds[p]
        width=np.clip(np.linalg.norm(uv[ti]-np.roll(uv[ti],1,axis=0),axis=1).max(),6.,200.)
        height=np.clip(areas[ti]*2/ds[p]**2*width,3.25,140.)
        tri=np.roll(np.array([[0,0],[width,0],[width*np.dot(e,c-a)/ds[p],height]]),p,axis=0)
        rect.append((int(np.ceil(height)),int(np.ceil(width)),ti,tri))
    x=16;y=16;h=0;new={}
    for hh,ww,ti,tri in sorted(rect,reverse=True):
        if x+ww>4080:
            x=16;y+=h+15;h=0
        new[ti]=tri+np.array([x,y])
        x+=ww+15;h=max(h,hh)
    reserve=(y+h+15) if rect else 0
    assert reserve<820,reserve
    if reserve:
        uv[:, :, 1]=uv[:, :, 1]*(1-reserve/4096.)+reserve
        for i,t in new.items():uv[i]=t
    print('Separated',len(chosen),'reserve',reserve,'px. Original',len(ix),'crossings')
    ret={k:np.asarray(uv[obj==i]/4096.,dtype='f') for i,k in zip(ids,pack.files)}
    a22,ix2,iy2,intr2=measure(np.concatenate(list(ret.values())).astype('f8')*4096.)
    print('final geometric overlap count',len(ix2),'area',float(intr2.sum()),'zero areas',(a22<1e-6).sum())
    assert len(ix2)==0 and np.min(a22)>0
    np.savez_compressed(work/('pack'+group+'.npz'),**ret)
    r=json.loads((work/('pack'+group+'.json')).read_text('utf8'))
    r.update(microcharts=len(chosen),strip_pixels=reserve,geometric_overlap=int(len(ix2)),min_area_px=float(a22.min()))
    (work/('pack'+group+'.json')).write_text(json.dumps(r,indent=2),'utf8')
