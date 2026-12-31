"""Create the two original, rest-UV registered back material maps for Blender.
No source image is edited. Dimensions and motifs are expressed in model mm.
"""
from pathlib import Path
import bpy,sys
import numpy as np
def step(a,b,x):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def paint(u,z):
    pi=np.pi
    f=np.float32
    def G(a):return np.exp(-np.minimum(a*a,60.))
    a=np.abs(u)
    # The nape follows the real V in the collar. The open back follows
    # the existing side armhole and points to the top clasp at Z 194.5.
    neck=266.6+.815*(np.hypot(a,2.25)-2.25)
    line=194.3+.667*(np.hypot(a,3.5)-3.5)-.0044*a*a+.0000029*a**3
    line-=np.maximum(0.,a-67.)**2*.07
    top=(z-neck)/1.286
    low=(line-z)/np.sqrt(1+(.665*a/np.hypot(a,3.5)-.0088*a)**2)
    cloth=np.maximum(top,low)
    silk=step(-.095,.095,cloth)
    skin=1.-silk
    # Smooth peach and mauve washes, avoiding any baked-in hair or wing shadows.
    shoulder=G((a-38.)/16.)*G((z-243.)/26.)
    base=G((z-236.)/47.)
    shade=G((cloth+.05)/2.3)*.058+G((cloth+.5)/6.)*.019
    glow=.029*shoulder+.012*base-.012*G(u/6.)*G((z-233)/25.)
    rgb=np.empty(u.shape+(3,),f)
    rgb[:]=(.929,.754,.751)
    rgb+=glow[:,:,None]*np.array([.86,.92,.93],f)
    rgb-=shade[:,:,None]*np.array([1.,1.37,1.12],f)
    rgb-=G((a-53)/16.)[:,:,None]*G((z-229.)/16.)[:,:,None]*np.array([0,.023,.009],f)
    # Silk ground, raised warp and a very low-contrast repeat related to the front.
    waist=np.clip((z-149.)/55.,-1.,1.3)
    t=u/(1.+.18*waist**2)
    warp=np.sin(2*pi*(u*1.56+.045*np.sin(z*.68)))
    weft=np.sin(2*pi*(z*1.97+.027*u))
    satin=.011*warp+.006*weft+.005*warp*weft
    edge=G((a-25.-.18*(z-149.))/7.)*.032
    broad=.009*np.cos(.31*t)+.012*np.cos(.55*t+.7*np.sin(z*.08))-.025*G(u/8.)
    dt=13.3;ct=20.
    vx=((t+dt*.5)%dt)-dt*.5
    vy=((z+ct*.5-2.+np.floor(t/dt+.5)*ct*.5)%ct)-ct*.5
    petals=G((np.hypot((np.abs(vx)-1.83)/1.12,vy/3.15)-1.)/.22)
    motif=G((np.abs(vx)*1.37+np.abs(vy)-7.85)/.37)+.95*petals+.69*G((np.abs(vx)*1.7+np.abs(vy)-1.31)/.39)
    sat=broad+.48*satin-.056*motif-edge-.018*G((cloth-2.)/3.)
    silk_rgb=np.empty_like(rgb);silk_rgb[:]=(.819,.746,.91)
    silk_rgb+=sat[:,:,None]*np.array([.94,1.06,.8],f)
    rgb+=(silk_rgb-rgb)*silk[:,:,None]
    height=(.34+.035*motif+.61*satin)*silk+.30*skin
    metal=np.zeros_like(u,dtype=f)
    def ink(mask,col,amount=1.,rise=0.,alloy=0.):
        b=np.minimum(mask*amount,1.)
        rgb[:]+=(np.array(col,f)-rgb)*b[:,:,None]
        if rise:height[:]+=b*rise
        if alloy:metal[:]=np.maximum(metal,b*alloy)
    flaw=(.157,.098,.274); light=(1.0,.985,1.); mid=(.326,.25,.53); pearl=(.82,.761,.937)
    def stitch(d,width,mask=1.,intensity=1.,amt=.17):
        ink(G(d/(width+.361))*mask,flaw,.862*intensity,-.025)
        ink((1.-step(width-.08,width+.08,np.abs(d)))*mask,mid,.98*intensity,amt*.55,.56)
        ink(G((d-.12)/(.65*width+.02))*mask,light,.88*intensity,amt,.35)
    # Two narrow couched threads and a pearl stitch at the cut edge.
    ink(G((cloth-1.47)/1.5)*silk,(.675,.599,.84),.44,.035)
    stitch(cloth-.36,.398,1.,1.,.21)
    stitch(cloth-2.13,.224,1.,.94,.125)
    dots=G((cloth-1.21)/.165)*G(np.sin(1.95*a)*3.45)
    ink(dots,light,.95,.12,.32)
    # Nape uses the same double fillet and little diamond as the standing collar.
    rim=311.56+.025*a-z
    stitch(rim-.35,.32,step(295.,300.,z),.79)
    stitch(rim-1.85,.19,step(295.,300.,z),.55,.10)
    def diamond(u,v,w,h,k=1.,core=False):
        b=(np.abs(u)/w+np.abs(v)/h-1.)*w*h/np.hypot(w,h)
        ink((1.-step(-.075,.075,b)),(0.514,.411,.745),.83*k,.024)
        stitch(b,.340,1.,k,.20)
        if core:
            c=(1.-step(-.06,.06,b+.86))
            ink(c,(.214,.143,.422),k,.117,.63)
            ink(c*step(-.65,.99,u/w+v/h),(.841,.798,1.),k,.033)
            ink(c*step(.4,-.45,u/w-v/h),(.427,.313,.747),.86*k)
            ink(G(((u+.23*w)/(.22*w))**2+((v-.23*h)/(.13*h))**2),light,.98*k,.05)
    diamond(u,z-273.38,4.43,5.58,.97,True)
    # Corset channels and delicate linked lozenges. The three raised
    # fixtures already in the mesh fix the spacing of the silver settings.
    edgeU=24.7+.0048*(z-149.)**2
    pin=a-edgeU
    seams=step(109.,122.,z)*step(5.,10.,low)*step(220.,211.,z)
    ink(G(pin/3.25)*seams,mid,.19,.038)
    stitch(pin-2.38,.139,seams,.79,.09)
    stitch(pin+2.38,.139,seams,.79,.09)
    det=(np.abs(z-143.+7.-14.*np.floor((z-143.+7.)/14.)-7.)/7.+np.abs(pin)/2.63-1.)*2.43
    stitch(det,.17,seams,.87,.1)
    ink(G((pin/.54)**2+(np.sin((z-143.)*pi/14.)/.145)**2)*seams,flaw,.57,.1,.38)
    inner=step(142.,151.,z)*step(2.8,6.,low)*step(207.,199.,z)
    fold=a-8.5-.00088*(z-169.)**2
    ink(G(fold/1.4)*inner,mid,.21,.035)
    stitch(fold,.23,inner,.94,.125)
    stitch(fold-.96,.099,inner,.61,.07)
    for topz,botz in [(193.8,177.2),(177.2,164.65),(164.65,152.6)]:
        norm=(z-botz)/(topz-botz)
        d=(a-8.5*np.abs(2*norm-1.))*.67
        k=step(-.005,.015,norm)*step(1.005,.985,norm)*step(9.,8.45,a)*step(0.,2.,low)
        stitch(d,.51,k,1.,.226)
    for cz in [193.8,177.2,164.65,152.6]:
        diamond(a-8.5,z-cz,1.94,1.67,.92,True)
    for cz,w,hh in [(194.1,4.2,5.05),(177.2,3.2,3.8),(164.65,2.89,3.5),(152.55,2.38,3.5)]:
        diamond(u,z-cz,w,hh,.95,True)
    # Luminous but clearly legible piping under the studio wash.
    under=np.array([.835,.774,.92],f)
    chroma=np.maximum(0.,under-rgb)
    rgb-=(.198*silk+.15*metal)[:,:,None]*chroma
    return np.clip(rgb,0.,1.),np.clip(np.stack([height,skin,metal],2),0.,1.)

