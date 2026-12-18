import bpy,numpy as np, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
s=bpy.context.scene
r=s.objects['Dragon Girl | Rig']
o=s.objects['Hand.L']
p=lambda obj: np.array([obj.matrix_world@v.co for v in obj.data.vertices])*1000
ap=lambda v: np.round(v,4)
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
from mathutils import Vector,Matrix
import hands52
from mathutils.bvhtree import BVHTree
def render(side,campos,name,zoom=.126):
 hand=s.objects['Hand.'+side]
 nails=s.objects['Hand | rose nails.'+side]
 for i in s.objects:
  if i.type=='MESH':i.hide_render=i not in [hand,nails]
 s.camera=cam=s.objects['Camera']
 s.render.engine='CYCLES'
 s.render.resolution_x=520;s.render.resolution_y=520;s.render.resolution_percentage=100
 s.cycles.samples=14;s.cycles.use_denoising=True
 s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGB'
 s.render.use_persistent_data=True
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX'
 prefs.refresh_devices()
 if any(d.type=='OPTIX' for d in prefs.devices):
  for d in prefs.devices:d.use=d.type=='OPTIX'
  s.cycles.device='GPU'
 frame=hands52.palm(r,side)
 pb=r.pose.bones['Hand.'+side]
 trans=np.array(pb.matrix@pb.bone.matrix_local.inverted())[:3,:3]
 f=trans@frame
 direction=f@np.array(campos)
 co=p(hand.evaluated_get(dg))*.001
 c=(co.min(0)+co.max(0))*.5
 direction=direction/np.linalg.norm(direction)
 right=np.cross(-f[:,1],direction)
 right/=np.linalg.norm(right)
 cam.location=Vector(c+direction*3.)
 cam.rotation_euler=Matrix(np.array([right,np.cross(direction,right),direction]).T.tolist()).to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=zoom
 s.render.filepath='//renders/'+name+'.png'
 bpy.ops.render.render(write_still=True)
def inspect(side,grip,relax):
 pb=r.pose.bones['Hand.'+side]
 pb['Grip']=float(grip);pb['Relax']=float(relax)
 r.update_tag()
 s.frame_set(1);bpy.context.view_layer.update()
 h=s.objects['Hand.'+side].evaluated_get(dg)
 pos=p(h)
 geo=np.array([list(t.vertices) for t in h.data.loop_triangles])
 t=BVHTree.FromPolygons(pos.tolist(),geo.tolist(),all_triangles=True)
 pairs=[(a,b) for a,b in t.overlap(t) if a<b and not set(geo[a]).intersection(geo[b])]
 print(side,grip,relax,len(pairs),flush=True)
 return len(pairs)
if __name__=='__main__':
 for side in 'LR':
    for label,g,r1 in [('relax',0.,1.),('half',.5,0.),('grip',1.,0.)]:
        inspect(side,g,r1)
        render(side,(.65,-.2,1) if label=='relax' else (1.,1.,-.4),label+'_'+side,zoom=.115 if not g else .104)
    inspect(side,0.,0.)
