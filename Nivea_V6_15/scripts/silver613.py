"""6.13 • rest contact and pearl gradient on actual locks. Bake contact to per-point colour for portable transfer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from outline611 import smooth
from wing613 import paint
assert s['Nivea Version']=='6.12'
rest()
# Rebuild the V4.19 packing with the original span registration.
ob=s.objects['Wing_L']
t=ob.data.materials[0].node_tree
tex=next(n for n in t.nodes if n.type=='TEX_IMAGE')
old=tex.image
tex.image=paint(ob.data);tex.label='613 | Radial stays, taper and membrane'
if not old.users:bpy.data.images.remove(old)
ramp=next(n for n in t.nodes if n.label=='Moonlit palette').color_ramp
for p,rgb in zip(sorted(ramp.elements,key=lambda p:p.position),[(.203,.133,.342),(.445,.315,.619),(.813,.697,.963),(.902,.825,.974),(1.,.964,1.)]):p.color=(*rgb,1.)
next(n for n in t.nodes if n.label=='Spars stay opaque').inputs[1].default_value=.68
next(n for n in t.nodes if n.label=='Micro relief').inputs['Distance'].default_value=.00105
names=['Nivea | V410 • Layered silver','Nivea | V410 • Silver underlayers','V48 | Silver fringe • tapered highlights']
locks=[o for o in s.objects if o.type=='MESH' and any(m and m.name in names for m in o.data.materials)]
setname='613 | Root to pearl'
# Measure contact in the original rest pose. No frame-dependent raycasts or runtime Python.
verts=[];polys=[];pieces={}
for o in locks:
    q=mixcoords(o);m=o.data
    ix=next(i for i,mat in enumerate(m.materials) if mat and mat.name in names)
    fs=[tuple(p.vertices) for p in m.polygons if p.material_index==ix]
    selected=np.array(sorted({i for tri in fs for i in tri}),dtype=int)
    start=len(verts)
    verts.extend(q.tolist());polys.extend([tuple(i+start for i in f) for f in fs])
    pieces[o]=(q,m,selected,m.materials[ix].name)
tree=BVHTree.FromPolygons(verts,polys)
def flow(me,n,N):
    vid=get(me.loops,'vertex_index',1,'i')
    u=get(me.uv_layers[n].data,'uv',2)[:,0]
    return np.bincount(vid,u,minlength=N)/np.maximum(1,np.bincount(vid,minlength=N))
def smoothfield(o,q,x,n):
    ij=get(o.data.edges,'vertices',2,'i').astype(int)
    i,j=np.r_[ij[:,0],ij[:,1]],np.r_[ij[:,1],ij[:,0]]
    d=np.maximum(np.bincount(i,minlength=len(x)),1)
    for _ in range(n):x=.45*x+.55*np.bincount(i,x[j],minlength=len(x))/d
    return x
for o,(q,m,sel,mn) in pieces.items():
    typ=names.index(mn);N=len(q)
    x,y,z=q.T
    # Head-facing rays sample only the exterior hemisphere. Use softened ring normals on the lock sheets.
    normals=get(m.vertices,'normal')@np.linalg.inv(np.array(o.matrix_world)[:3,:3])
    normals/=np.maximum(.00001,np.linalg.norm(normals,axis=1))[:,None]
    aux=np.zeros_like(normals);aux[:,2]=1;aux[abs(normals[:,2])>.91]=[0,1,0]
    a=np.cross(normals,aux);a/=np.maximum(1.e-5,np.linalg.norm(a,axis=1))[:,None];b=np.cross(normals,a)
    val=np.zeros(N)
    for j in range(11):
        cos=(j+.5)/11.;sn=np.sqrt(1-cos*cos)
        dirs=normals*cos+sn*(np.cos(2.399963*j)*a+np.sin(2.399963*j)*b)
        origins=q+.13*normals+.04*dirs
        for i in sel:
            _,_,hit,dist=tree.ray_cast(origins[i],dirs[i],22.)
            if hit is not None:val[i]+=max(0.,1.-dist/22.)**.82/11
    oc=smoothfield(o,q,val,4 if typ!=1 else 2)
    if typ==1:
        u=np.clip((446-z)/449.,0,1)
        root=smooth(398,453,z)
    else:
        u=flow(m,'V410 | Silk' if typ==0 else 'Strand UV',N)
        root=smooth(.31,.012,u)
    tip=smooth(.79,.991,u)
    # Keep white tips lit while bringing the turn under the lock into cool violet.
    yrel=y+13.43
    chest=smooth(165.,316.,z)*smooth(429.,345.,z)
    v= .67*oc+.43*root+.10*chest+.12*smooth(-30,48,x)*smooth(322,201,z)
    if typ==2:v*=.84
    hue=np.clip(v,0,.79)
    phase=z*.039+np.sin(yrel*.049)*.9+x*.036
    band=np.exp(-((np.cos(phase)-.38)/.32)**2)
    light=(.085*tip+.063*band)*(1-oc)
    if typ==1:light*=.55
    c=np.c_[1.-.80*hue+light, .991-.853*hue+light*.82, .998-.406*hue+light*.61]
    c+=np.clip((z-294.)/110.,0,1)[:,None]*np.array([.017,-.014,.002])
    c+=np.clip(1-oc,0,1)[:,None]*np.array([.024,.011,0.])
    attrc=m.color_attributes.get(setname) or m.color_attributes.new(name=setname,type='FLOAT_COLOR',domain='POINT')
    setar(attrc.data,'color',np.c_[c,np.ones(N)]);m.update()
    print(o.name,'p10/p90 contact',np.percentile(oc[sel],[10,90]).round(3))
for name in names:
    t=bpy.data.materials[name].node_tree
    ports=[g.inputs['Pigment'].links[0].from_socket for g in t.nodes if g.type=='GROUP' and 'Moonlight' in g.label]
    paintPort=ports[0];assert all(v==paintPort for v in ports)
    inject=via(t,paintPort)
    a=node(t,'VertexColor','613 | Layer contact',-837,-3310);a.layer_name=setname
    c=mix(t,'613 | Wisteria in the partings',paintPort,a.outputs[0],.90,-598,-3260,'MULTIPLY')
    inject(c)
    if name==names[0]:
        for g in t.nodes:
            if 'Broken ribbon lights' in g.label:g.inputs[2].default_value=(.61,.55,.68,1.)
patchtext('6.13 · Silver',"""发色与翼膜
613 | Root to pearl 顶点色保存银发发根、夹层遮蔽与冷暖关系，可直接在顶点绘制模式微调。
V4.4 | Dragon surface 的 UV 保持不变。613 翼图 R 调色、G 压纹、B 翼骨、A 透光强度，A 不是材质透明度。
""")
finish(13,'Layered silver, occluded roots, pearl tips, pinion ribs and transmitted light')
