"""Resting eyelid occlusion in the existing 4.13 pigment space."""
import bpy

def apply():
    head=bpy.data.objects['Head and hair | connected shell']
    tree=head.data.materials[0].node_tree
    def label(tag):
        return next(n for n in tree.nodes if n.label==tag)
    def source(n,i):
        return n.inputs[i].links[0].from_node
    def connect(s,n,idx):
        if isinstance(s,bpy.types.NodeSocket):
            tree.links.new(s,n.inputs[idx])
        else:
            n.inputs[idx].default_value=s
    frame=tree.nodes.new('NodeFrame')
    frame.label='5.1    /    Resting lids • iris coverage'
    frame.location=(-1300,-7600)
    def new(kind,name,x,y):
        n=tree.nodes.new(kind)
        n.parent=frame
        n.location=x,y
        n.label=name
        return n
    def op(mode,a,b,name,x,y):
        n=new('ShaderNodeMath',name,x,y)
        n.operation=mode
        connect(a,n,0)
        connect(b,n,1)
        return n.outputs[0]
    upper=label('413 | Plum upper lash • blink')
    lower=label('413 | Lower rim')
    ink=label('Retain lash between blinks')
    iris=label('413 | Violet iris pair')
    up_mul=source(source(source(upper,0),1),1)
    lo_mul=source(source(source(lower,0),1),1)
    half=source(up_mul,0)
    assert source(lo_mul,0)==half and half.inputs[1].default_value==.5
    b=half.inputs[0].links[0].from_socket
    head['LidRest']=.12
    head.id_properties_ui('LidRest').update(min=0.,max=.23,default=.12,description='上下睑静态遮盖。0 回到 V5.0 开合，闭眼位置固定。')
    prop=new('ShaderNodeValue','LidRest • 上下睑遮盖',0,220)
    prop.outputs[0].default_value=head['LidRest']
    drv=prop.outputs[0].driver_add('default_value').driver
    drv.type='SCRIPTED'
    var=drv.variables.new()
    var.name='rest'
    var.type='SINGLE_PROP'
    var.targets[0].id=head
    var.targets[0].data_path='["LidRest"]'
    drv.expression='rest'
    head.update_tag()
    tree.update_tag()
    remain=op('SUBTRACT',1.,b,'Remaining travel',0,0)
    bias=op('MULTIPLY',remain,prop.outputs[0],'Fade into complete blink',205,145)
    for i,(n,ratio) in enumerate(((up_mul,.46),(lo_mul,.595))):
        extra=op('MULTIPLY',bias,ratio,['Upper • rest','Lower • rest'][i],425,180-i*240)
        coord=op('ADD',half.outputs[0],extra,'Travel',630,180-i*240)
        connect(coord,n,0)
    # Move the existing lower pigment edge over the unscaled iris in the open branch as well.
    coverage=op('MULTIPLY',lower.outputs['Alpha'],iris.outputs['Alpha'],'Confine to original iris paint',0,-310)
    gain=op('MULTIPLY',prop.outputs[0],40.,'Rest mix',220,-310)
    strength=op('MULTIPLY',coverage,op('MINIMUM',gain,1.,'Limit',430,-310),'Lower contact',640,-310)
    blend=new('ShaderNodeMixRGB','Lower waterline',860,-260)
    connect(strength,blend,0)
    connect(ink.inputs[1].links[0].from_socket,blend,1)
    connect(lower.outputs[0],blend,2)
    connect(blend.outputs[0],ink,1)
    bpy.context.view_layer.update()
