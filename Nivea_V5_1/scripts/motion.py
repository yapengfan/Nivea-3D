"""Additional local sleeve clearance for crossed-arm gestures."""
import bpy
import numpy as np


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def add_correction(obj, offset, source, name):
    keys = obj.data.shape_keys
    basis = np.empty(offset.shape, np.float32)
    keys.reference_key.data.foreach_get('co', basis.ravel())
    key = obj.shape_key_add(name=name, from_mix=False)
    key.data.foreach_set('co', (basis + offset).astype(np.float32).ravel())
    driver = key.driver_add('value').driver
    driver.type = 'AVERAGE'
    variable = driver.variables.new()
    variable.type = 'SINGLE_PROP'
    target = variable.targets[0]
    target.id_type = 'KEY'
    target.id = source.id_data
    target.data_path = source.path_from_id('value')
    return key


def apply():
    bpy.context.scene.frame_set(1)
    for side, sign in [('L', 1), ('R', -1)]:
        obj = bpy.data.objects['Dress | side cascade.L' if side == 'L' else 'GPT_Body_Hair_Costume']
        key = obj.data.shape_keys.key_blocks['422 | Sleeve • across.' + side]
        basis = np.empty((len(obj.data.vertices), 3), np.float32)
        obj.data.shape_keys.reference_key.data.foreach_get('co', basis.ravel())
        mat = np.array(obj.matrix_world)
        x, y, z = ((basis @ mat[:3, :3].T + mat[:3, 3]) * 1000).T
        zone = np.ones(len(basis))
        if side == 'R':
            zone[:] = 0
            for face in obj.data.polygons:
                if face.material_index == 6:
                    zone[list(face.vertices)] = 1
        # Move the free flap inboard of the cuff, tapering the fold into the unaltered train.
        factor = zone * smooth(66, 178, x) * smooth(-85, 20, z) * smooth(130, 70, z)
        offset = np.zeros_like(basis)
        offset[:, 0] = -.030 * factor
        offset[:, 1] = -sign * .010 * factor
        offset[:, 2] = (-.055 if side == 'L' else -.034) * factor
        name = '510 | Cuff clearance.' + side
        driven = add_correction(obj, offset, key, name)
        rail = bpy.data.objects['417 | Piping • cascade.' + side]
        indices = np.empty(len(rail.data.vertices), np.int32)
        rail.data.attributes['417 | Rail index'].data.foreach_get('value', indices)
        add_correction(rail, offset[indices], driven, name)
        if side == 'R':
            # During the hand-to-heart transition the wrist crosses the hem briefly.
            # Use local elbow flexion to ease the leading edge inwards.
            offset[:] = 0
            offset[:, 1] = .011 * factor
            name = '510 | Heart gesture • wrist.R'
            transition = add_correction(obj, offset, key, name)
            curve = transition.id_data.animation_data.drivers.find(transition.path_from_id('value'), index=0)
            driver = curve.driver
            variable = driver.variables[0]
            variable.type = 'TRANSFORMS'
            variable.name = 'bend'
            target = variable.targets[0]
            target.id = bpy.data.objects['Dragon Girl | Rig']
            target.bone_target = 'Forearm.R'
            target.transform_type = 'ROT_X'
            target.rotation_mode = 'XYZ'
            target.transform_space = 'LOCAL_SPACE'
            driver.type = 'SCRIPTED'
            driver.expression = 'min(max((-bend-0.08)*4,0),1)'
            add_correction(rail, offset[indices], transition, name)
    bpy.context.view_layer.update()


