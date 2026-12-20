"""Read-only Nivea 6.1 comparison for Blender 5.3.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P verify61.py -- original.blend candidate.blend diff.json

The two .blend files are opened without running embedded scripts. This compares
source data, the active Cycles shader path and six viewport deformation samples.
It does not render, write preferences or save Blender files.
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

import bpy
import numpy as np

RIG = "Dragon Girl | Rig"
FRAMES = (60, 169, 265, 371, 465, 580)
TOLERANCE = 1e-6  # world space, Blender units


def digest(value):
    return sha256(repr(value).encode("utf-8")).hexdigest()


def array(pool, key, width=1, dtype="f"):
    a = np.empty(len(pool) * width, dtype)
    if a.size:
        pool.foreach_get(key, a)
    return a


def raw(*args):
    return sha256(array(*args)).digest()


def action_hash(a):
    data = [([(s.identifier, s.handle) for s in a.slots], a.use_frame_range,
             a.frame_start, a.frame_end, a.use_cyclic)]
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                data.append((layer.name, strip.type, bag.slot_handle))
                for f in bag.fcurves:
                    p = f.keyframe_points
                    data.append((f.data_path, f.array_index, f.extrapolation, f.auto_smoothing, f.mute,
                                 [m.type for m in f.modifiers], raw(f.sampled_points, "co", 2),
                                 [raw(p, k, 2) for k in ("co", "handle_left", "handle_right")],
                                 [raw(p, k) for k in ("amplitude", "back", "period")],
                                 [raw(p, k, 1, "i") for k in ("interpolation", "easing", "type",
                                                             "handle_left_type", "handle_right_type")]))
    return digest(data)


def controls(owner, nodes=None):
    anim = owner.animation_data
    if not anim:
        return []
    paths = [n.path_from_id() + "." for n in nodes] if nodes is not None else None
    items = []
    for f in anim.drivers:
        if paths is not None and not any(f.data_path.startswith(p) for p in paths):
            continue
        d = f.driver
        variables = [(v.name, v.type, [(t.id.name if t.id else None, t.data_path, t.bone_target,
                      t.transform_space, t.transform_type) for t in v.targets]) for v in d.variables]
        items.append((f.data_path, f.array_index, f.mute, d.type, d.expression, variables))
    return sorted(items)


def node_socket(s):
    v = getattr(s, "default_value", None)
    if isinstance(v, bpy.types.ID):
        v = (v.bl_rna.identifier, v.name)
    elif v is not None and not isinstance(v, (str, int, float)):
        try:
            v = tuple(v)
        except TypeError:
            v = str(v)
    return s.identifier, v


def shader_hash(tree, group=False):
    """Trace only links upstream of the active Cycles output. Ignore UI placement
    and ALL versus CYCLES target labels when both select the same network."""
    if not tree:
        return None
    if group:
        out = next((n for n in tree.nodes if n.type == "GROUP_OUTPUT" and n.is_active_output), None)
    else:
        out = tree.get_output_node("CYCLES")
    if not out:
        return None
    incoming = {}
    for link in tree.links:
        if not link.is_muted:
            incoming.setdefault(link.to_node.name, []).append(link)
    todo = [out]
    seen, links = {}, []
    while todo:
        n = todo.pop()
        if n.name in seen:
            continue
        seen[n.name] = n
        for link in incoming.get(n.name, ()):
            links.append((link.from_node.name, link.from_socket.identifier,
                          "@output" if n == out else n.name, link.to_socket.identifier))
            todo.append(link.from_node)

    data = []
    for n in seen.values():
        params = [(k, getattr(n, k)) for k in (
            "uv_map", "from_instancer", "attribute_name", "attribute_type", "layer_name",
            "operation", "use_clamp", "blend_type", "use_alpha", "extension", "interpolation",
            "projection", "projection_blend", "data_type", "mode", "space", "invert",
            "noise_dimensions", "wave_type", "bands_direction", "distribution", "subsurface_method",
            "clamp_factor", "clamp_result", "vector_type", "gradient_type") if hasattr(n, k)]
        for k in ("image", "object"):
            ref = getattr(n, k, None)
            if ref:
                params.append((k, ref.name))
        if hasattr(n, "color_ramp"):
            c = n.color_ramp
            params.append((c.interpolation, c.color_mode, c.hue_interpolation,
                           [(e.position, tuple(e.color)) for e in c.elements]))
        if hasattr(n, "mapping") and hasattr(n.mapping, "curves"):
            c = n.mapping
            params.append((c.extend, [[(tuple(p.location), p.handle_type)
                                       for p in curve.points] for curve in c.curves]))
        if n.type == "GROUP" and n.node_tree:
            params.append(("group", shader_hash(n.node_tree, True)))
        data.append(("@output" if n == out else n.name, n.bl_idname, n.mute, params,
                     list(map(node_socket, n.inputs)), list(map(node_socket, n.outputs))))
    return digest((sorted(data), sorted(links), controls(tree, seen.values())))


def mesh_hashes(o):
    m = o.data
    base = digest((raw(m.vertices, "co", 3), raw(m.edges, "vertices", 2, "i"),
                   raw(m.loops, "vertex_index", 1, "i"), raw(m.polygons, "loop_start", 1, "i"),
                   raw(m.polygons, "material_index", 1, "i"), raw(m.polygons, "use_smooth", 1, "?"),
                   [(slot.name, slot.link) for slot in o.material_slots]))
    uv = digest((m.uv_layers.active_index, [(u.name, u.active_render, raw(u.uv, "vector", 2))
                                           for u in m.uv_layers]))
    sk = m.shape_keys
    shape = digest(([(k.name, k.relative_key.name if k.relative_key else None, k.vertex_group,
                      k.mute, k.interpolation, raw(k.data, "co", 3)) for k in sk.key_blocks],
                    controls(sk))) if sk else None
    bind = digest((o.parent.name if o.parent else None, o.parent_type, o.parent_bone, o.hide_render,
                   [(g.name, g.index) for g in o.vertex_groups], controls(o),
                   [[(g.group, g.weight) for g in v.groups] for v in m.vertices],
                   [(m.name, m.type, m.show_render) for m in o.modifiers if m.show_render]))
    return base, uv, shape, bind


def poses(scene, meshes):
    """World positions from the viewport dependency graph, in vertex order."""
    result = {}
    for frame in FRAMES:
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        frame_data = {}
        for o in meshes:
            if o.hide_render or not o.visible_get():
                continue
            obj = o.evaluated_get(graph)
            coords = array(obj.data.vertices, "co", 3).reshape(-1, 3)
            matrix = np.asarray(obj.matrix_world, dtype=np.float32)
            frame_data[o.name] = coords @ matrix[:3, :3].T + matrix[:3, 3]
        result[frame] = frame_data
    return result


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    s.frame_set(1)
    r = s.objects[RIG]
    meshes = sorted((o for o in s.objects if o.type == "MESH"), key=lambda x: x.name)
    parts = {key: {} for key in ("mesh", "uv", "shape", "binding")}
    for o in meshes:
        for key, val in zip(("mesh", "uv", "shape", "binding"), mesh_hashes(o)):
            if val is not None:
                parts[key][o.name] = val
    parts["image"] = {i.name: digest((i.colorspace_settings.name, i.alpha_mode,
                      [sha256(p.packed_file.data).hexdigest() for p in i.packed_files]))
                      for i in bpy.data.images if i.packed_file}
    parts["action"] = {a.name: action_hash(a) for a in bpy.data.actions}
    parts["bones"] = {b.name: digest((b.parent.name if b.parent else None, b.use_connect,
                      b.use_deform, tuple(b.head_local), tuple(b.tail_local),
                      list(map(tuple, b.matrix_local)), b.inherit_scale)) for b in r.data.bones}
    ad = r.animation_data
    strips = [(tr.name, tr.mute, tr.is_solo, st.name, st.mute, st.action.name if st.action else None,
               st.frame_start, st.frame_end, st.action_frame_start, st.action_frame_end, st.scale,
               st.repeat, st.blend_type, st.extrapolation, st.influence, st.blend_in, st.blend_out)
              for tr in ad.nla_tracks for st in tr.strips]
    parts["rig"] = {r.name: digest((ad.use_nla, ad.action.name if ad.action else None,
                                    controls(r), strips, s.frame_start, s.frame_end,
                                    s.render.fps, s.render.fps_base))}
    parts["cycles"] = {}
    for prefix, pool in (("material", bpy.data.materials), ("world", bpy.data.worlds),
                         ("light", bpy.data.lights)):
        for item in pool:
            if item.node_tree:
                parts["cycles"][prefix + "/" + item.name] = shader_hash(item.node_tree)
    info = dict(file=path.name, counts={k: len(v) for k, v in parts.items()},
                strips=[dict(track=t[0], action=t[5], start=t[6], end=t[7]) for t in strips],
                hashes={k: digest(sorted(v.items())) for k, v in parts.items()})
    print(path.name, info["counts"], "NLA", len(strips), flush=True)
    return parts, info, poses(s, meshes)


def compare_positions(old, new):
    summary = {}
    for frame, a in old.items():
        b = new[frame]
        layout = sorted(a.keys() ^ b.keys())
        errors = {}
        for name in sorted(a.keys() & b.keys()):
            if a[name].shape != b[name].shape:
                layout.append(name)
            else:
                delta = float(np.max(np.abs(a[name] - b[name]), initial=0.0))
                if np.isfinite(delta):
                    errors[name] = delta
                else:
                    layout.append(name)
        worst = max(errors.values(), default=0.0)
        summary[frame] = dict(ok=bool(errors) and not layout and worst <= TOLERANCE,
                              meshes=len(errors), vertices=sum(len(a[k]) for k in errors),
                              max_abs_world_delta=worst, visibility_or_layout_changes=layout,
                              above_tolerance={k: v for k, v in errors.items() if v > TOLERANCE})
    return summary


def main():
    original, candidate, output = [Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]]
    if output.suffix.lower() != ".json" or original == candidate or output in (original, candidate):
        raise ValueError("Specify two distinct .blend inputs and a .json report")
    a, old, pa = snapshot(original)
    b, new, pb = snapshot(candidate)
    changed = {k: sorted(n for n in a[k] if n not in b[k] or a[k][n] != b[k][n]) for k in a}
    added = {k: sorted(b[k].keys() - a[k].keys()) for k in a}
    samples = compare_positions(pa, pb)
    expected = {"mesh": 99, "image": 44, "bones": 199, "action": 18}
    baseline = all(old["counts"][k] == v for k, v in expected.items()) and len(old["strips"]) == 6
    ok = (baseline and not any(changed.values()) and all(row["ok"] for row in samples.values())
          and not any(v for k, v in added.items() if k not in {"image", "cycles"}))
    results = dict(ok=ok, baseline_expected=baseline, original=old, candidate=new, changed_or_missing=changed,
                   added=added, viewport_position_tolerance=TOLERANCE, sample_frames=samples)
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS" if ok else "REVIEW", output.name, flush=True)
    if not ok:
        raise RuntimeError("Review the differences in " + output.name)


if __name__ == "__main__":
    main()