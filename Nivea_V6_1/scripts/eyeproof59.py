"""Read only. blender -b new.blend --disable-autoexec --python-exit-code 1 -P eyeproof59.py -- old.blend
Compare source data rather than a posed expression. The active facial action may change.
For the two iris materials only, trace the V5.9 gaze offset upstream to verify
the original closed-lid blend still feeds the original image on the same socket.
"""
from hashlib import sha256
from pathlib import Path
import sys
import bpy
import numpy as np


def raw(pool, prop, width=1, dtype='f'):
    values = np.empty(len(pool)*width, dtype)
    if len(values):
        pool.foreach_get(prop, values)
    return sha256(values).digest()


def digest(x):
    return sha256(repr(x).encode('utf8')).hexdigest()


def action_signature(a):
    data = [([(s.identifier, s.handle) for s in a.slots], a.use_frame_range,
             a.frame_start, a.frame_end, a.use_cyclic)]
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                data.append((layer.name, strip.type, bag.slot_handle))
                for f in bag.fcurves:
                    p = f.keyframe_points
                    data.append((f.data_path, f.array_index, f.extrapolation, f.auto_smoothing, f.mute,
                                 [m.type for m in f.modifiers], raw(f.sampled_points, 'co', 2),
                                 [raw(p, k, 2) for k in ('co', 'handle_left', 'handle_right')],
                                 [raw(p, k) for k in ('amplitude', 'back', 'period')],
                                 [raw(p, k, 1, 'i') for k in ('interpolation', 'easing', 'type',
                                                             'handle_left_type', 'handle_right_type')]))
    return digest(data)


def drivers(owner):
    curves = owner.animation_data.drivers if owner.animation_data else []
    rows = []
    for f in curves:
        d = f.driver
        variables = [(v.name, v.type, [(t.id_type, t.id.name if t.id else None, t.data_path,
                                      t.bone_target, t.transform_space, t.transform_type, t.rotation_mode)
                                      for t in v.targets]) for v in d.variables]
        rows.append((f.data_path, f.array_index, f.mute, d.type, d.expression, d.use_self,
                     variables, [m.type for m in f.modifiers], raw(f.keyframe_points, 'co', 2)))
    return sorted(rows)


def material_signature(m):
    tree = m.node_tree
    gaze = {n.name for n in tree.nodes if n.name.startswith('590 | Gaze')}
    links = [(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier,
              l.is_muted) for l in tree.links if not ({l.from_node.name, l.to_node.name} & gaze)]
    if gaze:
        assert m.name in ('540 | Fixed iris.L', '540 | Fixed iris.R')
        assert not any(hasattr(tree.nodes[name], 'image') for name in gaze)
        exits = [l for l in tree.links if l.from_node.name in gaze and l.to_node.name not in gaze]
        assert len(exits) == 1
        end = exits[0]
        assert end.to_node.type == 'TEX_IMAGE' and end.to_socket.identifier == 'Vector' and not end.is_muted
        stack, visited, sources = [end.from_node], set(), set()
        while stack:
            node = stack.pop()
            if node.name in visited:
                continue
            visited.add(node.name)
            for socket_in in node.inputs:
                for wire in socket_in.links:
                    assert not wire.is_muted
                    if wire.from_node.name in gaze:
                        stack.append(wire.from_node)
                    else:
                        assert wire.from_node.type == 'MIX_RGB'
                        sources.add((wire.from_node.name, wire.from_socket.identifier))
        assert len(sources) == 1
        src = sources.pop()
        links.append((*src, end.to_node.name, end.to_socket.identifier, False))
        print(m.name, 'verified original iris path through', len(visited), 'gaze nodes')
    driven = [d for d in drivers(tree) if not any(d[0].startswith('nodes["'+name+'"].') for name in gaze)]
    animated = {r[0] for r in driven}
    def socket(s):
        v = getattr(s, 'default_value', None)
        if v is not None and s.path_from_id('default_value') in animated:
            v = 'driven'
        return s.identifier, (tuple(v) if v is not None and not isinstance(v, (str, float, int)) else v)
    nodes = []
    for n in tree.nodes:
        if n.name in gaze:
            continue
        settings = [(k, getattr(n, k)) for k in (
            'uv_map', 'from_instancer', 'attribute_name', 'attribute_type', 'operation', 'use_clamp',
            'blend_type', 'use_alpha', 'extension', 'interpolation', 'projection', 'projection_blend',
            'target', 'is_active_output') if hasattr(n, k)]
        if hasattr(n, 'color_ramp'):
            c = n.color_ramp
            settings.append((c.interpolation, c.color_mode, c.hue_interpolation,
                            [(e.position, tuple(e.color)) for e in c.elements]))
        if hasattr(n, 'image'):
            settings.append(n.image.name if n.image else None)
        nodes.append((n.name, n.bl_idname, n.mute, settings, list(map(socket, n.inputs)), list(map(socket, n.outputs))))
    return digest((m.use_backface_culling, m.surface_render_method, sorted(nodes), sorted(links),
                   drivers(m), driven))


