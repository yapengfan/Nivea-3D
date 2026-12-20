"""Compare two releases at the saved Cycles resolution and sampling settings.
blender -b --factory-startup --disable-autoexec -P compare_cycles61.py -- a.blend b.blend new_folder
"""
import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
a,b,d=map(Path,args)
d.mkdir(parents=True,exist_ok=True)
frames=(1,465)
def pixels(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    v=np.empty(len(im.pixels),dtype=np.float32)
    im.pixels.foreach_get(v)
    bpy.data.images.remove(im)
    return np.rint(v.reshape(-1,4)[:,:3]*255).astype(np.int16)
def render(p,label):
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene;r=s.render
    assert r.engine=='CYCLES' and r.image_settings.file_format=='PNG'
    devices=bpy.context.preferences.addons['cycles'].preferences
    try:
        devices.compute_device_type='OPTIX';devices.refresh_devices()
        if any(v.type=='OPTIX' for v in devices.devices):
            for v in devices.devices:v.use=v.type=='OPTIX'
            s.cycles.device='GPU'
    except (TypeError,RuntimeError):pass
    info=dict(size=[r.resolution_x,r.resolution_y,r.resolution_percentage],fps=r.fps,samples=s.cycles.samples,engine=r.engine,denoise=s.cycles.use_denoising,device=s.cycles.device)
    print('SETTINGS',label,info,flush=True)
    for f in frames:
        s.frame_set(f)
        fn=d/(label+'-'+str(f)+'.png')
        if fn.exists():raise FileExistsError(fn)
        r.filepath=str(fn)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    return info
results={'original':render(a,'before'),'candidate':render(b,'after'),'frames':{}}
assert results['original']==results['candidate']
for f in frames:
    x=pixels(d/f'before-{f}.png');y=pixels(d/f'after-{f}.png')
    diff=np.abs(y-x)
    item={'pixel_count':len(x),'max_u8':int(diff.max()),'mean_u8':float(diff.mean()),'pixels_over_1':int((diff.max(axis=1)>1).sum()),'pixels_changed':int((diff.max(axis=1)>0).sum()),'rgb_original':hashlib.sha256(x.astype('uint8')).hexdigest(),'rgb_candidate':hashlib.sha256(y.astype('uint8')).hexdigest()}
    print('FRAME_DIFF',f,item,flush=True)
    results['frames'][str(f)]=item
(d/'cycles61.json').write_text(json.dumps(results,indent=2),encoding='utf8')
