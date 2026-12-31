"""Nivea V6.9. Run on the pinned V6.8 blend in background mode. Writes only in the new release folder."""
from pathlib import Path
import bpy, sys, math, json
import numpy as np
from collections import Counter,defaultdict
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
work=Path(__file__).resolve().parent
sys.path.insert(0,str(work))
sys.dont_write_bytecode=True
s=bpy.context.scene
s.frame_set(1)
h=s.objects['Head and hair | connected shell']
rig=s.objects['Dragon Girl | Rig']
lids=[o for o in s.objects if o.name.startswith("Lid | ")]
dg=bpy.context.evaluated_depsgraph_get()
def getco(k):
    box=k.data if not hasattr(k,"foreach_get") else k
    a=np.empty(len(box)*3,np.float32);box.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def co(o,ev=True):
    ob=o.evaluated_get(dg) if ev else o
    M=np.array(ob.matrix_world)
    return (getco(ob.data.vertices)@M[:3,:3].T+M[:3,3])*1000
def surf(points,me,mat=0):
    return BVHTree.FromPolygons(points,[p.vertices[:] for p in me.polygons if mat==None or p.material_index==mat])
def at(t,y,z):
    p,_,_,_=t.ray_cast((210.,float(y),float(z)),(-1,0,0),120.)
    return p.x if p else float('nan')
keys=h.data.shape_keys.key_blocks
def restcoords(obj=h):
    ks=obj.data.shape_keys.key_blocks
    a=getco(ks[0])
    for k in list(ks)[1:]:
        if not k.mute and k.value!=0.:a+=k.value*(getco(k)-getco(k.relative_key))
    M=np.array(obj.matrix_world)
    return (a@M[:3,:3].T+M[:3,3])*1000
def sample(t,pts):
    return np.array([at(t,y,z) for x,y,z in pts])
def stats(x):
    return np.round(np.nanpercentile(x,[0,10,50,90,100]),4)
import bmesh,hashlib
KEY_NAME='Stretch | Blink.'
SOURCE='0e73d94204391260455b443f3586fbc9bd8666d45e00520c8d05570d5ec33abc'
def uv0(v):
    return v[:,1:]/[80.,32.]+[.65275,-10.8125]
def attrdata(a):
    if a.data_type in ('FLOAT_COLOR','BYTE_COLOR'):kind,w,dt='color',4,'f'
    elif a.data_type=='FLOAT_VECTOR':kind,w,dt='vector',3,'f'
    elif a.data_type=='FLOAT2':kind,w,dt='vector',2,'f'
    elif a.data_type=='INT16_2D':
        return np.array([i.value[:] for i in a.data],dtype='int16')
    elif a.data_type=='INT':kind,w,dt='value',1,'i'
    elif a.data_type=='FLOAT':kind,w,dt='value',1,'f'
    elif a.data_type=='BOOLEAN':kind,w,dt='value',1,bool
    else:raise ValueError(a.name)
    z=np.zeros((len(a.data),w),dtype=dt)
    a.data.foreach_get(kind,z.ravel())
    return z
def putdata(a,x):
    if a.data_type=='INT16_2D':
        for i,v in enumerate(x):a.data[i].value=(int(v[0]),int(v[1]))
        return
    typ={'BYTE_COLOR':'color','FLOAT_COLOR':'color','FLOAT_VECTOR':'vector','FLOAT2':'vector'}.get(a.data_type,'value')
    a.data.foreach_set(typ,np.ascontiguousarray(x).ravel())
def putco(k,xyz):
    k.data.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
def layercopy(m):
    return {a.name:(a.domain,a.data_type,attrdata(a)) for a in m.attributes if not a.name.startswith('.') and a.domain in ('POINT','FACE','CORNER') and a.name not in ['position','material_index']}
def statistics():
    return len(h.data.vertices),len(h.data.polygons),len(h.data.loop_triangles)
