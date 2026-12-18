"""Additional checks for wrist tassels against moving fabric. Run with -- report.json [--sample] [--apply]."""
import bpy
import json
import numpy as np
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree


def vertices(obj):
    v = np.empty((len(obj.data.vertices), 3), np.float32)
    obj.data.vertices.foreach_get('co', v.ravel())
    m = np.asarray(obj.matrix_world)
    return v @ m[:3, :3].T + m[:3, 3]


def faces(obj, material=None):
    tri = obj.data.loop_triangles
    ids = np.empty((len(tri), 3), np.int32)
    tri.foreach_get('vertices', ids.ravel())
    if material is not None:
        ids = ids[[t.material_index == material for t in tri]]
    return ids


def overlaps(a, b):
    va, fa = a
    vb, fb = b
    bound = va[fa].reshape(-1, 3)
    triangles = vb[fb]
    take = ((triangles.max(1) >= bound.min(0)) & (triangles.min(1) <= bound.max(0))).all(1)
    if not take.any():
        return 0
    t1 = BVHTree.FromPolygons(va.tolist(), fa.tolist(), all_triangles=True)
    idx, inv = np.unique(fb[take], return_inverse=True)
    t2 = BVHTree.FromPolygons(vb[idx].tolist(), inv.reshape(-1, 3).tolist(), all_triangles=True)
    return len(t1.overlap(t2))


def scan(frames):
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    source = {'skirt': ('GPT_Body_Hair_Costume', 5),
              'sleeve.R': ('GPT_Body_Hair_Costume', 6),
              'sleeve.L': ('Dress | side cascade.L', None)}
    pairs = []
    for side in ['L', 'R']:
        source['wrist.' + side] = ('Wrist | cuff and tassel.' + side, None)
        source['cord.' + side] = ('418 | Silk trim • Wrist | cuff and tassel.' + side, None)
        source['edge.' + side] = ('417 | Piping • cascade.' + side, None)
        for panel in ('sleeve.', 'edge.'):
            for piece in ('wrist.', 'cord.'):
                pairs.append((piece + side, panel + side))
            pairs.append((panel + side, 'skirt'))
    faces_cache = {k: faces(scene.objects[name].evaluated_get(deps), mat) for k, (name, mat) in source.items()}
    hits = {a+' / '+b: {} for a, b in pairs}
    for frame in frames:
        scene.frame_set(frame)
        geo = {k: (vertices(scene.objects[name].evaluated_get(deps)), faces_cache[k]) for k, (name, _) in source.items()}
        for a, b in pairs:
            count = overlaps(geo[a], geo[b])
            if count:
                hits[a+' / '+b][frame] = count
    print([(k, len(v), min(v), max(v), max(v.values())) for k,v in hits.items() if v], flush=True)
    return {'frames': len(frames), 'contacts': hits}


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    if '--apply' in args:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        sys.dont_write_bytecode = True
        import motion
        motion.apply()
    frames = range(1, 617, 10 if '--sample' in args else 1)
    Path(args[0]).write_text(json.dumps(scan(frames), indent=2), encoding='utf8')
