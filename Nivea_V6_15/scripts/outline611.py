"""Projected eyelid profiles in mm. x in this chart is measured outwards from the bridge."""
import numpy as np
C=-13.43
Z=360.6
A=9.25
B=35.1
I=21.8
def smooth(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def curve(x,pairs):
    # Monotone Hermite, with explicit tangent breaks at turning points.
    x=np.asarray(x);t,y=np.array(pairs).T;dx=np.diff(t);s=np.diff(y)/dx
    m=np.r_[s[0],(s[1:]+s[:-1])/2,s[-1]]
    m[1:-1]=np.where(s[:-1]*s[1:]<=0,0,np.sign(s[1:])*np.minimum(np.abs(m[1:-1]),2.75*np.minimum(abs(s[1:]),abs(s[:-1]))))
    j=np.clip(np.searchsorted(t,x)-1,0,len(y)-2);u=np.clip((x-t[j])/dx[j],0,1)
    return y[j]+(y[j+1]-y[j])*(3-2*u)*u*u+dx[j]*u*(1-u)*(m[j]*(1-u)-m[j+1]*u)
def top(x):
    return curve(x,[(5,-1.38),(8.4,.43),(A,1.035),(11.1,2.54),(14.6,4.16),(18.3,4.99),(22.65,5.28),(26,5.14),(30.2,4.37),(33.5,3.45),(B,2.78),(37.3,1.97),(42,.25)])
def bot(x):
    return curve(x,[(5,3.8),(A,.995),(10.34,-.16),(12.31,-3.23),(15.3,-5.5),(18.6,-6.6),(23.8,-7.02),(27.6,-6.6),(29.1,-5.82),(31.2,-3.97),(33.6,-.35),(B,2.74),(42,3.25)])
def shut(x):
    return curve(x,[(5,1.13),(A,.21),(13,-1.26),(19,-2.75),(23,-3.09),(28,-2.45),(32,-1.28),(B,-.23),(38,.86),(42,2.3)])
def frame(x,w):
    f=shut(x)
    return (1-w)*bot(x)+w*(f-.004), (1-w)*top(x)+w*(f+.004)
def height(x):
    return curve(x,[(7.79,.02),(9.1,.83),(11.4,1.77),(14.3,2.19),(17.3,2.54),(23.3,2.85),(27.1,2.92),(31.3,2.84),(34.4,2.23),(36.8,1.04),(38.75,.03)])
