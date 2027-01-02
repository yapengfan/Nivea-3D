"""Take a disposable full-character bind snapshot. Run under Blender in a fresh background process."""
import sys,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from layout615 import NAMES,ATLAS,SIZES
from mathutils.geometry import barycentric_transform
from collections import Counter
work=Path(args[0]).resolve();work.mkdir(parents=True,exist_ok=True)
assert s['Nivea Version']=='6.15'
assert len(set(sum(ATLAS.values(),[])))==95
assert set(NAMES)==set(o.name for o in s.objects if o.type=='MESH')
rest()
B=rig.data.bones
lookup={b.name:i for i,b in enumerate(B)}
P={'bones':[b.name for b in B],'parent':[lookup[b.parent.name] if b.parent else -1 for b in B],'objects':{},'clips':[[st.action.name,round(st.frame_start),round(st.frame_end)] for st in rig.animation_data.nla_tracks[0].strips], 'fps':s.render.fps}
A={'bind':np.array([rig.matrix_world@b.matrix_local for b in B])}
timeframe=s.frame_current
packs=set()
def weights(ob,m):
    # Mesh.new_from_object carries the evaluated deform layer, including subdivision.
    sig={g.index:lookup[g.name] for g in ob.vertex_groups if g.name in lookup and B[g.name].use_deform}
    allw=np.zeros((len(m.vertices),len(B)),dtype='f')
    for v in m.vertices:
        for g in v.groups:
            if g.group in sig:allw[v.index,sig[g.group]]=g.weight
    return allw
def compact(w):
    total=w.sum(1)
    v=np.arange(len(w))[:,None]
    joint=np.argsort(-w,axis=1,kind='stable')[:,:4]
    wg=w[v,joint];sum0=wg.sum(1)
    wg/=np.maximum(sum0,1.e-12)[:,None]
    joint[wg<=0]=0
    return joint.astype('H'),wg.astype('f'),(total-sum0).max(),int((total<1.e-6).sum())
