"""Nivea V6.10 • localized rest-UV material on the V6.9 bridal back."""
import sys, json, bpy, hashlib
import numpy as np
from pathlib import Path
from hashlib import sha256
work=Path(__file__).resolve().parent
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
def rest_mesh():
    mat=np.array(o.matrix_world)
    return (attr(m.vertices,'co',3)@mat[:3,:3].T+mat[:3,3])*1000.
def chart():
    q=rest_mesh()
    x,y,z=q.T;v=y+11.96
    a=np.abs(v)
    # Registered in the bind pose. Unroll the sides of the ribcage and nape.
    cx=np.interp(z,[72,90,100,110,120,130,140,150,160,170,180,190,200,215,230,243,254,265,275,284,290,295,305,315],[65,74,80,88,96,104,109,110.6,109,106.4,102.8,98.4,94,86.5,78.7,73,71,71,71.7,73,75,77.0,78.5,79.5])
    warp=step(4.,23.,a)*np.maximum(x-cx,0.)*(.435+.19*step(263.,300.,z))
    u=(a+warp)*np.sign(v)
    uv=np.stack([.5+u/240.,(z-80.)/240.],axis=1)
    idx=attr(m.loops,'vertex_index',1,'i')
    mats=attr(m.polygons,'material_index',1,'i')
    mi=np.repeat(mats,attr(m.polygons,'loop_total',1,'i'))
    island=attr(m.attributes['Source_Island'].data,'value',1,'i')
    # Fully replace the inherited atlas on the back and feather only over sound edges.
    rear=np.interp(z,[70,105,130,148,164,180,195,215,223,228,239,260,277,286,293,299,316],
          [98,109,117,122,123,122,122,120,116,101,87,88,90,94,94,100,101])
    fade=np.interp(z,[70,115,160,190,215,224,237,263,280,290,305],[18,19,13,14,10,9,22,18,19,13,9])
    w=step(rear+fade,rear,x)
    w*=step(89.,104.,z)
    lim=np.interp(z,[75,110,143,175,197,215,222,230,243,276,289,316],[56,60,49,50,54,57,60,61,68,69,46,38])
    w*=step(lim+np.interp(z,[150,200,225,238,260,300],[11.,9.,7.,17.,20.,8.]),lim,a)
    # The back of the upper arm straddled the old rectangular skin assignment.
    arm=step(235.,244.,z)*step(284.,269.,z)*step(65.,79.,a)*step(118.,93.,a)
    arm=np.maximum(arm,step(207.,220.,z)*step(261.,241.,z)*step(69.,80.,a)*step(117.,102.,a))
    w=np.maximum(w,arm*step(114.,94.,x))
    w*=np.isin(island,[132,54])
    # No atlas sample from the front of the collar, sleeve, leg or skirt.
    w*=step(315.,314.5,z)
    w*=step(117.,103.,np.abs(u))
    w=np.clip(w,0.,1.)
    loopw=w[idx]*np.isin(mi,SLOTS)
    uv=np.clip(uv,0.,1.)
    active=m.uv_layers.active.name
    activerender=next(a.name for a in m.uv_layers if a.active_render)
    assert UV not in m.uv_layers and MASK not in m.attributes
    lay=m.uv_layers.new(name=UV,do_init=False)
    lay.uv.foreach_set('vector',np.asarray(uv[idx],dtype='f').ravel())
    m.uv_layers.active=m.uv_layers[active];m.uv_layers[activerender].active_render=True
    att=m.attributes.new(MASK,'FLOAT','CORNER')
    att.data.foreach_set('value',np.ascontiguousarray(loopw,dtype='f'))
    m.update()
    assert m.uv_layers.active.name==active and next(a.name for a in m.uv_layers if a.active_render)==activerender
    print('weights',[(int(i),int((loopw[mi==i]>.001).sum()),int((loopw[mi==i]>=.999).sum())) for i in np.unique(mi) if (loopw[mi==i]>.001).any()])
    return dict(corners=int((loopw>.0001).sum()),full=int((loopw>.9999).sum()),sourceUV=active,restUV=UV)
