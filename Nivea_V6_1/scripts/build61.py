"""Nivea V6.1. Run on a V6.0.1 file with -- /new/folder/Nivea_V6.1.blend.
The active Cycles graph, rest geometry, modifiers and animation remain shared.
The alternate outputs are evaluated by Blender's native material preview.
"""
from pathlib import Path
import sys
import bpy

def flow_group():
    # U is tangent to a line of constant V. An analytic screen derivative
    # avoids rebuilding a CPU MikkTSpace buffer on every deformed lock.
    t=bpy.data.node_groups.new('610 | Silver • local grain','ShaderNodeTree')
    t.interface.new_socket(name='Lock UV',in_out='INPUT',socket_type='NodeSocketVector')
    t.interface.new_socket(name='Grain',in_out='OUTPUT',socket_type='NodeSocketVector')
    def node(typ,x,y,text):
        n=t.nodes.new(typ);n.location=(x,y);n.label=text;return n
    i=node('NodeGroupInput',-780,20,'')
    sep=node('ShaderNodeSeparateXYZ',-570,20,'Cross-strand coordinate')
    bump=node('ShaderNodeBump',-340,20,'V gradient')
    bump.inputs['Strength'].default_value=1.
    bump.inputs['Distance'].default_value=1.
    geo=node('ShaderNodeNewGeometry',-360,-260,'Deformed surface')
    cross=node('ShaderNodeVectorMath',-120,20,'Isoline of V');cross.operation='CROSS_PRODUCT'
    unit=node('ShaderNodeVectorMath',90,20,'U direction');unit.operation='NORMALIZE'
    out=node('NodeGroupOutput',320,20,'')
    for x,y in [(i.outputs[0],sep.inputs[0]),(sep.outputs[1],bump.inputs['Height']),
            (bump.outputs[0],cross.inputs[0]),(geo.outputs['Normal'],cross.inputs[1]),
            (cross.outputs[0],unit.inputs[0]),(unit.outputs[0],out.inputs[0])]:
        t.links.new(x,y)
    return t

