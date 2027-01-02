"""Nivea 6.11 • original parametric brush maps for the mesh in outline611.py.
No input images needed. Writes sRGB PNGs for loading by Blender."""
from pathlib import Path
from outline611 import *
from PIL import Image
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'pigment'
out.mkdir(parents=True,exist_ok=True)
def field(w,h,x1,x2,z1,z2):
    return np.meshgrid(np.linspace(x1+(x2-x1)*.5/w,x2-(x2-x1)*.5/w,w,dtype='f'),np.linspace(z2-(z2-z1)*.5/h,z1+(z2-z1)*.5/h,h,dtype='f'))
def shade(x,keys):
    xx=np.array([k[0] for k in keys]);rgb=np.array([k[1] for k in keys],dtype='f')
    return np.stack([np.interp(x,xx,c) for c in rgb.T],axis=-1).astype('f')
def blend(p,a,rgb):
    return p+(np.asarray(rgb,dtype='f')-p)*np.clip(a,0,1)[...,None]
def save(file,c,a=None):
    if a is not None:c=np.dstack([c,255*a])
    Image.fromarray(np.clip(c+.5,0,255).astype('uint8')).save(out/(file+'.png'),compress_level=6)
def gauss(x,z,u,v,w,h):return np.exp(-((x-u)/w)**2-((z-v)/h)**2)
def iris():
    # Both pupils use the same light direction. Their outer flecks and radial filaments are mirrored.
    eyes=[]
    for s in (-1,1):
        x,z=field(1536,1280,-20,20,-16,16)
        dx=x*s
        u=dx/7.57;v=(z+.03)/8.23
        r=np.sqrt((u+.021*v)**2+v**2)
        a=np.arctan2(u,v)
        base=shade(z,[(-12,[186,169,186]),(-6,[198,187,191]),(-1,[193,180,188]),(2,[179,157,164]),(4.95,[142,106,133]),(7,[120,87,107])])
        base+=gauss(dx,z,-9.,-3.,5,4)[...,None]*[11,10,10]
        base=blend(base,.18*smooth(10,15,abs(dx)),[164,102,123])
        c=shade(z,[(-10,[151,110,205]),(-7.85,[138,84,187]),(-5.1,[181,137,215]),(-3.1,[154,106,207]),(-.6,[120,73,175]),(1.1,[99,53,151]),(3,[78,39,123]),(5.8,[54,30,86]),(8,[41,14,71])])
        c+=gauss(u,v,-.05,-.63,.47,.30)[...,None]*[23,16,15]
        # Broken arch inside the limbal border, two strokes reflected from below.
        c=blend(c,.62*smooth(.87,1.,r),[64,39,100])
        c=blend(c,.26*np.exp(-((r-.955)/.045)**2)*smooth(-.93,-.52,v),[61,29,120])
        c=blend(c,.089*np.exp(-((r-.886)/.045)**2)*smooth(.01,-.4,v),[245,209,255])
        for rad,k,m in [(.405,.082,.235),(.59,.10,.19),(.74,.083,.13)]:
            rr=np.sqrt((u*1.23)**2+(v-.045)**2)
            c=blend(c,m*np.exp(-((rr-rad)/k)**2)*(1-.7*smooth(.22,.49,v))*(.68+.32*np.cos(6*a)),[235,155,251])
        wav=a+.014*np.sin(10*a+4*r)
        streaks=(.44*np.sin(41*wav+np.sin(17*a))+.23*np.sin(91*wav+3*r)+.19*np.sin(137*wav-4*r)+.4*np.cos(20*wav+1.7*r))
        c+=(streaks*smooth(.15,.42,r)*smooth(1.03,.68,r)*smooth(.51,-.28,v))[...,None]*[1.55,1.45,1.25]
        for aa,l,w,chrom in [(2.54,.518,.036,[245,205,254]),(-2.5,.61,.025,[179,147,244]),(-2.17,.69,.082,[238,209,255]),(2.28,.61,.043,[229,199,254]),(1.86,.69,.028,[244,200,255]),(2.92,.51,.043,[195,144,239]),(-2.77,.48,.026,[236,208,255])]:
            c=blend(c,gauss(a,r,aa,l,w*2.65,.24)*.098,chrom)
        # Vertical, soft double-edged dark pupil with a lilac internal reflection.
        vv=(z-.57)/3.0
        rp=np.hypot((dx-.04+.05*vv)/(1.245+.09*np.clip(vv,-1,1)),vv)
        c=blend(c,.34*gauss(dx,z,0,1,1.96,4.1),[52,12,129])
        c=blend(c,.195*np.exp(-((rp-1.11)/.134)**2),[129,86,192])
        c=blend(c,smooth(1.074,.84,rp),shade(z,[(-2.3,[110,60,158]),(-1,[65,29,119]),(.41,[45,21,76]),(2.9,[37,17,64])]))
        c=blend(c,.205*gauss(dx,z,0,-.78,.46,.87),[214,166,255])
        c=blend(c,.13*gauss(dx,z,0,1.32,.48,.69),[223,200,255])
        col=blend(base,smooth(1.015,.979,r),c)
        # Keep a single, quiet catch light. No sparkles, outer trails or hard radial highlights.
        dots=[(-.615,2.17,.433,.461,.37)]
        for xx,zz,w,h,k in dots:
            d=np.hypot((x-xx)/w,(z-zz+.195*s*(x-xx))/h)
            col=blend(col, .109*k*np.exp(-(d/1.66)**2),[233,216,255])
            col=blend(col,k*smooth(1.37,.59,d),[215,190,240])
        eyes.append(col)
    save('611_Amethyst',np.hstack(eyes))
