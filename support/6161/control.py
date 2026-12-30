import numpy as np,json,csv,sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import Modelo3 as m
o=m.o
b=Path('Comprobaciones');b.mkdir(exist_ok=True)
def check(ok,why):
 if not ok:sys.exit('Revisar '+why)
fuente={int(n):(float(x),float(y)) for n,x,y in list(csv.reader(Path(__file__).with_name('masas_fuente.csv').open()))[1:]}
masas,pesos=m.construir()
m.asignaciones(b)
raw=json.load(open('nodal.json'))
with (b/'masas_nodos.csv').open('w',newline='') as f,(b/'pisos.csv').open('w',newline='') as h:
 c=csv.writer(f);c.writerow(['piso','id_excel','nodo_modelo','x_m','y_m','masa_t','Fz_kN'])
 w=csv.writer(h);w.writerow(['piso','masa_t','J_t_m2','x_cm_m','y_cm_m','D_kN'])
 for k in range(1,7):
  a=[]
  for i in range(4):
   for j in range(4):
    n=100*k+4*i+j+1;tag=m.nodo(k,i,j)
    x,y,z=o.nodeCoord(tag);v=raw[str(n)]
    check(np.allclose(fuente[n],v,rtol=0,atol=1e-12),'masa '+str(n))
    c.writerow([k,n,tag,x,y,v,-9.80665*v])
    a.append([v,v*((x-9.0)**2+(y-9.0)**2),x*v,y*v])
  t,J,X,Y=np.sum(a,axis=0)
  check(np.allclose([X/t,Y/t],[9.0,9.0]) and np.allclose(o.nodeMass(1000+k),[t,t,0,0,0,J]),'diafragma')
  w.writerow([k,t,J,X/t,Y/t,pesos[k-1]])
check(len(fuente)==96 and abs(sum(masas)-1148.6004)<1e-8,'masa total')
o.constraints('Transformation');o.numberer('RCM');o.system('UmfPack');o.test('NormDispIncr',1e-9,50);o.algorithm('Newton');o.integrator('LoadControl',.1);o.analysis('Static')
check(o.analyze(10)==0,'gravedad')
o.loadConst('-time',0.);o.reactions()
R=sum(o.nodeReaction(m.nodo(0,i,j),3) for i in range(4) for j in range(4))
check(abs(R-sum(pesos))<1e-6,'reaccion')
T=2*np.pi/np.sqrt(o.eigen('-fullGenLapack',18))
M=np.array([o.nodeMass(n) for n in range(1001,1007)])[:,[0,1,5]]
P=[]
for i in range(1,19):
 v=np.array([o.nodeEigenvector(n,i) for n in range(1001,1007)])[:,[0,1,5]]
 P.append(100*(M*v).sum(0)**2/((M*v*v).sum()*M.sum(0)))
check(np.allclose(np.sum(P,0),100) and tuple(np.argmax(P,axis=0)[:2])==(0,1),'modos')
np.savetxt(b/'modos.csv',np.c_[T,P],delimiter=',',header='T_s,X_pct,Y_pct,Rz_pct',comments='')
plan=[r for r in csv.DictReader(open('plan.csv')) if r['caso'] in ('XY0','XY90')]
check(len(plan)==len({(r['RSN'],r['caso']) for r in plan})==44 and all(abs(float(r['Tx'])-T[0])<1e-6 and abs(float(r['Sa0_g'])*float(r['factor_010g'])-.1)<1e-9 for r in plan),'escalamiento')
print('6161 | Masa %.4f t | R %.4f kN | Tx %.6f s | Ty %.6f s | 408 extremos'%(sum(masas),R,T[0],T[1]))
