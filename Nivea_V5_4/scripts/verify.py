"""Run with Blender -b Nivea_V5.4.blend --disable-autoexec --python-exit-code 1 -P scripts/verify.py.
Checks the live rig and eye drivers. Does not save the scene or render images.
"""
from hashlib import sha256
import json
import math
from pathlib import Path

import bpy
import numpy as np


def require(ok, *detail):
    if not ok:
        raise RuntimeError(" ".join(map(str, detail)))


def packed_textures(root):
    files = {}
    for image in bpy.data.images:
        if not image.packed_file:
            require(image.source != 'FILE' or not image.users, "Unpacked", image.name)
            continue
        rel = image.filepath.replace(chr(92), "/")
        name = rel.rsplit("/", 1)[-1]
        require(rel == "//textures/" + name and name not in files, "Texture path", image.name)
        path = root / "textures" / name
        require(len(image.packed_files) == 1 and path.is_file(), "Missing texture", name)
        data = image.packed_file.data
        require(data and path.read_bytes() == data, "Texture mismatch", name)
        files[name] = sha256(data).hexdigest()
    require(len(files) == 39, "Packed image count", len(files))
    return files


def check_driver(owner, path, source, blink):
    curve = owner.animation_data.drivers.find(path)
    require(curve and not curve.mute and curve.is_valid, "Missing or invalid driver", owner.name, path)
    driver = curve.driver
    require(driver.type == 'SCRIPTED' and driver.is_simple_expression and len(driver.variables) == 1,
            "Expected a single safe expression", owner.name, path)
    var = driver.variables[0]
    target = var.targets[0]
    require(var.type == 'SINGLE_PROP' and target.id == source and target.data_path == blink.path_from_id('value'),
            "Wrong blink source", owner.name, path)


