"""V5.3 • Preserve the original pigments, add directional satin and faceted highlights.
The neckline uses the original 417 rest-space warp. Seam masks, skin, alpha,
normal maps and all pre-existing shader branches remain attached.
"""
import bpy

def node(t,typ,x,y,label):
    n=t.nodes.new('ShaderNode'+typ)
    n.location=x,y
    n.label=label
    return n

def connect(t,n,i,v):
    if isinstance(v,bpy.types.NodeSocket):t.links.new(v,n.inputs[i])
    else:n.inputs[i].default_value=v

def tint(t,x,y,kind,source,amount,pigment,label):
    m=node(t,'MixRGB',x,y,label)
    m.blend_type=kind
    for i,v in enumerate((amount,source,pigment)):connect(t,m,i,v)
    return m.outputs[0]

def palette(t,v,x,y,stops,label):
    r=node(t,'ValToRGB',x,y,label)
    r.color_ramp.interpolation='EASE'
    def set_point(e,p,c):
        e.position=p
        e.color=(*c,1)
    stops=list(stops)
    set_point(r.color_ramp.elements[0],*stops[0])
    set_point(r.color_ramp.elements[-1],*stops[-1])
    for p,c in stops[1:-1]:set_point(r.color_ramp.elements.new(p),p,c)
    connect(t,r,0,v)
    return r.outputs[0]

def make_finish(kind):
    t=bpy.data.node_groups.new('530 | '+kind,'ShaderNodeTree')
    for slot,io in [('Pigment','INPUT'),('Depth','INPUT'),('Lustre','INPUT'),('Colour','OUTPUT')]:
        f=t.interface.new_socket(name=slot,in_out=io,socket_type='NodeSocketFloat' if slot in ('Depth','Lustre') else 'NodeSocketColor')
        if f.socket_type=='NodeSocketFloat':f.min_value=0;f.max_value=1
    source=t.nodes.new('NodeGroupInput')
    source.location=(-1030,460)
    out=t.nodes.new('NodeGroupOutput')
    out.location=(690,345)
    geo=node(t,'NewGeometry',-1030,230,'Smooth surface')
    def dot(a,b,x,y):
        d=node(t,'VectorMath',x,y,'Directional cosine')
        d.operation='DOT_PRODUCT'
        connect(t,d,0,a)
        connect(t,d,1,b)
        return d.outputs['Value']
    normal=geo.outputs['Normal']
    sky=dot(normal,(.56,-.47,.68),-801,221)
    refl=node(t,'VectorMath',-786,-121,'Reflection')
    refl.operation='REFLECT'
    connect(t,refl,0,geo.outputs['Incoming'])
    connect(t,refl,1,normal)
    line=dot(refl.outputs[0],(-.25,.41,-.876),-548,-121)
    if kind=='Pearl satin':
        shades=[(0.,(.59,.48,.81)),(.20,(.66,.55,.86)),(.36,(.85,.77,.96)),(.69,(.965,.91,1.)),(.93,(1.02,.997,1.))]
        flashes=[(.0,(0,0,0)),(.37,(.016,.021,.04)),(.56,(.33,.29,.45)),(.64,(.12,.10,.17)),(.86,(.024,.02,.04)),(.96,(.31,.275,.345))]
    elif kind=='Silver filigree':
        shades=[(.0,(.31,.24,.54)),(.30,(.51,.40,.65)),(.48,(.82,.74,.97)),(.83,(1.,.97,1.))]
        flashes=[(0.,(.0,.0,.01)),(.24,(.017,.023,.05)),(.33,(.45,.42,.62)),(.41,(.0,.0,.0)),(.72,(.01,.01,.02)),(.805,(.86,.84,1.08)),(.93,(.15,.15,.21))]
    else:
        shades=[(.0,(.48,.21,.87)),(.34,(.60,.33,.95)),(.51,(.74,.51,1.)),(.88,(.96,.78,1.06))]
        flashes=[(0.,(0.,0.,0.)),(.255,(.03,.03,.08)),(.34,(.34,.34,.60)),(.41,(0.,0.,0.)),(.73,(.01,.01,.02)),(.885,(.91,.94,1.2)),(.965,(.09,.1,.21))]
    shadow=palette(t,sky,-520,230,shades,'Two-tone body colour')
    return_light=palette(t,line,-254,-119,flashes,'Nacre and reflection')
    base=tint(t,-159,346,'MULTIPLY',source.outputs[0],source.outputs[1],shadow,'Cool fold')
    final=tint(t,238,346,'ADD',base,source.outputs[2],return_light,'Painted softbox')
    connect(t,out,0,final)
    return t

def source(socket):
    return socket.links[0].from_socket if socket.is_linked else tuple(socket.default_value)

