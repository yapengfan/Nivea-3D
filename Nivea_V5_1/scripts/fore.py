"""Support the inside of the side panels while the forearm sweeps past."""
import bpy
import numpy as np
from motion import smooth,add_correction

def apply():
    scene=bpy.context.scene
    scene.frame_set(1)
    for side,sign in [('L',1.),('R',-1.)]:
        drape=scene.objects['Dress | side cascade.L' if side=='L' else 'GPT_Body_Hair_Costume']
        piping=scene.objects['417 | Piping • cascade.'+side]
        p=np.array([drape.matrix_world@v.co for v in drape.data.vertices])*1000.
        x,y,z=p.T
        indices=np.array([a.value for a in piping.data.attributes['417 | Rail index'].data])
        mask=np.ones_like(z)
        if side=='R':
            mask[:]=0.
            for face in drape.data.polygons:
                if face.material_index==6:
                    mask[list(face.vertices)]=1.
        front=smooth(117.,150.,x)
        inside=smooth(136.,105.,x)
        factor=mask*smooth(57.,88.,z)*smooth(144.,111.,z)
        shift=np.zeros_like(p)
        shift[:,1]=-sign*((.013 if side=='R' else .018)*front+.016*inside)*factor
        shift[:,0]=-.010*inside*factor
        shift[:,2]=-.009*inside*factor
        if side=='L':
            tuck=smooth(78,101,x)*smooth(70,97,z)*smooth(147,113,z)*smooth(140,110,y+12.22)
            shift+=tuck[:,None]*np.array([.002,-.006,.002])
        name='510 | Inner fold.'+side
        source=drape.data.shape_keys.key_blocks['422 | Sleeve • across.'+side]
        driven=add_correction(drape,shift,source,name)
        add_correction(piping,shift[indices],driven,name)
        from sleeves import key,rotation
        yout=sign*(y+12.22)
        attach=smooth(96,127,x)*smooth(117,147,z)*smooth(144,112,yout)*mask
        if side=='R':
            for face in drape.data.polygons:
                if face.material_index!=6:attach[list(face.vertices)]=0.
        off=np.zeros_like(p)
        off[:,0]=-9.*attach
        off[:,1]=sign*attach*4.
        off[:,2]=-(14.+.25*(z-145.))*attach
        if side=='L':
            ease=smooth(94,117,x)*smooth(116,163,z)*smooth(140,110,y)
            off=ease[:,None]*np.array([-7.,14.,-10.])
            pleat=smooth(93,114,x)*smooth(118,143,z)*smooth(185,164,z)
            off+=pleat[:,None]*np.array([-22.,18.,-2.])
            turn=smooth(130,108,x)*smooth(118,146,z)*smooth(108,84,y)
            off+=turn[:,None]*np.array([-6.,2.,-2.])
        name='Gather at elbow.'+side
        flex=key(drape,name,off)
        rotation(flex,side,.80 if side=='R' else .62,2.08 if side=='R' else 1.18)
        add_correction(piping,.001*off[indices],flex,flex.name)
    bpy.context.view_layer.update()



