"""Nivea 4.15 / pigment, height, gloss and coat atlases on existing dragon UVs.
No mesh coordinates, UVs, modifiers or motion data are changed.
"""
import bpy
import numpy as np
from math import pi
TAU=2*pi
def sm(a,x,y):
    t=np.clip((a-x)/(y-x),0.,1.)
    return t*t*(3-2*t)
def bell(d,w):return np.exp(-(d/w)**2)
def interp(t,x,y):return np.interp(t,x,y).astype('f')
def atlas(label,w,h,func):
    im=bpy.data.images.new('415 | '+label,width=w,height=h,alpha=True,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    u=(np.arange(w,dtype='f')[None,:]+.5)/w
    a=np.empty((h,w,4),'f')
    for r in range(0,h,96):
        v=(np.arange(r,min(r+96,h),dtype='f')[:,None]+.5)/h
        for c,data in enumerate(func(u,v)):
            a[r:r+len(v),:,c]=data
    np.clip(a,0.,1.,out=a)
    im.pixels.foreach_set(a.ravel())
    im.update()
    im.pack()
    return im
def tail(u,v):
    # Paired alternating rows. Distance is to the edge of the most recent overlapping plate.
    mm=1100*v-70
    ds=np.linspace(-70.,1030.,2201)
    pitch=np.interp(ds,[0,220,330,490,645,772,905],[42.,48.,48.,40.,31.,21.,16.])
    t=interp(mm,ds,np.cumsum(.5/pitch))
    u=12.*u
    x=2*abs((u+.5)%1.-.5)
    def edge(x):
        return .5*x*(.32+.68*x)
    top=t+edge(x)
    alt=t+.5+edge(1-x)
    d1=top%1.
    d2=alt%1.
    prev=np.minimum(d1,d2)
    dist=1.-np.maximum(d1,d2)
    q=np.where(d1>d2,x,1-x)
    arc=dist/(prev+dist+1e-5)
    # The bevel belongs to the overlying scale; a softer lilac occlusion falls under it.
    shadow=bell(prev,.090)
    rim=bell(dist-.037,.031)
    edgeink=bell(prev,.02)+bell(dist,.012)
    flare=bell(dist-.085,.067)*(1.-q*q)
    gradient=.087*np.cos(np.pi*arc)-.071*q*q
    line=bell(dist-.10,.009)*(.7-.45*q)
    glint=(.55+.45*np.cos(TAU*(u+.165)))*rim
    pigment=.635+gradient-.21*shadow-.31*edgeink+.183*rim+.091*glint+.069*flare+.047*line
    height=.46+.19*np.cos(np.pi*arc)-.08*q*q+.17*rim-.16*edgeink-.12*shadow
    gloss=.43+.17*rim+.19*flare-.21*edgeink
    return pigment,height,gloss,.20+.22*rim+.09*flare
def horn(u,v):
    angle=TAU*u
    t=v*198-36
    wav=t+.95*np.sin(3*angle+.022*t)+.55*np.sin(6*angle)+.25*np.sin(angle-.09*t)
    rings=interp(wav,[0,15,33,51,68,84,99,112,123,135,160],np.arange(11))
    d=(rings+.5)%1.-.5
    taper=sm(t,-9,8)*sm(t,135,111)
    seam=bell(d,.059)
    lip=bell(d-.078,.039)
    stria=.46*np.cos(TAU*rings*4)+.32*np.sin(TAU*rings*9)+.22*np.sin(TAU*rings*18)
    sheen=np.cos(angle*6+.081*t)*.021+np.sin(angle*14-.04*t)*.012
    value=.474+.32*sm(t,6,131)+taper*(.22*lip-.36*seam-.105*bell(d+.115,.12)+.037*stria+sheen+.072*bell(d-.18,.018))
    return value,.5+taper*(.14*lip-.304*seam+.022*stria+sheen),.39+.24*sm(t,0,118),.15+.17*lip
def wing(u,v):
    span=u*304.-8.
    z=v*280.-6.
    def rib(zq,sq):
        return span-interp(z,zq,sq)
    r1=rib([110,130,150,175,200,220,240],[128,132,134.7,135.5,134,132,129])
    r2=rib([90,115,150,175,200,220,240],[193,187.4,175,165.3,154,144,130])
    edge=rib([20,50,80,105,135,165,185,210,225,240,255],[284,279,269,257,243,223,203,179,161,144,128])
    root=interp(span,[18,39,57,72,88,100,110,120,130],[227,211,201,195,194,194,197,216,240])
    crest=sm(z-root,-12,-3)*sm(span,134,114)
    frame=np.maximum(np.maximum(sm(edge,-12,-5),crest),np.maximum(sm(z,225,241),sm(span,44,14)))
    tendon=np.maximum(sm(z,109,125)*bell(r1,2.55),sm(z,89,100)*bell(r2,2.65))
    bone=np.maximum(frame,tendon)
    fibres=np.zeros_like(edge)
    for center,slant,org,reach in [(r1,-.33,210,84),(r1,.152,185,53),(r1,-.42,184,56),
             (r2,-.305,207,72),(r2,.31,198,82),(r2,.5,165,61),(r2,.385,216,103),
             (r1,-.575,204,84),(r2,-.24,166,50),(r2,.45,139,43),(r1,-.18,171,43)]:
        t=org-z
        line=center-slant*t*(.68+.003*t)-.27*np.sin(.083*t)
        a=bell(line,.70-.36*sm(t,6,reach))
        b=bell(line-.83,.77-.3*sm(t,6,reach))
        fibres+=(a-.40*b)*sm(t,0,8)*sm(t,reach,12)
    shade=bell(edge+11,2.7)+bell(r1,6.)+bell(r2,6.)+bell(z-root+11,3.)*sm(span,129,112)
    light=.051*bell(r1-13,15)+.064*bell(r2-26,25)
    wash=.285+.385*sm(z,236,108)-.195*shade+.257*fibres+light
    value=wash*(1.-bone)+bone*(.835+.102*bell(edge,3.)+.08*tendon)
    return value,.31+.47*bone-.061*shade+.174*fibres,bone,.115+.247*bone
def replace(key,img,palette,distance,strength):
    mat=bpy.data.materials['V4.4 | '+key]
    nodes=mat.node_tree.nodes
    def n(k):return next(x for x in nodes if x.label==k)
    tex=next(x for x in nodes if x.type=='TEX_IMAGE')
    tex.image=img;tex.label=img.name
    tex.interpolation='Linear'
    ramp=n('Moonlit palette').color_ramp
    for e,(x,col) in zip(ramp.elements,palette):
        e.position=x;e.color=(*col,1.)
    n('Micro relief').inputs['Distance'].default_value=distance
    n('Micro relief').inputs['Strength'].default_value=strength
    bs=n('Iridescent ivory')
    bs.inputs['Coat Roughness'].default_value=.285
    bs.inputs['Specular IOR Level'].default_value=.355
    if key=='Lilac wing silk':
        n('Avoid self-shadow in thin film').inputs[1].default_value=-.404
        n('Avoid self-shadow in thin film').inputs[2].default_value=.651
    mat.diffuse_color=(*palette[1][1],1.)
def flesh():
    # Keep local pigment within the original skin masks, so cloth and jewellery remain untouched.
    for key,boost in [('Shoulders and limbs',.62),('Knee warmth',.39),('Knuckles and fingertips.L',.83),('Knuckles and fingertips.R',.83)]:
        m=bpy.data.materials['Petal | '+key]
        nt=m.node_tree
        def pick(k):return next(x for x in nt.nodes if x.label==k)
        f=pick('Local colour strength')
        raw=f.inputs[0].links[0].from_socket
        gain=nt.nodes.new('ShaderNodeMath')
        gain.operation='MULTIPLY_ADD'
        gain.label='415 | Preserve clean skin midtones'
        gain.parent=f.parent
        gain.location=(f.location.x-150,f.location.y+215)
        # x + boost*x*(1-x) leaves both extremes of the painted mask fixed.
        gain.inputs[1].default_value=-boost
        gain.inputs[2].default_value=1+boost
        nt.links.new(raw,gain.inputs[0]);nt.links.new(gain.outputs[0],f.inputs[1])
        f.use_clamp=True
        bs=pick('Light-responsive painted surface')
        bs.inputs['Subsurface Scale'].default_value=.00073
        if 'Knuckles' in key:
            bs.inputs['Roughness'].default_value=.535
            bs.inputs['Specular IOR Level'].default_value=.21
def apply():
    replace('Opaline scales',atlas('Lapped pearl scales',1536,3584,tail),
        [(.035,(.245,.168,.392)),(.54,(.676,.624,.814)),(.933,(.997,.976,1.))],.00102,.78)
    replace('Carved ivory',atlas('Ivory growth rings',1024,2048,horn),
        [(.039,(.315,.226,.45)),(.53,(.76,.696,.853)),(.941,(1.,.97,.99))],.00044,.52)
    replace('Lilac wing silk',atlas('Translucent wing spars',2048,1920,wing),
        [(.048,(.269,.181,.429)),(.557,(.665,.566,.837)),(.94,(.998,.967,1.))],.00058,.53)
    flesh()
    print('V4.15 | Pearl maps packed, skin masks refined')
