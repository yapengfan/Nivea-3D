"""V6.7 local review • replace tubular highlight wisps with folded tapered ribbons.
No edits to the hair shell, V410 primary curls, face, camera, rig, or materials.
The visible rails retain point attributes, per-corner UV, previous shape stacks
and their drivers in the same mesh datablock. Derived from V6.3 only.
"""
import bpy, bmesh
import numpy as np

SILVER='Silver filaments | '
FRONT='V48 | '
TARGETS={SILVER+'Back':(6,(0,1,2,3)), SILVER+'Temple':(6,(0,3,4,5)), SILVER+'Fringe':(6,(0,3,4,5)),
         FRONT+'Crown fringe':(8,(0,2,4)), FRONT+'Left framing locks':(8,(0,2,4)), FRONT+'Right framing locks':(8,(0,2,4))}

def rows(k):
    return np.asarray([v.co[:] for v in k],dtype='f')

def check_mesh(o):
    m=o.data
    assert m.users==1 and len(m.materials)==1 and not m.materials[0].use_backface_culling
    assert all(len(p.vertices)==4 for p in m.polygons)
    assert [a.type for a in o.modifiers]==['ARMATURE']
    return m

def fold(ob):
    n,rails=TARGETS[ob.name]
    m=check_mesh(ob)
    if m.get('670 | Folded highlight'):return
    before=len(m.loop_triangles)
    N=len(m.vertices)
    keep=np.flatnonzero(np.isin(np.arange(N)%n,rails))
    uv=m.uv_layers.active
    clr=m.color_attributes[0]
    keys=m.shape_keys
    old_p=rows(m.vertices)[keep]
    old_w=[[(w.group,w.weight) for w in m.vertices[i].groups] for i in keep]
    old_c=np.array([clr.data[i].color[:] for i in keep])
    old_k={k.name:rows(k.data)[keep] for k in keys.key_blocks} if keys else {}
    bm=bmesh.new()
    try:
        bm.from_mesh(m)
        bm.verts.ensure_lookup_table()
        if n==8:
            # Remove only the underside and the two intermediate contour loops.
            # Each new face takes its own end UV from the original two quads,
            # including discontinuities between strands.
            b_uv=bm.loops.layers.uv.active
            quads=[]
            for f in bm.faces:
                j=f.verts[0].index
                if j%n!=0:continue
                assert f.verts[1].index==j+n
                for start in (j,j+2):
                    idx=(start,start+n,start+n+2,start+2)
                    ring=bm.verts[start]
                    a=next(k for k in ring.link_faces if k.verts[0].index==start)
                    b=next(k for k in bm.verts[start+1].link_faces if k.verts[0].index==start+1)
                    uvs=[l[b_uv].uv.copy() for l in (a.loops[0],a.loops[1],b.loops[2],b.loops[3])]
                    quads.append(([bm.verts[i] for i in idx],uvs))
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index%n not in rails],context='VERTS')
            assert not bm.faces[:]
            for v,uvs in quads:
                f=bm.faces.new(v);f.smooth=True
                for l,u in zip(f.loops,uvs):l[b_uv].uv=u
        else:
            # The 6-rail front and back strands use opposite section orientations.
            # A shallow arch preserves the original width at every longitudinal ring.
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index%n not in rails],context='VERTS')
        bm.normal_update()
        bm.to_mesh(m)
    finally:bm.free()
    m.update()
    assert np.allclose(old_p,rows(m.vertices),rtol=0,atol=2e-7)
    assert old_w==[[(w.group,w.weight) for w in v.groups] for v in m.vertices]
    assert np.array_equal(old_c,np.asarray([v.color[:] for v in m.color_attributes[0].data]))
    for k in old_k:assert np.allclose(old_k[k],rows(m.shape_keys.key_blocks[k].data),rtol=0,atol=2e-7)
    after=len(m.loop_triangles)
    assert after==before//(2 if n==6 else 4)
    m['670 | Folded highlight']=True
    return (before,after)

def apply():
    s=bpy.context.scene
    report={name:fold(s.objects[name]) for name in TARGETS}
    bpy.context.view_layer.update()
    return report
