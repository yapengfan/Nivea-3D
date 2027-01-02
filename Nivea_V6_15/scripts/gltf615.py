"""Animated Nivea transfer / glTF 2.0. One root, four influences, skinned facial elements and baked corrective morphs."""
from pathlib import Path
from layout615 import *
from credit615 import CREDIT,SCOPE,URL
from parts615 import SETS,TIPS
import sys,numpy as np,json,struct,hashlib
from scipy.spatial.transform import Rotation as R
U=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.parent.mkdir(exist_ok=True,parents=True)
read=lambda n:json.loads((U/(n+'.json')).read_text('utf8'))
p=read('binding')
m=np.load(U/'bind.npz');w=np.load(U/'weights.npz');poses=np.load(U/'transforms.npz');d=np.load(U/'correctives.npz')
atlas={group:np.load(U/('pack'+group+'.npz')) for group in SIZES}
# Source axes are +X front and Z up. Deliver +Z front and +Y up.
axis=np.eye(4)[[1,2,0,3]]
def conv(x):return np.ascontiguousarray(x[...,[1,2,0]],'f')
node=[];materials=[];views=[];access=[];images=[];textures=[];meshes=[];clips=[]
binary=bytearray()
doc={'asset':{'version':'2.0','generator':'Nivea 6.15 | atelier, Blender 5.3.1','extras':{'originalCharacterDesign':CREDIT,'designAttributionOnly':SCOPE,'designLicenseURL':URL}},
 'scene':0,'scenes':[{'name':'Nivea 6.15','nodes':[]}],'nodes':node,'skins':[],'meshes':meshes,'materials':materials,
 'images':images,'textures':textures,'samplers':[{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}],'animations':clips,
 'accessors':access,'bufferViews':views,'extensionsUsed':['KHR_materials_unlit']}
def view(data,target=None):
    binary.extend(b'\0'*(-len(binary)%4))
    v={'buffer':0,'byteOffset':len(binary),'byteLength':len(data)}
    if target:v['target']=target
    views.append(v);binary.extend(data);return len(views)-1
def acc(x,kind=None,bounds=False,target=None):
    ar=np.asarray(x)
    assert np.isfinite(ar).all()
    if ar.dtype.kind=='f':ar=np.ascontiguousarray(ar,'<f4');t=5126
    elif ar.dtype.itemsize==2:ar=np.ascontiguousarray(ar,'<u2');t=5123
    else:ar=np.ascontiguousarray(ar,'<u4');t=5125
    kind=kind or ('SCALAR' if ar.ndim==1 else 'VEC'+str(ar.shape[-1]))
    a={'bufferView':view(ar.tobytes(),target),'type':kind,'componentType':t,'count':len(ar)}
    if bounds:
        ar=ar.reshape(len(ar),-1);a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
    access.append(a);return len(access)-1
def tex(key):
    data=(U/'maps'/key).read_bytes()
    assert data.startswith(b'\x89PNG')
    images.append({'name':key[:-4],'mimeType':'image/png','bufferView':view(data)})
    textures.append({'sampler':0,'source':len(images)-1})
    return {'index':len(images)-1}
def paint(name,col,orm=None,unlit=False,alpha=None,glow=0.,rough=.6):
    t={'name':name,'doubleSided':True}
    pbr=t['pbrMetallicRoughness']={'metallicFactor':0.,'roughnessFactor':rough}
    if isinstance(col,dict):pbr['baseColorTexture']=col
    else:pbr['baseColorFactor']=list(col)
    if orm:
        pbr.update(metallicRoughnessTexture=orm,metallicFactor=1.,roughnessFactor=1.)
    if glow and isinstance(col,dict):
        t['emissiveTexture']=col;t['emissiveFactor']=[glow]*3
    if unlit:t['extensions']={'KHR_materials_unlit':{}}
    if alpha:
        t['alphaMode']=alpha
        if alpha=='MASK':t['alphaCutoff']=.42
    materials.append(t)
    return len(materials)-1
