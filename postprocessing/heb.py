import numpy as np,pandas as pd
def fibers(g):
 H,B,W,T,R=np.array([g[x] for x in ['d','b','tw','tf','r']])/1000
 a0=H/2-T;pts=[]
 for y,b,a,n,m in [(-H/2,B,T,6,12),(a0,B,T,6,12),(-a0,W,2*a0,32,4)]:
  for i in range(n):
   for j in range(m):pts.append((y+a*(i+.5)/n,b*((j+.5)/m-.5),a*b/(n*m)))
 u,v=np.polynomial.legendre.leggauss(16)
 for ang,wt in zip((u+1)*np.pi/4,v*np.pi/4):
  width=R*(1-np.sin(ang))
  for a in (-1,1):
   for b in (-1,1):pts.append((a*(a0-R*(1-np.cos(ang))),b*(W+width)/2,wt*R*np.sin(ang)*width))
 y,z,A=np.array(pts).T
 return y,z,A*248211.28
def evaluate(g,P,my,mz,step=.5):
 y,z,F=fibers(g);pc=F.sum();cy=abs(z)@F;cz=abs(y)@F
 p=np.abs(P)/pc;dy=np.abs(my)/cy;dz=np.abs(mz)/cz
 if p.max()>=1:raise ValueError('Fuera del dominio axial')
 ratio=np.zeros(len(p))
 for ang in np.deg2rad(np.arange(0,90+.1*step,step)):
  u,v=np.cos(ang),np.sin(ang);arm=z*u/cy+y*v/cz
  order=np.argsort(arm);xp=np.r_[0,F[order].cumsum()];yp=np.r_[0,(arm*F)[order].cumsum()]
  cap=-2*np.interp((1-p)*pc*.5,xp,yp)
  ratio=np.maximum(ratio,(dy*u+dz*v)/cap)
 return pc,cy,cz,p,dy,dz,ratio