def liner():
    x,z=field(2432,1152,4,42,0,18)
    d=z-6.8
    upper=z>5
    H=height(x)
    col=np.zeros((*d.shape,3),dtype='f');alpha=np.zeros_like(d)
    def layer(c,w):
        nonlocal col,alpha
        w=np.clip(w,0.,1.)
        a2=alpha*(1-w)+w
        col=blend(col,w/np.maximum(1.e-8,a2),c)
        alpha=a2
    def band(u,lo,hi,p=.044):
        return smooth(lo-p,lo+p,u)*smooth(hi+p,hi-p,u)
    def stroke(u,pts,widths,rgb,amt=1,blur=.045):
        center=curve(x,pts);w=curve(x,list(zip([q[0] for q in pts],widths)))
        layer(rgb,amt*band(x,pts[0][0],pts[-1][0],blur)*smooth(w+blur,w-blur,abs(u-center)))
    # Upper crease and soft rose lid wash.
    rel=d+top(x)
    layer([173,66,82],upper*.19*band(x,8,35.4,2.9)*np.exp(-((d-2.62)/1.94)**2))
    crease=[(10.46,9.91),(11.9,11.28),(14.8,12.24),(20,12.9),(25,12.95),(30.2,12.59),(34.8,11.7)]
    stroke(rel,crease,[0,.31,.32,.27,.21,.115,0],[177,72,76],.82,.085)
    stroke(rel,[(13.5,13.48),(20.5,13.79),(24.5,13.52),(26.7,13.19)],[0,.072,.066,0],[204,130,130],.35)
    stroke(d,[(8.95,1.33),(11.83,2.49),(15.7,2.87),(22,3.08),(26,3.08)],[0,.24,.15,.07,0],[96,44,65],.93)
    stroke(d,[(7.89,-.06),(9.24,-.28),(13.6,-.16),(21,-.12),(29.6,-.14),(33.35,-.23),(36.21,.28)],[.03,.43,.32,.11,.18,.25,.05],[157,67,84],.95)
    # Ribbon and irregular tapered guard lashes. Distance normal to lid is preserved during closure.
    h=d/(.001+H)
    ink=shade(h,[(-.10,[46,31,48]),(.24,[42,27,47]),(.51,[52,29,66]),(.72,[76,43,95]),(.86,[57,32,68]),(1,[60,27,67])])
    ink+=gauss(x,h,16.7,.702,2.7,.137)[...,None]*[77,68,97]
    ink+=gauss(x,h,28.3,.684,4.1,.109)[...,None]*[59,49,84]
    ink+=gauss(x,h,18.35,.72,.55,.14)[...,None]*[44,38,61]
    layer(ink,band(x,7.87,38.51,.08)*band(d,-.133,H,.055))
    for coords,widths in [
       ([(10.5,2.98),(11.7,2.46),(14,1.86)],[0,.133,.26]),
       ([(18.7,2.21),(20.8,2.64),(22.9,3.36),(24.33,4.59)],[.31,.307,.162,0]),
       ([(25.1,2.49),(27.41,2.98),(29.29,3.85)],[.315,.231,0]),
       ([(29.1,1.98),(32.4,3.31),(34.82,5.07)],[.32,.158,0]),
       ([(30.4,1.5),(34.92,2.24),(37.51,3.35)],[.32,.217,0]),
       ([(32,.72),(35.77,1.03),(39.91,1.7)],[.55,.31,.01]),
       ([(34,.51),(36.25,.25),(38.81,.28)],[.52,.38,0])]:
        stroke(d,coords,widths,[64,35,63],1,.043)
    stroke(d,[(31.5,2.89),(33.76,3.33),(35.5,4.19)],[0,.116,0],[74,33,69],.96)
    # Lower border. A carmine outer canthus and two delicate downstrokes.
    v=z-2.63
    layer([209,96,105],.24*np.exp(-((v+.27)/.48)**2)*band(x,10,32,3.3))
    stroke(v,[(11.1,-.12),(16.3,-.13),(22.8,-.16),(26.54,-.12),(29.1,.02),(31.5,.01)],[.012,.13,.222,.23,.21,.017],[100,39,65],.94)
    stroke(v,[(27.,-.08),(28.55,-.26),(29.42,-1.16)],[.21,.17,0],[82,26,47],.95)
    stroke(v,[(28.3,.11),(29.43,-.38),(30.58,-1.82)],[.26,.21,0],[75,26,46],.94)
    stroke(v,[(24.91,-.12),(25.66,-.33),(26.2,-.81)],[.07,.12,0],[120,49,64],.77)
    stroke(v,[(15.16,-.18),(18.79,-.29),(21.1,-.29)],[0,.081,0],[236,164,167],.74)
    stroke(v,[(30.87,.10),(32.61,.34),(34.14,.419),(35.36,.10)],[.03,1.05,1.54,.32],[149,61,71],.95)
    stroke(v,[(31.54,.05),(34.38,-.04),(35.34,-.23)],[0,.24,.0],[122,46,61],.80)
    save('611_Mulberry',col,alpha)
def skin():
    y,z=field(1792,1792,-59,59,300,418)
    d=abs(y);t=z-Z
    c=shade(z,[(311,[251,217,213]),(328,[255,235,217]),(340,[255,235,218]),(354,[252,218,203]),(367,[244,202,192]),(391,[232,209,196])])
    c=blend(c,.30*gauss(d,t,25,-10.8,12,6.2),[230,113,142])
    c=blend(c,.14*gauss(d,t,26,-8.1,10,3.1),[245,105,139])
    c=blend(c,.22*gauss(d,t,23.,5.1,15,5.45),[188,118,145])
    c=blend(c,.22*gauss(d,t,1.,-13,4,4.),[226,133,145])
    c=blend(c,.15*gauss(d,t,.5,-30.5,5.1,1.81),[236,135,147])
    c=blend(c,.22*gauss(d,t,32,-18,9,15),[220,137,147])
    c=blend(c,.32*smooth(29,48,d),[208,145,155])
    a=smooth(53,38,d)*smooth(303,320,z)*smooth(410,383,z)
    save('611_Rice_petal',c,a)
if __name__=='__main__':
    iris();liner();skin()
