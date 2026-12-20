"""The V6.0 set, modelled in Blender with native curves, lights and a separate camera."""
from math import sin,cos,pi,radians
from mathutils import Vector
import bpy,random
PREFIX='600 | '
ROOT=PREFIX+'Gallery'
CAM=PREFIX+'Showcase'
def create():
    s=bpy.context.scene
    c=bpy.data.collections.new('00  Nivea V6.0 • 月廊')
    s.collection.children.link(c);c.color_tag='COLOR_05'
    def new(name,data,parent=None):
        ob=bpy.data.objects.new(PREFIX+name,data);c.objects.link(ob)
        ob.parent=parent
        return ob
    root=new('Gallery',None);root.empty_display_size=.04
    def mat(name,color,emit=True):
        m=bpy.data.materials.new(PREFIX+name)
        t=m.node_tree
        if not t:m.use_nodes=True;t=m.node_tree
        t.nodes.clear()
        n=t.nodes.new('ShaderNodeEmission' if emit else 'ShaderNodeBsdfPrincipled')
        n.inputs[0].default_value=(*color,1)
        m.diffuse_color=(*[min(1,v) for v in color],1)
        out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(380,0)
        t.links.new(n.outputs[0],out.inputs[0])
        if not emit:
            n.inputs['Roughness'].default_value=.29;n.inputs['Metallic'].default_value=.23
        return m,t,n
    bg,t,shader=mat('Vesper',(.09,.1,.19))
    def node(typ,x,y,label):
        n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);n.label=label;return n
    tex=node('TexCoord',-1360,30,'Gallery space')
    tex.object=root
    diff=node('VectorMath',-1150,30,'Soft halo');diff.operation='SUBTRACT';diff.inputs[1].default_value=(-.85,-.05,.247)
    t.links.new(tex.outputs['Object'],diff.inputs[0])
    mul=node('VectorMath',-955,80,'Vertical falloff');mul.operation='MULTIPLY';mul.inputs[1].default_value=(0,1.33,.84)
    t.links.new(diff.outputs[0],mul.inputs[0])
    length=node('VectorMath',-745,80,'Distance');length.operation='LENGTH';t.links.new(mul.outputs[0],length.inputs[0])
    ramp=node('ValToRGB',-540,85,'Midnight • lilac');t.links.new(length.outputs['Value'],ramp.inputs[0])
    r=ramp.color_ramp;r.interpolation='B_SPLINE'
    r.elements[0].color=(.395,.368,.63,1);r.elements[1].color=(.016,.021,.068,1)
    for d,col in [(.26,(.163,.177,.357)),(.5,(.052,.053,.133)),(.66,(.03,.033,.096))]:
        r.elements.new(d).color=(*col,1)
    t.links.new(ramp.outputs[0],shader.inputs[0])
    def shape(name,m,pts,parent=root):
        cu=bpy.data.curves.new(PREFIX+name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.resolution_u=1
        sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        sp.points.foreach_set('co',[k for x,y in pts for k in (x,y,0,1)])
        sp.use_cyclic_u=True
        o=new(name,cu,parent);cu.materials.append(m)
        return o
    scr=shape('Silk backdrop',bg,[(-7,-7),(7,-7),(7,7),(-7,7)])
    scr.rotation_euler.y=pi/2;scr.location.x=-.85
    def dark(o):
        o.visible_diffuse=False;o.visible_shadow=False;o.visible_transmission=False;o.visible_volume_scatter=False
    dark(scr)
    floor,_,_=mat('Blue-grey pearl',(.094,.089,.18),False)
    pad=shape('Reflection pool',floor,[(-3,-6),(6,-6),(6,6),(-3,6)])
    pad.location.z=-.5001
    gold=mat('Silvery champagne',(.94,.655,.472))[0]
    mist=mat('Frost',(.48,.49,.95))[0]
    darkblue=mat('Enamel',(.052,.058,.146))[0]
    moon=mat('Moonlit bevel',(.95,.85,1.42))[0]
    spark=mat('Crystal light',(3.4,2.72,2.28))[0]
    faint=mat('Twilight',(.235,.233,.423))[0]
    rails={}
    def line(points,m=mist,r=.00055,loop=False):
        key=(m.name,r)
        if key not in rails:
            cu=bpy.data.curves.new(PREFIX+m.name[6:],'CURVE')
            cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;cu.resolution_u=1;cu.use_fill_caps=True
            o=new('Inlay • '+m.name[6:],cu,root);cu.materials.append(m);dark(o);rails[key]=cu
        sp=rails[key].splines.new('POLY');sp.points.add(len(points)-1)
        sp.points.foreach_set('co',[v for p in points for v in (*p,1)])
        sp.use_cyclic_u=loop
    def diamond(y,z,a,b,m,r=.00045,x=-.724):
        line([(x,y,z+b),(x,y+a,z),(x,y,z-b),(x,y-a,z)],m,r,True)
    for z,rad,material in [(-.495,.005,darkblue),(-.489,.001,gold),(-.478,.0012,faint)]:
        line([(-.772,-1.9,z),(-.772,1.9,z)],material,rad)
    for R,m,sz in [(.331,moon,.00066),(.34,faint,.0027),(.345,gold,.00062),(.373,faint,.00062),(.383,mist,.00076),(.391,darkblue,.0025),(.396,gold,.00045)]:
        line([(-.76,-R,-.55)]+[(-.76,-R*cos(pi*i/144),.155+R*sin(pi*i/144)) for i in range(145)]+[(-.76,R,-.55)],m,sz)
    for i in range(37):
        t=i*pi/36
        a=.357;b=.37 if i%3==0 else .362
        line([(-.747,-a*cos(t),.155+a*sin(t)),(-.747,-b*cos(t),.155+b*sin(t))],gold,.0008)
        if i%6==0:
            diamond(-.36*cos(t),.155+.36*sin(t),.006,.011,moon,.00061)
    for sign in (-1,1):
        for i in range(4):
            y=sign*(.419+i*.055)
            for gap,m,r in ((0,mist,.0005),(.007,darkblue,.0025),(.014,gold,.00048)):
                line([(-.782,y+gap*sign,-.54),(-.782,y+gap*sign,1.12)],m,r)
        for y,z,scale in [(.359,.079,1),(.359,-.199,.81),(.45,.318,1.14),(.292,.368,.69),(.232,.446,.4),(.404,-.01,.49),(.302,-.3,.69)]:
            y*=sign
            line([(-.748,y,z+.049*scale),(-.748,y,z+.224*scale)],faint,.00037)
            diamond(y,z,.014*scale,.049*scale,gold,.00057)
            diamond(y,z,.0075*scale,.025*scale,moon,.00062)
            diamond(y,z,.001*scale,.006*scale,spark,.0008)
            line([(-.745,y,z-.05*scale),(-.745,y,z-.086*scale)],gold,.00037)
        for h in [.285,.12,-.254]:
            for R,m in [(.052,gold),(.063,mist)]:
                line([(-.766,sign*(.442+R*cos(pi*i/76)),h+.115*sin(pi*i/76)) for i in range(77)],m,.0006)
    for rad,m,w in [(.349,faint,.0009),(.362,gold,.00065),(.391,faint,.00072),(.438,moon,.00068),(.449,gold,.00046),(.53,faint,.00065),(.574,faint,.00076)]:
        line([(rad*cos(t*pi/180),rad*sin(t*pi/180),-.49995) for t in range(360)],m,w,True)
    for i in range(64):
        theta=2*pi*i/64
        line([(rad*cos(theta+da),rad*sin(theta+da),-.49955) for rad,da in [(.397,0),(.415,.02),(.434,0),(.415,-.02)]],gold if i%4==0 else faint,.00042,True)
    # Fine light points sit behind the subject and do not illuminate the skin.
    rng=random.Random(913)
    for i in range(118):
        x=rng.uniform(-.72,-.50);y=rng.uniform(-.56,.56);z=rng.uniform(-.44,.6)
        if abs(y)<.192:continue
        a=rng.uniform(.00032,.0015)
        line([(x,y,z-a*.4),(x,y,z+a*.4)],rng.choice([faint,moon,spark]),round(a,4))
        if i%9==0:
            diamond(y,z,.0018,.009,spark,.00051,x)
            diamond(y,z,.006,.0015,moon,.0004,x+.001)
    def light(name,pos,target,energy,size,col):
        data=bpy.data.lights.new(PREFIX+name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=col
        ob=new(name,data);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    light('Warm outline',(-.68,-.79,.72),(0,0,.14),58.,.55,(1.,.762,.70))
    light('Silk edge',(.45,-.71,.49),(.02,0,.08),12.,.57,(.82,.89,1.))
    cam=new('Showcase',bpy.data.cameras.new(CAM));cam.data.type='ORTHO';cam.data.clip_start=.01;cam.data.clip_end=30
    s.camera=cam
    s.view_settings.exposure=.015
    s.render.engine='CYCLES';s.render.film_transparent=False
    s.render.resolution_x=1440;s.render.resolution_y=1800;s.render.resolution_percentage=100
    s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
    s.render.filepath='//renders/custom/portrait_'
    s.cycles.samples=24;s.cycles.use_denoising=True
    return root,cam

def pose(root,cam,yaw,pitch,scale,focus=(.025,-.012,-.003)):
    theta=radians(yaw);el=radians(pitch)
    root.rotation_euler.z=theta;root.location.y=-.012
    axis=Vector((cos(theta)*cos(el),sin(theta)*cos(el),sin(el)))
    cam.location=Vector(focus)+axis*3.15
    cam.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler('XYZ')
    cam.data.ortho_scale=scale

def quality(s,spp=6):
    s.render.engine='CYCLES'
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='OPTIX';p.refresh_devices()
        if any(d.type=='OPTIX' for d in p.devices):
            for d in p.devices:d.use=d.type=='OPTIX'
            s.cycles.device='GPU'
            s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
    except (TypeError,RuntimeError,ValueError,AttributeError):pass
    s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.use_animated_seed=False;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.cycles.transparent_max_bounces=32;s.render.use_persistent_data=True
    s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=15

# Each shot has a single slow dolly or arc. Locked camera distance within shots.
# Tuple per beat: frame, azimuth, elevation, ortho height, target x/y/z.
SHOTS=[
[(1,9,4.6,1.253,.03,-.012,.003),(70,-12,4.7,1.228,.035,-.012,.006)],
[(71,158,6,1.28,-.03,-.012,0),(120,188,4.4,1.25,-.045,-.012,0)],
[(121,-17,5.5,1.25,.05,-.012,.0),(170,-9,8,1.241,.071,-.012,-.023),(216,-4,5.1,1.24,.04,-.012,0)],
[(217,-16,3.2,.736,.116,-.022,.174),(263,-6,2.5,.651,.121,-.014,.204),(312,8,3.7,.798,.094,-.012,.146)],
[(313,9,5.5,1.258,.032,-.012,.003),(345,3,5.6,1.444,.022,-.023,-.009),(380,-4,5.6,1.443,.022,-.025,-.009),(416,-12,5.5,1.251,.03,-.012,.003)],
[(417,-9,4.6,.654,.105,-.012,.205),(457,11,1.7,.474,.136,-.014,.259),(484,16,1.7,.469,.138,-.007,.261),(520,22,3,.681,.115,-.012,.192)],
[(521,22,5.8,1.295,.034,-.016,0),(562,11,5.2,1.3,.034,-.012,0),(588,-2,4.5,1.272,.03,-.008,0),(616,9,4.6,1.253,.03,-.012,.003)]]

def camera_track(root,cam):
    s=bpy.context.scene
    for shot in SHOTS:
        for i,k in enumerate(shot):
            f,y,p,span,*pos=k
            pose(root,cam,y,p,span,pos)
            for o,dp in ((root,'rotation_euler'),(cam,'location'),(cam,'rotation_euler'),(cam.data,'ortho_scale')):
                o.keyframe_insert(data_path=dp,frame=f)
    ends={shot[-1][0] for shot in SHOTS}
    for ob,name in ((root,'Arch'),(cam,'Dolly'),(cam.data,'Framing')):
        a=ob.animation_data.action;a.name='600 | '+name
        for f in a.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves:
            keys=f.keyframe_points
            for i,k in enumerate(keys):
                k.interpolation='CONSTANT' if int(k.co.x) in ends else 'BEZIER'
                k.handle_left_type=k.handle_right_type='FREE'
                x,v=k.co;dx=(x-keys[i-1].co.x)/3 if i else 1
                dy=(keys[i+1].co.x-x)/3 if i+1<len(keys) else 1
                k.handle_left=(x-dx,v);k.handle_right=(x+dy,v)
            f.update()
    s.frame_set(1)
