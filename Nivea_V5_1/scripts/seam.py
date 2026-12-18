"""A curved armhole in undeformed garment coordinates. The original UVs and slots remain editable."""
import bpy
import numpy as np
from sleeves import smooth

def contour():
    group=bpy.data.node_groups.new('510 | Bias binding • armhole','ShaderNodeTree')
    group.interface.new_socket(name='Original',in_out='INPUT',socket_type='NodeSocketShader')
    group.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    def new(kind,x,y,title=''):
        n=group.nodes.new(kind)
        n.location=x,y
        n.label=title
        return n
    def link(node,i,value):
        if isinstance(value,bpy.types.NodeSocket):
            group.links.new(value,node.inputs[i])
        else:
            node.inputs[i].default_value=value
    def math(op,x,y,a,b=0):
        n=new('ShaderNodeMath',x,y)
        n.operation=op
        link(n,0,a)
        link(n,1,b)
        return n.outputs[0]
    def mix(x,y,w,a,b):
        n=new('ShaderNodeMixShader',x,y)
        link(n,0,w)
        link(n,1,a)
        link(n,2,b)
        return n.outputs[0]
    def ramp(x,y,d,a,b,title):
        n=new('ShaderNodeMapRange',x,y,title)
        n.interpolation_type='SMOOTHSTEP'
        link(n,0,d)
        link(n,1,a)
        link(n,2,b)
        return n.outputs[0]
    inp=new('NodeGroupInput',700,460)
    out=new('NodeGroupOutput',1260,390)
    attr=new('ShaderNodeAttribute',-1560,380,'Rest seam • millimetres')
    attr.attribute_name='510 | Seam coordinates'
    split=new('ShaderNodeSeparateXYZ',-1350,400)
    link(split,0,attr.outputs['Vector'])
    u,v,gate=split.outputs
    # Evaluate the quadratic along each triangle at shading time.
    up=math('MAXIMUM',-1130,180,v,0.)
    t=math('MULTIPLY',-930,180,up,up)
    falloff=math('MULTIPLY',-735,180,t,.0081)
    d=math('ADD',-540,350,u,falloff)
    mask=ramp(-330,350,d,-.56,.58,'Silk to skin')
    edge=math('ABSOLUTE',-330,20,math('ADD',-550,0,d,1.0))
    thread=ramp(-105,-10,edge,.14,.53,'Rolled silver edge')
    def paint(x,y,title,color,rough,fill,spec):
        bs=new('ShaderNodeBsdfPrincipled',x,y,title)
        bs.hide=True
        for slot,value in [('Base Color',color),('Specular IOR Level',spec),('Roughness',rough)]:link(bs,slot,value)
        em=new('ShaderNodeEmission',x,y-88)
        link(em,0,color)
        return mix(x+230,y,fill,bs.outputs[0],em.outputs[0])
    skin=paint(0,615,'Rose porcelain',(.944,.736,.735,1),.53,.27,.21)
    cloth=paint(0,-310,'Bodice facing',(.875,.835,.94,1),.46,.28,.28)
    trim=paint(0,-610,'Fine piping',(.699,.622,.803,1),.35,.27,.42)
    seam=mix(460,-45,thread,cloth,trim)
    patch=mix(700,210,mask,seam,skin)
    result=mix(977,390,gate,inp.outputs[0],patch)
    link(out,0,result)
    return group

def apply():
    obj=bpy.data.objects['GPT_Body_Hair_Costume']
    x,y,z=(np.array([obj.matrix_world@v.co for v in obj.data.vertices])*1000).T
    a=abs(y+12.22)
    upper=a-55.5+.11*np.clip(121.-x,-13.,27.)
    lower=.46*(z-226.)-.49*(x-119.)+.27*(a-55.)+1.67*np.maximum(a-58.,0.)
    blend=smooth(237,257,z)
    u=blend*upper+(1.-blend)*lower
    v=np.maximum(z-221.,0.)*blend
    distance=u+.0081*np.maximum(v,0.)**2
    gate=smooth(161,203,z)*smooth(292,272,z)*smooth(68,97,x)*smooth(165,137,x)
    gate*=smooth(-13,-3.0,distance)*smooth(77,53,distance)*smooth(19,37,a)
    attr=obj.data.attributes.new('510 | Seam coordinates','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.column_stack((u,v,gate)).astype('f').ravel())
    group=contour()
    for slot in (0,8,11):
        nt=obj.data.materials[slot].node_tree
        finish=next(n for n in nt.nodes if n.label=='421 | Studio finish')
        socket=finish.inputs['Surface']
        n=nt.nodes.new('ShaderNodeGroup')
        n.node_tree=group
        n.label='510 | Armhole facing'
        n.location=finish.location.x-110,finish.location.y+335
        nt.links.new(socket.links[0].from_socket,n.inputs['Original'])
        nt.links.new(n.outputs['Surface'],socket)
    # Restrict post-skin smoothing to the underarm, where the original rigid weights meet.
    amount=smooth(183,216,z)*smooth(251,230,z)*smooth(33,48,a)*smooth(87,61,a)
    amount*=smooth(69,91,x)*smooth(146,121,x)
    region=obj.vertex_groups.new(name='510 | Axillary fold')
    for idx in np.flatnonzero(amount>.001):
        region.add([int(idx)],float(amount[idx]),'REPLACE')
    mod=obj.modifiers.new('510 | Soften underarm on lift','CORRECTIVE_SMOOTH')
    mod.vertex_group=region.name
    mod.smooth_type='LENGTH_WEIGHTED'
    mod.factor=.76
    mod.iterations=5
    mod.use_pin_boundary=True
    bpy.context.view_layer.update()
