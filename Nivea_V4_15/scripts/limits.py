"""Frozen 4.11 edge curves and lash footprints in mm. These map only surface pigment."""
import numpy as np
def sm(x,l,r):
    a=np.clip((x-l)/(r-l),0.,1.)
    return a*a*(3-2*a)
def blend(a,b,t):
    t=t[...,None]
    return a*(1-t)+b*t
def G(x,w):
    return np.exp(-np.square(x/w))
def rgb(r,g,b):
    return np.array([r,g,b],dtype='f')/255.
def smooth_curve(x,k,v):
    # non-overshooting Hermite interpolation
    k=np.asarray(k,'f');v=np.asarray(v,'f')
    i=np.clip(np.searchsorted(k,x)-1,0,len(k)-2)
    sl=np.diff(v)/np.diff(k)
    m=np.r_[sl[0],np.where(sl[1:]*sl[:-1]>0,2*sl[1:]*sl[:-1]/np.where(abs(sl[1:]+sl[:-1])<1e-8,1.,sl[1:]+sl[:-1]),0.),sl[-1]]
    d=k[i+1]-k[i]
    t=np.clip((x-k[i])/d,0,1)
    return (v[i]+(v[i+1]-v[i])*t*t*(3-2*t)+d*t*(1-t)*((1-t)*m[i]-t*m[i+1])).astype('f')
def outline(a,left):
    u=np.where(left,smooth_curve(a,[10.6,12.9,15.8,20.7,24.5,29.,33.,35.6,40],[365.3,365.9,366.9,368.3,368.8,367.9,365.8,363.8,363.9]),
         smooth_curve(a,[10.6,13.,15.8,18.6,22.,26.,30.5,33.,35.6,40],[364.5,364.8,365.1,365.65,366.1,366.1,365.7,365.2,363.9,364.7]))
    l=np.where(left,smooth_curve(a,[10.6,12.7,15.,18.8,23.,27.,29.7,32.,34.5,35.6],[360.7,358.1,357.1,356.4,355.9,356.2,357.1,358.6,361.4,363.8]),
          smooth_curve(a,[10.6,12.7,15.,18.8,23.,27.,29.7,32.,34.5,35.6],[360.3,358.2,356.5,355.1,353.95,353.7,354.6,356.8,360.2,363.9]))
    c=smooth_curve(a,[10.6,13.,17.,22.8,27.,32.,35.6,40],[362.6,361.3,359.61,358.69,358.9,360.55,363.15,364.27])
    c=c+np.where(left,.26,-.26)*sm(a,11,18)*sm(a,35.,31.)
    l=np.minimum(c,l);u=np.maximum(c,u)
    aa=[10.6,13,15,17,19,21,23,25,27,29,31,33,35,37,39]
    depth=np.where(left,smooth_curve(a,aa,[.04,.64,1.79,2.54,3.02,3.50,3.63,3.72,3.98,4.11,4.10,3.83,2.95,1.1,.06]),
        smooth_curve(a,aa,[.03,.12,.76,1.54,2.12,2.48,2.78,3.06,3.23,3.24,3.35,3.15,2.76,1.89,.18]))
    return u,l,depth
def tufts(a,q,left):
    # Exactly the V4.11 taper paths and terminal lengths on each side.
    tips=np.zeros_like(q)
    streak=np.zeros_like(q)
    for j,(base,span,rise,radius) in enumerate([(22.4,1.52,.41,.18),(24.75,1.63,.63,.21),(26.48,2.08,.78,.31),(28.7,2.41,1.01,.36),(30.47,2.7,1.33,.46),(32.24,3.25,.86,.47),(33.81,3.1,.28,.37)]):
        u0=base+np.where(left,.1,-.42)
        t=(a-u0)/span
        clamped=np.clip(t,0,1)
        roots=np.where(left,[3.65,3.74,3.98,4.1,4.08,3.85,3.48][j],[2.73,3.01,3.21,3.24,3.36,3.21,2.96][j])
        path=q-(roots-1.16+.08*np.cos(j*1.73))-(rise+1.06)*clamped**1.4
        w=radius*(1.-clamped**1.4)+.20*(1.-clamped)**2
        alpha=sm(t,.0,.39)*sm(t,1.,.89)*sm(abs(path),w+.068,w-.067)
        tips=np.maximum(tips,alpha)
        streak=np.maximum(streak,alpha*sm(abs(path-.04),.42*w+.02,.04*w))
    return tips,streak
