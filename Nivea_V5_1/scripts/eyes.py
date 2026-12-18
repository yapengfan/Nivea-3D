"""Refine two existing Nivea eye maps in the original 48 texel/mm blink space."""
import bpy
import numpy as np


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0., 1.)
    return t * t * (3. - 2. * t)


def bell(x, width):
    return np.exp(-np.square(x / width))


def glaze(layer, color, amount):
    layer += (np.asarray(color, np.float32) / 255. - layer) * amount[..., None]


def violet(atlas):
    # Work only within the original two iris footprints. Keep the eye masks exact.
    for side in (-1, 1):
        center = -1.21 + side * 22.02
        left = int((40 + center - 7.5) * 48)
        zone = atlas[336:1024, left:left + 720, :3]
        x = ((np.arange(left, left + 720, dtype='f') + .5) / 48 - 40 - center) / 7.39
        y = ((np.arange(336, 1024, dtype='f')[:, None] + .5) / 48 + 346 - 362.24) / 8.37
        r = (abs(x)**2.24 + abs(y)**2.24)**(1 / 2.24)
        angle = np.arctan2(y, x * side)
        pupil = np.hypot(x * (7.39 / .914), y * (8.37 / 1.684))
        area = soft(r, .992, .928) * soft(pupil, .96, 1.14)
        # Upper lid shadow and diffuse lavender reflected from below.
        color = zone.copy()
        glaze(color, (56, 33, 91), .45 * soft(y, -.14, .435))
        glaze(color, (171, 123, 190), .18 * bell(y + .21, .63))
        glaze(color, (249, 215, 255), .24 * bell(y + .73, .20))
        # Short, interrupted fibres taper toward a slightly scalloped iris collarette.
        phase = angle + .013 * np.sin(7 * angle + 3 * r) + .008 * np.sin(18 * angle - r)
        collar = .355 + .018 * np.cos(11 * angle) + .014 * np.sin(19 * angle)
        depth = soft(r, .19, .41) * soft(r, .95, .61) * (.78 - .39 * soft(y, 0., .42))
        shadow = bell(np.sin(47 * phase + .34 * np.sin(19 * phase) - r), .32)
        lights = bell(np.sin(66 * phase + 1.84 * r), .39)
        loose = soft(np.sin(23 * phase + 4.6 * r), -.75, .63)
        glaze(color, (64, 37, 112), depth * shadow * (.057 + .11 * loose))
        glaze(color, (241, 220, 254), depth * lights * (.102 + .15 * (1 - loose)))
        glaze(color, (78, 47, 127), .26 * bell(r - collar + .027, .065))
        glaze(color, (234, 204, 253), .31 * bell(r - collar - .01, .017) * loose * soft(y, .42, .08))
        # Preserve the lower rim even where the aperture clips the iris.
        glaze(color, (95, 67, 142), .235 * bell(r - .925, .070))
        glaze(color, (248, 219, 250), .37 * bell(r - .832, .018) * soft(y, -.01, -.47))
        zone += (color - zone) * area[..., None]
        # Same pupil diameter, with a mauve reflected edge at the lower pole.
        glaze(zone, (41, 22, 68), .87 * soft(pupil, 1.02, .87) * soft(y, -.24, .07))
        glaze(zone, (120, 82, 164), .56 * soft(pupil, .98, .74) * soft(y, -.03, -.21))
        glaze(zone, (254, 220, 251), .7 * bell(pupil - 1.035, .047) * soft(y, -.03, -.18))
        # A common light direction in the two eyes, with a soft penumbra.
        for dx, dy, rx, ry, turn, strength in [
                (-.311, .304, .094, .077, .14, 1.), (-.153, .36, .034, .029, .0, .91),
                (.377, -.307, .065, .024, -.44, .89), (.47, -.231, .022, .019, .0, .78),
                (-.432, -.436, .027, .035, .5, .75), (-.56, .227, .084, .014, .24, .35),
                (.598, -.437, .018, .063, .58, .51), (.51, -.554, .013, .035, .74, .46)]:
            u, v = x - dx, y - dy
            radius = np.hypot((u + turn * v) / rx, (v - turn * u) / ry)
            shine = .31 * bell(radius, 2.3) + .75 * soft(radius, 1.17, .72)
            glaze(zone, (255, 250, 255), np.clip(shine * strength, 0., 1.) * area)


def flicks(atlas):
    # Only green drives the tapered lower lashes. Sample the original rim to
    # anchor the new tips even along its curved outer third.
    for side in (-1, 1):
        for a, outward, drop, width, peak in (
                (25.8, .4, .71, .117, .64), (28.18, .62, 1.04, .158, .87),
                (29.82, .76, .93, .15, .83), (31.21, .87, .70, .128, .76)):
            x = 48 * (40 - 1.21 + side * a)
            start = int(x - 60)
            anchor = int(np.argmax(atlas[300:650, int(x), 1])) + 300
            patch = atlas[anchor - 70:anchor + 10, start:start + 120, 1]
            z = np.arange(-70, 10, dtype='f')[:, None] / 48.
            u = (np.arange(start, start + 120, dtype='f') + .5 - x) * side / 48.
            t = np.clip((.09 - z) / drop, 0., 1.)
            arc = outward * (.56 * t + .44 * t**2)
            w = width * (1 - .82 * t)
            taper = soft(abs(u - arc), w + .052, w - .042)
            ink = peak * taper * soft(t, 0., .12) * soft(t, 1., .77)
            np.maximum(patch, ink, out=patch)
    line = atlas[280:710, :, 1]
    line += .41 * line * (1 - line)


def apply():
    for key, draw in [('413 | Violet iris pair', violet),
                      ('415 | Lilac water • lower lashes and crease', flicks)]:
        old = bpy.data.images[key]
        if old.get('V51 pigment'):
            continue
        width, height = old.size
        assert (width, height) == (3840, 1536) and old.alpha_mode == 'CHANNEL_PACKED'
        values = np.empty((height, width, 4), 'f')
        old.pixels.foreach_get(values.ravel())
        draw(values)
        replacement = bpy.data.images.new('V51 pigment', width=width, height=height, alpha=True)
        replacement.colorspace_settings.name = old.colorspace_settings.name
        replacement.alpha_mode = old.alpha_mode
        replacement.pixels.foreach_set(values.ravel())
        replacement.update()
        replacement.pack()
        replacement.filepath_raw = old.filepath
        replacement.packed_files[0].filepath = old.filepath
        replacement['V51 pigment'] = True
        old.user_remap(replacement)
        bpy.data.images.remove(old)
        replacement.name = key
    bpy.context.view_layer.update()
