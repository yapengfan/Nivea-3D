from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from build610 import *
import inventory, bmesh
assert s['Nivea Version']=='6.10'
assets.verify(base)
before=json.loads((base/'checks'/'baseline69.json').read_text('utf8'))
now=compare(before)
assert len(m.vertices)==7022 and len(m.polygons)==7992 and m.uv_layers.active.name==m.uv_layers[0].name
assert len(now['maps'])==52 and len(m.uv_layers)==6 and m.uv_layers[0].active_render
assert all(bpy.data.images[n].packed_file for n in FILES)
bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table()
f=bm.faces[7991];assert all(e.is_manifold and e.is_contiguous for e in f.edges) and f.normal.x<-.94
area=f.calc_area()*1e6;bm.free()
vis=[v for v in inventory.inventory() if v['kind']=='MESH' and v['view']]
counts=inventory.counts(vis)
print('CURRENT',counts)
assert counts['tris']==170443 and len(vis)==95
weights=attr(m.attributes[MASK].data)
assert np.isfinite(weights).all() and weights.max()==1.
rec={}
for frame in [1,41,42,57,166,267,365,465,568,616]:
    s.frame_set(frame)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    assert UV in e.uv_layers and MASK in e.attributes
    assert np.isfinite(attr(e.vertices,'co',3)).all()
    assert len(e.vertices)==len(m.vertices)
    area=[float(p.area)*1e6 for p in e.polygons if set(p.vertices[:])=={4382,4384,4393,4383}]
    assert len(area)==1 and area[0]>0
    stripe=attr(e.attributes[MASK].data)
    rawuv=attr(e.uv_layers[UV].uv,'vector',2)
    assert np.isfinite(rawuv).all() and stripe.max()>.99
    rec[frame]=dict(nape_mm2=round(area[0],4),uv_visible=int(np.sum(stripe>.001)),
        atlas_sha256=digest(rawuv))
s.frame_set(1)
assert len({r['atlas_sha256'] for r in rec.values()})==1
res=dict(version=s['Nivea Version'],source=SOURCE,sha256=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),frames=rec,
        maps=len(now['maps']),bones=len(now['bones']),strips=now['strips'],actions=len(now['actions']),rig_equal=True,
        original_uv_and_weights_equal=True,unchanged_meshes=len(now['meshes'])-1,visible=counts)
write('checked.json',res)
print('PASS',len(now['bones']),'bones',len(now['maps']),'maps. Stable coverage across',len(rec),'frames.')