def skin_repair(layout,report):
    m=h.data
    oldsize=statistics()
    vcount,fcnt,tcnt=oldsize
    ref=restcoords()
    print('original head',oldsize)
    mat0=m.uv_layers[0].name
    oldkeys={k.name:getco(k) for k in keys}
    attrs=layercopy(m)
    original_uv=[u.name for u in m.uv_layers]
    d=np.array(h.matrix_world.translation)*1000
    assert np.allclose(np.array(h.matrix_world)[:3,:3],np.eye(3),atol=1e-6)
    orig_faces=[tuple(p.vertices[:]) for p in m.polygons]
    orig_indices=[p.loop_start for p in m.polygons]
    orig_cc=np.array([c.vertex_index for c in m.loops])
    oldmat=np.array([f.material_index for f in m.polygons])
    original_weights=[[(g.group,g.weight) for g in v.groups] for v in m.vertices]
    allholes=set(k for a in layout for k in a['discard'])
    oldinside=set(v for a in layout for v in a['inner'])
    seam=set(v for a in layout for v in a['seam'])
    assert len(allholes)==384 and len(oldinside)==295 and len(seam)==60
    assert len(orig_faces)==9879 and set(oldmat[list(allholes)])=={0}
    assert all((i in allholes) or set(f).isdisjoint(oldinside) for i,f in enumerate(orig_faces))
    assert all(original_weights[v]==[(h.vertex_groups['Head'].index,1.0)] for v in (oldinside|seam))
    bm=bmesh.new();bm.from_mesh(m)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    vid=bm.verts.layers.int.new('patch_v_690')
    fid=bm.faces.layers.int.new('patch_f_690')
    for v in bm.verts:v[vid]=v.index
    for f in bm.faces:f[fid]=f.index
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    survivors={v.index:v for v in bm.verts if v.index not in oldinside}
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in sorted(allholes)],context='FACES')
    assert len(bm.verts)==len(survivors),(len(bm.verts),len(survivors))
    dgroup=bm.verts.layers.deform.verify()
    newseam={};newpolys=[];newids=[];newco={}
    for patch in layout:
        side=patch['side']
        rim=patch['seam']
        bound=len(rim)
        xyz=np.array(patch['xyz'])
        for i,v in enumerate(rim):newseam[v]=xyz[i]
        remap={v:survivors[v] for v in rim}
        for j,point in enumerate(xyz[bound:]):
            vn=vcount+len(newids)
            nv=bm.verts.new((point-d)*.001)
            nv[vid]=vn
            nv[dgroup][h.vertex_groups['Head'].index]=1.
            remap[vcount+j]=nv;newids.append(vn);newco[vn]=point
        for face in patch['faces']:
            f=bm.faces.new([remap[k] for k in face]);f.smooth=True;f.material_index=0;f[fid]=fcnt+len(newpolys)
            newpolys.append((side,[v[vid] for v in f.verts]))
    for e in bm.edges:
        i,j=[v[vid] for v in e.verts]
        if i>=vcount or j>=vcount or (i in seam and j in seam):
            assert e.is_manifold and e.is_contiguous,(i,j,len(e.link_faces))
            e.smooth=True
            e.seam=i<vcount and j<vcount
    bm.normal_update()
    bm.to_mesh(m);bm.free()
    m.update()
    ids=np.array([el.value for el in m.attributes['patch_v_690'].data])
    faceids=np.array([el.value for el in m.attributes['patch_f_690'].data])
    m.attributes.remove(m.attributes['patch_v_690']);m.attributes.remove(m.attributes['patch_f_690'])
    assert len(np.unique(ids))==len(ids) and len(set(faceids))==len(faceids)
    assert [u.name for u in m.uv_layers]==original_uv
    idx=np.full(vcount+len(newids),-1,int);idx[ids]=np.arange(len(ids))
    newix=idx[newids]
    rimarr=np.array(sorted(seam))
    rr=idx[rimarr]
    origv=np.flatnonzero(ids<vcount);srcv=ids[origv]
    newfaces=faceids>=fcnt
    # Exact correspondence on all surviving polygons, even if Blender rotated loop starts.
    origloop=np.full(len(m.loops),-1,int)
    for f in m.polygons:
        if newfaces[f.index]:continue
        oi=faceids[f.index];vv=orig_faces[oi]
        assert oldmat[oi]==f.material_index and set(ids[f.vertices[:],])==set(vv)
        for j,ind in zip(f.loop_indices,f.vertices):origloop[j]=orig_indices[oi]+vv.index(ids[ind])
    oldl=np.where(origloop>=0)[0];newl=np.where(origloop<0)[0]
    allids=np.array([l.vertex_index for l in m.loops])
    # UV and color propagation in the original front registration.
    world=np.zeros((len(ids),3))
    world[origv]=ref[srcv];world[newix]=np.array([newco[i] for i in newids]);world[rr]=np.array([newseam[i] for i in rimarr])
    oldskin=sorted(seam|oldinside)
    src=np.array(oldskin)
    # Wide, low-order filters use anatomical YZ, not the carved-in depth.
    dist=np.sum((world[newix,None,1:]-ref[None,src,1:])**2,axis=-1)
    def kernel(a):
        b=np.exp(-.5*dist/(a*a));return b/np.maximum(1e-12,b.sum(1,keepdims=True))
    weights=kernel(1.95)
    vw=np.array([oldkeys['413 | Eye width 90%'][v]-oldkeys['Basis'][v] for v in src])
    width=kernel(2.35)@vw
    origin=world.copy()
    origin[origv]=oldkeys['Basis'][srcv]*1000+d
    origin[newix]-=width*1000
    origin[rr]+=world[rr]-ref[rimarr]
    base=(origin-d)*.001
    # The blink still triggers the same eight layers. Old rim extrusion is retired.
    # A small tangential lid slide follows the lashes without reopening a socket.
    slide=np.zeros_like(world)
    for ii,patch in enumerate(layout):
        grid=newix[ii*165:(ii+1)*165].reshape(patch['size'])
        mx=world[grid,0];my=np.abs(world[grid,1]+13.43);mz=world[grid,2]
        xf=np.gradient(mx,axis=0);xs=np.gradient(mx,axis=1);yf=np.gradient(my,axis=0);ys=np.gradient(my,axis=1)
        zf=np.gradient(mz,axis=0);zs=np.gradient(mz,axis=1)
        slope=(xf*ys-xs*yf)/(zf*ys-zs*yf)
        delta=-.56*np.exp(-((mz-366)/4.15)**2-((my-22.)/9.5)**4)+.14*np.exp(-((mz-357)/2.3)**2-((my-22.)/8.5)**4)
        slide[grid,2]=delta
        slide[grid,0]=delta*slope
    for k in keys:
        p=oldkeys[k.name]
        a=base.copy()
        a[origv]=p[srcv]
        a[rr]+=(world[rr]-ref[rimarr])*.001
        if k.name=='413 | Eye width 90%':a[newix]+=width
        if k.name.startswith(KEY_NAME):
            sign=1 if k.name.endswith('.L') else -1
            side=(world[:,1]+13.43)*sign>0
            # The source skin only carried legacy cut-in movement on the socket and four temple vertices.
            assert set(np.where(np.linalg.norm(p-oldkeys['Basis'],axis=1)>1.e-7)[0])<=seam|oldinside|{6437,6438,1219,1220}
            a=base.copy();a[side]+=slide[side]*.001
        putco(k,a)
    m.vertices.foreach_set('co',np.ascontiguousarray(base,dtype='f').ravel())
    # Full preservation of point and corner attributes outside the new patch.
    corners=np.array([np.where(np.isin(orig_cc,[v]))[0][0] for v in src])
    def vdata(attr):
        return attr[corners] if len(attr)==len(orig_cc) else attr[src]
    polyl=np.repeat(newfaces,[len(f.vertices) for f in m.polygons])
    assert np.all(np.where(polyl)[0]==newl)
    pt_on_new=allids[newl]
    collar=np.isin(allids,rr)
    # An empty area of the original atlas was checked throughout the entire character.
    # Keep the 7 UV layers, give each new skin patch a dedicated unused rectangular island.
    def atlas(coords):
        x,y,z=coords.T
        sgn=np.sign(y+13.43)
        u=(.848048096*(np.abs(y+13.43)-22)-.529919264*(x-155.))
        U=(np.where(sgn>0,467,475)+16+(u-1.5)*.715*sgn)/1024.
        V=(np.where(sgn>0,134,209)+16+(z-364)*.735)/1024.
        return np.c_[U,V]
    for name,(domain,atype,old) in attrs.items():
        a=m.attributes.get(name)
        if a is None:a=m.attributes.new(name,atype,domain)
        out=np.zeros((len(a.data),old.shape[1]),dtype=old.dtype)
        if domain=='POINT':
            out[origv]=old[srcv]
            if atype in ('BOOLEAN','INT'):out[newix]=old[src[np.argmin(dist,axis=1)]]
            else:out[newix]=weights@old[src]
            if name=='621 | Forehead':out[newix,0]=world[newix,2]>355.
            if name=='V4_LashBoundary':out[newix]=False;out[rr]=False
            if name=='V4_ContinuousNormals':out[newix]=True
        elif domain=='FACE':
            out[~newfaces]=old[faceids[~newfaces]]
            if name=='Garment atlas carrier':out[newfaces]=1.
        elif domain=='CORNER':
            out[oldl]=old[origloop[oldl]]
            if name=='custom_normal':
                out[collar]=0
            elif name==mat0:out[newl]=atlas(world[pt_on_new])
            elif name=='411 | Eyelid travel':
                out[newl,:2]=uv0(origin[pt_on_new])
                out[newl,2]=slide[pt_on_new,2]/32.
                out[collar,:2]=uv0(origin[allids[collar]])
                out[collar,2]=0.
            elif name=='Face pigment | local projection':
                out[newl,0]=origin[pt_on_new,1]*.013336+.642013
                out[newl,1]=origin[pt_on_new,2]*.01673-5.41275
            elif name=='Portrait | local albedo':
                out[newl,0]=origin[pt_on_new,1]/96+.625
                out[newl,1]=origin[pt_on_new,2]/88-3.49
            elif name=='Fringe | strand pigment repair':out[newl]=-2.
            elif name.startswith(('Combed locks','V49 |')):out[newl]=0.
            else:
                field=np.zeros((len(ids),old.shape[1]))
                field[idx[src]] = old[corners]
                field[newix]=weights@old[corners]
                if name in ('413 | Porcelain','415 | Rose water'):
                    field[newix,3]=1.
                if name=='Refine_Response':field[newix]=(.035,.345,.11,.08)
                out[newl]=field[pt_on_new]
                if name in ('413 | Porcelain','415 | Rose water'):out[newl,3]=1.
        putdata(a,out)
    m.update()
    for vi in origv:
        assert [(g.group,g.weight) for g in m.vertices[int(vi)].groups]==original_weights[ids[vi]]
    for i in newix:assert [(g.group,g.weight) for g in m.vertices[int(i)].groups]==[(h.vertex_groups['Head'].index,1.)]
    for k in keys:
        mask=(ids<vcount)&~np.isin(ids,sorted(seam|{6437,6438,1219,1220}))
        assert np.array_equal(getco(k)[mask],oldkeys[k.name][ids[mask]]),k.name
    assert np.max(np.abs(restcoords()-world))<.0001
    for f in m.polygons:
        if newfaces[f.index]:assert f.material_index==0 and f.use_smooth
    patch_topo=dict(original=oldsize,final=statistics(),discarded_faces=len(allholes),quads=sum(len(i[1])==4 for i in newpolys),
           triangles=sum(len(i[1])==3 for i in newpolys),seam_vertices=len(seam),old_vertex_count=len(oldinside),new_vertex_count=len(newix),
           seam_displacement_mm=float(np.max(np.linalg.norm(world[rr]-ref[rimarr],axis=1))),
           vertex_slide_mm=round(float(np.max(abs(slide[:,2]))),4),
           connections_checked=True,old_uv_preserved=original_uv,patch_faces=np.flatnonzero(newfaces).tolist(),
           boundary_indices=rr.tolist(),new_indices=newix.tolist())
    print('surface',oldsize,'->',statistics(),'replaced',len(allholes),'by',len(newpolys))
    report['skin']=patch_topo
    h['690 | Orbital surface']='Two continuous skin grids. Original B-prime lash and iris Y/Z layout. Use 690 vertex groups to select.'
    h.vertex_groups.new(name='690 | Smooth eye field').add(newix.tolist(),1.,'REPLACE')
    h.vertex_groups.new(name='690 | Socket border').add(rr.tolist(),1.,'REPLACE')
    h.data.update()
    bpy.context.view_layer.update()

