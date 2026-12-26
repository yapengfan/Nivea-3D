"""Nivea V6.6 review only. Preserve rail controls; use rounded shading normals
on the long drape. Retain round sections along the flounced cuffs. Rebind the short sleeve piping at frame 1.
"""
import bpy,bmesh
import numpy as np

def _samples(c):
    # Keep cusps and short turns. Between them permit a five-step chord if
    # its largest centre line deviation is below 0.08 mm.
    n=len(c); cc=np.vstack([c,c[0]]); out=[0]
    while out[-1]<n:
        a=out[-1];b=min(n,a+5)
        while b>a+1:
            d=cc[b]-cc[a]; p=cc[a:b+1]-cc[a]; t=np.clip(p@d/max(d@d,1e-18),0,1)
            if np.linalg.norm(p-t[:,None]*d,axis=1).max()<.00008:break
            b-=1
        out.append(b)
    return out[:-1]

def _toggle(o,mod):
    with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o],selected_editable_objects=[o]):
        assert 'FINISHED' in bpy.ops.object.surfacedeform_bind(modifier=mod.name)

def _rail(o):
    me=o.data
    sleeve=o.name.startswith('Couture')
    m=next((m for m in o.modifiers if m.type=='SURFACE_DEFORM'),None)
    assert bool(m)==sleeve and me.users==1
    x=np.array([v.co[:] for v in me.vertices]).reshape(-1,8,3)
    c=x.mean(axis=1)
    n=len(c)
    assert len(me.polygons)==(n-1+int(sleeve))*8
    orig=len(me.loop_triangles)
    src=np.array([l.uv[:] for l in me.uv_layers[0].data])
    u=np.r_[src[::32,0],1.]
    sel=_samples(c) if sleeve else list(range(n))
    ends=sel+[n] if sleeve else sel
    sides=8 if sleeve else 3
    theta=2*np.pi*np.arange(sides)/sides
    # Match mean projected width of octagon to rounded-triangle profile.
    A=x[:,0]-c;B=x[:,2]-c
    disp=A[:,None,:]*np.cos(theta)[None,:,None]+B[:,None,:]*np.sin(theta)[None,:,None]
    dest=x if sleeve else c[:,None,:]+disp*1.158
    norm=(A/np.sum(A*A,axis=1,keepdims=True))[:,None,:]*np.cos(theta)[None,:,None]+(B/np.sum(B*B,axis=1,keepdims=True))[:,None,:]*np.sin(theta)[None,:,None]
    norm/=np.maximum(np.linalg.norm(norm,axis=2,keepdims=True),1.e-12)
    picks=list(range(8)) if sleeve else [0,3,5]
    keep=[8*i+j for i in sel for j in picks]
    ks=me.shape_keys
    deltas={}
    if ks:
        for key in ks.key_blocks:
            deltas[key.name]=np.array([key.data[i].co[:] for i in keep])-x.reshape(-1,3)[keep]
    wts=[[(g.group,g.weight) for g in me.vertices[i].groups] for i in keep]
    if m:
        assert m.is_bound
        _toggle(o,m)
        assert not m.is_bound
    bm=bmesh.new();bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    verts=[bm.verts[i] for i in keep]
    bmesh.ops.delete(bm,geom=list(bm.edges),context='EDGES_FACES')
    # EDGES_FACES can remove unused verts on some builds. Retain selected
    # source vertices so that rail attributes, weights and shape IDs survive.
    assert all(v.is_valid for v in verts)
    live=set(verts)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in live],context='VERTS')
    for v,p in zip(verts,dest[sel].reshape(-1,3)):v.co=p
    uv=bm.loops.layers.uv.active
    for j in range(len(ends)-1):
        for k in range(sides):
            a=j*sides;b=((j+1)%len(sel))*sides;h=(k+1)%sides
            nodes=[verts[a+k],verts[a+h],verts[b+h],verts[b+k]]
            ux,uy=u[ends[j]],u[ends[j+1]]
            tex=[(ux,k/sides),(ux,(k+1)/sides),(uy,(k+1)/sides),(uy,k/sides)]
            if sleeve:nodes.reverse();tex.reverse()
            f=bm.faces.new(nodes);f.smooth=True
            for l,coord in zip(f.loops,tex):l[uv].uv=coord
    bm.normal_update();bm.to_mesh(me);bm.free()
    co=dest[sel].reshape(-1,3)
    me.vertices.foreach_set('co',co.astype('f').ravel())
    if ks:
        for key in ks.key_blocks:key.data.foreach_set('co',(co+deltas[key.name]).astype('f').ravel())
    me.update()
    for i,v in enumerate(me.vertices):
        assert [(g.group,g.weight)for g in v.groups]==wts[i]
    if not sleeve:me.normals_split_custom_set_from_vertices(norm[sel].reshape(-1,3).tolist())
    me.update()
    if m:
        o.update_tag();bpy.context.view_layer.update()
        _toggle(o,m);assert m.is_bound
    if o.name.endswith('train'):
        # Pooled fabric follows the average of an entire profile. Both grouping
        # and averaging must be updated in the dedicated edge modifier.
        mod=next(m for m in o.modifiers if m.type=='NODES' and 'Rolled edge' in m.name)
        if mod.node_group.users>1:mod.node_group=mod.node_group.copy()
        div=[n for n in mod.node_group.nodes if n.type=='MATH' and n.operation=='DIVIDE' and not n.inputs[1].is_linked and n.inputs[1].default_value==8.]
        assert len(div)==2
        for node in div:node.inputs[1].default_value=3.
    return [orig,len(me.loop_triangles)]

def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    targets=[o for o in s.objects if o.name.startswith(('417 | Piping • ','Couture | rolled sleeve hem.'))]
    assert len(targets)==5
    result={o.name:_rail(o) for o in targets}
    bpy.context.view_layer.update()
    print('PIPING66',result,flush=True)
    return result
