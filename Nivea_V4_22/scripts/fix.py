"""Pose-dependent wrist clearance and left train edge ease for Nivea V4.22."""
import bpy
import numpy as np

def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)

def basis(obj):
    if not obj.data.shape_keys:obj.shape_key_add(name='Basis',from_mix=False)
    data=obj.data.shape_keys.reference_key.data
    pos=np.empty((len(data),3),'f')
    data.foreach_get('co',pos.ravel())
    return pos

def bind(obj,keyname,shape,side,expression=None):
    base=basis(obj)
    if keyname in obj.data.shape_keys.key_blocks:raise RuntimeError(keyname+' exists')
    shape=np.asarray(shape,'f')
    key=obj.shape_key_add(name=keyname,from_mix=False)
    key.data.foreach_set('co',(base+shape).ravel())
    if not expression:key.value=1.
    else:
        rig=bpy.data.objects['Dragon Girl | Rig']
        driver=key.driver_add('value').driver
        driver.type='SCRIPTED'
        for var,bn,axis in [('arm','Forearm','Z'),('curl','Forearm','X'),('fold','Sleeve.01','X')]:
            if var not in expression:continue
            v=driver.variables.new();v.name=var;v.type='TRANSFORMS'
            t=v.targets[0];t.id=rig;t.bone_target=bn+'.'+side
            t.transform_type='ROT_'+axis;t.rotation_mode='XYZ';t.transform_space='LOCAL_SPACE'
        driver.expression=expression
    pipe=bpy.data.objects['417 | Piping • cascade.'+side]
    reference=basis(pipe)
    idx=np.empty(len(reference),'i')
    pipe.data.attributes['417 | Rail index'].data.foreach_get('value',idx)
    pkey=pipe.shape_key_add(name=keyname,from_mix=False)
    pkey.data.foreach_set('co',(reference+shape[idx]).ravel())
    driver=pkey.driver_add('value').driver
    driver.type='AVERAGE'
    v=driver.variables.new();v.name='cascade';v.type='SINGLE_PROP'
    t=v.targets[0];t.id_type='KEY';t.id=obj.data.shape_keys;t.data_path=key.path_from_id('value')

def apply():
    scene=bpy.context.scene
    scene.frame_set(1)
    for side,sign in [('L',1.),('R',-1.)]:
        obj=bpy.data.objects['Dress | side cascade.L' if side=='L' else 'GPT_Body_Hair_Costume']
        p=basis(obj)
        world=np.array(obj.matrix_world)
        x,y,z=((p@world[:3,:3].T+world[:3,3])*1000.).T
        a=(y+12.4)*sign
        ids=np.ones(len(p))
        if side=='R':
            ids[:]=0.
            for f in obj.data.polygons:
                if f.material_index==6:ids[list(f.vertices)]=1.
        else:
            shift=np.zeros_like(p)
            shift[:,1]=.0075*np.exp(-((z+347.)/56)**2-((x-70)/50)**2)
            bind(obj,'422 | Train ease.L',shift,side)
        # Curl the hanging panel away from the moving wrist, preserving the shoulder and tip.
        window=ids*smooth(-185.,-39.,z)*smooth(127.,35.,z)
        gather=np.zeros_like(p)
        gather[:,1]=-sign*window*(.037+.027*smooth(85.,175.,a))
        gather[:,0]=-window*.012
        bind(obj,'422 | Sleeve • bow.'+side,gather,side,'min(max((fold-0.007)*4.73,0),1)')
        sweep=np.zeros_like(p)
        sweep[:,0]=-window*(.031+.047*smooth(20.,172.,x))
        sweep[:,1]=sign*window*(.011 if sign>0 else .000)
        arm='arm' if side=='L' else '(-arm)'
        expression=f'min(max(({arm}-0.018)*3.12,0),1)*min(max((0.073-fold)*18,0),1)*min(max((curl+0.44)*4,0),1)'
        bind(obj,'422 | Sleeve • across.'+side,sweep,side,expression)
    bpy.context.view_layer.update()
