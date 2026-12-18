"""Optional local heel seating. Run after feet60.apply()."""
import bpy

def apply():
    s=bpy.context.scene
    s.frame_set(1)
    ob=s.objects['GPT_Body_Hair_Costume']
    keyname='600 | Heel contact'
    keys=ob.data.shape_keys
    if keyname in keys.key_blocks: return
    assert len(ob.data.vertices)==7022 and 'Pump' in ob.data.materials[7].name
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    vertices={v for face in mesh.polygons if face.material_index==7 for v in face.vertices}
    points={i:mesh.vertices[i].co.copy() for i in vertices if mesh.vertices[i].co.x < .080 and mesh.vertices[i].co.z<-.455}
    sole=min(mesh.vertices[i].co.z for i in vertices)
    assert -.50002 < sole < -.499 and -.487<min(q.z for q in points.values())<-.483
    key=ob.shape_key_add(name=keyname,from_mix=False)
    for i,p in points.items():
        if p.z<-.480: newz=sole
        else: newz=p.z+.45*(p.z+.455)
        key.data[i].co.z+=newz-p.z
    key.value=1.
    ob.data.update()
    bpy.context.view_layer.update()
    print('Heel seats',len(points),'contact level',sole)
