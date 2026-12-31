import bpy, numpy as np, sys, os, math, json
from collections import Counter, defaultdict
from mathutils import Vector, Matrix
from pathlib import Path
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'scripts'))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()

def inventory():
    rows=[]
    for o in s.objects:
        if o.type not in ['MESH','CURVE','FONT','SURFACE']:continue
        e=o.evaluated_get(dg)
        raw=o.data if o.type=='MESH' else None
        me=e.to_mesh()
        mm=np.array(e.matrix_world)
        v=np.array([v.co[:] for v in me.vertices]).reshape(-1,3)@mm[:3,:3].T+mm[:3,3]
        b=np.round([v.min(0)*1000,v.max(0)*1000],3).tolist() if len(v) else []
        r=dict(name=o.name,kind=o.type,coll=[col.name for col in o.users_collection],parent=o.parent.name if o.parent else '',view=bool(o.visible_get()),render=not o.hide_render,bbox_mm=b,verts=len(me.vertices),polys=len(me.polygons),tris=len(me.loop_triangles),base_tris=len(raw.loop_triangles) if raw else 0,base_faces=len(raw.polygons) if raw else 0,base_vertices=len(raw.vertices) if raw else 0,by_material=dict(Counter(me.materials[t.material_index].name if len(me.materials) else '_' for t in me.loop_triangles)),modifiers=[(m.type,m.name,m.show_viewport,m.show_render) for m in o.modifiers])
        rows.append(r);e.to_mesh_clear()
    return rows
def counts(rows):
    return {k:sum(o[k] for o in rows) for k in ['verts','polys','tris','base_tris','base_faces','base_vertices']}
if __name__=='__main__':
    rows=inventory()
    for i,r in enumerate(rows): print(i,r['base_tris'],r['tris'],int(r['view']),int(r['render']),r['name'])
    print('SCENE',len(rows),counts(rows))
    (base/'checks').mkdir(exist_ok=True)
    (base/'checks'/'inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