def coat(m,shader,group,depth,shine,*,collar=False):
    t=m.node_tree
    base=shader.inputs['Base Color']
    paint=source(base)
    n=t.nodes.new('ShaderNodeGroup')
    n.node_tree=group
    n.label=group.name
    n.width=190
    x,y=shader.location_absolute
    n.parent=shader.parent
    n.location=shader.location.x-265,shader.location.y+364
    if collar:
        uv=next(a for a in t.nodes if a.label=='417 | Warp and weft')
        split=node(t,'SeparateXYZ',x-1030,y+501,'Rest pattern')
        connect(t,split,0,uv.outputs[0])
        step=node(t,'MapRange',x-818,y+509,'Neckline • warp height')
        step.interpolation_type='SMOOTHSTEP'
        connect(t,step,0,split.outputs['Y'])
        connect(t,step,1,2.62)
        connect(t,step,2,3.025)
        paint=tint(t,x-545,y+498,'MULTIPLY',paint,step.outputs[0],(.775,.68,.946,1),'Stiff lilac facing')
    connect(t,n,0,paint)
    connect(t,n,1,depth)
    connect(t,n,2,shine)
    result=n.outputs[0]
    for slot in [shader.inputs['Emission Color']]+[q.inputs[0] for q in t.nodes if q.type=='EMISSION']:
        if slot.is_linked and base.is_linked and source(slot)==source(base):
            t.links.new(result,slot)
    t.links.new(result,base)

def apply():
    groups={}
    for k in ('Pearl satin','Silver filigree','Lavender crystal'):
        groups[k]=bpy.data.node_groups.get('530 | '+k) or make_finish(k)
    fabric={'Guipure':(.63,.36,.395,.425),'Ruche':(.69,.25,.24,.535),
            'Upper sleeve':(.62,.24,.291,.482),'Train':(.61,.46,.20,.39),
            'Pump':(.63,.54,0.,0.)}
    for m in bpy.data.materials:
        if m.get('530 silk') or not m.node_tree:continue
        nt=m.node_tree
        by={n.label:n for n in nt.nodes}
        name=m.name
        kind=next((k for k in fabric if name.startswith('Bridal | '+k)),None)
        if kind:
            depth,shine,pattern,rough=fabric[kind]
            bs=by['Light-responsive painted surface']
            coat(m,bs,groups['Pearl satin'],depth,shine,collar=kind=='Guipure')
            if pattern:
                by['Woven motif depth'].inputs[1].default_value=pattern
                by['Silk roughness'].inputs[0].default_value=rough
                by['Raised pick'].inputs[1].default_value=.57
                by['Jacquard'].inputs['Strength'].default_value=.32
            if 'Embroidered edge depth' in by:
                by['Embroidered edge depth'].inputs[1].default_value=1.07
                by['Underside of silver thread'].inputs[2].default_value=(.146,.091,.266,1.)
                by['Sterling'].inputs[1].default_value=.53
            if kind=='Train':
                by['Violet folds'].inputs[1].default_value=.62
                bs.inputs['Anisotropic'].default_value=.655
            if kind=='Pump':
                bs.inputs['Coat Weight'].default_value=.49
                bs.inputs['Coat Roughness'].default_value=.165
            if 'Lining | fine silk' in by:
                coat(m,by['Lining | fine silk'],groups['Pearl satin'],.55,.14)
            by['Illustration fill light'].inputs[0].default_value=.19
        elif name.startswith(('416 |','417 | Silver silk','418 | Polished silver','V415 | Blossom','Bridal | Silver','415 | Six plaits')):
            bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            if name.startswith('416 | Crystal'):
                coat(m,bs,groups['Lavender crystal'],.94,.34)
                bs.inputs['Coat Weight'].default_value=.48
                bs.inputs['Coat Roughness'].default_value=.102
                bs.inputs['Emission Strength'].default_value=.078
                by['Cut contrast with softened inner reflections'].inputs[0].default_value=.62
                r=by['Deep violet through ice lilac'].color_ramp.elements
                r[0].color=(.11,.043,.30,1)
                r[1].color=(.30,.156,.566,1)
            elif name.startswith(('416 | Fittings','416 | Silver','417 | Silver silk','418 | Polished','V415 | Blossom','Bridal | Silver')):
                edge=name.startswith(('V415 | Blossom','Bridal | Silver'))
                coat(m,bs,groups['Silver filigree'],.76,.085 if edge else .29)
                if not bs.inputs['Emission Strength'].is_linked:
                    bs.inputs['Emission Strength'].default_value=.12 if edge else .145
                if 'Satin polish variation' in by:
                    by['Satin polish variation'].inputs[3].default_value=.17
                    by['Satin polish variation'].inputs[4].default_value=.31
            else:
                coat(m,bs,groups['Pearl satin'],.65,.21)
                if 'Original silver and lilac colour family' in by:
                    r=by['Original silver and lilac colour family'].color_ramp.elements
                    r[0].color=tuple(.69*v for v in r[0].color[:3])+(1.,)
                    r[1].color=tuple(.87*v for v in r[1].color[:3])+(1.,)
                    bs.inputs['Anisotropic'].default_value=.31
                if 'Yarn cores soften the reflection' in by:
                    bs.inputs['Anisotropic'].default_value=.59
                    by['Delicate relief along the thread bundle'].inputs['Strength'].default_value=.485
                    by['Yarn cores soften the reflection'].inputs[4].default_value=.54
                if name.startswith('415 | Six plaits'):
                    bs.inputs['Emission Strength'].default_value=.135
                    bs.inputs['Anisotropic'].default_value=.3
        else:
            continue
        m['530 silk']=True
    bpy.context.view_layer.update()

