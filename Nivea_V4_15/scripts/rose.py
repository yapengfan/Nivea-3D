"""Soft plum lashes, rose wash and local jaw taper. Uses V4.13 lid coordinates."""
import bpy
from limits import np,sm,G,outline,rgb,blend
def contours(h):
    m=h.data
    p=np.array([h.matrix_world@v.co for v in m.vertices])*1000
    x,y,z=p.T
    y=y+13.43
    a=abs(y)
    # Isolate the facial sheet via its existing cheek field. Don't move the eyes,
    # the corners of the lips, the ears or any lock affected by the hairstyle keys.
    ids=np.array([q.vertex_index for q in m.loops])
    field=m.color_attributes['413 | Porcelain']
    col=np.empty(len(m.loops)*4,'f');field.data.foreach_get('color',col)
    col=col.reshape(-1,4)
    skin=np.zeros(len(p),float)
    np.maximum.at(skin,ids,col[:,3])
    keep=np.zeros(len(p),bool)
    for poly in m.polygons:
        if poly.material_index!=0:keep[list(poly.vertices)]=True
    for k in m.shape_keys.key_blocks:
        if k.name=='Basis':continue
        b=np.array([q.co[:] for q in k.data])
        keep|=np.linalg.norm(b-np.array([q.co[:] for q in m.vertices]),axis=1)>1e-8
    # Cheek contour only. Fade to zero before the eye socket in all poses.
    env=sm(x,92,124)*sm(z,314.,324.)*sm(z,353.,345.)*sm(a,10.,21.)*sm(a,54.,43.)
    env*=np.where(keep,0.,sm(skin,.01,.57))
    strength=.021*env
    off=np.zeros_like(p);off[:,1]=-y*strength
    key=h.shape_key_add(name='415 | Soft jaw • 颊线微收',from_mix=False)
    base=np.array([v.co[:] for v in m.vertices])
    key.data.foreach_set('co',(base+.001*off@np.linalg.inv(np.array(h.matrix_world)[:3,:3]).T).astype('f').ravel())
    key.value=1.
    print('Jaw',np.sum(strength>1e-6),'peak inset mm',max(abs(off[:,1])),'peak ratio',max(strength))
    # Flushed broad ellipse, highest on the outer cheek. Keep the nose and lips.
    flush=G((a-24.6)/1.1,12.4)*G(z-347.1-.065*(a-24.6),6.64)*sm(a,6,15)
    flush*=sm(x,122,137)*sm(z,335.,340.)*sm(z,356.,350.)
    factors=.301*flush[ids]
    tones=np.asarray([1.,.215,.31])
    col[:,:3]=blend(col[:,:3],tones,factors)
    layer=m.color_attributes.new(name='415 | Rose water',type='FLOAT_COLOR',domain='CORNER')
    layer.data.foreach_set('color',col.ravel())
    m.update()
def pigment():
    # Channels at 48 texels per mm in original blink space.
    # lower colour includes hand-shaped tapers, upper pigment is a wash plus a fine crease.
    W=3840;H=1536
    a=np.abs((np.arange(W,dtype='f')+.5)/48-40+1.21)[None,:]
    u,l,dep=outline(a,np.zeros_like(a,dtype=bool))
    atlas=np.zeros((H,W,4),'f')
    for i in range(0,H,64):
        sl=slice(i,min(i+64,H))
        z=(np.arange(i,sl.stop,dtype='f')[:,None]+.5)/48+346
        d=z-l
        edge=sm(a,12.9,20.6)*sm(a,34.3,32.3)
        wash=G(d+.48,1.12)*(.17+.125*sm(a,23,32))*edge
        line=(.33+.40*sm(a,24,32))*G(d+.025,.143+.068*sm(a,27,33))*edge
        line+=.065*G(d-.06,.25)*G(a-16,2.3)
        # Three separated lower lashes, plus a shorter wispy accent near the pupil.
        for j,(x0,dx,dz,w,opa) in enumerate([(25.8,.34,.58,.114,.52),(28.18,.50,.89,.15,.80),(29.82,.65,.76,.141,.74),(31.21,.71,.56,.123,.64)]):
            top=outline(np.array([x0]),np.array([False]))[1][0]+.105
            t=np.clip((top-z)/dz,0.,1.)
            v=(a-x0-dx*(.58*t+.42*t*t))
            ink=sm(t,0.,.13)*sm(t,1.,.79)*sm(abs(v),w*(1.-.74*t)+.058,w*(1.-.74*t)-.041)
            line=np.maximum(line,ink*opa)
        ridge=z-u-dep
        gate=sm(a,10.6,15.8)*sm(a,37.9,34.7)*sm(ridge,-.12,.39)
        shade=gate*(.243+.153*sm(a,21,30))*G(ridge-.45,2.16)
        depth=1.74+.33*G(a-21.5,5.)-.19*sm(a,29.,34.)
        crease=(.39*G(ridge-depth,.143)+.11*G(ridge-depth,.33))*sm(a,12.,19.3)*sm(a,34.8,29.)
        atlas[sl]=np.stack([wash,line,shade,crease],axis=2)
    im=bpy.data.images.new('415 | Lilac water • lower lashes and crease',width=W,height=H,alpha=True)
    im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED'
    im.pixels.foreach_set(atlas.clip(0,1).ravel());im.update();im.pack()
    return im