def inspect_lid(obj, side, rig, source, blink, channels):
    mesh = obj.data
    name = obj.name
    require(any(m.type == 'ARMATURE' and m.object == rig and m.show_viewport and m.show_render
                for m in obj.modifiers), "Head follow", name)
    head = obj.vertex_groups['Head'].index
    require(len(mesh.vertices) and all(any(g.group == head and abs(g.weight-1) < 1e-6 for g in v.groups)
                                      for v in mesh.vertices), "Head weights", name)
    keys = mesh.shape_keys
    for key, kind in [('Blink 50', 'half'), ('Blink 100', 'full')]:
        block = keys.key_blocks[key]
        path = block.path_from_id('value')
        require(not block.mute and len(block.data) == len(mesh.vertices), "Shape key", name, key)
        check_driver(keys, path, source, blink)
        channels.append((keys, path, kind, name))

    mat = obj.active_material
    nt = mat.node_tree
    aperture = 'aperture' in name
    liner = 'eyeliner' in name
    uv_names = ['Eye', 'Close 50', 'Close 100'] if aperture else (['Eye'] if liner else [])
    for uv in uv_names:
        layer = mesh.uv_layers[uv]
        a = np.empty(len(mesh.loops)*2, dtype='f')
        layer.uv.foreach_get('vector', a)
        require(len(a) and np.isfinite(a).all() and np.ptp(a.reshape(-1, 2), axis=0).min() > 1e-6,
                "UV coordinates", name, uv)
        require(any(n.type == 'UVMAP' and n.uv_map == uv and n.outputs[0].is_linked for n in nt.nodes),
                "Unconnected UV", name, uv)
    if uv_names:
        require(any(n.type == 'TEX_IMAGE' and n.image and n.image.packed_file and n.inputs[0].is_linked
                    and n.outputs[0].is_linked for n in nt.nodes), "Image node", name)
    sockets = []
    if liner:
        require('Eyeliner return' in mesh.attributes, "Eyeliner mask", name)
        fade = next(n for n in nt.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD')
        require(fade.inputs[0].is_linked and fade.outputs[0].is_linked, "Liner return", name)
        sockets.append((fade.inputs[1], 'fade'))
    if aperture:
        for uv, kind in [('Close 50', 'first_uv'), ('Close 100', 'full')]:
            mix = next(n for n in nt.nodes if n.type == 'MIX_RGB' and n.inputs[2].is_linked
                       and getattr(n.inputs[2].links[0].from_node, 'uv_map', '') == uv)
            require(mix.inputs[1].is_linked and mix.outputs[0].is_linked, "UV blend", name, uv)
            sockets.append((mix.inputs[0], kind))
    for socket, kind in sockets:
        path = socket.path_from_id('default_value')
        check_driver(nt, path, source, blink)
        channels.append((mat, path, kind, name))
    return dict(vertices=len(mesh.vertices), uv_checked=uv_names, shape_drivers=2, material_drivers=len(sockets))


def verify():
    scene = bpy.context.scene
    rig = scene.objects['Dragon Girl | Rig']
    root = Path(bpy.data.filepath).parent
    source = scene.objects['Head and hair | connected shell'].data.shape_keys
    markers = sorted((m.frame, m.name) for m in scene.timeline_markers)
    require((scene.frame_start, scene.frame_end, scene.render.fps) == (1, 616, 24), "Timeline")
    require(len(rig.data.bones) == 199 and 'Head' in rig.data.bones, "Rig")
    require(len(markers) == len(set(f for f, _ in markers)) == 6, "Expected six timeline segments")
    require(len(bpy.data.actions) == 9, "Expected eight actions plus the shared camera action")
    lids = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith('Lid | ')]
    require(len(lids) == 8, "Lid objects", len(lids))
    report = dict(blend=Path(bpy.data.filepath).name, blender=bpy.app.version_string,
                  bones=len(rig.data.bones), action_datablocks=len(bpy.data.actions), fps=scene.render.fps,
                  frames=616, segments=markers, textures_sha256=packed_textures(root), lids={})
    scene.frame_set(1)
    channels = {'L': [], 'R': []}
    blinks = {side: source.key_blocks['Stretch | Blink.' + side] for side in channels}
    for side in channels:
        for section in ('VRM aperture', 'VRM 02 | eyeliner', 'Mucosa', 'Inset'):
            obj = scene.objects['Lid | ' + section + '.' + side]
            report['lids'][obj.name] = inspect_lid(obj, side, rig, source, blinks[side], channels[side])

    graph = bpy.context.evaluated_depsgraph_get()
    rig_hash = sha256()
    matrices = np.empty(199 * 16, dtype='f')
    errors = dict(half=0., full=0., first_uv=0., fade=0.)
    history = {side: [] for side in channels}
    for frame in range(1, 617):
        scene.frame_set(frame)
        rig.evaluated_get(graph).pose.bones.foreach_get('matrix', matrices)
        require(np.isfinite(matrices).all(), "Invalid pose", frame)
        rig_hash.update(matrices)
        for side, items in channels.items():
            v = blinks[side].value
            require(-1e-6 <= v <= 1.000001, "Blink range", side, frame, v)
            history[side].append(v)
            expected = dict(half=min(2*v, 2-2*v), full=max(0, 2*v-1), first_uv=min(1, 2*v),
                            fade=-min(1, max(0, (v-.38)*2.9)))
            for owner, path, kind, name in items:
                data = owner.evaluated_get(graph).node_tree if isinstance(owner, bpy.types.Material) else owner
                value = data.path_resolve(path)
                err = abs(value - expected[kind])
                require(math.isfinite(err) and err < 1e-5, "Driver mismatch", frame, name, kind, value, expected[kind])
                errors[kind] = max(errors[kind], err)
    report['rig_matrix_sha256'] = rig_hash.hexdigest()
    report['max_driver_error'] = errors
    report['eyes'] = {}
    for side, values in history.items():
        require(min(values) < .01 and max(values) > .99, "Incomplete blink", side)
        report['eyes'][side] = dict(drivers=len(channels[side]), minimum=min(values), maximum=max(values),
                                    active_frames=sum(v > 1e-6 for v in values),
                                    samples={str(f): values[f-1] for f in (1, 41, 42, 465, 616)})
    report['status'] = 'PASS'
    out = root / 'checks' / 'eyes.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + chr(10), encoding='utf-8')
    print("PASS checks/eyes.json | 616 frames, 6 segments, 199 bones, 39 packed textures, 8 lids, 22 drivers",
          rig_hash.hexdigest()[:12], flush=True)


if __name__ == '__main__':
    previous = bpy.context.scene.frame_current
    try:
        verify()
    finally:
        bpy.context.scene.frame_set(previous)
