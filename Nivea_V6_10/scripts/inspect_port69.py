"""Direct unmodified glTF export diagnostic. Supply a V6.9 blend, then -- <new folder>."""
import sys, json, bpy, hashlib
import numpy as np
from pathlib import Path
from hashlib import sha256
work=Path(sys.argv[sys.argv.index('--')+1]).resolve(); work.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(work))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
bpy.context.view_layer.update()
BODY='GPT_Body_Hair_Costume'
o=s.objects[BODY]
m=o.data
UV='6100 | Dorsal silk'
MASK='6100 | Back coverage'
SOURCE='d5c7954d6675460a17279a90cc731726e8a5f3ce37e7fe02f56bb30e85ef611b'
SLOTS=[0,11,8,9,13,5,4]
def step(a,b,x):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def attr(a,typ='value',n=1,dtype='f'):
    r=np.empty(len(a)*n,dtype);a.foreach_get(typ,r)
    return r if n==1 else r.reshape(-1,n)

bpy.ops.object.select_all(action='DESELECT')
o.select_set(True);bpy.context.view_layer.objects.active=o
js=work/'raw69.glb'
opt=dict(filepath=str(js),use_selection=True,export_format='GLB',export_animations=False,export_skins=False,export_apply=False)
bpy.ops.export_scene.gltf(**opt)
data=js.read_bytes()
d=json.loads(data[20:20+int.from_bytes(data[12:16],'little')]); res=[]
for mt in d['materials']:
  pbr=mt.get('pbrMetallicRoughness',{})
  res.append([mt.get('name'),pbr.get('baseColorTexture',{}).get('index'),pbr.get('metallicRoughnessTexture',{}).get('index'),mt.get('normalTexture',{}).get('index')])
(work/'raw_report.json').write_text(json.dumps(dict(materials=res,images=[i.get('name','')for i in d.get('images',[])],uv=[tuple(n for n in p['attributes'] if 'TEXCOORD' in n) for p in d['meshes'][0]['primitives']]),ensure_ascii=False,indent=1),'utf8')
print('BASIC glTF test',len(d['materials']),'materials',len(d.get('images',[])),'images')
print(*res,sep='\n')
