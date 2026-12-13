"""Run in the new file, giving the 4.14 baseline after --. Read only."""
from pathlib import Path
import bpy,sys,hashlib
from mathutils.bvhtree import BVHTree
import numpy as np
def buf(pool,field,n,dt='f'):
    a=np.empty(len(pool)*n,dt)
    pool.foreach_get(field,a)
    return a
def digest(*args):return hashlib.sha256(buf(*args)).digest()
def snapshot(new):
    s=bpy.context.scene;s.frame_set(1)
    h=s.objects['Head and hair | connected shell']; rig=s.objects['Dragon Girl | Rig']
    keys=h.data.shape_keys.key_blocks
    roots=[o for o in s.objects if o.type=='MESH']
    assert len(bpy.data.actions)==8 and len(rig.data.bones)==199
    assert len(bpy.data.armatures)==1 and not bpy.data.libraries
    assert (s.frame_start,s.frame_end)==(1,616)
    state={}
    for o in roots:
        m=o.data
        state[o.name+'/topology']=digest(m.loops,'vertex_index',1,'i'),digest(m.polygons,'loop_start',1,'i'),digest(m.edges,'vertices',2,'i')
        state[o.name+'/uv']=[(a.name,digest(a.uv,'vector',2)) for a in m.uv_layers]
        if not o.name.startswith('Blossom |'):state[o.name+'/basis']=digest(m.vertices,'co',3)
        state[o.name+'/weights']=hashlib.sha256(np.array([(v.index,g.group,g.weight) for v in m.vertices for g in v.groups if o.vertex_groups[g.group].name in rig.data.bones],dtype='f')).digest()
        if m.shape_keys:
            for k in m.shape_keys.key_blocks:state[o.name+'/'+k.name]=digest(k.data,'co',3)
    for o in [*s.objects,*bpy.data.shape_keys,*[x.node_tree for x in bpy.data.materials if x.node_tree]]:
        if o.animation_data:
            bad=[d.data_path for d in o.animation_data.drivers if not d.is_valid]
            assert not bad,(o.name,bad)
    if new:
        assert len(roots)==75
        assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
        fresh=[(im.name,im.size[:]) for im in bpy.data.images if im.name.startswith(('415','V415','4.15'))]
        print('new maps',fresh,flush=True)
        d=buf(keys['415 | Soft jaw • 颊线微收'].data,'co',3)-buf(keys[0].data,'co',3)
        assert np.all(d[2::3]==0) and np.max(abs(d))<.00073
        assert np.max(abs(d[1::3]))>.0007
        graph=bpy.context.evaluated_depsgraph_get()
        for ob in roots:
            if ob.name.startswith('Blossom |'):
                me=ob.evaluated_get(graph).data
                faces=[p.vertices[:] for p in me.polygons]
                b=BVHTree.FromPolygons([v.co for v in me.vertices],faces)
                assert not [(i,j) for i,j in b.overlap(b) if i<j and not set(faces[i])&set(faces[j])],ob.name
    dg=bpy.context.evaluated_depsgraph_get()
    motion=hashlib.sha256()
    face=hashlib.sha256()
    for f in range(1,617):
        s.frame_set(f)
        motion.update(buf(rig.evaluated_get(dg).pose.bones,'matrix',16))
        face.update(np.array([k.value for k in keys if not k.name.startswith('415 |')],dtype='f'))
        for name in ['Mouth | vermilion border','Mouth | recess, tooth arc and tongue']:
            e=s.objects[name].evaluated_get(dg)
            face.update(buf(e.data.vertices,'co',3))
        if new:
            for name in ['Blossom | Occipital','Clasp | Silk foundation']:
                a=s.objects[name].evaluated_get(dg)
                assert np.isfinite(buf(a.data.vertices,'co',3)).all()
    state['motion']=motion.digest();state['face']=face.digest()
    print('frames',616,'rig',motion.hexdigest()[:12],'face',face.hexdigest()[:12],flush=True)
    return state
current=snapshot(True)
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),use_scripts=False,load_ui=False)
prior=snapshot(False)
diff=[name for name,data in prior.items() if current.get(name)!=data]
assert not diff,diff
print('PASS | all existing topology, UV, bone weights, original shapes, rig motion, face and speech preserved.')
