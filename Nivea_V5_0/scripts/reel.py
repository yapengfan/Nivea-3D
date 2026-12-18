"""Camera-only animation. Existing NLA tracks, scene timing and preview camera stay intact."""
import math
import bpy
from mathutils import Vector

# Start, end, center, angle, rise, vertical field, all in the native file's units.
TAKES=[
    (1,72,(.060,-.006,.000,12,.028,1.115),(.074,-.004,.002,-12,.035,1.09)),
    (73,120,(-.035,.018,.004,147,.058,1.102),(-.024,.018,.008,174,.018,1.099)),
    (121,216,(.05,-.012,.002,-19,.045,1.116),(.086,-.010,-.007,7,.123,1.113)),
    (217,312,(.143,-.008,.246,-16,.033,.623),(.145,-.011,.249,5,.054,.567)),
    (313,416,(.080,-.007,.016,14,.049,1.167),(.095,-.001,.015,-10,.017,1.159)),
    (417,520,(.145,-.011,.339,4,.046,.408),(.143,.002,.343,25,.056,.383)),
    (521,616,(.056,.013,.005,-18,.042,1.121),(.060,-.006,.000,12,.028,1.115))]
def apply():
    s=bpy.context.scene
    static=s.camera
    cam=static.copy();cam.data=static.data.copy();cam.name='500 | Nivea • six gestures'
    cam.data.name='500 | Portrait gate'
    static.users_collection[0].objects.link(cam)
    cam.rotation_mode='QUATERNION'
    cam.data.type='ORTHO';cam.data.passepartout_alpha=1.
    s.camera=cam
    for start,end,first,last in TAKES:
        for f in sorted(set([start,end,*range(start+6,end,6)])):
            t=(f-start)/(end-start)
            t=.36*t+.64*(.5-.5*math.cos(math.pi*t))
            x,y,z,yaw,h,span=[a*(1.-t)+b*t for a,b in zip(first,last)]
            if start==313:span+=.171*math.sin(math.pi*t)**2
            if start==521:span+=.065*math.sin(math.pi*t)**2
            a=math.radians(yaw)
            direction=Vector((math.cos(a),math.sin(a),h)).normalized()
            cam.location=Vector((x,y,z))+direction*3.
            cam.rotation_quaternion=(-direction).to_track_quat('-Z','Y')
            cam.data.ortho_scale=span
            for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
            cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
    for obj,tag in [(cam,'Camera • orbital movement'),(cam.data,'Camera • portrait frame')]:
        action=obj.animation_data.action;action.name='500 | '+tag
        for bag in action.layers[0].strips[0].channelbags:
            for curve in bag.fcurves:
                for pt in curve.keyframe_points:
                    pt.interpolation='CONSTANT' if int(pt.co.x) in {b for _,b,_,_ in TAKES} else 'LINEAR'
                curve.update()
    s.render.resolution_x=1080;s.render.resolution_y=1440;s.render.fps=24;s.render.fps_base=1
    s.frame_start=1;s.frame_end=616;s.frame_step=1;s.frame_set(1)
    s.render.use_motion_blur=False
    for a in bpy.context.window.screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.camera=cam
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
            v.overlay.show_overlays=False
    for o in [cam,static]:o.show_in_front=False


