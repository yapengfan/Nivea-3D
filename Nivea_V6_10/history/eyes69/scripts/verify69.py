"""Run against the saved V6.9 file. The scene is never saved by this check."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build69 import *
import inventory

coverage={o:alphas(o)>.001 for o in lids}
def posed(f):
    s.frame_set(f);bpy.context.view_layer.update()
    head=rig.evaluated_get(dg).pose.bones['Head']
    T=np.linalg.inv(np.array(rig.matrix_world@head.matrix@head.bone.matrix_local.inverted()@rig.matrix_world.inverted()))
    def local(o):
        return co(o)@T[:3,:3].T+T[:3,3]*1000
    m=h.evaluated_get(dg).data
    points=local(h)
    tri=[tuple(q.vertices) for q in m.loop_triangles if q.material_index==0]
    tree=BVHTree.FromPolygons(points,tri,all_triangles=True)
    values={}
    for o in lids:
        pp=local(o)
        active=coverage[o]
        p=pp[active]
        v=p[:,0]-sample(tree,p)
        assert np.all(np.isfinite(v)) and v.min()>.004 and v.max()<.45,(f,o.name,stats(v))
        values[o.name]=stats(v).tolist()
    return values

def validate_surface(surgery):
    patch=surgery['skin']
    patchset=set(patch['patch_faces'])
    seam=set(patch['boundary_indices'])
    bm=bmesh.new()
    bm.from_mesh(h.data)
    for e in bm.edges:
        if any(f.index in patchset for f in e.link_faces):
            assert e.is_manifold and e.is_contiguous and e.smooth,([x.index for x in e.verts],e.index)
    bm.free()
    tri=np.array([t.vertices[:] for t in h.data.loop_triangles if t.polygon_index in patchset])
    main=np.array([t.loops[:] for t in h.data.loop_triangles if t.polygon_index in patchset])
    uv=attrdata(h.data.attributes[h.data.uv_layers[0].name])[main]
    a,b,c=uv.transpose(1,0,2);u=b-a;v=c-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    assert np.all(det>1.e-11),[det.min(),det.max()]
    assert len(tri)==716 and len(seam)==60
    pts=restcoords()
    records=[]
    for L,R in [(0.,0.),(1.,1.),(.5,.5),(1.,0.),(0.,1.)]:
        xyz=pts.copy()
        for amt,side in [(L,'L'),(R,'R')]:
            xyz+=amt*(getco(keys[KEY_NAME+side])-getco(keys[0]))*1000
        a,b,c=xyz[tri].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        assert (n[:,0]>0).all(),n[:,0].min()
        angle=n[:,0]/np.linalg.norm(n,axis=1)
        records.append(dict(L=L,R=R,min_x_normal=float(angle.min()),min_area_mm2=float(.5*np.linalg.norm(n,axis=1).min())))
    return dict(triangles=len(tri),boundary=len(seam),oriented=True,uv_min_area=float(det.min()*.5),checks=records)
ref=json.loads((base/'checks'/'baseline68.json').read_text(encoding='utf-8'))
surgery=json.loads((base/'checks'/'surgery.json').read_text(encoding='utf-8'))
assert s['Nivea Version']=='6.9' and '00 · Nivea V6.9' in bpy.data.texts
assert sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==surgery['sha256']
assets.verify(base)
changed=compare(ref)
assert surgery['changed']==changed
patch=validate_surface(surgery)
st=section_stats()
for side in st:
    assert st[side]['max_deviation_from_chord_mm']<.03 and .06<st[side]['aperture_depth_percentiles_mm'][2]<.075
rows=inventory.inventory()
visible=[r for r in rows if r['kind']=='MESH' and r['view']]
totals=inventory.counts(visible)
print('COUNT',totals)
assert len(visible)==95 and totals['tris']==170441
depth=inspect_contacts()
for name,values in depth.items():
    assert np.min(np.array(values)[:,0])>.005 and np.max(np.array(values)[:,4])<.4,name
write('contact.json',dict(columns=['min','p10','p50','p90','max'],unit='mm',weights=np.linspace(0.,1.,9).tolist(),depth=depth))
frames={}
for f in [1,40,41,42,43,44,45,57,166,267,365,465,568,616]:
    d=posed(f)
    v=[round(float(keys[KEY_NAME+side].value),4) for side in 'LR']
    frames[f]=dict(closed=v,measured_mm=d)
    print('Pose',f,v,round(min(val[0] for val in d.values()),4),round(max(val[-1] for val in d.values()),4))
s.frame_set(1)
data=dict(version=s['Nivea Version'],sha256=surgery['sha256'],maps=len(ref['check']['maps']),bones=len(rig.data.bones),actions=len(bpy.data.actions),strips=ref['check']['strips'],frame_count=s.frame_end,visible_count=len(visible),visible_geometry=totals,changed=changed,unchanged_meshes=len(ref['check']['meshes'])-len(changed),rig_and_actions_equal=True,eye_registration_equal=True,patch=patch,sections=st,frames=frames)
write('checked.json',data)
print('PASS V6.9',data['sha256'],len(frames),'evaluated frame samples',len(depth),'layers')
