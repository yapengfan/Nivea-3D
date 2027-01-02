"""Unique UV0 layouts in world scale for the four portable texture sets. Requires xatlas."""
from layout615 import *
from pathlib import Path
import sys,json,numpy as np,xatlas
work=Path(sys.argv[1]);a=np.load(work/'bind.npz')
for group in sys.argv[2:] or SIZES:
    if (work/('pack'+group+'.npz')).exists():continue
    atlas=xatlas.Atlas();uv={};plan=[]
    for i in ATLAS[group]:
        if 'q'+str(i) not in a:continue
        q=a[f'q{i}'];f=a[f'f{i}'];m=a[f'm{i}']
        uv[f'uv{i}']=np.full((*f.shape,2),np.nan,dtype='f')
        def add(ix,d):
            ids,inv=np.unique(f[ix].ravel(),return_inverse=True)
            tri=np.ascontiguousarray(inv.reshape(-1,3),np.uint32)
            atlas.add_mesh(np.ascontiguousarray(q[ids]*(1000*d),dtype='f'),tri)
            plan.append((i,ix,d,tri))
        if i==0:
            region=np.where(m==5,0,np.where(m==6,1,np.where(np.isin(m,[8,9,0,13,11]),2,3)))
            for k,d in enumerate([.94,1.08,2.28,1.76]):add(region==k,d)
        elif i==19:
            add(m==0,5.8);add(m==4,1);add(m==5,1.8)
        else:
            size=1.
            if group=='Satin':size=[1,2.5,2.5,1.8,1.8,1.08,2.2,2.2,1.8,1.8,2.12,2.,2.,2.][ATLAS[group].index(i)]
            if group=='Pearl':size=1.72 if i in (69,70,71,76,77,84,85,86,87) else 1.18
            if group=='Dragon':size=1.67 if i in (17,20) else (1.15 if i in (43,45) else 1.)
            if group=='Jewel':size=2.6 if i in (35,37,39,40,42,52,53,54,55,56,57,58,59,60,61,62,63) else (.65 if i in (10,11,12,50,51) else 1.)
            add(np.ones(len(f),bool),size)
    co=xatlas.ChartOptions();co.max_iterations=3
    po=xatlas.PackOptions();po.resolution=SIZES[group];po.padding={'Satin':14,'Pearl':10,'Dragon':16,'Jewel':9}[group]
    po.bilinear=True;po.create_image=False;po.rotate_charts=True;po.blockAlign=True
    print('Packing',group,len(plan),flush=True)
    atlas.generate(chart_options=co,pack_options=po)
    if atlas.atlas_count!=1:raise Exception('Multiple tiles')
    for j,(i,ix,d,tri) in enumerate(plan):
        mapping,indices,t=atlas[j];indices=indices.reshape(-1,3)
        assert np.array_equal(mapping[indices],tri)
        uv[f'uv{i}'][ix]=t[indices]
    area=0.
    for t in uv.values():
        assert np.isfinite(t).all() and t.min()>=0. and t.max()<=1.
        t*=1.-34./SIZES[group];t+=17./SIZES[group]
        r=t[:,1:,:]-t[:,[0],:]
        area+=np.abs(r[:,0,0]*r[:,1,1]-r[:,0,1]*r[:,1,0]).sum()*.5
    stats=dict(size=SIZES[group],width=atlas.width,height=atlas.height,charts=atlas.chart_count,fill=round(float(area),5),padding=po.padding)
    print(group,stats,flush=True)
    np.savez_compressed(work/('pack'+group+'.npz'),**uv)
    (work/('pack'+group+'.json')).write_text(json.dumps(stats,indent=2),'utf8')