def derive(o,ev,geo,x):
    target=next((a.target for a in o.modifiers if a.type=='SURFACE_DEFORM'),None)
    if target:
        t=target.evaluated_get(dg);tm=t.data
        q=world(t);wt=weights(target,tm)
        tri=get(tm.loop_triangles,'vertices',3,'i').astype('i')
        tree=BVHTree.FromPolygons(q,tri,all_triangles=True)
        allw=[]
        for point in x:
            a,n,k,dist=tree.find_nearest(point)
            bi=tri[k]
            c=barycentric_transform(a,*[Vector(row) for row in q[bi]],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
            allw.append(np.maximum(np.nan_to_num(np.array(c)),0.)@wt[bi])
        return np.array(allw),'surface'
    if o.parent_type=='BONE':
        u=np.zeros((len(x),len(B)),'f');u[:,lookup[o.parent_bone]]=1.
        return u,'bone'
    if o.parent_type=='VERTEX_3':
        p=o.parent
        w=weights(p,p.data)[list(o.parent_vertices)].mean(0)
        return np.broadcast_to(w[None,:],(len(x),len(B))).copy(),'anchors'
    return weights(ev,geo),'skin'
for group,ii in ATLAS.items():
    for i in ii:
        o=s.objects[NAMES[i]];ev=o.evaluated_get(dg)
        assert not ev.hide_render
        M=ev.matrix_world.copy()
        geo=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
        geo.name='Transfer '+str(i)
        orig=len(geo.vertices)
        uv0=next((a.name for a in geo.uv_layers if a.active_render),'')
        # Only the staging meshes are triangulated. Drop archived transparent anchors, never the knot that uses them.
        if group!='Face':
            bm=bmesh.new();bm.from_mesh(geo)
            retired={j for j,mt in enumerate(geo.materials) if mt and mt.name.startswith(('V415 | Archived clasp anchors','418 | Retired waist castings','415 | Clasp / shadow silk'))}
            omit=[p for p in bm.faces if p.material_index in retired]
            if omit:bmesh.ops.delete(bm,geom=omit,context='FACES')
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
            bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
            seen=set();dupe=[]
            for face in bm.faces:
                key=(frozenset(face.verts),face.material_index)
                if key in seen:dupe.append(face)
                seen.add(key)
            if dupe:bmesh.ops.delete(bm,geom=dupe,context='FACES_ONLY')
            bm.to_mesh(geo);bm.free();geo.update()
        else:omit=[];dupe=[]
        if not len(geo.polygons):
            print('Transparent:',i,o.name);continue
        geo.calc_loop_triangles()
        tx=str(i)
        f=get(geo.loop_triangles,'vertices',3,'i').astype('i')
        ix=get(geo.loop_triangles,'loops',3,'i').astype('i')
        mt=get(geo.polygons,'material_index',1,'i')[get(geo.loop_triangles,'polygon_index',1,'i')]
        if group!='Face':
            assert np.array_equal(f.ravel(),get(geo.loops,'vertex_index',1,'i'))
        xyz=world(ev,get(geo.vertices))
        n=get(geo.corner_normals,'vector',3)[ix]@np.linalg.inv(np.array(M)[:3,:3])
        leng=np.linalg.norm(n,axis=2)
        n/=np.maximum(1e-8,leng)[:,:,None];n[leng<1.e-8]=[0.,0.,1.]
        raw,mode=derive(o,ev,geo,xyz)
        ji,w,loss,err=compact(raw)
        if err:
            print('Unweighted',i,o.name,err,mode,flush=True)
            if i in [19,66,67,68] or group=='Face':raw[raw.sum(1)<1.e-6,lookup['Head']]=1.
            else:
                from mathutils.kdtree import KDTree
                nz=np.flatnonzero(raw.sum(1)>=1.e-6);assert len(nz)>0
                kd=KDTree(len(nz))
                for j in nz:kd.insert(xyz[j],int(j))
                kd.balance()
                for j in np.flatnonzero(raw.sum(1)<1.e-6):raw[j]=raw[kd.find(xyz[j])[1]]
            ji,w,loss,err2=compact(raw);assert not err2
        if loss>.001:
            A['all'+tx]=(raw/np.maximum(raw.sum(1),1.e-9)[:,None]).astype('f')
        for k,v in zip('qfnmjw',[xyz.astype('f')/1000.,f,n.astype('f'),mt,ji,w]):A[k+tx]=v
        info=dict(name=o.name,atlas=group,vertices=len(xyz),triangles=len(f),materials={str(j):geo.materials[j].name for j in set(mt)},weight_source=mode,missing_filled=err,discarded_peak=round(float(loss),5),orig_uv=uv0,anchors=len(omit),duplicates=len(dupe))
        P['objects'][tx]=info
        print(i,group,len(xyz),len(f),mode,len(geo.uv_layers),'omitted',len(omit),len(dupe),'groups',len(ev.vertex_groups),flush=True)
        if group=='Face':
            if i in [88,89]:
                cl=np.zeros((len(f),3,4))
                for j in set(mt):
                    mat=geo.materials[j];g=mat.node_tree;main=next(q for q in g.nodes if q.type=='BSDF_PRINCIPLED')
                    k=main.inputs[0]
                    def dye(k):
                        if not k.is_linked:return np.zeros_like(cl)+list(k.default_value)
                        v=k.links[0].from_node
                        if v.type=='VERTEX_COLOR':
                            layer=geo.color_attributes[v.layer_name];t=get(layer.data,'color',4)
                            return t[ix if layer.domain=='CORNER' else f]
                        if v.type=='MIX_RGB':
                            a,b=dye(v.inputs[1]),dye(v.inputs[2])
                            return a+(b-a)*float(v.inputs[0].default_value)
                        if v.type=='RGB':return np.zeros_like(cl)+list(v.outputs[0].default_value)
                        raise RuntimeError(v.type)
                    cl[mt==j]=dye(k)[mt==j]
                    print('lip',mat.name,cl[mt==j].mean((0,1)))
                A['col'+tx]=cl.astype('f')
            if geo.uv_layers.get('Eye') is not None:
                a=get(geo.uv_layers['Eye'].data,'uv',2)
                uv=np.zeros((len(xyz),2));uv[get(geo.loops,'vertex_index',1,'i')]=a
                A['uv'+tx]=uv
            if i>=90:
                for num,key in enumerate(o.data.shape_keys.key_blocks):
                    A['pos'+tx+'_'+str(num)]=world(o,get(key.data))*.001
            continue
        copy=o.copy();copy.data=geo;copy.animation_data_clear();copy.modifiers.clear();copy.constraints.clear()
        copy.name='UV0_'+str(i).zfill(2)+'_'+o.name.replace(' | ','_')
        copy.parent=None;copy.parent_type='OBJECT';copy.matrix_world=M
        s.collection.objects.link(copy)
        packs.update(geo.materials[j] for j in set(mt))
np.savez_compressed(work/'bind.npz',**A)
(work/'binding.json').write_text(json.dumps(P,ensure_ascii=False,indent=1),encoding='utf8')
print(P['clips'],flush=True)
def lines(g):
    top=next((n for n in g.nodes if n.type=='OUTPUT_MATERIAL' and n.target in {'CYCLES','ALL'}),None)
    done=set();out=[]
    def rec(n):
        if n in done:return
        done.add(n);v=[]
        for j,t in enumerate(n.inputs):
            if t.is_linked:v.append(f'{j} {t.name}={t.links[0].from_node.name}.{t.links[0].from_socket.name}')
            elif (n.type in {'BSDF_PRINCIPLED','EMISSION','MIX_SHADER'} and j==0) or (n.type=='BSDF_PRINCIPLED' and t.name in ['Alpha','Roughness','Metallic']):
                v.append(str(t.name)+'='+str(tuple(t.default_value) if t.type=='RGBA' else t.default_value))
        out.append(n.type+' '+n.name+' '+(n.node_tree.name if n.type=='GROUP' else (n.image.name if n.type=='TEX_IMAGE' and n.image else ''))+' : '+' '.join(v))
        for k in n.inputs:
            if k.is_linked:rec(k.links[0].from_node)
    if top:rec(top)
    return out
(work/'graphs.json').write_text(json.dumps({mt.name:lines(mt.node_tree) for mt in sorted(packs.union({slot.material for j in ATLAS['Face'] for slot in s.objects[NAMES[j]].material_slots if slot.material}),key=lambda a:a.name)},ensure_ascii=False,indent=1),'utf8')
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'stage.blend'),compress=False,check_existing=False,copy=True)