slot={}
for group in SIZES:
    base=tex('Nivea_'+group+'_BaseColor.png');aux=tex('Nivea_'+group+'_ORM.png')
    slot[group]=paint('Nivea | '+group,base,aux,glow={'Satin':.046,'Pearl':.025,'Dragon':.058,'Jewel':.05}[group])
    if group=='Pearl':
        slot['Skin']=paint('Nivea | Rice petal',base,aux,glow=.125)
    if group in ['Jewel','Satin']:slot[group+'Mask']=paint('Nivea | '+group+' lace',base,aux,alpha='MASK',glow=.13)
import copy
def modulate(label,values):
    materials[slot[label]]['pbrMetallicRoughness']['baseColorFactor']=[*values,1.]
modulate('Pearl',[.865,.839,.963]);modulate('Skin',[.961,.827,.826]);modulate('Dragon',[.882,.842,.981])
modulate('Jewel',[.91,.877,.998]);modulate('Satin',[.953,.909,1.])
def patch(base,key,col):
    material=copy.deepcopy(materials[slot[base]]);material['name']='Nivea | '+key
    materials.append(material);slot[key]=len(materials)-1;modulate(key,col)
patch('Satin','Outer silk',[.968,.936,1.]);patch('Satin','Arms',[.968,.866,.861])
patch('Jewel','Amethyst drop',[.632,.56,.91])
slot['Lining']=paint('Nivea | Lavender lining',(.54,.459,.75,1.),rough=.613)
for k in ['Outer silk','Lining']:materials[slot[k]]['doubleSided']=False
slot['Eye']=paint('Nivea | Amethyst',tex('611_Amethyst.png'),unlit=True)
slot['Lash']=paint('Nivea | Mulberry',tex('611_Mulberry.png'),unlit=True,alpha='BLEND')
slot['Line']=paint('Nivea | Aubergine',(.031,.0075,.04,1.),unlit=True)
slot['Water']=paint('Nivea | Lash waterline',(.305,.058,.125,.67),unlit=True,alpha='BLEND')
slot['Lips']=paint('Nivea | Petal glaze',(1.,1.,1.,1.),unlit=True)
def tr(m):
    r=m[...,:3,:3].astype('f8')
    scale=np.linalg.norm(r,axis=-2)
    rot=r/scale[...,None,:]
    q=R.from_matrix(rot.reshape(-1,3,3)).as_quat().reshape(*r.shape[:-2],4)
    return m[...,:3,3],q,scale
def local(x):
    z=x.astype('f8').copy();parents=np.array(p['parent']);ir=parents<0
    z[:,ir]=axis@z[:,ir]
    z[:,~ir]=np.linalg.inv(x[:,parents[~ir]].astype('f8'))@x[:,~ir]
    return tr(z)
allposes=np.concatenate([m['bind'][None],poses['matrix']])
movement=local(allposes)
bones=p['bones'];hier=p['parent']
roots=[i for i,v in enumerate(hier) if v<0]
assert len(roots)==1
doc['scenes'][0]['nodes'].extend(roots)
for i,name in enumerate(bones):
    position,rot,sc=[k[0,i] for k in movement]
    obj={'name':name,'translation':position.tolist(),'rotation':rot.tolist(),'scale':sc.tolist()}
    kids=[j for j,v in enumerate(hier) if v==i]
    if kids:obj['children']=kids
    node.append(obj)
ib=np.linalg.inv(axis@m['bind']).transpose(0,2,1).copy()
doc['skins'].append({'name':'Nivea | 199','inverseBindMatrices':acc(ib,'MAT4'),'skeleton':roots[0],'joints':list(range(len(bones)))})
def material(i,k,mname,group):
    if i in [88,89]:return 'Lips'
    if i>=90:return ('Eye','Lash','Line','Water')[(i-90)%4]
    if i==19 and k==0:return 'Skin'
    if (i==0 and k in [5,6]) or i==3:return 'Outer silk'
    if i in [1,4] or (i==0 and k in [4,11,12]):return 'Arms'
    if group=='Jewel' and 'Crystal' in mname:return 'Amethyst drop'
    if mname.startswith(('416 | Tassels','630 | Blossom','630 | Oval silver','630 | Tassel')):return group+'Mask'
    return group