def maps(folder,n=2048):
    folder.mkdir(exist_ok=True,parents=True)
    xy=(np.arange(n,dtype=np.float32)+.5)*(240./n)
    albedo=np.empty((n,n,4),'f');albedo[:,:,3]=1.
    pbr=np.empty_like(albedo);pbr[:,:,3]=1.
    for k in range(0,n,96):
        u,z=np.meshgrid(xy-120.,xy[k:k+96]+80.)
        albedo[k:k+96,:,:3],pbr[k:k+96,:,:3]=paint(u,z)
    for filename,table,space in [('Back_Pearl_and_Petal.png',albedo,'sRGB'),('Back_Height_Skin_Silver.png',pbr,'Non-Color')]:
        im=bpy.data.images.new(filename,width=n,height=n,float_buffer=False,alpha=False)
        im.colorspace_settings.name=space
        if space=='sRGB':
            t=table[:,:,:3]
            t[:]=np.where(t<.0031308,t*12.92,1.055*np.power(t,1/2.4)-.055)
        im.pixels.foreach_set(table.ravel());im.update()
        im.file_format='PNG';im.filepath_raw=str(folder/filename)
        im.save()
        bpy.data.images.remove(im)
        print('PAINT',filename,space)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    maps(Path(args[0]),int(args[1]) if len(args)>1 else 2048)