def eye_type(o):
    return o.name[6:].split(' ')[-1].split('.')[0]
def geteye(o):
    return np.stack([getco(k)*1000 for k in list(o.data.shape_keys.key_blocks)[:3]])
def eye_tris(o):
    arr=np.empty(len(o.data.loop_triangles)*3,'i')
    o.data.loop_triangles.foreach_get('vertices',arr)
    return arr.reshape(-1,3)
def alphas(o):
    if eye_type(o)!='eyeliner':
        return np.ones(len(o.data.vertices))
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    pix=np.empty(len(im.pixels),'f');im.pixels.foreach_get(pix)
    pix=pix.reshape((im.size[1],im.size[0],4))[:,:,3]
    v=np.empty((len(o.data.loops),2),'f');o.data.uv_layers[0].uv.foreach_get('vector',v.ravel())
    vi=np.empty(len(o.data.loops),'i');o.data.loops.foreach_get('vertex_index',vi)
    uv=np.zeros((len(o.data.vertices),2));uv[vi]=v
    i,j=np.floor(uv*[im.size[0],im.size[1]]).astype(int).T
    return np.max([pix[(j+jj)%im.size[1],(i+ii)%im.size[0]] for ii in [-1,0,1] for jj in [-1,0,1]],axis=0)
def interp(a,w):
    v=w*(len(a)-1)
    j=min(int(v),len(a)-2);t=v-j
    return a[j]*(1-t)+a[j+1]*t
