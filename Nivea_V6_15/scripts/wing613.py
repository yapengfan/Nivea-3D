"""V6.13. Reuse the V4.19 spar registration. Wings use the existing V4.4 rest UV and original topology.
Packed image R: pearl tint, G: relief, B: opaque spar mask, A: transmitted light.
"""
import bpy
import numpy as np

UV = 'V4.4 | Dragon surface'
NAME = '419 | Pearl spars and lilac flight membrane'
MAP = '613 | Pearl • membrane pinions'

def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def glow(d,w):
    return np.exp(-np.square(d/w))

def spline(t,keys):
    """C1 shape-preserving Hermite interpolation of spars in rest coordinates."""
    x,y=np.asarray(keys,dtype='f').T
    d=np.gradient(y,x)
    d[1:-1]=np.where(np.diff(y)[1:]*np.diff(y)[:-1]<=0,0.,d[1:-1])
    i=np.clip(np.searchsorted(x,t)-1,0,len(x)-2)
    h=x[i+1]-x[i]
    k=np.clip((t-x[i])/h,0.,1.)
    m=k*k*(3.-2.*k)
    return (1.-m)*y[i]+m*y[i+1]+k*(1-k)*h*((1-k)*d[i]-k*d[i+1])

def scallop(mesh,span):
    # The unbroken underside follows the actual V4.18 mesh, not an idealised arc.
    uv=np.empty((len(mesh.vertices),2),'f')
    for j,l in enumerate(mesh.loops):
        uv[l.vertex_index]=mesh.uv_layers[UV].uv[j].vector[:]
    uv *= (304,280)
    uv -= (8,6)
    edge=np.full(len(span),1e3,'f')
    for e in mesh.edges:
        (x0,y0),(x1,y1)=uv[list(e.vertices)]
        if x0>x1:
            x0,x1,y0,y1=x1,x0,y1,y0
        start,end=np.searchsorted(span,(x0,x1))
        if start>=end: continue
        exposed=y0+(y1-y0)*(span[start:end]-x0)/(x1-x0)
        edge[start:end]=np.minimum(edge[start:end],exposed)
    valid=edge<999
    edge=np.interp(span,span[valid],edge[valid])
    kernel=glow(np.arange(-16,17),7.)
    y=np.convolve(np.pad(edge,16,mode='edge'),kernel/kernel.sum(),mode='valid')
    return y.astype('f'),np.hypot(np.gradient(y,span),1.).astype('f')

