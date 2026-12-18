"""A soft, rose-tinted light break on skin with iris and eyelash exclusion."""
import bpy

NAME='530 | Camellia • skin light'

def node(t,kind,x,y,name):
    n=t.nodes.new('ShaderNode'+kind)
    n.label=name
    n.location=x,y
    return n

def set_input(t,n,i,src):
    if isinstance(src,bpy.types.NodeSocket):
        t.links.new(src,n.inputs[i])
    else:
        n.inputs[i].default_value=src

def make_skin():
    t=bpy.data.node_groups.new(NAME,'ShaderNodeTree')
    for name,kind in [('Paint','Color'),('Normal','Vector'),('Amount','Float'),('Local rose','Float')]:
        s=t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
        if kind=='Float':
            s.min_value=0
            s.max_value=1
    t.interface.new_socket(name='Pigment',in_out='OUTPUT',socket_type='NodeSocketColor')
    i=t.nodes.new('NodeGroupInput')
    i.location=(-930,150)
    o=t.nodes.new('NodeGroupOutput')
    o.location=(670,230)
    d=node(t,'VectorMath',-690,-140,'Key side')
    d.operation='DOT_PRODUCT'
    set_input(t,d,0,i.outputs['Normal'])
    set_input(t,d,1,(.764,-.399,.505))
    m=node(t,'MapRange',-440,-140,'Soft light boundary')
    m.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([d.outputs['Value'],.115,.625,1.,0.]):set_input(t,m,j,v)
    def blend(op,a,b,f,x,y,name):
        n=node(t,'MixRGB',x,y,name)
        n.blend_type=op
        for j,v in enumerate([f,a,b]):set_input(t,n,j,v)
        return n.outputs[0]
    hue=blend('MIX',(1.148,.925,.909,1),(.995,.695,.764,1),m.outputs[0],-183,-107,'Ivory to mauve')
    wash=blend('MULTIPLY',hue,(1.04,.625,.724,1),i.outputs['Local rose'],40,-140,'Cheeks and joints')
    final=blend('MULTIPLY',i.outputs['Paint'],wash,i.outputs['Amount'],302,229,'Tint density')
    t.links.new(final,o.inputs['Pigment'])
    return t

def attach(t,g,dest,src,normal,amount,rose,loc):
    n=node(t,'Group',*loc,'530 | Skin pigment')
    n.node_tree=g
    n.width=216
    for j,v in enumerate([src,normal,amount,rose]):set_input(t,n,j,v)
    for sock in dest:t.links.new(n.outputs[0],sock)
    return n

def find(t,tag):
    return next(n for n in t.nodes if n.label==tag)

def face(head,g):
    t=head.data.materials[0].node_tree
    skin=find(t,'Isolate forehead, cheeks and chin')
    paint=skin.inputs[2].links[0].from_socket
    normal=find(t,'Continuous shade only on moving eyelids').inputs[2].links[0].from_socket
    split=node(t,'SeparateColor',-1450,-8000,'Cheek gradient')
    set_input(t,split,0,paint)
    m=node(t,'MapRange',-1210,-8000,'Existing flush')
    m.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([split.outputs[1],.775,.59,0.,.20]):set_input(t,m,j,v)
    # The open and closed states have separate lid paint. Exclude ink,
    # pearlescent sclera, iris and lash pixels, retaining the skin underneath.
    dst=find(t,'Preserve lavender and skin undertones').inputs['Color']
    old=dst.links[0].from_socket
    sep=node(t,'SeparateColor',-1620,-8450,'Lid paint and iris')
    set_input(t,sep,0,old)
    def math(op,a,b,x,y):
        n=node(t,'Math',x,y,'Skin protection')
        n.operation=op
        set_input(t,n,0,a)
        set_input(t,n,1,b)
        return n.outputs[0]
    def soft(a,lo,hi,x,y):
        n=node(t,'MapRange',x,y,'Pigment range')
        n.interpolation_type='SMOOTHSTEP'
        for j,v in enumerate([a,lo,hi]):set_input(t,n,j,v)
        return n.outputs[0]
    rosy=soft(math('SUBTRACT',sep.outputs[0],sep.outputs[2],-1390,-8450),.018,.113,-1180,-8450)
    pale=soft(sep.outputs[0],.50,.84,-1180,-8720)
    pigment=math('MULTIPLY',rosy,pale,-970,-8450)
    mask=math('MULTIPLY',skin.inputs[0].links[0].from_socket,pigment,-750,-8450)
    strength=math('MULTIPLY',mask,.87,-530,-8450)
    attach(t,g,[dst],old,normal,strength,m.outputs[0],(-290,-8200))

def patch(t,g,tag,amount):
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED' and n.label==tag)
    em=next(q for q in t.nodes if q.type=='MIX_SHADER' and q.inputs[1].links and q.inputs[1].links[0].from_node==bs).inputs[2].links[0].from_node
    geo=node(t,'NewGeometry',-1630,-2150,'Skin normal')
    attach(t,g,[bs.inputs['Base Color'],em.inputs['Color']],bs.inputs['Base Color'].default_value[:],geo.outputs['Normal'],amount,0.,(-1380,-2150))

def limb(mat,g,amount,mask=''):
    t=mat.node_tree
    geo=node(t,'NewGeometry',-1790,-4700,'Skin normal')
    tint=next((n.outputs['Fac'] for n in t.nodes if n.type=='ATTRIBUTE' and n.attribute_name==mask),0.) if mask else 0.
    if mask.startswith('420 | Knee'):
        # Continue the original ankle tone at the transition to slot 0.
        tex=node(t,'TexCoord',-2620,-4630,'Resting body')
        z=node(t,'SeparateXYZ',-2400,-4630,'Ankle level')
        set_input(t,z,0,tex.outputs['Generated'])
        fade=node(t,'MapRange',-2140,-4630,'Fade at ankle')
        fade.interpolation_type='SMOOTHSTEP'
        for j,v in enumerate([z.outputs['Z'],.285,.412,0.,amount]):set_input(t,fade,j,v)
        amount=fade.outputs[0]
    targets=[find(t,'Light-responsive painted surface').inputs['Base Color'],find(t,'Retain drawn lines in shadow').inputs['Color']]
    for j,dest in enumerate(targets):
        n=dest.links[0].from_node
        if n.parent and 'Armhole transition' in n.parent.label:dest=n.inputs[1]
        attach(t,g,[dest],dest.links[0].from_socket,geo.outputs['Normal'],amount,tint,(-1430,-4630-325*j))

def apply():
    if bpy.data.node_groups.get(NAME):return
    g=make_skin()
    h=bpy.data.objects['Head and hair | connected shell']
    b=bpy.data.objects['GPT_Body_Hair_Costume']
    face(h,g)
    patch(bpy.data.node_groups['510 | Bias binding • armhole'],g,'Rose porcelain',.80)
    patch(b.data.materials[0].node_tree,g,'Shoulder tone',.8)
    limb(h.data.materials[5],g,.57)
    for idx in [4,11,12]:
        limb(b.data.materials[idx],g,.80,'420 | Knee '+str(idx))
    for side in 'LR':
        limb(bpy.data.objects['Hand.'+side].data.materials[0],g,.81,'420 | Knuckle tint')
    bpy.context.view_layer.update()

