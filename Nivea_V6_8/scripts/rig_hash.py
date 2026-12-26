import json
import sys
from hashlib import sha256
from pathlib import Path

import bpy
import numpy as np

RIG = "Dragon Girl | Rig"
FRAMES = (1, 42, 60, 169, 265, 371, 465, 580)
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