def paint(mesh):
    w,h=2304,2112
    x=((np.arange(w,dtype='f')+.5)/w*304.-8.)[None,:]
    z=((np.arange(h,dtype='f')+.5)/h*280.-6.)[:,None]
    bottom,slope=scallop(mesh,x[0])
    a=spline(z,[(109,128),(120,130),(130,131.8),(150,134.4),(174,135.8),(190,135.7),(204,134.6),(218,133.7),(234,132.)])
    b=spline(z,[(88,193),(100,191),(110,188.3),(130,182.7),(150,176),(170,167.7),(190,158.4),(210,148.9),(223,141.8),(235,132.7)])
    lead=spline(z,[(12,283),(32,283.5),(51,280.1),(70,274.9),(90,265.9),(110,255.5),(130,244.1),(152,227.4),(165,217.7),(180,206.8),(200,188.8),(220,165.1),(235,145.2),(245,132.7)])
    thickness=spline(z,[(10,2.5),(45,3.8),(75,4.8),(110,6.7),(138,7.8),(158,10),(179,7.2),(215,8.4),(240,12)])
    shoulder=spline(x,[(15,227),(33,219),(53,205),(66,198),(81,194.8),(96,193.5),(106,194.5),(114,197),(121,206.1),(126,219),(134,232)])
    # stroke origin, target, outward quadratic bow and initial width;
    # the finer offshoots fade before the scalloped edge.
    veins=[
        (a,207,85,164,5.,.92),(a,190,110,151,4.,.68),(a,175,124,137,2.,.55),
        (a,205,151,136,2.1,.67),(a,178,142,136,.75,.42),
        (b,206,170,124,2.,.72),(b,170,181,115,1.7,.42),
        (b,220,224,119,-1.4,.94),(b,198,211,120,-3.,.81),
        (b,169,200,115,-2.,.55),(lead,196,241,101,-1.1,.67),
        (lead,179,247,97,-1.,.43),
        (a,194,67,147,-4.2,.58),(a,164,87,150,.8,.46),(a,174,167,127,2.55,.59),
        (b,203,193,124,.4,.77),(b,173,215,115,-1.35,.54),(b,172,219,123,-1.85,.42),
        (a,221,156,132,-2.,.88),(lead,183,236,101,-3.1,.37)]
    pixels=np.empty((h,w,4),'f')
    for off in range(0,h,96):
        sl=slice(off,off+96)
        t=z[sl]
        d1=x-a[sl]
        d2=x-b[sl]
        d3=x-lead[sl]
        df=(t-bottom)/slope
        # Ivories and raised edges. Preserve all silhouette tips.
        width1=1.05+1.12*ramp(t,112,212)
        width2=1.18+1.59*ramp(t,89,217)
        radius=np.minimum(np.abs(d1)/width1,np.abs(d2)/width2)
        root=np.maximum(ramp(t-shoulder,-7,1)*ramp(x,139,117),ramp(x,56,24))
        horn=ramp(t,218,239)
        spine=ramp(d3/thickness[sl],-1.39,-.66)
        spar=np.maximum(np.maximum(root,spine),horn)
        joint=np.hypot(x-132.,t-234.)
        spar=np.maximum(spar,ramp(joint,18,10))
        bone=np.maximum(spar,ramp(radius,1.51,.54))
        belly=glow(d1-1.,1.34)+glow(d2-1.24,1.43)
        ribshade=glow(radius-1.5,.87)+glow(d3/thickness[sl]+1.28,.43)
        rimshade=glow(t-shoulder+6,3)*ramp(x,130,106)
        glaze=glow(d3/thickness[sl]-.24,.48)+.64*glow(t-shoulder-1.15,2.4)*ramp(x,136,113)
        glacis=.63*glow(radius-.72,.27)+.55*glow(d3/thickness[sl]+.76,.14)
        # An ivory seam fades inward before it reaches a raised spar.
        edge=ramp(df,2.4,.8)*(1.-bone)
        seam=glow(df-1.34,.53)*ramp(x,59,86)*(1.-bone)
        stroke=np.zeros_like(df)
        glint=np.zeros_like(df)
        for i,(axis,base,target,tip,bow,width) in enumerate(veins):
            if t.min()>base or t.max()<tip:continue
            u=ramp(t,base+1.,base-6.)*ramp(t,tip,tip+(base-tip)*.64)
            f=np.clip((base-t)/(base-tip),0.,1.)
            start=np.interp(base,z[:,0],axis[:,0])
            arc=(1-f)*start+f*target+4*f*(1.-f)*bow
            v=x-arc
            w0=width*(1.-.70*f)
            stroke=np.maximum(stroke,u*glow(v,w0))
            glint=np.maximum(glint,u*glow(v-.82*w0,1.32*w0))
            if i in (0,3,5,7,8,10):
                # small, nearly tangential secondary veinlet
                fork=np.clip((f-.39)/.47,0.,1.)
                mask=ramp(f,.37,.45)*ramp(f,.88,.46)
                delta=v-(7.8 if i in (0,7,8) else -5.4)*fork*(.56+.44*fork)
                stroke=np.maximum(stroke,.79*mask*glow(delta,.41-.20*fork))
                glint=np.maximum(glint,.66*mask*glow(delta-.5,.68-.2*fork))
        # Gentle airbrushed pools of cool and warm lilac between the spars.
        stroke*=ramp(df,3.5,15.0)*ramp(-d3,4.,17.)
        glint*=ramp(df,3.5,15.0)*ramp(-d3,4.,17.)
        light=glow(d1-13,12)+glow(d2-25,19)+glow(d1+22,14)
        shade=.138*rimshade+.175*ribshade+.096*glow(df,5.)
        membrane=.233+.282*ramp(t,232,111)+.089*light+.1*glow(df-18,27)-shade
        membrane+=.519*stroke-.213*glint-.218*edge+.47*seam
        # Narrow interference bands open from the wrist and taper before meeting the edge.
        arc=np.arctan2(x-132.,np.maximum(235.-t,1.))
        base=ramp(joint,10,38)*ramp(df,.6,14)*ramp(t,91,154)
        tension=(.4*np.cos(23*arc+.018*joint)+.23*np.sin(47*arc-.017*joint)+.14*np.cos(120*arc+.014*joint))
        lobe=ramp(t,213,124)*glow(df-11.,19.)*ramp(df,1.,8.)
        core=glow(d1,16)+glow(d2-3,12)
        membrane+=.077*tension*base+.047*lobe-.077*core-.063*glow(df-3.,2.2)
        membrane+=.11*glow(df-4.5,.62)*ramp(x,56,104)*ramp(df,1,4)
        # Violet edging is thin; the actual membrane remains continuous with no alpha test.
        bonecolor=.795+.146*glaze+.162*belly-.192*glacis+.06*glow(joint-9,5)
        bonecolor+=.08*glow(t-252,8)+.062*ramp(t,111,41)
        pigment=membrane*(1-bone)+bone*bonecolor
        relief=.29+.435*bone+.065*glaze+.195*stroke-.083*glint+.053*tension*base*(1-bone)-.086*shade+.104*seam
        through=(1.-bone)*(.18+.49*ramp(t,217,102)+.085*light-.17*stroke-.19*edge+.096*lobe)
        pixels[sl]=np.stack((pigment,relief,bone,through),axis=2)
    im=bpy.data.images.new(MAP,width=w,height=h,alpha=True)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    im.pixels.foreach_set(np.clip(pixels,0.,1.).ravel())
    im.update()
    im.pack()
    im.filepath_raw='//textures/613_MoireWing.png';im.packed_files[0].filepath=im.filepath_raw
    return im
