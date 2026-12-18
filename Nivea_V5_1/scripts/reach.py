"""Release the leading pleat in the greeting and the inside edge in the bow."""
import bpy
import numpy as np
from motion import smooth,add_correction
from sleeves import key

def apply():
    scene=bpy.context.scene
    scene.frame_set(1)
    for side,sign in [('L',1.),('R',-1.)]:
        drape=scene.objects['Dress | side cascade.L' if side=='L' else 'GPT_Body_Hair_Costume']
        piping=scene.objects['417 | Piping • cascade.'+side]
        x,y,z=(np.array([drape.matrix_world@v.co for v in drape.data.vertices])*1000.).T
        out=sign*(y+12.22)
        ids=np.array([a.value for a in piping.data.attributes['417 | Rail index'].data])
        w=np.ones(len(x))
        if side=='R':
            # Exclude anchors that also belong to the arm.
            for face in drape.data.polygons:
                if face.material_index!=6:w[list(face.vertices)]=0.
        front=w*smooth(99,121,x)*smooth(75,117,z)*smooth(177,145,z)*smooth(98,128,out)
        offset=front[:,None]*np.array([15.,8.5*sign,23.])
        f=key(drape,'Open pleat.'+side,offset)
        drv=f.driver_add('value').driver
        drv.type='SCRIPTED'
        for name,bone in [('lift','UpperArm.'),('sweep','Forearm.')]:
            var=drv.variables.new()
            var.type='TRANSFORMS'
            var.name=name
            target=var.targets[0]
            target.id=scene.objects['Dragon Girl | Rig']
            target.bone_target=bone+side
            target.transform_type='ROT_Z'
            target.transform_space='LOCAL_SPACE'
            target.rotation_mode='XYZ'
        drv.expression=f'min(1,max(0,({-sign}*lift-0.035)/0.62))*min(1,max(0,(0.31-abs(sweep))/0.2))'
        add_correction(piping,.001*offset[ids],f,f.name)
        lining=w*smooth(78,101,x)*smooth(70,97,z)*smooth(147,113,z)*smooth(140,110,out)
        bow=drape.data.shape_keys.key_blocks['422 | Sleeve • bow.'+side]
        offset=lining[:,None]*np.array([(.006 if side=="L" else .002),-.0065*sign,-.002])
        b=add_correction(drape,offset,bow,'510 | Curtsy lining.'+side)
        add_correction(piping,offset[ids],b,b.name)
    bpy.context.view_layer.update()