def build_normals(q,face,norm,shift):
    # Differentiate the geometric normal, retaining the base shading on custom split normals.
    v=q[face];r=v[:,1]-v[:,0];s=v[:,2]-v[:,0]
    ar=np.cross(r,s)
    base=np.zeros_like(q)
    for c in face.T:np.add.at(base,c,ar)
    L=np.linalg.norm(base,axis=1,keepdims=True)
    base/=np.maximum(1e-15,L)
    for delta in shift:
        dq=delta[face]
        dif=np.cross(dq[:,1]-dq[:,0],s)+np.cross(r,dq[:,2]-dq[:,0])
        g=np.zeros_like(q)
        for c in face.T:np.add.at(g,c,dif)
        vel=np.cross(base,g/np.maximum(1e-15,L))
        out=np.cross(vel,norm)
        out/=np.maximum(1.,np.linalg.norm(out,axis=1,keepdims=True))
        yield out
weights={}; xrefs={}; nv=nt=0
for k in sorted(p['objects'],key=int):
    o=p['objects'][k];i=int(k);f=m['f'+k];mt=m['m'+k];group=o['atlas']
    q=conv(d['q'+k] if 'q'+k in d else m['q'+k])
    nrm=conv(m['n'+k]);J=w['j'+k];W=w['w'+k]
    isface=group=='Face'
    uv=None;colour=None
    if not isface:uv=atlas[group]['uv'+k].copy()
    elif i in (88,89):colour=m['col'+k][:,:,:3].astype('f').clip(0,1)
    elif 'uv'+k in d:uv=d['uv'+k][f]
    elif 'uv'+k in m:uv=m['uv'+k][f]
    if uv is not None:uv[:,:,1]=1.-uv[:,:,1]
    if i==89:
        colour=colour*.75+np.array([.221,.134,.141],'f')
    labels=np.array([material(i,int(t),o['materials'][str(t)],group) for t in mt])
    name=o['name']
    glmesh={'name':name,'primitives':[]}
    category=[a for a,b in SETS.items() if name in b]
    if name in TIPS:category+=['Long flounces']
    meta={'part':i,'group':group,'authoringObject':name}
    if category:meta['wardrobe']=category
    elem={'name':name,'mesh':len(meshes),'skin':0,'extras':meta}
    if 'd'+k in d:
        diff=conv(d['d'+k]);co=d['c'+k]
        # Keep every animation factor in [0,1]. Some readers clamp negative morph coefficients.
        base=np.zeros(len(diff))
        if co.min()<-1.e-7:
            lo=np.minimum(co.min(0),0.);hi=np.maximum(co.max(0),0.)
            width=np.maximum(hi-lo,.000001)
            neutral=(lo@diff.reshape(len(diff),-1)).reshape(diff.shape[1:])
            diff=np.concatenate([diff*width[:,None,None],neutral[None]],axis=0)
            base=np.r_[-lo/width,1.]
            co=np.column_stack([(co-lo)/width,np.ones(len(co))]).astype('f')
        weights[len(node)]=np.clip(co,0.,1.)
        glmesh['weights']=base.tolist()
        keys=['Motion %02d'%(j+1) for j in range(len(diff))]
        if i>=90 and i not in [90,94]:keys=['Blink 50','Blink 100']
        glmesh['extras']={'targetNames':keys}
    doc['scenes'][0]['nodes'].append(len(node));node.append(elem)
    for label in np.unique(labels):
        ids=np.flatnonzero(labels==label)
        if not len(ids):continue
        v=f[ids].ravel()
        s=[v[:,None]]
        if not isface:s.append(np.round(nrm[ids].reshape(-1,3)*10000).astype('i'))
        if uv is not None:s.append(np.round(uv[ids].reshape(-1,2)*1e7).astype('i'))
        if colour is not None:s.append(np.round(colour[ids].reshape(-1,3)*65535).astype('i'))
        _,unique,order=np.unique(np.hstack(s),axis=0,return_index=True,return_inverse=True)
        pos=v[unique];q1=q[pos]
        order=order.reshape(-1,3).astype('H' if len(unique)<65535 else 'I')
        normal=nrm[ids].reshape(-1,3)[unique]
        norm=np.linalg.norm(normal,axis=1)
        normal=normal/np.maximum(1e-9,norm[:,None]);normal[norm<1e-9]=[0.,0.,1.]
        def vert(ar):return acc(ar,target=34962)
        at={'POSITION':acc(q1,bounds=True,target=34962),'NORMAL':vert(normal),'JOINTS_0':vert(J[pos]),'WEIGHTS_0':vert(W[pos])}
        if uv is not None:at['TEXCOORD_0']=vert(uv[ids].reshape(-1,2)[unique])
        if colour is not None:at['COLOR_0']=vert(colour[ids].reshape(-1,3)[unique])
        primitive={'attributes':at,'indices':acc(order.ravel(),target=34963),'material':slot[label]}
        if 'd'+k in d:
            delta=diff[:,pos]
            shapes=[{'POSITION':acc(v,bounds=True,target=34962)} for v in delta]
            if not isface and np.abs(delta).max()>.002:
                for t,cn in zip(shapes,build_normals(q1,order,normal,delta)):
                    t['NORMAL']=acc(cn,target=34962)
            primitive['targets']=shapes
        glmesh['primitives'].append(primitive)
        xrefs[k+'_'+label]=pos
        if label=='Outer silk':
            # Keep the inside free of the exterior silhouette-print; share positions and skin.
            lining=copy.deepcopy(primitive)
            lining['material']=slot['Lining'];lining['indices']=acc(order[:,[0,2,1]].ravel(),target=34963)
            # Cycles renders backfaces even for single-sided glTF data. Use 0.15 mm clearance to avoid z-fighting.
            smooth=np.zeros_like(q)
            F=f[ids];patchq=q[F]
            normal_sum=np.cross(patchq[:,1]-patchq[:,0],patchq[:,2]-patchq[:,0])
            for col in F.T:np.add.at(smooth,col,normal_sum)
            smooth/=np.maximum(np.linalg.norm(smooth,axis=1,keepdims=True),1.e-12)
            lining['attributes']['POSITION']=acc(q1-.00015*smooth[pos],bounds=True,target=34962)
            lining['attributes'].pop('TEXCOORD_0',None)
            lining['attributes']['NORMAL']=vert(-normal)
            for variant in lining.get('targets',[]):variant.pop('NORMAL',None)
            glmesh['primitives'].append(lining)
            xrefs[k+'_Lining']=pos;nt+=len(v)//3
        nv+=len(pos);nt+=len(v)//3
    meshes.append(glmesh)
