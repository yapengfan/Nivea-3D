"""Nivea 5.2 / optional anatomical grip, calibrated to each hand in the rest pose."""
from math import radians,cos,sin
import bpy
import numpy as np
from mathutils import Matrix, Vector

DIGITS=('Index','Middle','Ring','Pinky','Thumb')
def unit(v):
    return v/np.linalg.norm(v)

def palm(rig,side):
    def head(j):return np.array(rig.data.bones[j+'.'+side].head_local)
    x=unit(head('Index.01')-head('Pinky.01'))
    sign=1 if side=='L' else -1
    z=unit(np.cross(x,head('Middle.01')-head('Hand')))*sign
    y=np.cross(z,x)*sign
    return np.array([x,y,z]).T

def finger_targets(rig,side,relaxed):
    frame=palm(rig,side)
    for i,digit in enumerate(DIGITS):
        prev=np.eye(3)
        for j in range(2 if digit=='Thumb' else 3):
            bone=rig.pose.bones[f'{digit}.{j+1:02d}.{side}']
            basis=np.asarray(bone.bone.matrix_local)[:3,:3]
            if digit=='Thumb':
                d=[(.40,.26,-.88),(-.24,.42,-.88)][j]
                if relaxed:d=[(.48,.56,-.68),(.34,.78,-.52)][j]
                y=frame@unit(np.array(d))
                g=np.array(Vector(basis[:,1]).rotation_difference(Vector(y)).to_matrix())
            else:
                # Use a common transverse direction to avoid finger splay under large bends.
                angles=[(64,149,208),(69,160,216),(71,162,216),(69,148,212)]
                lateral=[(.033,.017,.018),(-.008,.0,.06),(-.092,-.048,.055),(-.16,-.045,.035)]
                if relaxed:
                    angles=[(3,24,34),(9,30,41),(16,36,48),(24,41,49)]
                    lateral=[(.10,.06,.04),(-.05,-.04,-.028),(-.15,-.11,-.075),(-.26,-.15,-.09)]
                a=radians(angles[i][j])
                y=frame@unit(np.array([lateral[i][j],cos(a),-sin(a)]))
                x=frame[:,0]*(1 if side=='L' else -1)
                z=unit(np.cross(x,y))
                orient=np.column_stack([np.cross(y,z),y,z])
                g=orient@basis.T
            local=basis.T@prev.T@g@basis
            prev=g
            yield bone, Matrix(local.tolist()).to_euler('XYZ')

def drive(owner,field,rig,hand,prop):
    d=owner.driver_add(field).driver
    d.type='AVERAGE'
    var=d.variables.new()
    var.type='SINGLE_PROP'
    var.targets[0].id=rig
    var.targets[0].data_path=hand.path_from_id()+'["'+prop+'"]'

def pad_contour(rig,side):
    obj=bpy.data.objects['Hand.'+side]
    shape=obj.shape_key_add(name='520 | Fingertip cushion.'+side,from_mix=False)
    p=np.array([obj.matrix_world@v.co for v in obj.data.vertices])*1000.
    offset=np.zeros_like(p)
    for digit in DIGITS:
        name=digit+('.02.' if digit=='Thumb' else '.03.')+side
        bone=rig.data.bones[name]
        group=obj.vertex_groups[name].index
        ids=[v.index for v in obj.data.vertices if any(g.group==group and g.weight>.45 for g in v.groups)]
        t=unit(np.array(bone.tail_local-bone.head_local))
        length=p[ids]@t
        # Ease the pointed tip, preserving the nail-bed attachment and distal hinge.
        back=length.max()-length
        axis=np.array(bone.tail_local)*1000
        radial=p[ids]-axis-(p[ids]@t-axis@t)[:,None]*t
        offset[ids]=-np.exp(-(back/4.6)**2)[:,None]*t*1.60
        offset[ids]+=radial*np.exp(-((back-3.2)/3.4)**2)[:,None]*.105
    for i in np.flatnonzero(np.linalg.norm(offset,axis=1)>1.e-5):
        shape.data[int(i)].co+=Vector(.001*offset[i])
    shape.value=1.

def apply():
    rig=bpy.data.objects['Dragon Girl | Rig']
    for side in 'LR':
        hand=rig.pose.bones['Hand.'+side]
        pad_contour(rig,side)
        for prop,desc in [('Relax','自然放松，0 保留原动作'),('Grip','五指收握，0 保留原动作，0.5 半握，1 握拳')]:
            hand[prop]=0.
            hand.id_properties_ui(prop).update(description=desc,min=0.,max=1.,default=0.)
            for pb,angles in finger_targets(rig,side,prop=='Relax'):
                c=pb.constraints.new('LIMIT_ROTATION')
                c.name='520 | '+prop
                c.owner_space='LOCAL'
                c.euler_order='XYZ'
                c.influence=0.
                for a,val in zip('xyz',angles):
                    setattr(c,'use_limit_'+a,True)
                    setattr(c,'min_'+a,val)
                    setattr(c,'max_'+a,val)
                drive(c,'influence',rig,hand,prop)
    bpy.context.view_layer.update()