def close_nape():
    # A single open diamond at the rear collar was visible as a cut in the skin.
    # Append one quad, with the original four vertices and no re-index of other faces.
    import bmesh
    cycle=[4382,4384,4393,4383]
    pts=rest_mesh()[cycle]
    assert np.allclose(pts,[[71.53,-5.62,258.54],[71.04,-3.17,263.43],[70.56,-.73,267.82],[71.04,-3.17,262.45]],atol=.04)
    poly0=attr(m.polygons,'material_index',1,'i')
    co0=attr(m.vertices,'co',3);loops0=attr(m.loops,'vertex_index',1,'i')
    olduv=[attr(a.uv,'vector',2) for a in m.uv_layers]
    bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    vs=[bm.verts[j] for j in cycle]
    edges=[bm.edges.get((vs[j-1],vs[j])) for j in range(4)]
    assert all(e and e.is_boundary and e.link_faces[0].material_index==0 for e in edges)
    donors={v:next(l for l in v.link_loops if l.face.material_index==0) for v in vs}
    new=bm.faces.new(vs);new.material_index=0;new.smooth=True;new.normal_update()
    for l in new.loops:l.copy_from(donors[l.vert])
    for e in edges:
        assert e.is_manifold and e.is_contiguous
        e.smooth=True
    assert new.normal.x<-.94
    bm.to_mesh(m);bm.free();m.update()
    assert len(m.polygons)==len(poly0)+1 and np.array_equal(poly0,attr(m.polygons,'material_index',1,'i')[:-1])
    assert np.array_equal(co0,attr(m.vertices,'co',3)) and np.array_equal(loops0,attr(m.loops,'vertex_index',1,'i')[:-4])
    for u,uv in zip(olduv,m.uv_layers):assert np.array_equal(u,attr(uv.uv,'vector',2)[:-4])
    # Two UV islands meet at this tiny boundary. Use the contiguous rear
    # chart for the new quad instead of stretching across the atlas.
    a=m.uv_layers[0]
    for j in m.polygons[-1].loop_indices:
        vertex=m.loops[j].vertex_index
        options=olduv[0][loops0==vertex]
        uv=min(options,key=lambda p:p[1])
        assert .377<uv[0]<.379 and .591<uv[1]<.596
        a.uv[j].vector=uv.tolist()
    # Reset only the new loops' encoded custom normals.
    a=m.attributes.get('custom_normal')
    if a and a.data_type=='INT16_2D':
        for j in range(len(loops0),len(loops0)+4):a.data[j].value=(0,0)
    m.update()
    print('Nape connection',cycle,'area in mm squared',round(m.polygons[-1].area*1e6,4))
    return m.polygons[-1].index
GROUP_NAME='6100 | Pearl back • atelier'
FILES=['Back_Pearl_and_Petal.png','Back_Height_Skin_Silver.png']
def newmap(folder,name,space):
    im=bpy.data.images.load(str(folder/name),check_existing=False)
    im.name=name; im.colorspace_settings.name=space
    assert im.size[0]==im.size[1] and im.size[0]>=1024
    im.pack()
    return im
