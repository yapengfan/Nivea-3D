"""Pack 14 disjoint sets into TEXCOORD_0. Standalone Python with numpy and xatlas 0.0.11."""
import numpy as np, sys, json
from pathlib import Path
work=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(work/'uvlib'))
import xatlas as xa
a=np.load(work/'bind.npz')
arrays={}
plan=[]
atlas=xa.Atlas()
def add(i,idx,density):
    q=a[f'q{i}'];tri=a[f'f{i}'][idx]
    vi,fi=np.unique(tri.ravel(),return_inverse=True)
    mesh=np.array(q[vi]*(1000.*density),dtype='f',order='C')
    faces=np.array(fi.reshape(-1,3),dtype=np.uint32,order='C')
    atlas.add_mesh(mesh,faces)
    plan.append((i,idx,vi,faces,density))
for i in range(14):
    f=a[f'f{i}'];mt=a[f'm{i}']
    arrays[f'uv{i}']=np.full((len(f),3,2),np.nan,dtype='f')
    if i==0:
        # Allocate the largest texel density to the neckline and bodice.
        groups=np.where(mt==5,0,np.where(mt==6,1,np.where(np.isin(mt,[8,9,0,13,11]),2,3)))
        for k,density in enumerate([.94,1.08,2.28,1.76]):add(i,groups==k,density)
    else:add(i,np.ones(len(f),dtype=bool),[1,2.5,2.5,1.8,1.8,1.08,2.2,2.2,1.8,1.8,2.12,2.,2.,2.][i])
co=xa.ChartOptions()
co.max_iterations=3
po=xa.PackOptions()
po.resolution=4096;po.padding=14;po.bilinear=True;po.create_image=False;po.rotate_charts=True;po.blockAlign=True
atlas.generate(chart_options=co,pack_options=po)
print('Atlas',atlas.width,atlas.height,atlas.atlas_count,atlas.chart_count,atlas.utilization)
assert atlas.atlas_count==1
for j,(i,idx,vi,faces,density) in enumerate(plan):
    mapping,tri,t=atlas[j];tri=tri.reshape(-1,3)
    assert np.array_equal(mapping[tri],faces)
    arrays[f'uv{i}'][idx]=t[tri]
    print(j,'mesh',i,'faces',len(faces),'density',density,'charts',atlas.get_mesh_chart_count(j))
# Leave a full guard band even when the sampler repeats UV into the next tile.
for k,uv in arrays.items():
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    uv[:]=uv*(1-34/4096.)+17/4096.
np.savez_compressed(work/'pack.npz',**arrays)
stats=dict(atlas_input_size=[atlas.width,atlas.height],n_charts=atlas.chart_count,padding=po.padding,objects=14,resolution=4096)
(work/'packstats.json').write_text(json.dumps(stats,indent=2),'utf8')
