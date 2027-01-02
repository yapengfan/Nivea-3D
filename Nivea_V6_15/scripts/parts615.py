"""Non-destructive wardrobe switches. Original pieces, UV and armature stay intact."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from credit615 import *
PARTS='Nivea | Parts'
SETS={'Wings': ['Wing_R', 'Wing_R_Root', 'Wing_L', 'Wing_L_Root'],
 'Tail': ['Tail | scales'],
 'Horns': ['Horn.L', 'Horn.R'],
 'Temple clasp': ['Temple | knot and pendant.L', '418 | Silk trim • Temple | knot and pendant.L', 'Blossom | Temple.L'],
 'Waist jewelry': ['Waist | right knot and drops',
                   'Waist | draped chain',
                   'Waist | left knot and lariat',
                   '418 | Waist • interlocked oval links',
                   '418 | Waist • chased bezels and crystal drops',
                   '418 | Silk trim • Waist | right knot and drops',
                   '418 | Silk trim • Waist | left knot and lariat',
                   'Belt | Refit diamond 01',
                   'Belt | Refit diamond 03',
                   'Belt | Refit diamond 02',
                   'Blossom | Waist.L',
                   'Blossom | Waist.R'],
 'Long flounces': ['Dress | side cascade.L', '417 | Piping • cascade.R', '417 | Piping • cascade.L'],
 'Garter clasp': ['Garter | fitted clasps.R'],
 'Sleeve knots': ['Blossom | Armlet.L', 'Blossom | Armlet.R'],
 'Hem knots': ['Blossom | Hem.L', 'Blossom | Hem.R', 'Blossom | Apron', 'Blossom | Side hem.R', 'Blossom | Side hem.L']}
TIPS={'Blossom | Side hem.R','Blossom | Side hem.L'}
def main():
    import atelier as a
    bpy,s,body=a.bpy,a.s,a.body
    assert s['Nivea Version']=='6.14'
    assert PARTS not in s.objects
    lib=bpy.data.collections.new('615 | Wardrobe')
    s.collection.children.link(lib)
    ctrl=bpy.data.objects.new(PARTS,None);lib.objects.link(ctrl)
    ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=.012;ctrl.location=(.18,-.31,.04)
    ctrl.hide_render=True;ctrl.show_name=False
    desc=['双翼和翼根','尾巴','双角','耳侧发饰和流苏','腰部结饰、腰链和垂坠','左右长袖片和滚边，保留上臂荷叶边','腿环立体扣','上臂编结','裙缘编结']
    for (n,objs),label in zip(SETS.items(),desc,strict=True):
        ctrl[n]=True;ctrl.id_properties_ui(n).update(description=label)
        for name in objs:
            o=s.objects[name]
            assert not o.hide_render and not o.hide_viewport and not (o.animation_data and any(k.data_path in ('hide_render','hide_viewport') for k in o.animation_data.drivers)),name
            for prop in ['hide_render','hide_viewport']:
                if name in TIPS:a.drive(o,prop,[('on',ctrl,'["'+n+'"]'),('longs',ctrl,'["Long flounces"]')],'1.0 - on*longs')
                else:a.drive(o,prop,[('on',ctrl,'["'+n+'"]')],'1.0 - on')
    assert body.material_slots[6].name=='Bridal | Ruche • organza.R'
    ng=bpy.data.node_groups.new('615 | Paired flounces • right panel','GeometryNodeTree')
    for pin in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=pin,socket_type='NodeSocketGeometry')
    def new(t,x,y):
        m=ng.nodes.new(t);m.location=(x,y);return m
    ip=new('NodeGroupInput',-430,115);op=new('NodeGroupOutput',290,100)
    mi=new('GeometryNodeInputMaterialIndex',-680,-105)
    cmp=new('FunctionNodeCompare',-410,-103);cmp.data_type='INT';cmp.operation='EQUAL'
    cmp.inputs['B'].default_value=6;ng.links.new(mi.outputs[0],cmp.inputs['A'])
    deln=new('GeometryNodeDeleteGeometry',0,110);deln.domain='FACE';deln.mode='ONLY_FACE'
    ng.links.new(ip.outputs[0],deln.inputs['Geometry']);ng.links.new(cmp.outputs[0],deln.inputs['Selection']);ng.links.new(deln.outputs[0],op.inputs[0])
    mod=body.modifiers.new('615 | Long flounce.R • visibility','NODES');mod.node_group=ng
    for prop in ['show_viewport','show_render']:a.drive(mod,prop,[('on',ctrl,'["Long flounces"]')],'1.0 - on')
    # This shared mount holds two anchors. Keep vertex order so the lower knot stays on its three parents.
    carrier=s.objects['Dress | lower hem motifs.R']
    mask='615 | Side diamonds'
    data=carrier.data
    z=a.world(carrier)[:,2]
    bit=data.attributes.new(mask,'BOOLEAN','FACE')
    sel=[min(z[i] for i in f.vertices)>-310 for f in data.polygons]
    assert 0<sum(sel)<len(sel)
    a.setar(bit.data,'value',sel,'?')
    mount=ng.copy();mount.name='615 | Side diamonds'
    for nod in list(mount.nodes):
        if nod.type in {'INPUT_MATERIAL_INDEX','COMPARE'}:mount.nodes.remove(nod)
    attr=mount.nodes.new('GeometryNodeInputNamedAttribute');attr.location=(-390,-90);attr.data_type='BOOLEAN';attr.inputs['Name'].default_value=mask
    mount.links.new(attr.outputs[0],next(n for n in mount.nodes if n.type=='DELETE_GEOMETRY').inputs['Selection'])
    md=carrier.modifiers.new('615 | Long flounce.R • diamonds','NODES');md.node_group=mount
    for prop in ['show_viewport','show_render']:a.drive(md,prop,[('on',ctrl,'["Long flounces"]')],'1.0 - on')
    a.patchtext('615 · Design credit',TEXT)
    a.patchtext('615 · 开始 / Start',"""NIVEA   /   6.15

选中 Nivea | Parts，在「物体属性 → 自定义属性」切换部件。默认都显示。长袖片的右侧属于身体网格，开关只在求值时临时隐藏相应面。
头部控制器 Face | Animator 的 Breath 值为 0 时是微笑，值为 1 时轻启双唇。说话和表情控制照常使用。
按空格播放 1–616 帧。选中 Dragon Girl | Rig，在 NLA 静音 614 | Secondary • Inertia 可还原原动作的运动。改动作后的重算步骤见 6.14 · Dynamics。
正式渲染使用场景相机，材质和贴图已打包。形象设计来源见 615 · Design credit。

Use Object Properties → Custom Properties on Nivea | Parts. All switches are on by default.
The smile is the neutral pose. Face | Animator → Breath parts the lips.
Play frames 1–616. Mute 614 | Secondary • Inertia on the armature to compare against the base actions.
Original design attribution is in 615 · Design credit.
""")
    s['Character design source']=CREDIT
    a.finish(15,'Wardrobe controls and portable companion; neutral smile, restrained irises, reversible secondary motion')
if __name__=='__main__':main()