def shader(folder):
    assert not bpy.data.node_groups.get(GROUP_NAME)
    g=bpy.data.node_groups.new(GROUP_NAME,'ShaderNodeTree')
    def socket(name,t,default=None,d='INPUT'):
        sk=g.interface.new_socket(name=name,in_out=d,socket_type='NodeSocket'+t)
        if default is not None:
            sk.default_value=default
            if t=='Float':sk.min_value=0.;sk.max_value=1.
        return sk
    socket('Coverage','Float',1.);socket('Thread relief','Float',.3)
    socket('Silver','Float',.21);socket('Cloth roughness','Float',.444)
    socket('Skin tint','Float',.8)
    socket('Finish','Shader',d='OUTPUT');socket('Mask','Float',d='OUTPUT')
    def node(typ,name,x,y,w=170):
        n=g.nodes.new(typ);n.name=n.label=name;n.location=(x,y);n.width=w
        return n
    def put(n,i,a):
        if isinstance(a,bpy.types.NodeSocket):g.links.new(a,n.inputs[i])
        else:n.inputs[i].default_value=a
    def math2(name,op,a,b,x,y):
        n=node('ShaderNodeMath',name,x,y,150);n.operation=op;put(n,0,a);put(n,1,b)
        return n.outputs[0]
    def tint(name,k,c1,c2,x,y):
        n=node('ShaderNodeMixRGB',name,x,y);put(n,0,k);put(n,1,c1);put(n,2,c2)
        return n.outputs[0]
    def inputs(x,y):
        return node('NodeGroupInput','Controls',x,y).outputs
    output=node('NodeGroupOutput','Rear surface',1390,40)
    uv=node('ShaderNodeUVMap','Bind pose UV',-1360,240);uv.uv_map=UV
    uv=uv.outputs['UV']
    def texture(name,f,space,y):
        n=node('ShaderNodeTexImage',name,-1110,y,234)
        n.image=newmap(folder,f,space);n.extension='EXTEND';n.interpolation='Linear'
        put(n,0,uv);return n.outputs[0]
    dye=texture('01  •  Bridal back / petal',FILES[0],'sRGB',530)
    ctl=texture('02  •  Height / skin / silver',FILES[1],'Non-Color',126)
    sep=node('ShaderNodeSeparateColor','H  /  S  /  Ag',-800,112)
    put(sep,0,ctl);bump,skin,metal=sep.outputs[:3]
    adj=inputs(-812,-123)
    skinlight=node('ShaderNodeGroup','Camellia skin wash',-494,593,202);skinlight.node_tree=bpy.data.node_groups['530 | Camellia • skin light']
    geom=node('ShaderNodeNewGeometry','Surface normal',-797,524)
    put(skinlight,0,dye);put(skinlight,1,geom.outputs['Normal']);put(skinlight,2,adj['Skin tint']);put(skinlight,3,0.)
    col=tint('Colour on satin and skin',skin,dye,skinlight.outputs[0],-206,543)
    met=math2('Silver fillet','MULTIPLY',metal,adj['Silver'],-475,135)
    soft=math2('Skin gloss','MULTIPLY',.125,skin,-475,-55)
    gloss=math2('Silk roughness','ADD',soft,adj['Cloth roughness'],-208,53)
    bright=math2('Burnish','MULTIPLY',metal,.12,-475,-271)
    response=math2('Finish','SUBTRACT',gloss,bright,11,81)
    h=node('ShaderNodeBump','Sewn threads',-206,-249);put(h,'Strength',adj['Thread relief']);put(h,'Distance',.00016);put(h,'Height',bump)
    diffuse=node('ShaderNodeBsdfDiffuse','Matte silk and skin',256,89,212)
    put(diffuse,'Color',col);put(diffuse,'Roughness',.18);put(diffuse,'Normal',h.outputs[0])
    spec=node('ShaderNodeBsdfAnisotropic','Silk and silver glints',256,-196,215)
    put(spec,'Color',(.79,.768,.976,1.));put(spec,'Normal',h.outputs[0]);put(spec,'Roughness',response)
    reflect=math2('Reflectance','ADD',met,.025,281,-515)
    bs=node('ShaderNodeMixShader','Satin / porcelain',551,-72)
    put(bs,0,reflect);put(bs,1,diffuse.outputs[0]);put(bs,2,spec.outputs[0])
    light=node('ShaderNodeEmission','Painted bounce',320,472)
    put(light,0,col);put(light,1,1.05)
    blend=node('ShaderNodeMixShader','Illustration light',770,296)
    put(blend,0,.233);put(blend,1,bs.outputs[0]);put(blend,2,light.outputs[0])
    finish=node('ShaderNodeGroup','Aurora finish',1007,252,197)
    finish.node_tree=bpy.data.node_groups['421 | Aurora • line and light']
    put(finish,0,blend.outputs[0]);put(finish,1,.48);put(finish,2,0.);put(finish,3,skin)
    cov=node('ShaderNodeAttribute','Rest coverage',610,-152);cov.attribute_name=MASK
    ci=inputs(613,-403)
    weight=math2('Coverage','MULTIPLY',cov.outputs['Fac'],ci['Coverage'],1010,-153)
    put(output,0,finish.outputs[0]);put(output,1,weight)
    return g

