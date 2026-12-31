from pathlib import Path
from PIL import Image
import numpy as np, json, sys
root=Path(sys.argv[1]); w=Path(sys.argv[2])
mask=np.load(w/'valid_mask.npy')[::-1]
info={}
for path in sorted(root.glob('Nivea_Body_*.png')):
  if len(sys.argv)>3 and sys.argv[3] not in path.name:continue
  a=np.asarray(Image.open(path).convert('RGB'))
  orig=np.asarray(Image.open(w/'pre_bleed'/path.name).convert('RGB'))
  changed=np.any(orig!=a,axis=2)
  diff=int((changed&mask).sum())
  assert not diff,(diff,path.name)
  valid=orig[:,:,0]!=0
  assert not (changed&valid).any(),path.name
  assert a[:,:,0].min()>0
  if 'ORM' in path.name:assert np.all(a[:,:,0]==255)
  print('Extended',changed.sum(),'on model',diff)
  rgb=a[mask,:3]
  qs=np.percentile(rgb, [0,.01,1,10,50,90,99,100],axis=0)
  i=dict(gutter_texels=int(changed.sum()),changed_covered_texels=diff,mode=Image.open(path).mode,dimensions=list(a.shape),pixels=len(rgb),black=int(np.sum(np.all(rgb<32,axis=1))),pink=int(np.sum((rgb[:,0]>232)&(rgb[:,1]<28)&(rgb[:,2]>231))),range=qs.tolist())
  print(path.stem,i['mode'],i['black'],'black',i['pink'],'error pink',np.rint(qs).astype('i').tolist(),flush=True)
  info[path.stem]=i
(w/'mapstats.json').write_text(json.dumps(info,indent=2),'utf8')
