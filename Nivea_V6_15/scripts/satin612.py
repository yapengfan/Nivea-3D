"""6.12 | Pressure map in rest coordinates on the original wedding dress; no new polygons."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from outline611 import smooth
assert s['Nivea Version']=='6.11'
assert s.objects['Face | Animator']['Breath']==0.,'Use the closed smile print'
rest()
simple=loadimg('612_Bias.png','612 | Duchess • warp tension',True)
sleeve=loadimg('612_Organdy.png','612 | Organdy • bell pleats',True)
def inject(o):
    x,y,z=mixcoords(o).T
    a=smooth(93.,153.,x)
    vecattr(o.data,'612 | Princess',np.c_[(y+12.1)/240.+.5,(z+190.)/510,a])
    u=abs(y+12.38)-110.-(170-z)*.267+(x-106.)*.31
    vecattr(o.data,'612 | Flounce',np.c_[u/240.+.5,(z+190.)/510,smooth(-35.,62.,x)])
for o in (body,s.objects['417 | Pearl silk underlap'],s.objects['Dress | side cascade.L']):
    inject(o)
def bias(mat,name,kind):
    t=mat.node_tree;isbell=kind=='bell'
    use=attr(t,'612 | Flounce' if isbell else '612 | Princess',-1800,-6910)
    sep=node(t,'SeparateXYZ','612 | Front mask',-1520,-7420)
    t.links.new(use.outputs['Vector'],sep.inputs[0])
    raw=imnode(t,'612 | Warp / relief / reflection',sleeve if isbell else simple,use.outputs['Vector'],-1520,-6900)
    k=node(t,'SeparateColor','612 | Silk channels',-1180,-6890)
    t.links.new(raw.outputs[0],k.inputs[0])
    amp=mathnode(t,'612 | Weight','MULTIPLY',sep.outputs['Z'],{'body':.94,'center':.83,'apron':.97,'bell':.85}[kind],-1180,-7220)
    ramp=node(t,'ValToRGB','612 | Lilac half-light',-960,-6775)
    r=ramp.color_ramp;r.interpolation='LINEAR'
    r.elements[0].position=.16;r.elements[0].color=(.352,.313,.57,1)
    r.elements[1].position=.502;r.elements[1].color=(1.,1.,1.,1.)
    e=r.elements.new(.726);e.color=(1.423,1.39,1.345,1.)
    t.links.new(k.outputs['Red'],ramp.inputs[0])
    dry=mathnode(t,'612 | Broken reflection','SUBTRACT',.502,k.outputs['Blue'],-964,-7440)
    dry=mathnode(t,'612 | Silk ease','MULTIPLY',dry,amp,-745,-7420)
    dry=mathnode(t,'612 | Microgloss','MULTIPLY',dry,.416,-534,-7400)
    used=set()
    for nodeid,sh in enumerate(list(t.nodes)):
        if sh.type!='BSDF_PRINCIPLED' or not sh.inputs['Base Color'].is_linked:continue
        port=sh.inputs['Base Color'].links[0].from_socket
        if port.node.type!='GROUP' or port.name!='Colour' or port.node.as_pointer() in used:continue
        used.add(port.node.as_pointer())
        y=-6760.-482.*len(used)
        inner='Lining' in sh.label or 'Lining' in port.node.label
        dst=via(t,port)
        cloth=mix(t,'612 | Pressure on '+name,port,ramp.outputs[0],amp,-270,y,'MULTIPLY')
        if isbell:cloth=mix(t,'612 | Organdy undertone',cloth,(.875,.821,1.,1.),.47,-50,y+10,'MULTIPLY')
        if inner:cloth=mix(t,'612 | Violet reverse',cloth,(.76,.702,.935,1.),.67,185,y+20,'MULTIPLY')
        dst(cloth)
        rough=sh.inputs['Roughness']
        if rough.is_linked:
            base=rough.links[0].from_socket
            nr=mathnode(t,'612 | Specular break','ADD',base,dry,-267,y-184)
            t.links.new(nr,rough)
        if '610' not in sh.label:
            b=node(t,'Bump','612 | Pressure on normals',405,y)
            b.inputs['Distance'].default_value=.00055 if kind in ('body','center') else .00084
            b.inputs['Strength'].default_value=.44 if kind!='center' else .32
            if 'Filter Width' in b.inputs:b.inputs['Filter Width'].default_value=.24
            if sh.inputs['Normal'].is_linked:t.links.new(sh.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
            t.links.new(k.outputs['Green'],b.inputs['Height'])
            t.links.new(b.outputs[0],sh.inputs['Normal'])
    print(mat.name,len(used),'surfaces')
    assert len(used)>=2,mat.name
for n,k,tag in [('Bridal | Guipure • princess seam','body','satin'),('630 | Underlap with silver thread and amethyst eyes','center','inlay'),('Bridal | Train • pearl satin','apron','train'),('Bridal | Ruche • organza.L','bell','left cuff'),('Bridal | Ruche • organza.R','bell','right cuff')]:
    bias(bpy.data.materials[n],tag,k)
patchtext('6.12 · Satin',"""6.12  /  胸衣、前裙与荷叶袖
材料中搜索 612 | Weight，调为 0 可关闭着色层。最终渲染另有 612 | Pressure on normals 节点可独立控制。
两张非彩色贴图共用 RGB 通道约定，分别用于明暗、压纹和反射变化。坐标由静止位置计算，跟随蒙皮。
基于低高光、淡紫瞳、默认闭唇微笑的面部修订版。
""")
finish(12,'Closed smile, diffuse amethyst. Princess seams, ribbon pulls, skirt tension and bell flounces')