def attach(g):
    changed=[]
    for i in SLOTS:
        mt=m.materials[i]
        if mt.users>1:
            mt=mt.copy();mt.name='6100 | Spine • silver seat' if i==9 else mt.name+' • Back'
            m.materials[i]=mt
        graph=mt.node_tree
        exits=[a for a in graph.nodes if a.type=='OUTPUT_MATERIAL' and a.inputs['Surface'].is_linked]
        assert exits
        # Both the preview and final renderer share the same single atlas.
        px=max(n.location.x for n in exits)
        py=max(n.location.y for n in exits)
        detail=graph.nodes.new('ShaderNodeGroup')
        detail.node_tree=g;detail.location=(px+81,py-401)
        detail.name='6100 | Back';detail.label='V6.10  /  Pearl back';detail.width=223
        detail.use_custom_color=True;detail.color=(.37,.265,.50)
        for k,plug in enumerate(exits):
            socket=plug.inputs['Surface']
            prev=socket.links[0].from_socket
            mix=graph.nodes.new('ShaderNodeMixShader');mix.name='6100 | '+plug.target
            mix.location=(px+382,py-47-340*k);mix.label='V6.10  /  '+plug.target
            graph.links.new(detail.outputs['Mask'],mix.inputs[0]);graph.links.new(prev,mix.inputs[1]);graph.links.new(detail.outputs['Finish'],mix.inputs[2])
            graph.links.new(mix.outputs[0],socket)
            plug.location=(px+624,py-47-340*k)
        changed.append([i,mt.name,[n.target for n in exits]])
    return changed
def dress(folder):
    patch=close_nape()
    fields=chart()
    g=shader(folder);actions=attach(g)
    bpy.context.view_layer.update()
    return dict(chart=fields,materials=actions,patch=patch)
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

def digest(v):return sha256(v.tobytes()).hexdigest()
def core():
    clips=state()
    clips['vertices']=raw(m.vertices,'co',3).hex()
    clips['weights']=sha256(repr([[(w.group,w.weight) for w in v.groups] for v in m.vertices]).encode()).hexdigest()
    clips['bind_shapes']={k.name:raw(k.data,'co',3).hex() for k in m.shape_keys.key_blocks} if m.shape_keys else {}
    clips['uv']={a.name:digest(attr(a.uv,'vector',2)[:28935])for a in m.uv_layers if a.name!=UV}
    clips['old_corner_faces']=digest(attr(m.loops,'vertex_index',1,'i')[:28935])
    clips['old_material_slots']=digest(attr(m.polygons,'material_index',1,'i')[:7991])
    clips['modifiers']=[[a.name,a.type,a.show_viewport,a.show_render] for a in o.modifiers]
    return clips
def compare(before):
    now=core()
    for k in before:
        if k not in ('maps','meshes'):assert before[k]==now[k],k
    assert [n for n in before['meshes'] if before['meshes'][n]!=now['meshes'][n]]==[BODY]
    assert before['meshes'].keys()==now['meshes'].keys()
    assert len(now['maps'])==52 and len(before['maps'])==50 and set(before['maps']).issubset(now['maps'])
    return now
def main():
    origin=Path(bpy.data.filepath)
    assert sha256(origin.read_bytes()).hexdigest()==SOURCE and s.get('Nivea Version')=='6.9'
    path=base/'Nivea_V6.10.blend'
    if path.exists():raise FileExistsError(path)
    for directory in ['checks','renders','textures']:(base/directory).mkdir(exist_ok=True)
    before=core()
    write('baseline69.json',before)
    report=dress(base/'textures')
    s['Nivea Version']='6.10'
    s['6100 | Surface']='Back silk and shoulder wash. Added one nape quad without moving vertices. Rest UV and masks retained.'
    old=bpy.data.texts.get('00 · Nivea V6.9')
    if old:old.name='Nivea · V6.9'
    note=bpy.data.texts.new('00 · Nivea V6.10')
    note.write("""NIVEA   /   V6.10
后背贴图与领口修复    24 fps   ·   1–616 帧

独立版保留 V6.9 的眼睛和六段动作，52 张贴图均已内嵌。
背部两张 2K 贴图使用 6100 | Dorsal silk，随蒙皮运动。
Back_Pearl_and_Petal 是颜色，Back_Height_Skin_Silver 是非颜色数据。
后者红通道为起伏，绿通道为皮肤，蓝通道为银线，不能用作法线。

身体的 6100 | Back 材质组同时服务于材质预览和最终渲染。
Coverage 控制修复范围内的覆盖强度。原有材质和 UV 保留。
后领下方的裂口只补了一个四边面。原顶点位置与权重未改。""")
    assets.package(base)
    now=compare(before)
    write('back.json',report)
    s.render.filepath='//renders/Nivea_V6.10_'
    s.frame_set(1);bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.use_preferences_save=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)
    print('PASS',path.name,sha256(path.read_bytes()).hexdigest(),len(now['maps']),'maps')
if __name__=='__main__':main()