def keys(o):
    return [(k.name, k.relative_key.name, k.interpolation, k.vertex_group, k.mute, k.slider_min,
             k.slider_max, raw(k.data, 'co', 3)) for k in o.data.shape_keys.key_blocks]


def snapshot():
    s = bpy.context.scene
    s.frame_set(1)
    meshes = [o for o in s.objects if o.type == 'MESH']
    eyes = [o for o in meshes if o.name.startswith('Lid | ')]
    images = [im for im in bpy.data.images if im.packed_file]
    mats = {m for o in eyes for m in o.data.materials}
    assert (len(eyes), len(mats), len(images), len(meshes)) == (8, 6, 44, 99)
    out = {}
    for im in images:
        assert len(im.packed_files) == 1
        out['image/'+im.name] = digest((tuple(im.size), im.colorspace_settings.name, im.alpha_mode,
                                        sha256(im.packed_file.data).hexdigest()))
    for a in bpy.data.actions:
        out['action/'+a.name] = action_signature(a)
    for o in meshes:
        m = o.data
        out['mesh/'+o.name] = digest((raw(m.vertices, 'co', 3), raw(m.edges, 'vertices', 2, 'i'),
                raw(m.loops, 'vertex_index', 1, 'i'), raw(m.polygons, 'loop_start', 1, 'i'),
                m.uv_layers.active_index, [(u.name, u.active_render, raw(u.uv, 'vector', 2)) for u in m.uv_layers]))
        if o not in eyes:
            continue
        tag = 'eye/'+o.name+'/'
        out[tag+'shape'] = digest((keys(o), m.shape_keys.use_relative))
        out[tag+'drivers'] = digest([drivers(owner) for owner in (o, m, m.shape_keys)])
        out[tag+'bind'] = digest((o.parent.name if o.parent else None, o.parent_type, o.parent_bone,
             list(map(tuple, o.matrix_basis)), o.hide_render, o.hide_viewport,
             [(a.name, a.type, a.show_viewport, a.show_render, a.object.name, a.vertex_group,
               a.use_vertex_groups, a.use_bone_envelopes, a.use_deform_preserve_volume) for a in o.modifiers],
             [(g.name, g.index) for g in o.vertex_groups], [(v.index, g.group, g.weight)
                                                          for v in m.vertices for g in v.groups]))
        out[tag+'surface'] = digest(([(slot.name, slot.link) for slot in o.material_slots],
             raw(m.polygons, 'material_index', 1, 'i'), raw(m.polygons, 'use_smooth', 1, '?'),
             raw(m.corner_normals, 'vector', 3), [(a.name, a.domain, a.data_type, raw(a.data, 'value'))
                for a in m.attributes if a.data_type == 'FLOAT' and not a.name.startswith('.')]))
    head = s.objects['Head and hair | connected shell']
    out['eye/head-controls'] = digest([r for r in keys(head) if r[0].startswith(('Stretch | Blink.', '413 | Eye'))])
    for mat in mats:
        out['material/'+mat.name] = material_signature(mat)
    print(Path(bpy.data.filepath).name, len(meshes), 'meshes,', len(eyes), 'eye objects,', len(mats),
          'eye materials,', len(images), 'packed images,', len(bpy.data.actions), 'actions')
    return out


if __name__ == '__main__':
    reference = str(Path(sys.argv[sys.argv.index('--')+1]).resolve())
    after = snapshot()
    bpy.ops.wm.open_mainfile(filepath=reference, use_scripts=False, load_ui=False)
    before = snapshot()
    diffs = [k for k in sorted(before) if before[k] != after.get(k)]
    assert not diffs, ('Changed / missing', diffs)
    assert all(x.startswith('action/') for x in after.keys()-before.keys())
    for section in ('eye', 'material', 'image', 'mesh', 'action'):
        rows = sorted((k,v) for k,v in before.items() if k.startswith(section+'/'))
        print(section, len(rows), 'matching signatures', digest(rows))
    print('PASS V5.9 B-prime meshes, original eye nodes and drivers, packed images, base geometry, UVs, original actions')
    print('Additional actions:', sorted(after.keys()-before.keys()))
