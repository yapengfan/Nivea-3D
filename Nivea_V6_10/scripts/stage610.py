"""Prepare evaluated V6.10 body in bind space. Run as a disposable background process, never save over the primary file."""
import sys, json, bpy, hashlib
import numpy as np
from pathlib import Path
from hashlib import sha256
work=Path(sys.argv[sys.argv.index('--')+1]).resolve();work.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(work))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
bpy.context.view_layer.update()
BODY='GPT_Body_Hair_Costume'
o=s.objects[BODY]
m=o.data
UV='6100 | Dorsal silk'
MASK='6100 | Back coverage'
SOURCE='d5c7954d6675460a17279a90cc731726e8a5f3ce37e7fe02f56bb30e85ef611b'
SLOTS=[0,11,8,9,13,5,4]
def step(a,b,x):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def attr(a,typ='value',n=1,dtype='f'):
    r=np.empty(len(a)*n,dtype);a.foreach_get(typ,r)
    return r if n==1 else r.reshape(-1,n)
def rest_mesh():
    mat=np.array(o.matrix_world)
    return (attr(m.vertices,'co',3)@mat[:3,:3].T+mat[:3,3])*1000.

oset=[o,s.objects['Hand.L'],s.objects['Hand.R'],s.objects['Sleeve | upper flounce.L'],s.objects['Sleeve | upper flounce.R'],s.objects['Dress | side cascade.L'],s.objects['Head and hair | connected shell'],s.objects['Tail | scales'],s.objects['Wing_R'],s.objects['Wing_L']]
rig=s.objects['Dragon Girl | Rig']
import bmesh
from collections import Counter
oset=oset[:6]+[s.objects[n] for n in ('Wrist | cuff and tassel.L','Wrist | cuff and tassel.R',
    '550 | Organza petal.L','550 | Organza petal.R','417 | Pearl silk underlap','417 | Halter eyes and pendants',
    'Shoe | ankle jewelry.L','Shoe | ankle jewelry.R')]
rig.data.pose_position='REST'
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
exports=[]
surface={}
user_mats=set()
for i,ob in enumerate(oset):
    ev=ob.evaluated_get(dg)
    geo=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
    geo.name=f'Transfer_{i:02d}'
    # Use an evaluated copy for body drape, skin correction, sleeve winding and hands.
    # Keep the deform layer. Do not merge coincident seams.
    copy=ob.copy()
    copy.data=geo
    copy.animation_data_clear()
    copy.modifiers.clear()
    copy.constraints.clear()
    copy.name='UV0_'+str(i).zfill(2)+'_'+ob.name.replace(' | ','_')
    trans=ev.matrix_world.copy()
    copy.parent=rig
    copy.matrix_parent_inverse=rig.matrix_world.inverted()
    copy.matrix_world=trans
    s.collection.objects.link(copy)
    bm=bmesh.new()
    bm.from_mesh(geo)
    if i==0:
        retired=[a for a in bm.faces if a.material_index==16]
        print('Omitting archived transparent anchors:',len(retired))
        bmesh.ops.delete(bm,geom=retired,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    # Only on the evaluated interchange copy: two exact coincident halves of
    # the original centre-front patch. Preserve the first face as in glTF.
    bm.verts.index_update()
    tri_seen={};duplicates=[]
    for face in bm.faces:
        key=tuple(sorted(v.index for v in face.verts))
        if key in tri_seen:
            assert face.material_index==tri_seen[key].material_index
            duplicates.append(face)
        else:tri_seen[key]=face
    if i==0:
        assert len(duplicates)==2
        assert {tuple(sorted(v.index for v in face.verts)) for face in duplicates}=={(2790,2816,2817),(2784,2790,2816)}
    else:assert not duplicates,(ob.name,len(duplicates))
    if duplicates:bmesh.ops.delete(bm,geom=duplicates,context='FACES_ONLY')
    bm.to_mesh(geo);bm.free();geo.update()
    assert len(geo.loops)==3*len(geo.polygons)
    if i==0:assert geo.attributes.get(MASK) and geo.uv_layers.get(UV)
    assert len([v for v in geo.vertices if not v.groups])==0
    xyz=attr(geo.vertices,'co',3)
    tris=attr(geo.loops,'vertex_index',1,'i').reshape(-1,3)
    slot=attr(geo.polygons,'material_index',1,'i')
    surface['q'+str(i)]=xyz
    surface['f'+str(i)]=tris
    surface['m'+str(i)]=slot
    print(copy.name,len(xyz),len(tris),len(geo.uv_layers),Counter(slot.tolist()),len(copy.vertex_groups))
    exports.append(copy)
    user_mats.update(geo.materials[j] for j in set(slot.tolist()))
print('UV sets',[(ob.name,[k.name for k in ob.data.uv_layers]) for ob in exports])
np.savez_compressed(work/'bind.npz',**surface)
idx={}
for mt in user_mats:
    nodes=mt.node_tree.nodes
    out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.target in {'CYCLES','ALL'})
    seen=set();lines=[]
    def rec(n):
        if n in seen:return
        seen.add(n)
        inp=[]
        for j,k in enumerate(n.inputs):
            if k.is_linked:
                link=k.links[0];inp.append(str(j)+' '+k.name+'='+link.from_node.name+'.'+link.from_socket.name)
            elif n.type=='MIX_SHADER' and j==0:inp.append('w='+str(k.default_value))
        lines.append(n.name+' '+n.type+' '+(n.node_tree.name if n.type=='GROUP' else (n.image.name if n.type=='TEX_IMAGE' and n.image else ''))+' : '+' '.join(inp))
        for k in n.inputs:
            if k.is_linked:rec(k.links[0].from_node)
    rec(out)
    idx[mt.name]=lines
(work/'portmat.json').write_text(json.dumps(idx,ensure_ascii=False,indent=1),'utf8')
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'stage.blend'),compress=False,check_existing=False,copy=True)
