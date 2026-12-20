"""Nivea 6.0 material-preview compatibility build. Run on the unmodified 6.0 release only."""
import bpy, numpy as np, sys, json, hashlib
from pathlib import Path
def used(nt):
    live=set()
    def visit(n):
        if n in live:return
        live.add(n)
        for socket in n.inputs:
            for link in socket.links:visit(link.from_node)
    for n in nt.nodes:
        if n.type=='OUTPUT_MATERIAL' and n.is_active_output:visit(n)
    return live

def passthrough(mat):
    nt=mat.node_tree
    by={n.label:n for n in nt.nodes if n.label}
    for fr,to in [('Silk thread coverage','Hem embroidery'),('Satin stitch height','Thread height')]:
        for l in list(by[fr].outputs[0].links):
            nt.links.new(by[to].outputs[0],l.to_socket)
    # The hem and halter masks don't exist on the head. Leave the old nodes editable.
    if mat.name.startswith(('Face |','Petal | Under')):
        for l in list(by['Clean fabric around eyelets'].outputs[0].links):
            nt.links.new(by['Original 4K illustration'].outputs[0],l.to_socket)
    for n in list(used(nt)):
        if n.type=='ATTRIBUTE' and n.attribute_name in ('Garment atlas carrier','Halter substrate'):
            for l in list(n.outputs[2].links):
                if l.to_node in used(nt):
                    q=l.to_socket;nt.links.remove(l);q.default_value=1.

def pack():
    ob=bpy.data.objects['GPT_Body_Hair_Costume'];me=ob.data
    name='601 | Preview masks'
    assert name not in me.attributes
    mindex=np.array([p.material_index for p in me.polygons])
    slots=np.repeat(mindex,[p.loop_total for p in me.polygons])
    verts=np.array([l.vertex_index for l in me.loops])
    channels=np.zeros((len(verts),4),'f')
    layout={}
    for i in (0,4,5,6,11,12,13):
        mat=me.materials[i]
        if i in (0,4,11,12,13):
            for k,value in [('Halter substrate',1.),('Garment atlas carrier',1.)]:
                a=me.attributes[k];assert a.domain=='FACE'
                v=np.empty(len(a.data),'f');a.data.foreach_get('value',v)
                assert (v[mindex==i]==value).all()
            a=me.attributes['GPT_Hem_Gate']
            v=np.empty((len(a.data),4),'f');a.data.foreach_get('color',v.ravel())
            assert not v[slots==i].any()
            passthrough(mat)
        nt=mat.node_tree
        active=used(nt)
        parts={}
        for n in nt.nodes:
            if n not in active or n.type!='ATTRIBUTE':continue
            a=me.attributes[n.attribute_name]
            if a.domain=='POINT' and a.data_type=='FLOAT':
                parts.setdefault(a.name,[]).append(n)
        assert 1<=len(parts)<=3,(i,parts)
        layer=nt.nodes.new('ShaderNodeVertexColor');layer.layer_name=name;layer.label='601 | Surface masks'
        sep=nt.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB'
        sep.label='601 | '+str(i)+' : RGB'
        layer.location=(-3450,-2450);sep.location=(-3160,-2450)
        nt.links.new(layer.outputs[0],sep.inputs[0])
        layout[i]=list(parts)
        for j,(key,nodes) in enumerate(parts.items()):
            a=me.attributes[key];v=np.empty(len(a.data),'f');a.data.foreach_get('value',v)
            channels[slots==i,j]=v[verts[slots==i]]
            for n in nodes:
                assert all(not s.is_linked for s in (n.outputs[0],n.outputs[1],n.outputs[3]))
                for l in list(n.outputs[2].links):
                    nt.links.new(sep.outputs[j],l.to_socket)
        sep.width=220
    channels[:,3]=1.
    ac=me.color_attributes.active_color_name
    idx=me.color_attributes.render_color_index
    a=me.attributes.new(name,'FLOAT_COLOR','CORNER');a.data.foreach_set('color',channels.ravel())
    if ac:me.color_attributes.active_color_name=ac
    if idx>=0:me.color_attributes.render_color_index=idx
    me.update()
    print('PACKED',layout,flush=True)
    return layout
def run():
    s=bpy.context.scene
    assert s['Nivea Version']=='6.0'
    h=s.objects['Head and hair | connected shell'].data
    for i in (0,5):passthrough(h.materials[i])
    layout=pack()
    s.frame_set(1);bpy.context.view_layer.update()
    return layout
if __name__=='__main__':
    run()
