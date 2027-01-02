"""6.12 • bridal silk. Physically scaled tension lines at the eyelets and side seams.
One continuous rest-space chart across both panels. RGB = ambient pigment gain, height, gloss encoding.
The rear yoke retains the dedicated silverwork atlas from 6.10."""
import numpy as np
from pathlib import Path
from PIL import Image
import sys
from outline611 import smooth
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'pigment'
out.mkdir(exist_ok=True,parents=True)
def make(u,z,ruffle):
    d=np.abs(u);s=np.sign(u)
    H=np.zeros_like(z+u);shine=H.copy();tone=H.copy()
    def valley(t,dist,width,level,k,gradient=True):
        nonlocal H,tone,shine
        g=smooth(0.,.16,t)*smooth(1.,.61,t)
        a=dist/(width*(.72+.41*np.sin(np.pi*np.clip(t,0,1)))+.01)
        a*=k
        pinch=np.exp(-a*a*2.85)
        crest=np.exp(-((a-1.36)/1.34)**2)
        line=np.exp(-((a-.94)/.45)**2)
        amp=g*level
        H+=amp*(-.81*pinch+.55*crest-.13*np.exp(-((a+1.9)/1.3)**2))
        shine+=amp*(.83*crest+.23*line-.91*pinch)
        tone+=amp*(-.91*pinch+.48*crest+.24*line)
    if not ruffle:
        # Pull from the five lacing rows. Oblique ridges soften into the convex field.
        for i,(st,en,root,m,bulge,w,l) in enumerate([
           (5.9,27.,268.,-9.,.64,.86,.39),(5.7,34.,257.,-12.4,.81,1.07,.51),
           (6.1,30.,241.8,-7.6,.91,.85,.41),(5.85,27.,225.7,-8.65,1.36,1.19,.59),
           (5.6,24.,207.4,-5.8,1.3,1.09,.68),(5.7,32.,193.9,1.5,.83,.82,.67),
           (5.,30.,184.9,-6,.47,1.34,.6)]):
            t=(d-st)/(en-st)
            line=root+(m+.55*s*(-1)**i)*t-bulge*np.sin(3.14*t)+.29*s
            valley(t,z-line,w*1.25,l*1.12,1)
            if i in [1,4,6]:valley(t*1.38,z-line-3.75*t,.68,.28,-1)
        # Side tension, forepart folds and under-bust fabric compression.
        for i,(st,en,root,m,b,w,l) in enumerate([
           (44.,16.,245.,7.,2.9,.93,.45),(49,23.,236.,5.,1.96,1.19,.67),
           (63.,37.,216.,-8.,1.4,1.59,.66),(59.,39.,208.,-11.,1.4,1.04,.74),
           (48.,21.,196.,-6.4,.47,.95,.7),(43.,21.,189.,-6.,1.03,.77,.67),
           (41.,8.,183.,-6.,1.34,1.28,.61),(46.,9.,170.,-11.,-1.85,1.54,.61),
           (43.,21.,152.,-7.,.84,1.21,.39),(42.,10.,147.,-7.,1.7,1.31,.45),
           (42.,3.,130.,-16.,1.66,1.81,.66),(49.,5.,124.,-11.,2.5,1.12,.38)]):
            t=(d-st)/(en-st)
            line=root+(m+s*1.1)*t-b*np.sin(np.pi*t)+np.sin(t*5.8+i)*.28+s*(.29+.42*(i%3))
            valley(t,z-line,w*1.25,l*.87,-1 if i in (0,1,6,8) else 1)
        # Slender contour accents along collar and fitted side pieces.
        for start,end,y0,y1,b,w,amp in [(275,314,9,13,-2,1.27,.59),(235,278,48,9,3.9,.86,.69),
            (194,251,33,38,6.,1.26,.34),(105.,184.,32.,41.,-6.,1.6,.63),(104,163,24,28,-3,1.27,.46),
            (163,193,12,21,3,.83,.53),(97,135,10.,18.,1.9,.92,.29)]:
            t=(z-start)/(end-start)
            valley(t,d-y0-(y1-y0)*t-b*np.sin(t*np.pi),w,amp,-1)
        # V-shaped pick-up at the belt ornaments. Cross-body folds are asymmetrical.
        for i,(base,curv,skew,w,amt) in enumerate([(96.,.00356,-.07,2.55,.43),(84.,.00675,-.139,3.9,.81),(71,.00853,-.176,2.49,.65),(51,.0101,-.131,5.51,.75),(33,.0112,-.36,4.34,.75),(12.,.0111,-.284,5.67,.62),(-12,.0139,-.38,5.9,.59)]):
            line=base+curv*u**2+skew*u+1.45*np.sin((u*.076)+i*.79)
            t=(u+74.)/148.
            line+=np.where(u<4, np.sin(1.05*i)*.115, -.14*np.cos(i*1.74))*(u-4.)
            amp=amt*(.63+.40*np.cos(u*.052+i*.92))
            valley(t,z-line,w,amp,1)
        for i,(x0,xx,z0,length,w,amp) in enumerate([(52,6,102,135,3.,.57),(58,26,97,158,2.45,.64),(64,48,106,182,3.12,.83),(59,78,104,204,2.5,.60),(70,106,103,241,2.45,.62)]):
            t=(z0-z+5*s)/length
            line=x0+(xx-x0)*t+np.sin(t*3.55+i)*2.76
            valley(t,d-line,w*1.5,amp*smooth(65,82,z) + amp*1.13*smooth(86.,69.,z),-1)
        top=smooth(320,307,z);hem=smooth(-180.,-112.,z);lim=smooth(118,91,d)*top*hem
        # Low-frequency reflected silk glints, very faint warp to break up the satin.
        arc=(z-223.+.0041*(d-25)**2+.067*(d-31)*s)
        glow=(np.exp(-((arc-5)/6.3)**2)*.61+np.exp(-((arc-.35)/1.05)**2)*.29)*smooth(5.,26.,d)*smooth(65.,37.,d)
        shine+=glow; tone+=.49*glow
        shade=np.exp(-((d-10.4)/.87)**2)*smooth(155,175,z)*smooth(266,239,z)
        tone-=shade*.47
        for b in (-.41,.41):
            line=d-10.3-b
            stitch=(np.cos(z*4.8+.34*s)>.03)*np.exp(-(line/.13)**2)
            tone+=stitch*.45*smooth(166,183,z)*smooth(265,238,z)
            H+=stitch*.18
        weave=(np.sin(u*14.+z*.25)*np.sin(z*13.21))
    else:
        lim=smooth(-186.,-112.,z)*smooth(280.,182.,z)*smooth(118.,98.,d)
        # Axial tucks from armlet and layered bell rims.
        for i,(a,b,c) in enumerate([(-14,-27,-3),(-8,-16,-1.2),(-1,3,-3.7),(4.7,13,1.8),(10,24,3.4),(15.8,33,4.8)]):
            t=(213.-z)/73.
            valley(t,u-a-(b-a)*t-c*np.sin(2.8*t),1.58,.72 if i%2 else .44,1 if i<3 else -1)
            t=(161.-z)/99.
            valley(t,u-1.47*a-(b-a)*t-1.4*c*np.cos(3.7*t),1.86,.55,-1)
            t=(112.-z)/169.
            valley(t,u-a*1.8-(b-a)*1.3*t-2.3*c*np.sin(t*5.3),2.45,.55,1)
        for h in (168.,124.,66.):
            valley((u+37.)/74,z-h+.26*u+4.13*np.sin(.146*u+.01*h),1.45,.56,1)
        weave=np.cos(u*12.1)*np.sin(z*14.9+.21*u)
    return np.clip(np.dstack([.5+(.276*tone+.011*weave)*lim,.5+(.39*H+.016*weave)*lim,.5+(.398*shine+.023*weave)*lim]),0,1)
def atlas(n,h,tag,r):
    pic=np.zeros((h,n,3),'uint8')
    u=((np.arange(n,dtype='f')+.5)/n*240.-120.)[None,:]
    for yy in range(0,h,48):
        z=(320.-(np.arange(yy,min(yy+48,h),dtype='f')+.5)/h*510.)[:,None]
        pic[yy:yy+48]=(255*make(u,z,r)+.5).astype('uint8')
    Image.fromarray(pic).save(out/tag,compress_level=6)
if __name__=='__main__':
    atlas(1536,3264,'612_Bias.png',False)
    atlas(768,1632,'612_Organdy.png',True)
