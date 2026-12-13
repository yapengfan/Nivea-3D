"""Nivea V4.15. The existing 37 x 13 rail grid, UVs and triangle-parent mounts stay editable."""
import math
import bpy
import numpy as np
from mathutils import Vector

COL='06  GPT blossom insignia'
MASTER='GPT | interwoven blossom master'

def _reshape(mesh):
    p=np.array([v.co[:] for v in mesh.vertices]).reshape(6,37,13,3)
    # Keep the same six curves seen along the normal. Replace the inflated
    # twisted section with a flat nacre inlay and a slim rounded silver bead.
    rail=p[0,:,4,:2].copy()
    rail[:9,1]=[-.102,-.074,-.051,-.027,0.,.027,.073,.132,.182]
    r=.0415
    theta=np.linspace(0,math.pi/3,4)
    rail[9:13,0]=rail[8,0]+r*(1-np.cos(theta))
    rail[9:13,1]=.234-(r-.0287)*math.tan(math.pi/6)+r*np.sin(theta)
    # Arc-length fillet at each end of each bend. Keep the six holes open.
    vec=np.diff(rail,axis=0)
    vec/=np.linalg.norm(vec,axis=-1,keepdims=True)
    tan=np.r_[vec[0:1],vec]+np.r_[vec,vec[-1:]]
    tan/=np.linalg.norm(tan,axis=-1,keepdims=True)
    tan[9:13]=np.stack([np.sin(theta),np.cos(theta)],1)
    side=np.stack([-tan[:,1],tan[:,0]],1)
    # Only the underpassing ends dip. No height oscillations over the crown.
    h=np.zeros(37)
    h[:6]=[-.166,-.166,-.166,-.166,-.083,0.]
    h[-6:]=[0.,-.017,-.104,-.163,-.166,-.166]
    x=np.array([-1,-.925,-.765,-.698,0,.698,.765,.925,1,1,.87,-.87,-1.])
    d=np.array([-.044,-.019,-.003,0.,0.,0.,-.003,-.019,-.044,-.099,-.121,-.121,-.099])
    xy=rail[:,None,:]+.0361*side[:,None,:]*x[None,:,None]
    for j in range(6):
        a=j*math.pi/3
        cs,sn=math.cos(a),math.sin(a)
        p[j,:,:,:2]=xy@np.array([[cs,sn],[-sn,cs]])
        p[j,:,:,2]=.153+h[:,None]+d
    p[:,:,:,:2]/=np.ptp(p[:,:,:,0])
    mesh.vertices.foreach_set('co',p.astype('f').ravel())
    mesh.update()
    if mesh.has_custom_normals:
        mesh.normals_split_custom_set([(0.,0.,0.)]*len(mesh.loops))
    # Narrow cool edge with softly contrasting flat pearl faces.
    edge=mesh.materials[1].copy()
    edge.name='V415 | Blossom • brushed silver edge'
    mesh.materials[1]=edge
    for n in edge.node_tree.nodes:
        if n.type=='VALTORGB':
            n.color_ramp.elements[0].color=(.221,.165,.324,1)
            n.color_ramp.elements[1].color=(.125,.079,.173,1)
        if n.type=='BSDF_PRINCIPLED':
            n.inputs['Metallic'].default_value=.53
            n.inputs['Roughness'].default_value=.35
    mesh['V415 finished']=True

def _archive_parts(assets):
    # Original decorative shards remain as attachment points for triangle parenting.
    # Archive the visible facets with a transparent material, preserving vertex order.
    islands={'Temple | knot and pendant.L':{248:85},
             'Dress | lower hem motifs.R':{0:34,85:77},
             'Dress | diagonal hem motifs.L':{0:32,59:32,156:31,102:28,72:38}}
    archive=bpy.data.materials.new('V415 | Archived clasp anchors')
    archive.use_nodes=True
    t=archive.node_tree
    t.nodes.clear()
    shader=t.nodes.new('ShaderNodeBsdfTransparent')
    shader.inputs[0].default_value=(1.,1.,1.,1.)
    out=t.nodes.new('ShaderNodeOutputMaterial')
    shader.location=(-240,0)
    t.links.new(shader.outputs[0],out.inputs[0])
    archive.diffuse_color=(.8,.8,.8,0.)
    coords={o.name:np.array(o.matrix_world) for o in assets}
    for title,seeds in islands.items():
        obj=bpy.context.scene.objects[title]
        mesh=obj.data
        adj=[set() for v in mesh.vertices]
        for e in mesh.edges:
            a,b=e.vertices;adj[a].add(b);adj[b].add(a)
        selected=set()
        for seed,size in seeds.items():
            stack=[seed];part={seed}
            while stack:
                for k in adj[stack.pop()]-part:
                    part.add(k);stack.append(k)
            assert len(part)==size
            selected.update(part)
        mesh.materials.append(archive)
        for f in mesh.polygons:
            if f.vertices[0] in selected:f.material_index=len(mesh.materials)-1
        mesh.update()
    bpy.context.view_layer.update()
    for o in assets:assert np.max(np.abs(coords[o.name]-np.array(o.matrix_world)))<1.e-5

def apply():
    mesh=bpy.data.meshes[MASTER]
    if mesh.get('V415 finished'):return
    assets=list(bpy.data.collections[COL].objects)
    assert len(assets)==12 and all(o.data==mesh and o.parent_type=='VERTEX_3' for o in assets)
    bpy.context.view_layer.update()
    _archive_parts(assets)
    _reshape(mesh)
    for o in assets:
        ctrl=o.modifiers['Mount | shallow curvature'].properties.inputs
        # Retain the mounting tangent. Remove high curvature and the hard
        # clipped corners of the old quadratic warp; no additional modifier.
        for i in (3,4,5):ctrl['Socket_'+str(i)]['value']*=.48
        ctrl['Socket_6']['value']=2.
        label=o.name.partition(' | ')[-1]
        recess={'Temple.L':.47,'Waist.L':.46,'Waist.R':.31,'Pump.L':.20,
                'Pump.R':.16,'Hem.L':.51,'Hem.R':.52,'Apron':.73,
                'Side hem.R':.61,'Side hem.L':.21}
        # Follow the original animated triangle. Lift both sleeve badges off the
        # overlapping ruffle edge while keeping their existing armlet backing.
        local=Vector((0.,0.,-recess.get(label,0.)))
        if label.startswith('Armlet'):
            ctrl['Socket_2']['value']-=.44
            local=Vector((0.,.113,.31))
        o.location+=o.matrix_basis.to_3x3()@local
        o.update_tag()
    bpy.context.view_layer.update()

def create(name,center,normal,up,radius):
    """One independent copy of the same mesh in world space. Caller supplies its rig."""
    master=bpy.data.meshes[MASTER]
    assert master.get('V415 finished')
    mesh=master.copy()
    mesh.name=name+' | silver inlay'
    ob=bpy.data.objects.new(name,mesh)
    bpy.data.collections[COL].objects.link(ob)
    z=Vector(normal).normalized()
    x=Vector(up).cross(z).normalized()
    y=z.cross(x).normalized()
    assert x.length>.99
    p=np.array([v.co[:] for v in mesh.vertices])
    p[:,:2]/=np.max(np.linalg.norm(p[:,:2],axis=1))
    p[:,2]-=(p[:,2].min()+p[:,2].max())*.5
    p[:,2]*=.525
    q=np.array(center)+radius*(p@np.array([tuple(x),tuple(y),tuple(z)]))
    mesh.vertices.foreach_set('co',q.astype('f').ravel())
    mesh.update()
    return ob
