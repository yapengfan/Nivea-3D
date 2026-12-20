"""Package PNG frames from render60.py in order. No source blend is needed.

blender -b --factory-startup --python-exit-code 1 -P encode59.py -- frames glance.mp4 417 520
blender -b --factory-startup --python-exit-code 1 -P encode59.py -- test stills.mp4 --frames 417,465,481 --fps 1
"""
import argparse
import struct
import sys
from pathlib import Path

import bpy


def dimensions(path):
    with path.open('rb') as f:
        header = f.read(24)
        f.seek(-8, 2)
        if header[:8] != b'\x89PNG\r\n\x1a\n' or f.read(4) != b'IEND':
            raise ValueError(f'Incomplete PNG frame: {path.name}')
        return struct.unpack('>II', header[-8:])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('start', type=int, nargs='?', default=1)
    p.add_argument('end', type=int, nargs='?', default=616)
    p.add_argument('--frames', help='Comma separated frame numbers override the range')
    p.add_argument('--fps', type=int, default=24)
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    folder = a.directory.resolve()
    out = a.output.resolve()
    if out.exists():
        raise FileExistsError(out)
    ids = ([int(x) for x in a.frames.split(',')] if a.frames
           else list(range(a.start, a.end+1)))
    if not ids or out.suffix.lower() != '.mp4' or a.fps < 1:
        p.error('Use an .mp4 file, positive fps and nonempty frame sequence.')
    files = [folder / f'nivea_{n:04d}.png' for n in ids]
    sizes = {dimensions(path) for path in files}
    if len(sizes) != 1:
        raise ValueError(f'Inconsistent input image sizes: {sizes}')
    w, h = sizes.pop()
    if w % 2 or h % 2:
        raise ValueError('H.264 export requires even dimensions.')
    out.parent.mkdir(exist_ok=True, parents=True)
    # The PNG files already have their display transform baked in.
    s = bpy.data.scenes.new('Portrait assembly')
    bpy.context.window.scene = s
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.sequencer_colorspace_settings.name = 'sRGB'
    s.frame_start, s.frame_end = 1, len(files)
    r = s.render
    r.use_sequencer = True
    r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = w, h
    r.fps, r.fps_base = a.fps, 1.
    ed = s.sequence_editor_create()
    strip = ed.strips.new_image('Portrait', str(files[0]), 1, 1)
    for f in files[1:]:
        strip.elements.append(f.name)
    strip.duration = len(files)
    r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'HIGH'
    r.ffmpeg.audio_codec = 'NONE'
    r.filepath = str(out)
    s.frame_set(1)
    bpy.ops.render.render(animation=True, scene=s.name)
    if not out.is_file() or out.stat().st_size < 1000:
        raise RuntimeError('Video file not created.')
    print('Encoded', out, len(files), 'frames', w, h, r.fps, 'fps')


if __name__ == '__main__':
    main()
