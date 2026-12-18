"""Additional narrow-phase tests at long panel / forearm attachments, including sewn edges."""
import bpy
from pathlib import Path
import sys,json
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from motion_check import vertices, faces

def record(frames):
    scene=bpy.context.scene
    deps=bpy.context.evaluated_depsgraph_get()
    body=scene.objects['GPT_Body_Hair_Costume']
    items={}
    def evaluated(obj):
        return vertices(obj.evaluated_get(deps))
    def tree(points,tri):
        return BVHTree.FromPolygons(points.tolist(),tri.tolist(),all_triangles=True)
    for side,sign in [('L',1),('R',-1)]:
        scene.frame_set(1)
        drape=body if side=='R' else scene.objects['Dress | side cascade.L']
        edge=scene.objects['417 | Piping • cascade.'+side]
        x,y,z=vertices(body).T*1000.
        keep=((y+12.2)*sign>74)&(z>36)&(z<161)
        skin=faces(body,11)
        arm=skin[keep[skin].all(1)]
        panel=faces(drape,6 if side=='R' else None)
        tube=faces(edge)
        for frame in frames:
            scene.frame_set(frame)
            bvh=tree(evaluated(body),arm)
            for label,obj,tri in [('panel',drape,panel),('trim',edge,tube)]:
                name=label+'.'+side
                items.setdefault(name,{})[frame]=len(bvh.overlap(tree(evaluated(obj),tri)))
    return dict(file=Path(bpy.data.filepath).name,frames=frames,
        measurement='Intersecting pairs of triangles, includes shared boundaries, fixed trim, hidden contacts and garment attachments.',pairs=items)

if __name__=='__main__':
    frames=[1,101,169,231,235,242,266,342,361,435,444,465,560]
    report=record(frames)
    print(report)
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2),encoding='utf8')
