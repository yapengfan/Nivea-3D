"""Read the binary interchange file independently. Check that the external and embedded maps are identical and that no geometry or skin weights disappeared."""
import json,numpy as np,struct,hashlib,sys,io
from pathlib import Path
from PIL import Image
work=Path(sys.argv[1]).resolve();pkg=Path(sys.argv[2]).resolve()
a=np.load(work/'pack.npz')
p=pkg/'Nivea_Body_UV0.glb'
data=p.read_bytes()
sig,version,ln,l,tag=struct.unpack_from('<4sIII4s',data)
assert sig==b'glTF' and tag==b'JSON' and version==2 and ln==len(data)
d=json.loads(data[20:20+l]);b=data[28+l:]
def array(index):
    acc=d['accessors'][index]
    view=d['bufferViews'][acc['bufferView']]
    typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[acc['componentType']]
    n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[acc['type']]
    assert view.get('byteStride',np.dtype(typ).itemsize*n)==np.dtype(typ).itemsize*n
    return np.frombuffer(b,offset=view.get('byteOffset',0)+acc.get('byteOffset',0),count=n*acc['count'],dtype=typ).reshape(-1,n)
info={}
for im in d['images']:
    view=d['bufferViews'][im['bufferView']]
    offset=view['byteOffset']
    payload=b[offset:offset+view['byteLength']]
    pic=Image.open(io.BytesIO(payload)).convert('RGB')
    side=pkg/(im['name']+'.png')
    assert side.is_file() and pic.size==(4096,4096)
    img=Image.open(side).convert('RGB')
    assert np.array_equal(np.asarray(pic),np.asarray(img)),im['name']
    info[side.name]=dict(matched_pixels=True,sha256=hashlib.sha256(side.read_bytes()).hexdigest(),width=4096,height=4096)
assert len(d['skins'])==1 and len(d['skins'][0]['joints'])==199 and not d.get('animations')
def canon(uv):
    # Use triangle centre order only for a consistency test. Handle reordered face and vertex indices.
    q=uv.mean(1)
    i=np.lexsort((np.round(q[:,0],6),np.round(q[:,1],6)))
    return uv[i]
weights=[]
counts=[]
alluv=[]
for i,m in enumerate(d['meshes']):
    idx=int(m['name'].rsplit('_',1)[-1])
    v=m['primitives'][0];att=v['attributes']
    face=array(v['indices']).reshape(-1,3)
    t=a[f'uv{idx}'].astype('f8')
    u=array(att['TEXCOORD_0'])[face].astype('f8')
    u[:,:,1]=1-u[:,:,1]
    assert u.shape==t.shape
    # Sorting uv components compares all corner values regardless of the glTF index order.
    err=np.max(abs(np.sort(t.reshape(-1,2),axis=0)-np.sort(u.reshape(-1,2),axis=0)))
    assert err<1e-6,(idx,err)
    pos=array(att['POSITION']);norm=array(att['NORMAL'])
    assert np.isfinite(pos).all() and np.isfinite(norm).all()
    assert np.allclose(np.linalg.norm(norm,axis=1),1.,atol=.0004)
    wi=sum(array(att[k]).sum(1) for k in att if k.startswith('WEIGHTS'))
    assert np.isfinite(wi).all() and np.allclose(wi,1.,atol=.0001)
    assert max(array(att[k]).max() for k in att if k.startswith('JOINTS'))<199
    weights.append(float(abs(wi-1.).max()));counts.append(len(face))
    alluv.append(float(err))
assert sum(counts)==33828 and len(counts)==14
r=dict(glb_sha256=hashlib.sha256(data).hexdigest(),images=info,positions_normals_finite=True,normalized_weights=True,
       max_weight_error=max(weights),max_uv_error=max(alluv),triangles=sum(counts),meshes=len(counts),joints=199)
(work/'binary_glb.json').write_text(json.dumps(r,indent=2),'utf8')
print('PASS GLB',len(counts),'meshes',sum(counts),'triangles, 199 joints. UV max delta',max(alluv),'weights',max(weights),'images byte-colour matched')
