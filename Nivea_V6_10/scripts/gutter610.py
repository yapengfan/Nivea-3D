"""Blender atlas gutter synthesis for low resolution mip levels. Keep all baked pixels byte-identical."""
import sys,bpy,numpy as np,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0]);pkg=Path(args[1])
mask=np.load(work/'valid_mask.npy')
def pull_push(color,valid):
    if valid.all():return color
    h,w=valid.shape
    if h==1:raise ValueError('empty map')
    rgb=color.reshape(h//2,2,w//2,2,3).sum(axis=(1,3))
    weight=valid.reshape(h//2,2,w//2,2).sum(axis=(1,3))
    rgb/=np.maximum(weight,1)[:,:,None]
    low=pull_push(rgb,weight>0)
    # Smoothly extrapolate the surrounding colour into the unoccupied area.
    y,x=np.where(~valid)
    ax=(x.astype('f')-.5)*.5;ay=(y.astype('f')-.5)*.5
    px=np.floor(ax).astype('i');py=np.floor(ay).astype('i')
    dx=(ax-px).astype('f')[:,None];dy=(ay-py).astype('f')[:,None]
    xx=(px+1).clip(0,w//2-1);yy=(py+1).clip(0,h//2-1)
    px=px.clip(0,w//2-1);py=py.clip(0,h//2-1)
    color[y,x]=((1.-dx)*low[py,px]+dx*low[py,xx])*(1.-dy)+((1.-dx)*low[yy,px]+dx*low[yy,xx])*dy
    return color
for k,name in enumerate(['Nivea_Body_BaseColor_4K.png','Nivea_Body_ORM_4K.png']):
    if len(args)>2 and str(k) not in args[2:]:continue
    f=pkg/name
    raw=work/'pre_bleed'
    raw.mkdir(exist_ok=True)
    im=bpy.data.images.load(str(f),check_existing=False)
    im.colorspace_settings.name='Non-Color' if k else 'sRGB'
    assert im.size[:]==(4096,4096)
    buf=np.empty(4096*4096*4,'f')
    im.pixels.foreach_get(buf)
    pix=buf.reshape(4096,4096,4)
    assert np.isfinite(pix).all()
    valid=pix[:,:,0]>.000001
    print('UNFILLED',int((~valid).sum()),'on mesh',int((~valid&mask).sum()),flush=True)
    assert np.all(valid[mask])
    if valid.all():continue
    (raw/name).write_bytes(f.read_bytes())
    rgb=pix[:,:,:3]
    pull_push(rgb,valid)
    pix[:,:,3]=1.
    assert rgb[:,:,0].min()>0.
    im.pixels.foreach_set(buf)
    im.update()
    im.file_format='PNG'
    im.filepath_raw=str(f)
    im.save()
    del pix,valid,buf,rgb
    bpy.data.images.remove(im)
    print('READY',f,flush=True)
