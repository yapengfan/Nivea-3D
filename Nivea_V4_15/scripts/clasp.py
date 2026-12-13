"""Flatten the embedded crest locally, keeping the original shell and original UVs.
The detachable insignia uses one constant weight profile from the actual hair roots."""
import bpy,numpy as np
import insignia
def seat():
    # A softly scalloped inner foundation under the overlapping strands.
    # It closes the old crest recess and is just smaller than the openwork.
    n=96
    a=np.arange(n,dtype='f')*(np.pi*2/n)
    d=np.array([-1.,0.,.314]);d/=np.linalg.norm(d)
    u=np.array([0.,-1.,0.]);v=np.cross(d,u)
    base=np.array([-.00846,-.01365,.3063])
    points=[];faces=[]
    for ring,(r,h) in enumerate([(.08,-.00064),(.44,-.00069),(.76,-.00091),(.882,-.00103),(.925,-.00124),(.939,-.00167),(.919,-.0023),(.78,-.0042),(.25,-.0052)]):
        for ang in a:
            radius=.0204*r*(1+.033*np.cos(6*ang+.78))
            points.append(base+radius*(u*np.cos(ang)+v*np.sin(ang))+d*h)
        if ring:
            for j in range(n):
                k=(ring-1)*n+j;l=(ring-1)*n+(j+1)%n
                faces.append((k,k+n,l+n,l))
    faces.append(tuple(range(n)));faces.append(tuple(reversed(range(len(points)-n,len(points)))))
    m=bpy.data.meshes.new('415 | Recessed clasp seat')
    m.from_pydata(points,[],faces);m.update()
    for f in m.polygons:f.use_smooth=True
    mat=bpy.data.materials.new('415 | Lilac silk clasp lining')
    mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.42,.324,.57,1.)
    bs.inputs['Roughness'].default_value=.52
    bs.inputs['Sheen Weight'].default_value=.15
    bs.inputs['Specular IOR Level'].default_value=.18
    bs.inputs['Emission Color'].default_value=(.403,.31,.584,1.)
    bs.inputs['Emission Strength'].default_value=.17
    mat.diffuse_color=(.43,.36,.57,1.)
    m.materials.append(mat)
    uv=m.uv_layers.new(name='415 | Seat')
    for f in m.polygons:
        back=f.index>=n*5 and f.index!=len(m.polygons)-2
        for j in f.loop_indices:
            pt=np.array(points[m.loops[j].vertex_index])-base
            uv.data[j].uv=(.25+int(back)*.50+np.dot(u,pt)*11.4,.50+np.dot(v,pt)*11.4)
    o=bpy.data.objects.new('Clasp | Silk foundation',m)
    bpy.data.collections[insignia.COL].objects.link(o)
    return o
from mathutils import Vector
def island(m,seeds):
    nbr=[[] for _ in m.vertices]
    for e in m.edges:
        a,b=e.vertices;nbr[a].append(b);nbr[b].append(a)
    ids=set()
    for j,expected in seeds:
        work=[j];seen={j}
        for i in work:
            for t in nbr[i]:
                if t not in seen:seen.add(t);work.append(t)
        assert len(seen)==expected,(j,len(seen))
        ids.update(seen)
    return sorted(ids)
def lining():
    mat=bpy.data.materials.new('415 | Clasp / shadow silk')
    mat.use_nodes=True
    mat.diffuse_color=(.513,.456,.633,1.)
    t=mat.node_tree
    t.nodes.clear()
    def node(k,x,y):
        n=t.nodes.new('ShaderNode'+k);n.location=(x,y)
        return n
    e=node('BsdfTransparent',0,15)
    a=node('OutputMaterial',420,20)
    t.links.new(e.outputs[0],a.inputs[0])
    return mat