def branch(mat,flow):
    nt=mat.node_tree
    if not nt or mat.name.startswith(('600 |','540 |','Portrait','Waterline','Aubergine')):return
    orig=nt.get_output_node('CYCLES')
    if not orig or not orig.inputs[0].is_linked:return
    assert orig==nt.get_output_node('EEVEE')
    by={n.label:n for n in nt.nodes if n.label}
    face=mat.name.startswith('Face |')
    skin=face or mat.name.startswith(('Skin |','Petal |','415 | Transition','Refined |'))
    links=nt.links
    # Keep all texture reads upstream of the new shader shared with the master.
    memo={};proxies=[];groups={}
    def add(typ,label,col):
        p=nt.nodes.new('ShaderNode'+typ)
        p.label='610 · '+label
        p.hide=True;p.width=185
        proxies.append((p,col))
        return p
    def pass_value(x,y):
        if x.is_linked:links.new(x.links[0].from_socket,y)
        elif hasattr(x,'default_value'):y.default_value=x.default_value
    def flow_for(tangent):
        name=tangent.uv_map
        if name not in groups:
            uv=next((n for n in nt.nodes if n.type=='UVMAP' and n.uv_map==name),None)
            if not uv:uv=add('UVMap','Lock UV',0);uv.uv_map=name
            f=add('Group','Strand flow',1);f.node_tree=flow
            links.new(uv.outputs[0],f.inputs[0]);groups[name]=f.outputs[0]
        return groups[name]
    def feed(src,dst):
        if not src.is_linked:pass_value(src,dst);return
        a=src.links[0].from_socket;n=a.node
        if n.type=='GROUP' and n.node_tree.name.startswith(('530 | Moonlight','580 | Silk •')):
            # Feed the original pigment, print, inlay and two-sided lining.
            # Avoid the cascading derivative chain in the viewport.
            if n not in groups:
                flowports=[x for x in n.inputs if x.is_linked and x.links[0].from_node.type=='TANGENT']
                is_silk=n.node_tree.name.startswith('580 | Silk •')
                if not flowports and not is_silk:
                    links.new(a,dst);return
                q=add('Group',n.label.split('|')[-1].strip() or 'Colour',2)
                q.node_tree=n.node_tree
                for x,y in zip(n.inputs,q.inputs):
                    if is_silk and x.name=='Normal':continue
                    if x in flowports:links.new(flow_for(x.links[0].from_node),y)
                    else:pass_value(x,y)
                groups[n]=q
            links.new(groups[n].outputs[list(n.outputs).index(a)],dst)
        else:links.new(a,dst)
    def sub(socket):
        if socket in memo:return memo[socket]
        n=socket.node
        if n.type=='BSDF_PRINCIPLED':
            if not any(x.is_linked for x in n.inputs):return socket
            p=add('BsdfPrincipled','Surface',3)
            for key in ('Base Color','Metallic','Roughness','IOR','Alpha','Emission Color','Emission Strength','Specular IOR Level'):
                if skin and key in ('Metallic','Roughness'):
                    p.inputs[key].default_value=0. if key=='Metallic' else .57
                elif face and key=='Base Color':
                    links.new(by['Ink and pearl values'].outputs[0],p.inputs[key])
                else:feed(n.inputs[key],p.inputs[key])
            if face:
                eye=by['Continuous shade only on moving eyelids']
                m=add('MixRGB','Lid normals',2)
                g=add('NewGeometry','Skin normal',1)
                pass_value(eye.inputs[0],m.inputs[0])
                links.new(g.outputs['Normal'],m.inputs[1]);pass_value(eye.inputs[2],m.inputs[2])
                links.new(m.outputs[0],p.inputs['Normal'])
        elif n.type=='EMISSION':
            x=n.inputs[0]
            if not (x.is_linked and x.links[0].from_node.type=='GROUP' and
                    x.links[0].from_node.node_tree.name.startswith(('530 | Moonlight','580 | Silk •'))):return socket
            p=add('Emission','Bounce',3)
            for x,y in zip(n.inputs,p.inputs):feed(x,y)
        elif n.type in ('GROUP','MIX_SHADER','ADD_SHADER') and any(x.type=='SHADER' for x in n.inputs):
            repl={x:sub(x.links[0].from_socket) for x in n.inputs if x.type=='SHADER' and x.is_linked}
            if all(x.links[0].from_socket==v for x,v in repl.items()):return socket
            level=max([c for k,c in proxies if any(v.node==k for v in repl.values())]+[3])+1
            p=add({'GROUP':'Group','MIX_SHADER':'MixShader','ADD_SHADER':'AddShader'}[n.type],n.label or 'Combine',level)
            if n.type=='GROUP':p.node_tree=n.node_tree
            for x,y in zip(n.inputs,p.inputs):
                if x in repl:links.new(repl[x],y)
                else:pass_value(x,y)
        else:return socket
        memo[socket]=p.outputs[0]
        return p.outputs[0]
    was=nt.nodes.active
    selected={n for n in nt.nodes if n.select}
    edge=orig.inputs[0].links[0].from_socket
    src=sub(edge)
    if src==edge:return
    f=nt.nodes.new('NodeFrame')
    f.name='610 | Viewport'
    f.label='6.1   /   Material Preview   •   EEVEE'
    f.use_custom_color=True;f.color=(.095,.185,.198)
    f.label_size=26
    f.location=(orig.location_absolute.x+330,orig.location_absolute.y-180)
    col0=min(i for _,i in proxies);cols={}
    for p,i in proxies:
        p.parent=f;p.location=((i-col0)*250,-cols.get(i,0)*86)
        cols[i]=cols.get(i,0)+1
    end=nt.nodes.new('ShaderNodeOutputMaterial')
    end.parent=f;end.location=((max(cols)-col0+1)*250,0)
    end.label='610 · Preview';end.target='EEVEE';end.is_active_output=True
    links.new(src,end.inputs['Surface'])
    for n in nt.nodes:n.select=n in selected
    nt.nodes.active=was
    assert nt.get_output_node('CYCLES')==orig and nt.get_output_node('EEVEE')==end,mat.name
    return len(proxies)

def simplify():
    flow=flow_group()
    result={}
    for mat in bpy.data.materials:
        count=branch(mat,flow)
        if count:result[mat.name]=count
    print('PREVIEW',len(result),sum(result.values()),flush=True)
    return result