print('Geometry',len(meshes),nv,nt,len(weights),'morph meshes',len(binary),flush=True)
np.savez_compressed(U/'export-ids.npz',**xrefs)
dispatch=[]
for field,v in zip(['translation','rotation','scale'],movement):
    for j in range(len(bones)):
        ar=v[:,j].copy()
        if field=='rotation':
            flips=(ar[:-1]*ar[1:]).sum(1)<0.
            ar[1:]*=np.cumprod(np.where(flips,-1.,1.))[:,None]
        if (np.max(abs(ar-ar[0]))<{'translation':4e-7,'rotation':1.e-6,'scale':6.e-6}[field]):continue
        dispatch.append((j,field,ar[1:]))
for j,ar in weights.items():dispatch.append((j,'weights',ar))
for name,start,end in p['clips']:
    knot=acc(np.arange(end-start+1,dtype='f')/p['fps'],bounds=True)
    sam=[];ch=[]
    clip={'name':name.partition(' | ')[-1],'channels':ch,'samplers':sam,'extras':{'sourceFrames':[start,end],'fps':p['fps']}}
    for j,field,v in dispatch:
        vals=v[start-1:end]
        if field=='weights':vals=vals.ravel()
        ch.append({'sampler':len(sam),'target':{'node':j,'path':field}})
        sam.append({'input':knot,'output':acc(vals),'interpolation':'LINEAR'})
    clips.append(clip)
binary.extend(b'\0'*(-len(binary)%4))
doc['buffers']=[{'byteLength':len(binary)}]
j=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
j+=b' '*(-len(j)%4)
with dest.open('wb') as out:
    out.write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(binary),len(j),0x4E4F534A));out.write(j)
    out.write(struct.pack('<I4s',len(binary),b'BIN\0'));out.write(binary)
summary=dict(nodes=len(node),meshes=len(meshes),triangles=nt,vertices=nv,joints=len(bones),materials=len(materials),maps=len(images),corrected_meshes=len(weights),clips={c['name']:c['extras']['sourceFrames'] for c in clips},channels=len(dispatch),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
print(summary,flush=True)
(U/'glb.json').write_text(json.dumps(summary,indent=2),'utf8')
