"""Study 6.8 • retain the faceted stones, simplify the silver bails and braided garter only."""
import bpy,bmesh,numpy as np
GARTER='Garter | fitted clasps.R'
SET='418 | Waist • chased bezels and crystal drops'
def revised(o):
    me=o.data;before=len(me.loop_triangles)
    assert not o.children and me.users==1
    garter=o.name==GARTER
    starts=[72,1232] if garter else list(range(360,1800,144))+[1920,2064,2328,2472,2736,2880]
    assert len(me.vertices)==(2392 if garter else 3024)
    count=145 if garter else 18
    xyz=np.array([v.co[:] for v in me.vertices])
    old_norm=np.array([v.normal[:] for v in me.vertices])
    weights=[[(w.group,w.weight) for w in v.groups] for v in me.vertices]
    keys={k.name:np.array([v.co[:] for v in k.data]) for k in me.shape_keys.key_blocks} if me.shape_keys else {}
    b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table()
    vs=list(b.verts)
    mask=np.ones(len(vs),bool)
    for start in starts:
        idx=np.arange(start,start+8*count).reshape(-1,8)
        center=xyz[idx].mean(1)
        if garter:
            # Keep the sharp turns and terminal positions on the two braided strings.
            deviation=np.linalg.norm(center[1:-1]-.5*(center[:-2]+center[2:]),axis=1)
            rows=[0]+[i for i in range(1,count-1) if i%2==0 or deviation[i-1]>.000070]+[count-1]
        else:
            rows=[i for i in range(count) if i%3!=1]
        rails=[0,2,4,6]
        mask[idx]=False;mask[idx[rows,:][:,rails]]=True
        src={};caps=[]
        for row in idx:
            for i in row:
                for f in vs[i].link_faces:
                    if len(f.verts)==8:
                        if f not in caps:caps.append(f)
                        continue
                    assert len(f.verts)==4
                    a=(f.verts[0].index-start)//8
                    c=(f.verts[0].index-start)%8
                    src[a,c]=f
        assert len(src)==8*(count-int(garter)) and len(caps)==2*int(garter)
        for r0,r1 in zip(rows,rows[1:]+([] if garter else [0])):
            for c0,c1 in zip(rails,rails[1:]+[0]):
                poly=[vs[idx[r0,c0]],vs[idx[r0,c1]],vs[idx[r1,c1]],vs[idx[r1,c0]]]
                new=b.faces.new(poly);new.smooth=True;new.material_index=src[r0,c0].material_index
                # Take each UV and corner attribute from its own side of the original seam.
                for loop,(rr,cc) in zip(new.loops,[(r0,c0),(r0,(c1-1)%8),((r1-1)%count,(c1-1)%8),((r1-1)%count,c0)]):
                    old=src[rr,cc];link=next(l for l in old.loops if l.vert==loop.vert)
                    loop.copy_from(link)
        for cap in caps:
            orig=[l for l in cap.loops if mask[l.vert.index]]
            fac=b.faces.new([l.vert for l in orig]);fac.material_index=cap.material_index;fac.smooth=False
            for x,y in zip(fac.loops,orig):x.copy_from(y)
    bmesh.ops.delete(b,geom=[v for i,v in enumerate(vs) if not mask[i]],context='VERTS')
    for e in list(b.edges):
        if not e.link_faces:b.edges.remove(e)
    b.normal_update();b.to_mesh(me);b.free();me.update()
    assert np.allclose(xyz[mask],np.array([v.co[:] for v in me.vertices]),atol=1.e-7,rtol=0)
    # Flat gemstone normals stay authored on flat faces.
    live_idx=np.flatnonzero(mask)
    selected=np.zeros(len(mask),bool)
    for start in starts:selected[start:start+count*8]=True
    per_loop=[old_norm[live_idx[l.vertex_index]].tolist() if selected[live_idx[l.vertex_index]] else (0.,0.,0.) for l in me.loops]
    me.normals_split_custom_set(per_loop);me.update()
    for k,v in keys.items():assert np.allclose(v[mask],np.array([p.co[:] for p in me.shape_keys.key_blocks[k].data]),atol=1.e-7,rtol=0)
    assert [weights[i] for i in np.flatnonzero(mask)]==[[(w.group,w.weight) for w in v.groups] for v in me.vertices]
    return [before,len(me.loop_triangles)]
def apply():
    s=bpy.context.scene
    result={name:revised(s.objects[name]) for name in [GARTER,SET]}
    # Per-view-layer hide only. Camera, lamps and final render visibility remain untouched.
    stage=[o for o in s.objects if o.type=='CURVE' and o.name.startswith('600 |')]
    assert len(stage)==63
    for o in stage:o.hide_set(True)
    bpy.context.view_layer.update()
    return result
