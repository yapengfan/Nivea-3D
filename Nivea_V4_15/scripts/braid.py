"""Six pearl silk ribbons. Local weave field repeated by rest-distance along each shuttle.
The original Blender bake UV remains active on all of the metalwork.
"""
import numpy as np,bpy
from insignia import MASTER
from limits import G,sm
def ribbon_map():
    # One cycle of the diagonally crossing satin braids. Longitudinal coordinate
    # uses lengths on the actual centreline, never the old packed bake UV.
    W,H=1024,512
    u,v=np.meshgrid((np.arange(W,dtype='f')+.5)/W,(np.arange(H,dtype='f')+.5)/H)
    x=2*v-1
    side=abs(x)
    # Two pairs of folded silk plies and the slimmer warp cords at either edge.
    # Slim paired cords with a softened seam down the middle and S bends at each wrap.
    bend=.017*np.sin(4*np.pi*u)
    roundX=np.sqrt((x-bend)**2+.0015)
    warp=2*u-1.13*roundX
    warp+=.065*np.sin(2*np.pi*(2*u+.12*roundX))
    beat=np.cos(2*np.pi*warp)
    valley=np.power(np.clip(.5-.5*beat,0.,1.),4)
    fine=np.cos(2*np.pi*warp*6)+.45*np.cos(2*np.pi*(warp*11-.2))
    sat=.907-.176*valley+.032*fine-.227*G(roundX,.072)-.189*G(side-.706,.043)
    sat+=.144*G(roundX-.332,.19)+.037*np.sin(32*np.pi*roundX)
    sat+=.051*np.cos(2*np.pi*(u+warp)) * np.sign(x)
    mid=G(side-.31,.18)
    t=sm(side,.65,.83)
    h=(.41+.118*beat+.022*fine+.211*G(roundX-.33,.212)-.215*G(x,.054))*sm(side,.77,.64)
    h+=.47*G(side-.884,.12)
    rope=np.cos(2*np.pi*(5*u-1.25*x))
    silk=(1.-t)*sat+t*(.777+.124*rope)
    arr=np.stack([.82*silk,np.clip(h,0.,1.),np.clip(mid*.57+.40*t+.11*rope*t,0.,1.),np.ones_like(x)],-1)
    im=bpy.data.images.new('415 | Silk knot • chevron plies and double selvedge',width=W,height=H,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(arr.clip(0,1).astype('f').ravel());im.update();im.pack()
    return im
def apply():
    me=bpy.data.meshes[MASTER]
    assert me.get('V415 finished')
    p=np.array([v.co[:] for v in me.vertices]).reshape(6,37,13,3)
    center=p[0,:,4,:2]
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
    w=np.linalg.norm(p[0,6,6,:2]-p[0,6,2,:2])
    # Maintain an uninterrupted seam across the top, even over individual cuts
    # in the baked UV. Z stores a soft occlusion term where bands pass beneath.
    cross=np.array([-.997,-.997,-.997,-.842,0,.842,.997,.997,.997,.997,.996,-.996,-.997])
    a=me.attributes.new('415 | Braid along each shuttle','FLOAT_VECTOR','CORNER')
    ids=np.array([li.vertex_index for li in me.loops])
    i,j=(ids//13)%37,ids%13
    u=length[i]/(w*.91)
    v=cross[j]*.5+.5
    col=.66+.34*sm(i,3.8,7.2)*sm(i,34.,29.5)
    a.data.foreach_set('vector',np.stack([u,v,col],1).astype('f').ravel())
    mat=me.materials[2].copy()
    mat.name='415 | Six plaits • porcelain silk'
    me.materials[2]=mat
    t=mat.node_tree;t.nodes.clear()
    def node(name,x,y,label):
        n=t.nodes.new('ShaderNode'+name);n.location=(x,y);n.label=label
        return n
    L=t.links.new
    att=node('Attribute',-900,90,'Continuous braid / local rest space');att.attribute_name=a.name
    tex=node('TexImage',-690,90,'Folded silk and edge fibres');tex.image=ribbon_map()
    L(att.outputs['Vector'],tex.inputs[0])
    spl=node('SeparateColor',-380,96,'Silk glint • height • edges')
    L(tex.outputs[0],spl.inputs[0])
    sep=node('SeparateXYZ',-374,305,'Weave at crossing')
    L(att.outputs['Vector'],sep.inputs[0])
    oc=node('Math',-145,188,'Plum shadow under next ribbon');oc.operation='MULTIPLY'
    L(spl.outputs[0],oc.inputs[0]);L(sep.outputs[2],oc.inputs[1])
    ramp=node('ValToRGB',45,124,'Cool pearl to silver-white')
    r=ramp.color_ramp
    r.elements[0].position=.36;r.elements[0].color=(.275,.188,.39,1.)
    r.elements[1].position=.86;r.elements[1].color=(1.,.982,1.,1.)
    r.elements.new(.654).color=(.778,.687,.89,1.)
    L(oc.outputs[0],ramp.inputs[0])
    norm=node('Bump',105,-208,'Silk only • no displacement')
    norm.inputs['Strength'].default_value=.235;norm.inputs['Distance'].default_value=.000049
    L(spl.outputs[1],norm.inputs['Height'])
    sh=node('BsdfPrincipled',437,120,'Pearl white woven tape')
    L(ramp.outputs[0],sh.inputs['Base Color']);L(ramp.outputs[0],sh.inputs['Emission Color'])
    L(norm.outputs[0],sh.inputs['Normal'])
    for k,val in [('Metallic',.135),('Roughness',.36),('Coat Weight',.088),('Sheen Weight',.21),('Emission Strength',.24)]:sh.inputs[k].default_value=val
    out=node('OutputMaterial',775,110,'');L(sh.outputs[0],out.inputs[0])
    me.update()