def apply():
    s=bpy.context.scene; s.frame_set(1)
    h=s.objects['Head and hair | connected shell']
    m=h.data
    assert len(m.vertices)==9019
    P=np.array([h.matrix_world@v.co for v in m.vertices])*1000
    x,y,z=P.T
    separate=island(m,[(2932,101),(3064,26),(5155,25)])
    vg=h.vertex_groups.new(name='415 | Inset relics')
    vg.add(separate,1.,'REPLACE')
    mask=h.modifiers.new('415 | Old clasp • three buried fragments','MASK')
    mask.vertex_group=vg.name;mask.invert_vertex_group=True
    # The central medallion shares vertices with the hair shell. Fit it against a
    # plane tangent to the rear hair, moving only the old protruding relief.
    sign=set()
    m.materials.append(lining())
    surround=set()
    for f in m.polygons:
        c=P[list(f.vertices)].mean(0)
        if f.material_index==0 and c[0]<24 and abs(c[1]+13.25)<27 and 290<c[2]<322 and f.vertices[0] not in separate:
            sign.update(f.vertices)
            f.material_index=len(m.materials)-1
        else:surround.update(f.vertices)
    assert len(sign)==350,len(sign)
    idx=np.array(sorted(sign))
    ky=h.shape_key_add(name='415 | Back clasp seat',from_mix=False)
    p=np.array([v.co[:] for v in m.vertices])
    plane=-4.2+.314*(z-306.)+.0024*(y+13.35)**2
    dx=np.maximum(plane-x,0)*.946
    p[idx,0]+=.001*dx[idx]
    ky.data.foreach_set('co',p.astype('f').ravel())
    ky.value=1.
    ob=insignia.create('Blossom | Occipital',(-.00846,-.01365,.3063),(-1.,0.,.314),(0.,0.,1.),.0204)
    rig=s.objects['Dragon Girl | Rig']
    # The old baked-in brooch was fused with hair deform groups. Average the
    # central weights to follow the knot, protecting the metal from shear.
    weights={}
    for i in idx:
        weight=np.exp(-((y[i]+13.38)/12.)**2-((z[i]-305)/10.)**2)*float(x[i]<-4)
        for group in m.vertices[i].groups:
            name=h.vertex_groups[group.group].name
            if name in rig.data.bones:weights[name]=weights.get(name,0)+weight*group.weight
    total=sum(weights.values());weights={k:v for k,v in weights.items() if v>.005*total}
    wsum=sum(weights.values())
    for asset in [ob,seat()]:
        for name,amt in weights.items():
            asset.vertex_groups.new(name=name).add(list(range(len(asset.data.vertices))),float(amt/wsum),'REPLACE')
        bind=asset.modifiers.new('Rear locks | weighted silver','ARMATURE')
        bind.object=rig
        bind.use_deform_preserve_volume=h.modifiers[0].use_deform_preserve_volume
        asset.parent=rig
        asset.matrix_parent_inverse=rig.matrix_world.inverted()
    # Gently part the narrow strand next to the right-hand edge. Keep its
    # weight groups, crown and tips unaffected. Avoid the hard edge crossing.
    strand=s.objects['Silver filaments | Back']
    ev=strand.evaluated_get(bpy.context.evaluated_depsgraph_get())
    P=np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1000.
    delta=P-[-8.46,-13.65,306.3]
    N=np.array([-1.,0.,.314]);N/=np.linalg.norm(N)
    dist=delta@N
    X=delta-dist[:,None]*N
    R=np.linalg.norm(X,axis=1)
    t=np.clip((36.-R)/13.,0.,1.)
    u=np.clip((dist+17.)/10.,0.,1.)
    ray=2.7*(t*t*(3.-2*t))*(u*u*(3.-2*u))
    shift=(X/np.maximum(.01,R[:,None]))*ray[:,None]
    adjust=strand.shape_key_add(name='415 | Clasp clearance',from_mix=False)
    q=np.array([v.co[:] for v in strand.data.vertices])
    q+=.001*shift@np.linalg.inv(np.asarray(strand.matrix_world)[:3,:3]).T
    adjust.data.foreach_set('co',q.astype('f').ravel())
    adjust.value=1.
    print('Clasp',len(sign),'seat points',len(separate),'archived',weights)
    s.frame_set(1);bpy.context.view_layer.update()