def headsurface(w,side=None):
    loc=restcoords()
    for name in (side,) if side else 'LR':
        loc+=w*(getco(keys[KEY_NAME+name])-getco(keys[0]))*1000
    polys=[tuple(t.vertices) for t in h.data.loop_triangles if t.material_index==0]
    return BVHTree.FromPolygons(loc,polys,all_triangles=True)
def seat(t,p):
    # Extrude along the forward axis. Keep the innermost and outermost anchor positions exactly.
    return sample(t,p)
def fitted(o,t,p):
    q=p.copy();x,y,z=q.T
    kind=eye_type(o)
    off=np.abs(y+13.43)
    hit=seat(t,q)
    assert np.isfinite(hit).all(),o.name
    offset={'aperture':.066,'Mucosa':.105,'Inset':.144,'eyeliner':.195}[kind]
    if kind=='eyeliner':
        # Axial clearance across the strongly sloping temple, fading out towards the cheek.
        u=np.clip((off-34.6)/2.35,0.,1.)
        offset+=.149*u*u*(3.-2.*u)
        # The transparent UV border also sits on the surface, including in solid mode.
        fade=np.clip((off-38.6)/1.6,0.,1.)
        offset-=(offset-.07)*fade*fade*(3.-2.*fade)
    x[:]=hit+offset
    return q
