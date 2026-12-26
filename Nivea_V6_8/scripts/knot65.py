"""Study 6.5 — preserve real crossing depths and the original directional fabric.
Only the six solid emblems are affected. Requires 6.3 or unchanged 6.3 mount grids.
"""
import bpy
import numpy as np

NAMES = ('Temple.L','Waist.L','Waist.R','Armlet.L','Armlet.R','Occipital')
WARP = '415 | Braid along each shuttle'
ROWS = [0,3,5,7,9,10,11,12,15,18,20,22,24,26,28,29,31,32,33,34,36]
BAND = [0,2,6,8,9,12]
def _light(src):
    assert len(src.vertices)==2886 and len(src.polygons)==2820 and not src.shape_keys
    assert WARP in src.attributes
    # Use the original indices at each passing and fillet, including both ends.
    I=np.arange(2886).reshape(6,37,13)[:,ROWS,:][:,:,BAND].reshape(-1)
    P=np.array([v.co[:] for v in src.vertices])
    # Original per-rail silk coordinates, including the baked occlusion at crossings.
    stitch=np.zeros((len(P),3),dtype='f')
    stitch[[l.vertex_index for l in src.loops]]=np.array([v.vector[:] for v in src.attributes[WARP].data])
    stitch=stitch[I]
    F=[];M=[];tex=[]
    nr=len(ROWS);ns=len(BAND)
    for k in range(6):
        start=k*nr*ns
        # Secondary UV: unroll each tape with caps in separate islands.
        sections=P.reshape(6,37,13,3)[k,ROWS]
        ds=np.linalg.norm(np.diff(sections[:,4],axis=0),axis=1)
        dv=.09+.9*np.r_[0.,np.cumsum(ds)]/sum(ds)
        strip=sections[:,BAND]
        arc=np.linalg.norm(np.diff(strip[:,:,],axis=1,append=strip[:,:1]),axis=2).mean(axis=0)
        du=(k+.05+.9*np.r_[0.,np.cumsum(arc)]/sum(arc))/6
        for i in range(nr-1):
            for j,m in enumerate([1,2,1,1,3,1]):
                a=start+i*ns+j;b=start+i*ns+(j+1)%ns
                F.append((a,a+ns,b+ns,b)); M.append(m)
                tex.extend([(du[j],dv[i]),(du[j],dv[i+1]),(du[j+1],dv[i+1]),(du[j+1],dv[i])])
        for end in [0,1]:
            order=list(range(ns))[::1-2*end]
            F.append([start+end*(nr-1)*ns+j for j in order]);M.append(3)
            tex.extend([((k+.25+end*.5)/6+.032*np.cos(j*np.pi/3),.044+.032*np.sin(j*np.pi/3)) for j in order])
    me=bpy.data.meshes.new('65 | Six-shuttle relief'+(' • rear' if 'Occipital' in src.name else ''))
    me.from_pydata(P[I].tolist(),[],F)
    for m in src.materials:me.materials.append(m)
    for p,m in zip(me.polygons,M):
        p.material_index=m;p.use_smooth=len(p.vertices)==4
    me.update()
    uv=me.uv_layers.new(name='BlossomBake')
    uv.uv.foreach_set('vector',np.array(tex,dtype='f').ravel())
    band=me.attributes.new('Band surface','INT','FACE')
    band.data.foreach_set('value',np.array([{1:1,2:0,3:2}[m] for m in M],dtype=np.int32))
    st=me.attributes.new(WARP,'FLOAT_VECTOR','CORNER')
    st.data.foreach_set('vector',stitch[[l.vertex_index for l in me.loops]].ravel())
    # Sample the original smooth normal field on the retained section stations.
    normals=np.array([v.normal[:] for v in src.vertices])
    me.normals_split_custom_set_from_vertices(normals[I].tolist())
    me.update()
    assert len(me.loop_triangles)==1488
    return me,I

def apply():
    scene=bpy.context.scene
    obs=[scene.objects['Blossom | '+n] for n in NAMES]
    if all(o.data.name.startswith('65 | Six-shuttle relief') for o in obs):return
    shared=obs[0].data
    assert all(o.data==shared and o.parent_type=='VERTEX_3' for o in obs[:5])
    assert obs[-1].parent_type=='OBJECT' and len(obs[-1].vertex_groups)==4
    light,_=_light(shared)
    back,I=_light(obs[-1].data)
    mapped=[[(g.group,g.weight) for g in obs[-1].data.vertices[i].groups] for i in I]
    for ob in obs[:5]:
        ob.data=light
    ob=obs[-1]
    names=[g.name for g in ob.vertex_groups]
    ob.data=back
    for name in names:
        if ob.vertex_groups.get(name) is None:ob.vertex_groups.new(name=name)
    for i,row in enumerate(mapped):
        for g,w in row:ob.vertex_groups[g].add([i],w,'REPLACE')
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    count=sum(len(o.evaluated_get(dg).data.loop_triangles) for o in obs)
    assert count==8928
    print('6.5 solid knots • 34488 ->',count,flush=True)
    return count
