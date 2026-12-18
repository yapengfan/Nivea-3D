"""Compare the actual rigs, mesh data, original UV layers and all 616 animation frames."""
from pathlib import Path
import bpy
import sys
import numpy as np
from hashlib import sha256
def buf(pool,field,n,dt='f'):
    a=np.empty(len(pool)*n,dt)
    pool.foreach_get(field,a)
    return a
def digest(*args):return sha256(buf(*args)).digest()

def snapshot():
    s=bpy.context.scene;s.frame_set(1)
    h=s.objects['Head and hair | connected shell'];rig=s.objects['Dragon Girl | Rig']
    keys=h.data.shape_keys.key_blocks
    roots=[o for o in s.objects if o.type=='MESH']
    assert len([a for a in bpy.data.actions ])==9 and len(rig.data.bones)==199
    assert (s.frame_start,s.frame_end)==(1,616)
    state={'actions':sorted(a.name for a in bpy.data.actions),'bones':[b.name for b in rig.data.bones]}
    for o in roots:
        m=o.data
        state[o.name+'/materials']=[m.name if m else '' for m in m.materials],digest(m.polygons,'material_index',1,'i')
        state[o.name+'/topology']=digest(m.loops,'vertex_index',1,'i'),digest(m.polygons,'loop_start',1,'i'),digest(m.edges,'vertices',2,'i')
        for a in m.uv_layers:state[o.name+'/uv/'+a.name]=digest(a.uv,'vector',2)
        state[o.name+'/basis']=digest(m.vertices,'co',3)
        state[o.name+'/modifiers']=[(v.name,v.type) for v in o.modifiers if v.name != '510 | Soften underarm on lift']
        state[o.name+'/weights']=sha256(repr([(v.index,o.vertex_groups[g.group].name,g.weight) for v in m.vertices for g in v.groups if o.vertex_groups[g.group].name != '510 | Axillary fold']).encode()).digest()
        if m.shape_keys:
            for k in m.shape_keys.key_blocks:state[o.name+'/'+k.name]=digest(k.data,'co',3)
        if o.name.startswith(('417 |','418 |')):
            assert any(mo.type=='ARMATURE' and mo.object==rig for mo in o.modifiers),o.name
            assert all(any(g.weight>0. and o.vertex_groups[g.group].name in rig.data.bones for g in v.groups) for v in m.vertices),o.name
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    dg=bpy.context.evaluated_depsgraph_get()
    motion=sha256();face=sha256();clasps=sha256()
    rails=[o for o in roots if o.name.startswith('417 | Piping')]
    error=0.
    for f in range(1,617):
        s.frame_set(f)
        motion.update(buf(rig.evaluated_get(dg).pose.bones,'matrix',16))
        face.update(np.array([k.value for k in keys],dtype='f'))
        for name in ['Mouth | vermilion border','Mouth | recess, tooth arc and tongue','Head and hair | connected shell']:
            e=s.objects[name].evaluated_get(dg)
            face.update(buf(e.data.vertices,'co',3))
        for name in ['Blossom | Waist.L','Blossom | Waist.R','Blossom | Temple.L','Blossom | Armlet.L','Blossom | Armlet.R']:
            clasps.update(np.ascontiguousarray(s.objects[name].matrix_world,dtype='f'))
        if f%10==1 or f in (42,169,365,555,616):
            for r in rails:
                pp=buf(r.evaluated_get(dg).data.vertices,'co',3).reshape((-1,8,3)).mean(1)
                orig=buf(r.parent.evaluated_get(dg).data.vertices,'co',3).reshape((-1,3))
                ids=buf(r.data.attributes['417 | Rail index'].data,'value',1,'i')[::8]
                dist=np.linalg.norm(pp-orig[ids],axis=1)
                if r.name.endswith('cascade.R') and '520 | Cord seat.R' in r.data.shape_keys.key_blocks:
                    key=r.data.shape_keys.key_blocks['520 | Cord seat.R']
                    moved=np.linalg.norm(buf(key.data,'co',3).reshape((-1,8,3))[:,0]-buf(key.relative_key.data,'co',3).reshape((-1,8,3))[:,0],axis=1)>1e-6
                    assert int(moved.sum())<=42 and float(dist[moved].max())<.0013
                    dist=dist[~moved]
                error=max(error,float(dist.max()))
    for o in [*s.objects,*bpy.data.shape_keys]:
        if o.animation_data:
            bad=[d.data_path for d in o.animation_data.drivers if not d.is_valid]
            assert not bad,(o.name,bad)
    state.update(motion=motion.digest(),face=face.digest(),clasps=clasps.digest())
    print(Path(bpy.data.filepath).name, len(roots),'meshes / 616 frames. Rig', motion.hexdigest()[:12],'head',face.hexdigest()[:12],'clasps',clasps.hexdigest()[:12],'edge error',error,flush=True)
    assert error<.00001,error
    print('Triangle count',sum(len(o.data.loop_triangles) for o in roots),'Packed images',len([im for im in bpy.data.images if im.packed_file]),flush=True)
    return state
current=snapshot()
for path in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),use_scripts=False,load_ui=False)
    prior=snapshot()
    diff=[name for name,data in prior.items() if current.get(name)!=data]
    assert not diff,diff
    print('PASS',len(prior),'checks',flush=True)
    current=prior