def fit_eyes(report):
    surfaces=[headsurface(w) for w in [0,.5,1]]
    info={}
    for o in lids:
        assert np.allclose(np.array(o.matrix_world),np.eye(4))
        k=o.data.shape_keys.key_blocks
        sample0=geteye(o)
        fit=np.stack([fitted(o,t,p) for t,p in zip(surfaces,sample0)])
        for key,coords in zip(k,fit):putco(key,coords*.001)
        o.data.vertices.foreach_set('co',np.array(fit[0]*.001,dtype='f').ravel())
        o.data.update()
        after=geteye(o)
        assert np.array_equal(sample0[:,:,1:],after[:,:,1:])
        active=alphas(o)>.002
        dx=(after-sample0)[:,active,0]
        info[o.name]=dict(delta_depth_mm=stats(dx).tolist(),front_shape_preserved=True)
        o['690 | Contact']='Depth refit only. Original registration and UVs retained.'
    report['contact']=info
    bpy.context.view_layer.update()
def inspect_contacts():
    data={}
    Q={o:geteye(o) for o in lids}
    F={o:eye_tris(o) for o in lids}
    ok={o:alphas(o)>.001 for o in lids}
    for w in np.linspace(0,1,9):
        tt=headsurface(w)
        print(round(w,3),'---')
        for o in lids:
            xyz=interp(Q[o],w)
            f=F[o];p=xyz[ok[o]]
            nearby=ok[o][f].any(1)
            vt=xyz[f[nearby]]
            q=np.concatenate([p,vt.mean(axis=1),.5*(vt[:,0]+vt[:,1]),.5*(vt[:,1]+vt[:,2]),.5*(vt[:,0]+vt[:,2])])
            gap=q[:,0]-sample(tt,q)
            if o.name.endswith('L') or np.min(gap)<.01:
                print(o.name,stats(gap),len(gap[gap<0]),q[gap.argmin()].round(2))
            data.setdefault(o.name,[]).append(stats(gap).tolist())
    return data