def apply():
    h=bpy.context.scene.objects['Head and hair | connected shell']
    contours(h)
    tr=h.data.materials[0].node_tree
    link=tr.links.new
    def label(st):return next(n for n in tr.nodes if n.label.startswith(st))
    def texture(st):return next(n for n in tr.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith(st))
    fr=tr.nodes.new('NodeFrame')
    fr.label='4.15   /   Lavender wash • separate lower and upper lid coordinates'
    fr.location=(3000,-6500)
    def node(kind,l,x,y):
        n=tr.nodes.new('ShaderNode'+kind);n.label=l;n.parent=fr;n.location=(x,y)
        return n
    def mix(a,b,amount,label,x,y):
        n=node('MixRGB',label,x,y)
        for i,v in enumerate((amount,a,b)):
            if isinstance(v,bpy.types.NodeSocket):link(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    def prop(key,desc,v,x,y):
        h[key]=v
        h.id_properties_ui(key).update(default=v,min=0.,max=1.,description=desc)
        n=node('Value',desc,x,y)
        d=n.outputs[0].driver_add('default_value').driver
        var=d.variables.new();var.name='v';var.type='SINGLE_PROP'
        var.targets[0].id=h;var.targets[0].data_path='["'+key+'"]';d.expression='v'
        return n.outputs[0]
    def prod(a,b,x,y):
        n=node('Math','Pigment amount',x,y);n.operation='MULTIPLY'
        link(a,n.inputs[0]);link(b,n.inputs[1]);return n.outputs[0]
    orig=next(n for n in tr.nodes if n.type=='VERTEX_COLOR' and n.layer_name=='413 | Porcelain')
    edges=[l.to_socket for l in orig.outputs[0].links]
    new=node('VertexColor','Outer cheek wash',-440,-1100);new.layer_name='415 | Rose water'
    c=mix(orig.outputs[0],new.outputs[0],prop('RoseCheek','Cheek • 颊色',.85,-440,-985),'Cheek tint',-162,-1003)
    for e in edges:link(c,e)
    al=pigment()
    low=node('TexImage','Lower lid • moving',-475,-30);up=node('TexImage','Upper lid • moving',-475,-470)
    for n,im in [(low,texture('413 | Lower rim')),(up,texture('413 | Plum upper lash'))]:
        n.image=al;n.extension='CLIP';link(im.inputs[0].links[0].from_socket,n.inputs[0])
    L=node('SeparateColor','Lower line and small fans',-121,-21)
    U=node('SeparateColor','Upper diffuse shadow',-121,-405)
    link(low.outputs[0],L.inputs[0]);link(up.outputs[0],U.inputs[0])
    ink=label('Only when blinking').outputs[0]
    dest=[v.to_socket for v in ink.links]
    s=prop('LidWash','Eyeshadow • 眼影',.81,82,-473)
    l=prop('LowerFlicks','Lower lashes • 下睫毛',.88,82,-175)
    # Preserve the full width of the upper band when closed.
    oc=node('Math','Upper lash exclusion',63,132);oc.operation='SUBTRACT'
    oc.inputs[0].default_value=1.
    link(label('Lash only').outputs[0],oc.inputs[1])
    gain=prod(oc.outputs[0],label('Violet detail').outputs[0],271,145)
    S=prod(gain,s,460,-376);Lash=prod(gain,l,460,-98)
    top=mix(ink,(.59,.21,.29,1),prod(S,U.outputs[2],677,-466),'Mauve haze',874,126)
    top=mix(top,(.255,.075,.127,1),prod(S,up.outputs[1],677,-675),'Upper crease',1072,100)
    top=mix(top,(.73,.168,.203,1),prod(S,L.outputs[0],677,-249),'Rose at lower lid',1271,70)
    top=mix(top,(.095,.035,.08,1),prod(Lash,L.outputs[1],677,-27),'Lower tapered lashes',1472,48)
    assert dest
    for d in dest:link(top,d)
    h.update_tag();bpy.context.scene.frame_set(1)
