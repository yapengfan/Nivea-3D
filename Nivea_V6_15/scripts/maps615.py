"""Pack the Cycles RGB and alpha/roughness/metallic passes into standard UV0 PNGs.
The empty moat is extended from the nearest valid texel. Active dye is kept byte-for-byte.
"""
from pathlib import Path
import json,sys,shutil
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
from layout615 import *
U=Path(sys.argv[1]);src=Path(sys.argv[2]);dst=U/'maps';dst.mkdir(exist_ok=True)
for n in ['611_Amethyst.png','611_Mulberry.png']:shutil.copyfile(src/n,dst/n)
for g in sys.argv[3:] or SIZES:
    name='Nivea_'+g+'_'
    r=U/'raw'
    rgb=np.array(Image.open(r/(name+'BaseColor.png')).convert('RGB'))
    aux=np.array(Image.open(r/(name+'RMA.png')).convert('RGB'))
    mask=np.load(U/('mask'+g+'.npy'))[::-1]
    valid=rgb.any(2)|aux.any(2)
    for k in [rgb,aux]:assert k.shape==(4096,4096,3)
    print(g,'missing',int((mask&~valid).sum()),'transparent texels',int((mask&(aux[:,:,0]<128)).sum()),flush=True)
    assert not (mask&~valid).any()
    pad=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    rgb=rgb[pad[0],pad[1]]
    aux=aux[pad[0],pad[1]]
    del pad
    alpha=aux[:,:,0].copy();aux[:,:,0]=255
    use_rgba=(alpha[mask]<249).any() and g in ('Jewel','Satin')
    img=Image.fromarray(np.dstack([rgb,alpha]) if use_rgba else rgb)
    img.save(dst/(name+'BaseColor.png'),compress_level=5)
    Image.fromarray(aux).save(dst/(name+'ORM.png'),compress_level=5)
    val=json.loads((U/('pack'+g+'.json')).read_text(encoding='utf8'))
    val.update(missing_texels=int((mask&~valid).sum()),alpha=bool(use_rgba),texels_below_50pct_alpha=int((mask&(alpha<128)).sum()))
    print(g,'ready',img.mode,flush=True)
    (U/('report'+g+'.json')).write_text(json.dumps(val,indent=2),'utf8')
    del rgb,aux,alpha,img