base=work.parent
from hashlib import sha256
import assets
from rig_hash import action_hash,raw
def write(fname,obj):
    (base/'checks'/fname).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def state():
    rig=s.objects['Dragon Girl | Rig']
    meshes={}
    for ob in s.objects:
        if ob.type!='MESH':continue
        me=ob.data
        vals=[raw(me.vertices,'co',3),raw(me.loops,'vertex_index',1,'i'),raw(me.polygons,'material_index',1,'i')]
        vals.extend(raw(u.uv,'vector',2) for u in me.uv_layers)
        if me.shape_keys:vals.extend(raw(k.data,'co',3) for k in me.shape_keys.key_blocks)
        meshes[ob.name]=sha256(b''.join(vals)).hexdigest()
    return dict(actions={a.name:action_hash(a) for a in bpy.data.actions},
        bones={b.name:[b.parent.name if b.parent else '',list(b.head_local),list(b.tail_local)] for b in rig.data.bones},
        strips=[[a.name,a.action.name,a.frame_start,a.frame_end] for a in rig.animation_data.nla_tracks[0].strips],
        markers=[[m.name,m.frame] for m in s.timeline_markers],
        playback=[s.frame_start,s.frame_end,s.render.fps],meshes=meshes,
        maps=sorted(sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file))

def eye_signature():
    info={}
    for o in lids:
        m=o.data
        info[o.name]=dict(
            uv={u.name:raw(u.uv,'vector',2).hex() for u in m.uv_layers},
            faces=raw(m.loops,'vertex_index',1,'i').hex(),
            keys={k.name:sha256(getco(k)[:,1:].astype('<f').tobytes()).hexdigest() for k in m.shape_keys.key_blocks},
            materials=[u.name for u in m.materials])
    return info
def interface():
    return dict(eyes=eye_signature(),
        shape_names=[k.name for k in keys],
        layers=[u.name for u in h.data.uv_layers],
        materials={o.name:[a.name if a else None for a in o.data.materials] for o in s.objects if o.type=='MESH'},
        modifiers={o.name:[[m.type,m.name,m.show_viewport,m.show_render] for m in o.modifiers] for o in s.objects if o.type=='MESH'},
        labels={o.name:[(f.data_path,f.array_index,f.driver.expression) for f in o.data.shape_keys.animation_data.drivers]
             for o in [h]+lids if o.data.shape_keys.animation_data})
def save_state():
    return json.loads(json.dumps(dict(check=state(),interface=interface())))
