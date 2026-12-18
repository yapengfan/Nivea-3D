"""Sleeve opening and elbow ease in the original upper-arm frame."""
from collections import Counter
import bpy
import numpy as np

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def key(o,title,offset):
    if not o.data.shape_keys:
        o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name='510 | '+title,from_mix=False)
    xyz=np.empty_like(offset,dtype=np.float32)
    o.data.shape_keys.reference_key.data.foreach_get('co',xyz.ravel())
    local_delta=offset@np.linalg.inv(np.asarray(o.matrix_world)[:3,:3]).T*.001
    k.data.foreach_set('co',(xyz+local_delta).astype('f').ravel())
    return k

def rotation(k,side,low,high):
    driver=k.driver_add('value').driver
    driver.type='SCRIPTED'
    v=driver.variables.new()
    v.name='elbow'
    v.type='TRANSFORMS'
    target=v.targets[0]
    target.id=bpy.data.objects['Dragon Girl | Rig']
    target.bone_target='Forearm.'+side
    target.transform_type='ROT_X'
    target.transform_space='LOCAL_SPACE'
    target.rotation_mode='XYZ'
    driver.expression=f'min(1,max(0,(-elbow-{low})/{high-low:.5f}))'

def fit_band(o,side,points):
    edges=Counter(e for face in o.data.polygons for e in face.edge_keys)
    rim=sorted({j for e,count in edges.items() if count==1 for j in e if points[j,2]>185})
    assert len(rim)==14
    sign=1 if side=='L' else -1
    z=points[:,2]
    radial=points[:,:2]-np.array([103.,-12.22+sign*80.0])
    radial[:,1]-=sign*.31*(225-z)
    radial[:,1]*=1.55
    radial/=np.maximum(1.e-6,np.linalg.norm(radial,axis=1,keepdims=True))
    move=np.zeros_like(points)
    move[rim,:2]=radial[rim]*3.0
    outer=(z>211)
    outer[rim]=False
    move[outer,:2]=radial[outer]*smooth(211,227,z[outer,None])*.88
    adjust=key(o,'Armlet lining.'+side,move)
    adjust.value=1.

def lift(o,side,points):
    x,y,z=points.T
    sign=1 if side=='L' else -1
    u=x-103.
    v=(y+12.22)*sign-110.
    # Gather the front of the ruffle as the elbow bends, avoiding the back pleats.
    front=smooth(-3,26,u)*smooth(44,21,abs(v))*smooth(213,185,z)
    shift=np.zeros_like(points)
    shift[:,0]=front*(30-u)*.68
    shift[:,2]=front*((204. if side=='R' else 194.)-z)*.87
    shift[:,1]=-sign*front*9.
    k=key(o,'Elbow fold.'+side,shift)
    rotation(k,side,.68 if side=='R' else .58,2.098 if side=='R' else 1.527)

def apply():
    s=bpy.context.scene
    s.frame_set(1)
    for side in ('L','R'):
        # These obsolete triangle caps still provide all three locators of the woven insignia.
        anchor=s.objects['Armlet | knot.'+side]
        anchor.hide_render=True
        anchor.hide_set(True)
        o=s.objects['Sleeve | upper flounce.'+side]
        points=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000.
        fit_band(o,side,points)
        lift(o,side,points)
        if side=='R':
            # As the arm crosses the waist, unroll only the inside of the free hem.
            from motion import add_correction
            x,y,z=points.T
            w=smooth(149,116,z)*smooth(119,102,x)*smooth(127,96,-y)
            src=s.objects['GPT_Body_Hair_Costume'].data.shape_keys.key_blocks['422 | Sleeve • across.R']
            add_correction(o,w[:,None]*np.array([0.,.00645,0.]),src,'510 | Inner roll.R')
    bpy.context.view_layer.update()


