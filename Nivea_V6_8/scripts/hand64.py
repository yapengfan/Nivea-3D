"""Study 6.4. Lower only the two hand subdivisions, re-seat and rebind both nail surfaces in rest space."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def update():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def coords(o,dg):
    e=o.evaluated_get(dg)
    return np.asarray([e.matrix_world@v.co for v in e.data.vertices])
def shell(h,dg):
    e=h.evaluated_get(dg)
    return BVHTree.FromPolygons(coords(h,dg).tolist(),[p.vertices[:] for p in e.data.polygons])
def compare(T,P):
    result=[T.find_nearest(Vector(co)) for co in P]
    Q=np.array([v[0][:] for v in result])
    N=np.array([v[1][:] for v in result])
    return ((P-Q)*N).sum(1),N
def toggle(o,m):
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]):
        res=bpy.ops.object.surfacedeform_bind(modifier=m.name)
    assert 'FINISHED' in res
def apply():
    s=bpy.context.scene
    rig=s.objects['Dragon Girl | Rig']
    pose=rig.data.pose_position
    rig.data.pose_position='REST'
    try:
        report={}
        for side in 'LR':
            dg=update()
            h=s.objects['Hand.'+side];n=s.objects['Hand | rose nails.'+side]
            sub=next(m for m in h.modifiers if m.type=='SUBSURF')
            m=next(m for m in n.modifiers if m.type=='SURFACE_DEFORM')
            assert sub.levels==sub.render_levels==2 and m.is_bound and m.target==h
            P=coords(n,dg)
            old,_=compare(shell(h,dg),P)
            toggle(n,m); assert not m.is_bound
            sub.levels=sub.render_levels=1
            dg=update()
            T=shell(h,dg)
            current,N=compare(T,P)
            target=P.copy()
            # Smooth fitted offsets, one small quadratic field per plate. The original signed clearances stay intact.
            for vg in n.vertex_groups:
                ii=np.array([v.index for v in n.data.vertices if any(g.group==vg.index for g in v.groups)])
                assert len(ii)==157
                p=P[ii]-P[ii].mean(0)
                _,sig,axes=np.linalg.svd(p,full_matrices=False)
                u,v=(p@axes[:2].T*1000.).T
                x=np.stack((u*0+1,u,v,u*v,u**2,v**2),axis=1)
                disp=np.clip(old[ii]-current[ii],-.00022,.00022)
                change=x@np.linalg.lstsq(x,disp,rcond=None)[0]
                normal=N[ii].mean(0)
                normal/=np.linalg.norm(normal)
                direction=(N[ii]*.45+.55*normal)
                target[ii]+=direction*change[:,None]
            inv=n.matrix_world.inverted()
            for v,p in zip(n.data.vertices,target):
                v.co=inv@Vector(p)
            n.data.update();dg=update()
            toggle(n,m);dg=update()
            assert m.is_bound
            final=coords(n,dg)
            report[side]=dict(tris=len(h.evaluated_get(dg).data.loop_triangles),bound=m.is_bound,
                movement_mm=np.percentile(np.linalg.norm(P-final,axis=1)*1000,[50,95,100]).tolist(),
                original_gap_microns=np.percentile(old*1e6,[0,50,100]).tolist(),
                fit_change_microns=np.percentile(abs(compare(T,final)[0]-old)*1e6,[50,95,100]).tolist())
        return report
    finally:
        rig.data.pose_position=pose;update()