def compare(ref):
    now=save_state()
    assert ref['interface']==now['interface'],[k for k in now['interface'] if ref['interface'][k]!=now['interface'][k]]
    assert ref['check'].keys()==now['check'].keys()
    for key in now['check']:
        if key!='meshes':assert now['check'][key]==ref['check'][key],key
    old=ref['check']['meshes'];after=now['check']['meshes']
    assert old.keys()==after.keys()
    changed=sorted(n for n in old if old[n]!=after[n])
    assert changed==sorted(o.name for o in [h]+lids),changed
    return changed

def section_stats():
    pts=restcoords()
    polys=[tuple(t.vertices) for t in h.data.loop_triangles if t.material_index==0]
    t=BVHTree.FromPolygons(pts,polys,all_triangles=True)
    out={}
    for side,sign in [('L',1),('R',-1)]:
        ap=s.objects['Lid | VRM aperture.'+side]
        xy=geteye(ap)[0]
        v=xy[:,0]-sample(t,xy)
        z=np.arange(356.,370.01,.25)
        x=np.array([at(t,-13.43+22*sign,height) for height in z])
        out[side]=dict(aperture_depth_percentiles_mm=stats(v).tolist(),
           z_mm=z.tolist(),x_mm=x.round(5).tolist(),
           max_deviation_from_chord_mm=round(float(abs(x-np.linspace(x[0],x[-1],len(z))).max()),5))
    return out
def main():
    src=Path(bpy.data.filepath)
    assert sha256(src.read_bytes()).hexdigest()==SOURCE,'Use the unchanged V6.8 standalone release'
    assert s['Nivea Version']=='6.8' and len(lids)==8
    assert sha256((work/'surface.json').read_bytes()).hexdigest()=='add29bb9865d098f1fa772f5839ea343daa64b09a68986d43cc3bf22b361853a'
    path=base/'Nivea_V6.9.blend'
    if path.exists():raise FileExistsError(path)
    for sub in ('checks','renders'):(base/sub).mkdir(exist_ok=True)
    before=save_state()
    assert len(before['check']['maps'])==50 and len(before['check']['meshes'])==98
    write('baseline68.json',before)
    rep=dict(source=SOURCE,version='6.9',before=section_stats())
    plan=json.loads((work/'surface.json').read_text('utf8'))
    skin_repair(plan,rep)
    fit_eyes(rep)
    rep['after']=section_stats()
    rep['changed']=compare(before)
    s['Nivea Version']='6.9'
    s['690 | Eye surface']='Connected facial skin under graphic eye layers. Original B-prime shape, UV, blink drivers and 6.8 texture set.'
    prev=bpy.data.texts.get('00 · Nivea V6.8')
    if prev:prev.name='Nivea · V6.8'
    note=bpy.data.texts.new('00 · Nivea V6.9')
    note.write("""NIVEA   /   V6.9
眼周曲面修复   ·   24 fps   ·   1–616 帧
空格播放六段动作。第 1 帧睁眼，第 41 帧眨眼过渡，第 42 帧闭眼。

头部和头发仍在同一个对象内。旧眼窝与上睫线凸棱已移除，
用两块连续皮肤接回脸面。编辑时可以通过以下顶点组选中相关区域。
690 | Smooth eye field    双侧新眼周
690 | Socket border       与现有脸壳共用的环线

眼部沿用八个独立图层，原眼型和 UV 保留。深度跟随面部，
留有微小的防闪烁间距。请在材质预览或渲染模式下查看透明睫线。
50 张贴图已打包，textures 文件夹中另有外部副本。
原有舞台曲线保持视口隐藏，最终渲染可见。""")
    assets.package(base)
    s.render.filepath='//renders/Nivea_V6.9_'
    s.frame_set(1)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.use_preferences_save=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)
    rep['sha256']=sha256(path.read_bytes()).hexdigest()
    write('surgery.json',rep)
    print('SAVED',path,rep['sha256'])
    print('Projection and eye UVs unchanged.',len(rep['changed']),'local mesh updates')
if __name__=='__main__':main()
