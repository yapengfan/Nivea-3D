"""Round-trip glTF in Blender. The full native scene supplies only the stage, lighting and camera."""
import sys,bpy,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from layout615 import NAMES
from mathutils import Matrix,Vector
import numpy as np
argv=sys.argv[sys.argv.index('--')+1:]
U=Path(argv[0]);s=bpy.context.scene
assert s.get('Nivea Version')=='6.15'
old=set(s.objects);oldacts=set(bpy.data.actions)
for ob in old:
    if ob.type in {'MESH','CURVE','ARMATURE'}:
        if ob.animation_data:
            for d in ob.animation_data.drivers:
                if d.data_path in ('hide_render','hide_viewport'):d.mute=True
        ob.hide_render=True
        if ob.type=='MESH':ob.name='Source '+ob.name
s.frame_set(0)
assert bpy.ops.import_scene.gltf(filepath=str(U/'Nivea_V6.15.glb'),import_pack_images=True,merge_vertices=False,guess_original_bind_pose=True,bone_heuristic='BLENDER')=={'FINISHED'}
new=[o for o in s.objects if o not in old]
act=[a for a in bpy.data.actions if a not in oldacts]
meshes=[o for o in new if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
print('ids',[(o.name,o.get('part')) for o in meshes[:4]],'aux',[(o.name,len(o.data.vertices)) for o in new if o.type=='MESH' and o not in meshes])
for ob in new:
    if ob.type=='MESH' and ob not in meshes:ob.hide_render=True
root=next(o for o in new if o.type=='ARMATURE')
tris=sum(len(o.data.loop_triangles) for o in meshes)
print('Meshes',len(meshes),tris,'bones',len(root.data.bones),'actions',len(act),[a.name for a in act[:8]],flush=True)
print('NLA',[(t.name,t.mute) for t in root.animation_data.nla_tracks],root.animation_data.action,flush=True)
for ob in new:
    if not ob.parent:ob.matrix_world=Matrix.Rotation(math.pi/2,4,'Z')@ob.matrix_world
s.frame_set(0)
bpy.context.view_layer.update()
print('bound',len([o for o in meshes if any(m.type=='ARMATURE' for m in o.modifiers)]),'morph',len([o for o in meshes if o.data.shape_keys]),flush=True)
print('Arm',root.name,'matrix',np.round(np.array(root.matrix_world),3).tolist())
for ii in (0,19,89,90,91):
    o=next((o for o in meshes if o.get('part')==ii or o.name.startswith(NAMES[ii])),None)
    if o is None:continue
    print(ii,len(o.data.vertices),np.round(np.array([o.matrix_world@Vector(v) for v in o.bound_box]).mean(0),4),o.parent.name if o.parent else None)
k=next(o for o in meshes if o.name.startswith(NAMES[90])).data.shape_keys
print('eyes',len(k.key_blocks),k.animation_data.action,len(k.animation_data.nla_tracks),k.key_blocks[1].slider_min,flush=True)
assert len(meshes)==92 and tris==json.loads((U/'glb.json').read_text("utf8"))['triangles'] and len(root.data.bones)==199
assert len(act)>=6
if len(argv)>1:
    code=(Path(__file__).parent/'render615.py').read_text(encoding='utf8')
    setup=code[code.index('def render('):code.index("want=lambda")]
    folder=Path(argv[1]);tag='round';exec(setup)
    s.frame_set(0)
    render(s,'face',(.155,-.01343,.36),0,.179,870,620,10,.0)
    render(s,'front',(.081,-.013,.012),0,1.145,820,1190,12,0)
    s.frame_set(42)
    render(s,'blink',(.152,-.01343,.36),0,.209,750,535,9,0)
print('Finished',flush=True)