def tune(s):
    ee=s.eevee
    ee.use_fast_gi=False
    ee.taa_samples=16
    ee.use_taa_reprojection=False
    ee.shadow_step_count=2
    ee.shadow_resolution_scale=.4
    ee.use_shadow_jitter_viewport=False
    s.sync_mode='FRAME_DROP'
    masks()

def masks():
    head=bpy.data.objects['Head and hair | connected shell']
    mods=[m for m in head.modifiers if m.type=='MASK']
    assert len(mods)==2 and all(m.mode=='VERTEX_GROUP' and m.invert_vertex_group and not m.use_smooth and m.show_viewport and m.show_render and not m.show_in_editmode for m in mods)
    i=head.modifiers.find(mods[0].name)
    assert i+1==head.modifiers.find(mods[1].name)
    g=bpy.data.node_groups.new('610 | Two masks • viewport','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add(kind,x,y,label=''):
        n=g.nodes.new(kind);n.location=(x,y);n.label=label;return n
    enter=add('NodeGroupInput',-360,185)
    end=add('NodeGroupOutput',330,185)
    combine=add('FunctionNodeBooleanMath',-160,-20,'Hidden by either mask')
    combine.operation='OR'
    for ix,m in enumerate(mods):
        src=add('GeometryNodeInputNamedAttribute',-710,-ix*235-25,m.vertex_group)
        src.data_type='FLOAT'
        src.inputs['Name'].default_value=m.vertex_group
        compare=add('FunctionNodeCompare',-420,-ix*235-25,'Above threshold')
        compare.data_type='FLOAT';compare.operation='GREATER_THAN'
        compare.inputs[1].default_value=m.threshold
        g.links.new(src.outputs['Attribute'],compare.inputs[0])
        g.links.new(compare.outputs[0],combine.inputs[ix])
    mask=add('GeometryNodeDeleteGeometry',70,185,'Single pass')
    mask.domain='POINT';mask.mode='ALL'
    g.links.new(enter.outputs[0],mask.inputs['Geometry'])
    g.links.new(combine.outputs[0],mask.inputs['Selection'])
    g.links.new(mask.outputs[0],end.inputs[0])
    for m in mods:m.show_viewport=False
    m=head.modifiers.new('610 | Head masks • viewport','NODES')
    m.node_group=g;m.show_render=False;m.show_in_editmode=False
    head.modifiers.move(len(head.modifiers)-1,i+2)
    bpy.context.view_layer.update()
    ev=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
    print('MASK',len(ev.data.vertices),len(ev.data.polygons))
    assert (len(ev.data.vertices),len(ev.data.polygons))==(8723,9548)

def build():
    path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if path.exists() or path.suffix.lower()!='.blend':raise FileExistsError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene
    assert s['Nivea Version']=='6.0.1' and s.render.engine=='CYCLES'
    assert s.frame_end==616 and len(s.objects['Dragon Girl | Rig'].data.bones)==199
    s.frame_set(1)
    tuned=simplify()
    tune(s)
    assert len(tuned)>10
    s['Nivea Version']='6.1'
    s['610 | Preview materials']=len(tuned)
    assert len(tuned)==46
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
    bpy.data.texts.new('Nivea · V6.1').write("""NIVEA    /    月廊    6.1

按空格播放。Layout 默认使用材质预览，保留场景灯、环境和月廊。
Z → 渲染或 F12 查看完整 Cycles 着色。实时预览与最终成片可以有细微的光泽、缝线和阴影差异。
Z → 实体可快速检查动作。

610 · Preview 输出供 EEVEE 使用。原始 Cycles 着色路径及贴图不变。
实时预览共享原色、纹样、内外裙及表情，减少微观凹凸、各向异性、透光和多层反光计算。
如切换到 EEVEE 渲染，使用的是轻量输出。最终出图请保持原有 Cycles 引擎。
长发用变形表面和 UV 梯度确定高光方向。眼线和虹膜继续用原材质。
Head and hair | connected shell 的 610 修改器只在视口合并读取两组旧遮罩。渲染仍用原两项 MASK。
修改遮罩范围时请直接编辑原顶点组。调整阈值时需同步 610 节点组中的对应比较值。
六段原地动作仍在 600 | Six gestures。保持 1–616 帧、24 fps。
""")
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.use_preferences_save=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)
if __name__=='__main__':build()
