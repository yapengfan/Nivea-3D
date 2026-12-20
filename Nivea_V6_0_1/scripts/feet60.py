"""Planted shoes, baked local Euler rotations for non-travelling V6 clips.
Call after assigning disposable copies to the six original NLA strips.
No scene constraints, IK dependencies, rest-pose or mesh edits.
"""
import bpy,math
from mathutils import Matrix,Vector,Euler
from collections import defaultdict

def apply():
    s=bpy.context.scene
    rig=s.objects['Dragon Girl | Rig']
    b=rig.data.bones
    s.frame_set(1)
    bind={k.name:k.matrix_local.copy() for k in b}
    rel={k.name:(k.parent.matrix_local.inverted()@k.matrix_local if k.parent else k.matrix_local.copy()) for k in b}
    clips=[st for t in rig.animation_data.nla_tracks if not t.mute for st in t.strips if st.action and not st.mute]
    assert len(clips)==6
    for strip in clips:
        a=strip.action
        if a.name in {'Serene_Breathing','Graceful_Bow','Heart_To_Chest','Two_Hand_Welcome','Look_Around_Shy','Joyful_Sway'}:
            raise ValueError('Expected NLA action copies for planting')
        bag=a.layers[0].strips[0].channelbags[0]
        refs={(fc.data_path,fc.array_index):fc for fc in bag.fcurves}
        def path(name,attr):return 'pose.bones["'+name+'"].'+attr
        def curve(name,attr,axis,time,default):
            f=refs.get((path(name,attr),axis))
            return f.evaluate(time) if f else default
        def local(name):
            return Matrix.LocRotScale(Vector(tuple(curve(name,'location',i,fr,0) for i in range(3))),Euler(tuple(curve(name,'rotation_euler',i,fr,0) for i in range(3)),'XYZ'),Vector((1.,1.,1.)))
        def put(name,attr,values):
            for i,v in enumerate(values):
                write[path(name,attr),i].append((fr,v))
        write=defaultdict(list)
        lo,hi=round(strip.action_frame_start),round(strip.action_frame_end)
        for fr in range(lo,hi+1):
            pelvis=bind['Root']@local('Root')@rel['Pelvis']@local('Pelvis')
            for side in ('.L','.R'):
                thigh,shin,foot=[n+side for n in ('Thigh','Shin','Foot')]
                upper=pelvis@rel[thigh]@local(thigh)
                lower=upper@rel[shin]@local(shin)
                heel=lower@rel[foot]
                hip=upper.translation;ankle=bind[foot].translation
                a0=b[thigh].length;b0=b[shin].length
                d0=(ankle-bind[thigh].translation).length
                d=(ankle-hip).length
                # Soften the straight-leg singularity. The thigh and shin
                # share one small uniform reach correction, cancelled at foot.
                drop=max(0.,d0-d)
                sc=(d+.79*drop*(1.-math.exp(-drop/.004)))/d0
                n=(ankle-hip).normalized()
                along=(d*d+sc*sc*(a0*a0-b0*b0))/(2*d)
                radius=math.sqrt(max(0.,a0*a0*sc*sc-along*along))
                pole=lower.translation-hip-(heel.translation-hip)*(a0/(a0+b0))
                restpole=bind[shin].translation-bind[thigh].translation-(ankle-bind[thigh].translation)*(a0/(a0+b0))
                pole=pole*.28+restpole*.72
                pole=(pole-n*pole.dot(n)).normalized()
                knee=hip+n*along+pole*radius
                def point(mat,vec):
                    q=mat.to_quaternion()
                    return ((q@Vector((0,1,0))).rotation_difference(vec)@q).normalized()
                up=point(upper,knee-hip)
                low=point(lower,ankle-knee)
                def key(parent,name,q):
                    local_rot=(parent@rel[name].to_quaternion()).inverted()@q
                    put(name,'rotation_euler',local_rot.to_euler('XYZ'))
                key(pelvis.to_quaternion(),thigh,up)
                key(up,shin,low)
                key(low,foot,bind[foot].to_quaternion())
                put(thigh,'scale',(sc,)*3)
                put(foot,'scale',(1/sc,)*3)
            # Only the moving right slit can sweep across the fixed ankle.
            # Estimate its lateral travel in the undeformed skirt frame, and
            # feather a local outward rotation over adjacent panels.
            if strip.frame_start>=417:
                probe=Vector((.104,-.114,-.359))
                def section(k,level):return f'Skirt.{k:02}.{level:02}.R'
                def part(parent,name):return parent@rel[name]@local(name)
                station=pelvis
                for j in range(1,5):
                    name=section(2,j)
                    station=part(station,name)
                swing=(station@bind[name].inverted()@probe).y-probe.y
                # Integrate a smoothstep instead of switching from a quadratic
                # to a linear response at the ankle, where a visible jerk arose.
                width=.030
                x=(swing+.005)/width
                lift=0. if x<0 else (swing-.010 if x>=1 else width*(x**3-.5*x**4))
                q=min(1.,(fr-lo)/10.,(hi-fr)/10.)
                angle=-lift*2.84*q*q*(3.-2.*q)
                for k,influence in enumerate((.42,1.,1.,.64,.25),1):
                    base=part(pelvis,section(k,1))@rel[section(k,2)]
                    src=base.to_quaternion()
                    offset=Matrix.Rotation(angle*influence,3,'X').to_quaternion()
                    name=section(k,2)
                    turn=src.inverted()@offset@src@local(name).to_quaternion()
                    put(name,'rotation_euler',turn.to_euler('XYZ'))
        for (key,i),seq in write.items():
            f=refs.get((key,i))
            if not f:f=bag.fcurves.new(data_path=key,index=i)
            f.keyframe_points.clear()
            f.keyframe_points.add(len(seq))
            f.keyframe_points.foreach_set('co',[t for pair in seq for t in pair])
            for k in f.keyframe_points:k.interpolation='LINEAR'
            f.update()
        a.update_tag()
    rig.update_tag()
    s.frame_set(1)
