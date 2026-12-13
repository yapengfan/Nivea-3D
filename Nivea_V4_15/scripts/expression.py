"""High key studio still only. The supplied scene's default lighting stays intact."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look import scene,bpy
scene.frame_set(1)
w=scene.world.node_tree
# Use a camera-ray-only ramp. The light mix is saved nowhere outside the render.
bg=next(n for n in w.nodes if n.type=='BACKGROUND' and n.outputs[0].links[0].to_socket.identifier=='Shader_001')
uv=w.nodes.new('ShaderNodeTexCoord')
sep=w.nodes.new('ShaderNodeSeparateXYZ')
ramp=w.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.56,.47,.79,1.)
ramp.color_ramp.elements[1].color=(1.97,1.90,2.56,1.)
ramp.color_ramp.elements.new(.56).color=(1.71,1.53,2.05,1.)
w.links.new(uv.outputs['Window'],sep.inputs[0])
w.links.new(sep.outputs[1],ramp.inputs[0])
w.links.new(ramp.outputs[0],bg.inputs[0])
scene.view_settings.exposure=.025
scene.view_settings.look='AgX - Medium High Contrast'
scene.objects['Studio | Rim'].data.energy=142.
scene.objects['Studio | Key'].data.color=(1.,.876,.833)
scene.objects['Studio | Fill'].data.energy=58
bpy.context.view_layer.update()
from mathutils import Vector
import math
from look import cam,render,root
# Camera roll, a very small O vowel and asymmetric lift of the original brows.
# This example is a disposable proof. Do not save this camera or performance.
c=scene.objects['Face | Animator']
for k,v in {'Performance':0.,'SoftSmile':.10,'O':.40,'A':.082,'BrowUp.L':.095,'BrowUp.R':.128,'BrowInner.R':.13,'BrowInner.L':.19}.items():
    c[k]=v
c.update_tag();scene.frame_set(1)
a=math.radians(-6.)
center=Vector((.112,-.013,.369))
cam.location=center+Vector((3*math.cos(a),3*math.sin(a),.13))
q=(center-cam.location).to_track_quat('-Z','Y')
from mathutils import Quaternion
cam.rotation_euler=(q@Quaternion((0,0,1),math.radians(-14.5))).to_euler()
cam.data.ortho_scale=.302
render.resolution_x,render.resolution_y=1150,1280
scene.cycles.samples=17
render.filepath=str(root/'renders/expression.png')
bpy.ops.render.render(write_still=True)
