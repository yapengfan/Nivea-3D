"""Nivea / local studio lighting response, using the existing flow maps."""
import bpy

def socket(nt,n,i,value):
    if isinstance(value,bpy.types.NodeSocket):nt.links.new(value,n.inputs[i])
    else:n.inputs[i].default_value=value

def make_group():
    nt=bpy.data.node_groups.new('530 | Moonlight • silver and nacre','ShaderNodeTree')
    for title,kind,default in [('Pigment','Color',(.8,.8,.8,1)),('Grain','Vector',(0.,0.,0.)),('Brush','Float',.5),('Fibre','Float',0.),('Depth','Float',.85),('Pearl','Float',.75)]:
        sp=nt.interface.new_socket(name=title,in_out='INPUT',socket_type='NodeSocket'+kind)
        sp.default_value=default
        if kind=='Float':sp.min_value=0.;sp.max_value=1.5
    nt.interface.new_socket(name='Tint',in_out='OUTPUT',socket_type='NodeSocketColor')
    def node(typ,x,y,label=''):
        a=nt.nodes.new(typ);a.location=x,y;a.label=label
        return a
    inp=node('NodeGroupInput',-1180,400)
    pigment,grain,brush,fibre,depth,pearl=inp.outputs[:6]
    def vec(mode,a,b,x,y,tag):
        n=node('ShaderNodeVectorMath',x,y,tag);n.operation=mode
        socket(nt,n,0,a)
        if b is not None:socket(nt,n,1,b)
        return n.outputs['Value' if mode=='DOT_PRODUCT' else 'Vector']
    def math(mode,a,b,x,y,tag=''):
        n=node('ShaderNodeMath',x,y,tag);n.operation=mode
        socket(nt,n,0,a);socket(nt,n,1,b)
        return n.outputs[0]
    def mix(mode,f,a,b,x,y,tag):
        n=node('ShaderNodeMixRGB',x,y,tag);n.blend_type=mode
        for i,v in enumerate([f,a,b]):socket(nt,n,i,v)
        return n.outputs[0]
    def ramp(a,keys,x,y,tag):
        n=node('ShaderNodeValToRGB',x,y,tag);socket(nt,n,0,a)
        r=n.color_ramp;r.interpolation='EASE'
        r.elements.remove(r.elements[1])
        for i,(p,c) in enumerate(keys):
            e=r.elements.new(p) if i else r.elements[0];e.position=p
            e.color=(*(c if isinstance(c,tuple) else [c]*3),1.)
        return n.outputs[0]
    geo=node('ShaderNodeNewGeometry',-1200,-20)
    light=(.53,-.53,.66)
    ndl=vec('DOT_PRODUCT',geo.outputs['Normal'],light,-953,60,'Window direction')
    painted=ramp(ndl,[(.01,(.58,.475,.765)),(.19,(.642,.54,.82)),(.31,(.817,.761,.915)),(.59,(.88,.83,.97)),(.66,(1.,.98,1.)),(.97,(1.08,1.043,1.04))],-700,440,'Lilac half-tone')
    diff=mix('MULTIPLY',depth,pigment,painted,-375,444,'Soft bands')
    half=vec('NORMALIZE',vec('ADD',geo.outputs['Incoming'],light,-920,-195,'Half angle'),None,-714,-220,'Key + camera')
    t=vec('DOT_PRODUCT',grain,half,-432,-187,'Flow across each lock')
    t=math('ABSOLUTE',t,0,-231,-176)
    shimmer=ramp(t,[(0.,.4),(.052,.64),(.13,.09),(.214,.026),(.25,.134),(.293,.015),(.36,0.)],-21,-238,'Silver ribbon and echo')
    gate=ramp(ndl,[(.0,.02),(.33,.51),(.69,.99)],-401,55,'No light on reverse')
    shine=math('MULTIPLY',shimmer,gate,250,-118)
    line=math('MULTIPLY',fibre,shine,458,-105,'Combed locks')
    raised=math('MULTIPLY',brush,2.5,255,90,'Original glint mask')
    raised=math('ADD',raised,.32,466,104)
    value=math('MULTIPLY',raised,line,679,70)
    value=math('MULTIPLY',pearl,value,885,76)
    brush_sheen=mix('ADD',value,diff,(.86,.778,1.,1.),1076,380,'Catchlight')
    out=node('NodeGroupOutput',1308,342)
    socket(nt,out,0,brush_sheen)
    return nt

def neckline():
    """Blend the collar facing into the old seam field. Original coordinates stay available."""
    import numpy as np
    def sm(lo,hi,a):
        t=np.clip((a-lo)/(hi-lo),0,1)
        return t*t*(3-2*t)
    o=bpy.data.objects['GPT_Body_Hair_Costume']
    x,y,z=(np.array([o.matrix_world@v.co for v in o.data.vertices])*1000).T
    a=abs(y+12.22)
    data=np.array([v.vector[:] for v in o.data.attributes['510 | Seam coordinates'].data])
    u,v,gate=data.T
    d=u+.0081*np.maximum(v,0)**2
    radius=22.7+.0265*np.maximum(293-z,0.)**2
    target=a-radius
    blend=sm(261,277,z)*sm(302,291,z)*sm(86,103,x)*sm(154,128,x)*sm(49,38,a)
    u+=(target-d)*blend
    gate[:]=np.maximum(gate,blend*sm(14.8,20.8,a)*sm(-6.,-2.,target))
    attr=o.data.attributes.new('530 | Neckline','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',data.astype('f').ravel())
    group=bpy.data.node_groups['510 | Bias binding • armhole']
    next(n for n in group.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='510 | Seam coordinates').attribute_name=attr.name

def apply():
    neckline()
    g=make_group()
    for m in bpy.data.materials:
        hair=m.name.startswith('Nivea | V410')
        if not hair and not m.name.startswith(('V48 | Silver fringe','419 |')):continue
        nt=m.node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        em=next(n for n in nt.nodes if n.type=='EMISSION')
        old=bs.inputs['Base Color'].links[0].from_socket
        target=nt.nodes.new('ShaderNodeGroup')
        target.name=target.label='530 | Moonlight'
        target.node_tree=g;target.width=214
        target.location=bs.location.x-246,bs.location.y+344
        socket(nt,target,'Pigment',old)
        if hair:
            socket(nt,target,'Grain',next(n for n in nt.nodes if n.type=='TANGENT').outputs[0])
            socket(nt,target,'Brush',next(n for n in nt.nodes if n.label.startswith('Tone • Ridge')).outputs[2])
            socket(nt,target,'Fibre',1.)
            sub='underlayers' in m.name
            socket(nt,target,'Depth',.88 if sub else .68)
            socket(nt,target,'Pearl',.53 if sub else .74)
        else:
            socket(nt,target,'Depth',.56 if 'flight membrane' in m.name else .69)
            if m.name.startswith('419 |'):
                pal=next(n for n in nt.nodes if n.label=='Moonlit palette').color_ramp
                for el in pal.elements:
                    c=el.color
                    el.color=(c[0]**1.23,c[1]**1.25,c[2]**1.10,1.)
        socket(nt,bs,'Base Color',target.outputs[0])
        socket(nt,em,'Color',target.outputs[0])
    bpy.context.view_layer.update()


