"""Clean shoulder transition and two old swatches behind hip ornaments."""
import bpy,numpy as np
from limits import sm
def apply():
    s=bpy.context.scene
    ob=s.objects['GPT_Body_Hair_Costume']
    m=ob.data
    x,y,z=(np.array([ob.matrix_world@v.co for v in m.vertices])*1000.).T
    a=abs(y+12.22)
    # Only the three original material slots which still see pigment here
    # are modified. Texture values are assigned to the rest points.
    def veil(idx,field,hue,tag):
        mat=m.materials[idx]
        if idx==0:
            mat=mat.copy();mat.name='415 | Transition around collar'
            m.materials[idx]=mat
        t=mat.node_tree
        layer=m.attributes.new('415 | '+tag,'FLOAT','POINT')
        layer.data.foreach_set('value',field.astype('f'))
        def node(kind,p,q):
            r=t.nodes.new('ShaderNode'+kind);r.location=(p,q);r.label=tag
            return r
        L=t.links.new
        out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        a,b=out.location
        old=out.inputs[0].links[0].from_socket
        amount=node('Attribute',a-80,b+340)
        amount.attribute_name=layer.name
        veil=node('MixShader',a+536,b)
        sh=node('BsdfPrincipled',a+68,b-136)
        sh.inputs['Base Color'].default_value=(*hue,1.)
        sh.inputs['Roughness'].default_value=.54
        sh.inputs['Specular IOR Level'].default_value=.19
        fill=node('Emission',a+110,b+224)
        fill.inputs['Color'].default_value=(*hue,1.)
        fill.inputs['Strength'].default_value=1.05
        illum=node('MixShader',a+355,b+86)
        illum.inputs[0].default_value=.69
        L(sh.outputs[0],illum.inputs[1]);L(fill.outputs[0],illum.inputs[2])
        L(amount.outputs['Fac'],veil.inputs[0])
        L(old,veil.inputs[1]);L(illum.outputs[0],veil.inputs[2]);L(veil.outputs[0],out.inputs[0])
        out.location=(a+765,b)
    veil(0,sm(z,265,282)*sm(z,305,296)*sm(a,14,22)*sm(a,61,35)*sm(x,74.,96.),(.93,.743,.741),'Shoulder tone')
    veil(4,sm(x,135,156)*sm(z,76,86)*sm(a,26,39)*sm(a,72,54),(.91,.838,.943),'Hip underlap')
    veil(13,sm(x,92,111)*sm(z,97,109)*sm(z,128,121)*sm(a,53,60)*sm(a,84,73),(.865,.786,.916),'Skirt facing')
    m.update()
