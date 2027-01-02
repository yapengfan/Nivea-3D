"""Reusable non-destructive pass helpers for Nivea. World lengths in mm inside the numerical routines."""
import bpy,sys,json,math,os,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from rig_hash import action_hash
s=bpy.context.scene
h=s.objects['Head and hair | connected shell']
rig=s.objects['Dragon Girl | Rig']
dg=bpy.context.evaluated_depsgraph_get()
body=s.objects['GPT_Body_Hair_Costume']
def actions():
    return {a.name:action_hash(a) for a in bpy.data.actions if not a.name.startswith('614 | ')}
prev=actions()
root=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]
def rest():
    s.frame_set(1);rig.data.pose_position='REST';bpy.context.view_layer.update()
def pose():
    rig.data.pose_position='POSE';s.frame_set(1);bpy.context.view_layer.update()
def get(a,key='co',size=3,dtype='f'):
    x=np.empty(size*len(a),dtype=dtype);a.foreach_get(key,x);return x.reshape(-1,size).astype(float) if size>1 else x
def setar(a,key,values,dtype='f'):
    a.foreach_set(key,np.ascontiguousarray(values,dtype=dtype).ravel())
def world(o,x=None):
    M=np.array(o.matrix_world)
    if x is None:x=get(o.data.vertices)
    return (x@M[:3,:3].T+M[:3,3])*1000
def local(o,x):
    M=np.array(o.matrix_world)
    return (x*.001-M[:3,3])@np.linalg.inv(M[:3,:3].T)
def mixcoords(o):
    k=o.data.shape_keys
    if k is None:return world(o)
    a=get(k.key_blocks[0].data)
    for p in list(k.key_blocks)[1:]:
        if not p.mute and p.value!=0:a+=p.value*(get(p.data)-get(p.relative_key.data))
    return world(o,a)
def newkey(o,name,goal):
    if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
    current=mixcoords(o)
    k=o.shape_key_add(name=name,from_mix=False)
    setar(k.data,'co',get(k.relative_key.data)+local(o,goal)-local(o,current));k.value=1
    o.data.update()
    return k
def loadimg(filename,title,data=False):
    path=Path(args[1] if len(args)>1 else root/'pigment')/filename
    img=bpy.data.images.load(str(path),check_existing=False);img.name=title
    if data:img.colorspace_settings.name='Non-Color'
    img.pack()
    img.filepath_raw='//textures/'+path.name;img.packed_files[0].filepath=img.filepath_raw
    return img
def node(tree,nt,name,x,y):
    p=tree.nodes.new('ShaderNode'+nt);p.label=name;p.name=name;p.location=(x,y)
    return p
def show(p,v):
    try:p.default_value=v
    except (ValueError,TypeError,AttributeError):p.id_data.links.new(v,p)
def mix(tree,name,A,B,F,x,y,method='MIX'):
    p=node(tree,'MixRGB',name,x,y);p.blend_type=method
    for inp,v in zip(p.inputs,[F,A,B]):show(inp,v)
    return p.outputs[0]
def mathnode(tree,name,mode,A,B,x,y):
    p=node(tree,'Math',name,x,y);p.operation=mode
    for inp,v in zip(p.inputs,[A,B]):show(inp,v)
    return p.outputs[0]
def attr(tree,n,x,y):
    p=node(tree,'Attribute',n,x,y);p.attribute_name=n;return p
def imnode(t,n,im,uv,x,y,ex='EXTEND'):
    p=node(t,'TexImage',n,x,y);p.image=im;p.extension=ex;p.interpolation='Linear'
    t.links.new(uv,p.inputs[0]);return p
def vecattr(me,n,v):
    a=me.attributes.get(n) or me.attributes.new(n,'FLOAT_VECTOR','POINT')
    setar(a.data,'vector',v);me.update()
def scalattr(me,n,v):
    a=me.attributes.get(n) or me.attributes.new(n,'FLOAT','POINT')
    setar(a.data,'value',v);me.update()
def via(tree,socket):
    targets=[p.to_socket for p in socket.links]
    def connect(new):
        for z in targets:tree.links.new(new,z)
    return connect
def patchtext(name,body):
    t=bpy.data.texts.get(name) or bpy.data.texts.new(name);t.clear();t.write(body);return t
def finish(ver,brief):
    pose()
    assert actions()==prev,'unexpected action change'
    assert len(rig.data.bones)==199 and len(rig.animation_data.nla_tracks[0].strips)==6
    s['Nivea Version']=f'6.{ver}'
    s[f'6.{ver} | Atelier']=brief
    path=Path(args[0]).resolve()
    assert path!=Path(bpy.data.filepath).resolve()
    path.parent.mkdir(exist_ok=True,parents=True)
    if path.stem.startswith('Nivea_V'):
        import assets
        assets.package(path.parent)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True,relative_remap=False)
    print('Saved',path,len(prev),'actions preserved',flush=True)
def drive(owner,field,variables,formula):
    f=owner.driver_add(field);d=f.driver;d.type='SCRIPTED'
    for name,x,path in variables:
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id_type=x.id_type;v.targets[0].id=x;v.targets[0].data_path=path
    d.expression=formula
    return f
