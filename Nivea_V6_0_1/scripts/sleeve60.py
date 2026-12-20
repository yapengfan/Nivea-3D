"""Right waterfall elbow. Rest mesh, all sewn points, weights and UVs remain fixed."""
import bpy
import numpy as np

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3.-2.*t)

def old(t):
    def r(a,b):return np.clip((t-a)/(b-a),0.,1.)
    return np.array([r(.94,1.13)*r(1.24,1.14),r(1.14,1.25)*r(1.48,1.27),r(1.245,1.36)*r(1.57,1.42),r(1.42,1.57)*r(2.15,1.74)]) @ np.array([[0,0,0,0,10,16],[-30,-2,6,-6,-10,-10],[5,-10,-14,0,0,0],[9,-13,-14,0,1,-8]])

def apply():
    s=bpy.context.scene;s.frame_set(1)
    body=s.objects['GPT_Body_Hair_Costume']
    cord=s.objects['417 | Piping • cascade.R']
    rail=np.array([u.value for u in cord.data.attributes['417 | Rail index'].data])
    def basis(o):
        a=np.empty((len(o.data.vertices),3),'f')
        o.data.shape_keys.reference_key.data.foreach_get('co',a.ravel())
        return a
    vb,vc=basis(body),basis(cord)
    x,y,z=vb.T*1000.
    active=np.zeros(len(x),bool);shared=np.zeros_like(active)
    for poly in body.data.polygons:
        (active if poly.material_index==6 else shared)[list(poly.vertices)]=True
    assert (active&shared).sum()==35
    free=active&~shared
    hi=(smooth(113,152,z)*smooth(94,113,x)*free)[:,None]
    lo=(smooth(163,132,z)*smooth(89,106,z)*smooth(90,108,x)*free)[:,None]
    targets=[
        (1.14,None),
        (1.196,[5,-2,6,-1,16,25]),
        (1.245,[-19,5,5,-12,-9,-14]),
        (1.25,[-19,5,5,-11,-9,-14]),
        (1.27,[-17,5,4,-9,-8,-12]),
        (1.36,[-9,2,1,-4,-5,-6]),
        (1.42,[-6,0,-3,-3,-4,-6]),
        (1.48,[-3,-2,-8,-2,-4,-7]),
        (1.57,[8,-12,-13,0,1,-8]),
        (1.74,[7,-11,-12,0,1,-8]),
        (1.8,None)]
    for idx,(t,u) in enumerate(targets):
        if u is None:continue
        l=targets[idx-1][0];h=targets[idx+1][0]
        delta=u-old(t)
        move=(hi*delta[:3]+lo*delta[3:])*.001
        assert not np.any(move[shared])
        title='600 | Elbow ease %02d.R'%idx
        def key(o,b,m):
            k=o.shape_key_add(name=title,from_mix=False)
            k.data.foreach_set('co',(b+m).astype('f').ravel())
            return k
        k=key(body,vb,move)
        d=k.driver_add('value').driver
        d.type='SCRIPTED'
        v=d.variables.new();v.type='TRANSFORMS';v.name='curl'
        a=v.targets[0];a.id=s.objects['Dragon Girl | Rig'];a.bone_target='Forearm.R'
        a.transform_type='ROT_X';a.transform_space='LOCAL_SPACE';a.rotation_mode='XYZ'
        d.expression=f'max(0,min((-curl-{l:.6f})/{t-l:.6f},({h:.6f}+curl)/{h-t:.6f}))'
        m=key(cord,vc,move[rail])
        dr=m.driver_add('value').driver;dr.type='AVERAGE'
        v=dr.variables.new();v.type='SINGLE_PROP'
        a=v.targets[0];a.id_type='KEY';a.id=k.id_data;a.data_path=k.path_from_id('value')
    bpy.context.view_layer.update()
if __name__=='__main__':apply()
