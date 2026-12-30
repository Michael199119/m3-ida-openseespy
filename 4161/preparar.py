import numpy as np,zipfile,csv,json
from scipy.signal import lfilter
from scipy.linalg import expm
from pathlib import Path
from scipy.spatial import ConvexHull
def calc(T,n):
 om=2*np.pi/T
 B=expm(np.array([[0,1,0,0],[-om**2,-.1*om,-1,0],[0,0,0,1],[0,0,0,0]])*dt)
 A=B[:2,:2];v=B[:2,3]/dt;u=B[:2,2]-v
 num=[v[0],u[0]+A[0]@v-A.trace()*v[0],A[0]@u-A.trace()*u[0]]
 Z=np.pad(z,((0,0),(0,int(4*T/dt))))
 U=lfilter(num,[1,-A.trace(),np.linalg.det(A)],Z)*om**2
 U=U[:,ConvexHull(U.T).vertices]
 a=np.arange(n)*np.pi/n
 return np.median(abs(np.c_[np.cos(a),np.sin(a)]@U).max(axis=1))
T=json.load(open('modal3.json'))['Tx']
with zipfile.ZipFile('Registros.zip') as f,open('plan.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow(['RSN','dt','N','Tx','Sa0_g','caso','X','Y','factor_010g'])
 for i,(k,dt,pga) in enumerate(json.load(open('D1.json')),1):
  z=np.stack([np.loadtxt(f.open(f'Registros/{i:02d}_RSN{k}/{c}.txt')) for c in 'XY'])/9.80665
  assert np.isfinite(z).all() and round(abs(z).max(),3)==pga
  sa=calc(T,180);z=np.stack([z[1],-z[0]])
  assert np.isclose(sa,calc(T,180))
  for mode,x,y in [('XY0','X','Y'),('XY90','Y','-X'),('X','X','0'),('Y','0','Y')]:
   w.writerow([k,dt,z.shape[1],T,sa,mode,x,y,.1/sa])
