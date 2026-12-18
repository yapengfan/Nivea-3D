"""Local, reusable skinning correctives. Do not move the 35 sewn points."""
import bpy
import numpy as np
from collections import defaultdict

def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def key(obj,title,delta):
    pos=np.empty((len(obj.data.vertices),3),'f')
    obj.data.shape_keys.reference_key.data.foreach_get('co',pos.ravel())
    k=obj.shape_key_add(name='520 | '+title,from_mix=False)
    k.data.foreach_set('co',(pos+delta*.001).astype('f').ravel())
    return k

def driven(k,side,expr):
    drv=k.driver_add('value').driver
    drv.type='SCRIPTED'
    for name,bone,axis in [('curl','Forearm','X'),('cross','Forearm','Z'),('spread','UpperArm','Z')]:
        if name not in expr:continue
        var=drv.variables.new()
        var.type='TRANSFORMS'
        var.name=name
        t=var.targets[0]
        t.id=bpy.data.objects['Dragon Girl | Rig']
        t.bone_target=bone+'.'+side
        t.transform_type='ROT_'+axis
        t.transform_space='LOCAL_SPACE'
        t.rotation_mode='XYZ'
    drv.expression=expr

def link(k,f):
    drv=k.driver_add('value').driver
    drv.type='AVERAGE'
    v=drv.variables.new()
    v.type='SINGLE_PROP'
    v.targets[0].id_type='KEY'
    v.targets[0].id=f.id_data
    v.targets[0].data_path=f.path_from_id('value')

def ramp(x,a,b):
    return f'min(1,max(0,(({x})-({a}))/({b-a:.6f})))'

def fit_trim(body,trim,p,ids):
    inner=defaultdict(list)
    outer=defaultdict(list)
    for poly in body.data.polygons:
        dst=outer if poly.material_index==6 else inner
        for i in poly.vertices:
            dst[i].extend(j for j in poly.vertices if j!=i)
    seam=set(outer)&set(inner)
    assert len(seam)==35
    shift=np.zeros_like(p)
    for i in seam:
        vec=np.zeros(3)
        for ids0,factor in [(set(outer[i])-seam,1.),(set(inner[i])-seam,-.64)]:
            if ids0:
                a=p[list(ids0)]-p[i]
                vec+=factor*(a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1.e-5)).mean(0)
        if np.linalg.norm(vec)>.01:
            shift[i]=1.04*vec/np.linalg.norm(vec)
    key(trim,'Cord seat.R',shift[ids]).value=1.

def apply():
    s=bpy.context.scene
    s.frame_set(1)
    for side,sign in [('L',1.),('R',-1.)]:
        o=s.objects['Dress | side cascade.L' if side=='L' else 'GPT_Body_Hair_Costume']
        r=s.objects['417 | Piping • cascade.'+side]
        ids=np.array([v.value for v in r.data.attributes['417 | Rail index'].data])
        p=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000.
        x,y,z=p.T
        out=sign*(y+12.22)
        w=np.ones(len(x))
        if side=='R':
            for poly in o.data.polygons:
                if poly.material_index!=6:w[list(poly.vertices)]=0.
            fit_trim(o,r,p,ids)
        g=sm(99,121,x)*sm(75,117,z)*sm(177,145,z)*sm(98,128,out)
        h=sm(87,108,x)*sm(70,97,z)*sm(159,115,z)*sm(140,112,out)
        lip=sm(97,134,x)*sm(88,115,z)*sm(148,120,z)*sm(102,135,out)
        a=sm(90,113,x)*sm(114,140,z)*sm(182,164,z)
        def add(title,expr,*layers):
            delta=sum(factor[:,None]*np.array(vec) for factor,vec in layers)*w[:,None]
            name=title+'.'+side
            k=key(o,name,delta)
            driven(k,side,expr)
            link(key(r,name,delta[ids]),k)
        if side=='L':
            add('Outer petal',ramp('-curl',.16,.55)+'*'+ramp('-cross',.11,.24)+'*'+ramp('-curl',.91,.63),(a,[-40,-29,-22]),(lip,[-4,-1,-13]))
            add('Turn fold',ramp('-curl',.63,.89)+'*'+ramp('-curl',1.33,.89),(a,[-27,-4,-7]))
            add('Swing',ramp('-curl',.14,.35)+'*'+ramp('-spread',.19,.30)+'*'+ramp('-spread',.49,.35)+'*'+ramp('cross',.16,.055),(h,[0,-5,0]))
        else:
            add('Front petal',ramp('-curl',.322,.94)+'*'+ramp('-curl',1.415,1.065)+'*'+ramp('-cross',.13,.24),(g+.32*a,[-4,35,35]))
            add('Elbow ease',ramp('-curl',1.107,1.382)+'*'+ramp('-curl',1.67,1.39),(a,[-23,0,-25]),(g,[-4.,-4.,-5.]))
            add('Inner return',ramp('-curl',1.59,2.04),(a,[2.,-4.,-2.]))
            add('Across waist',ramp('-cross',.12,.46)+'*'+ramp('-curl',.46,.19)+'*'+ramp('spread',.24,.12),(h,[7,0,0]))
    bpy.context.view_layer.update()




