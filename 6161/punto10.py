import sys,json,csv,zipfile,numpy as np,Modelo3 as m
from pathlib import Path
k,mode,im,folder=sys.argv[1:5]
extra=int(sys.argv[5]) if len(sys.argv)>5 else 1
if extra<1:raise ValueError("sub debe ser positivo")
out=Path(folder);out.mkdir(exist_ok=True,parents=True)
r=next(a for a in csv.DictReader(open('plan.csv')) if a['RSN']==k and a['caso']==mode)
dt=float(r['dt']);factor=float(im)/float(r['Sa0_g'])
assert np.isfinite(factor) and factor>0
with zipfile.ZipFile('Registros.zip') as f:
 x,y=[np.loadtxt(f.open(next(n for n in f.namelist() if n.endswith(f'_RSN{k}/{c}.txt')))) for c in 'XY']
Z=np.stack(dict(XY0=(x,y),XY90=(y,-x),X=(x,y*0),Y=(x*0,y))[mode])
assert Z.shape==(2,int(r['N']))
sub=int(np.ceil(dt/.005))*extra;steps=(len(x)-1+round(1/dt))*sub
o=m.o
g=9.80665
mass,W=m.construir()
m.asignaciones(out)
o.constraints('Transformation');o.numberer('RCM');o.system('FullGeneral');o.test('NormDispIncr',1e-9,50);o.algorithm('Newton');o.integrator('LoadControl',.1);o.analysis('Static')
if o.analyze(10)!=0:raise RuntimeError('Fallo gravitacional')
o.loadConst('-time',0.);o.reactions()
R=sum(o.nodeReaction(m.nodo(0,i,j),3) for i in range(4) for j in range(4))
assert abs(R-sum(W))<1e-6
M=np.array([o.nodeMass(n) for n in range(1001,1007)])[:,[0,1,5]]
assert np.allclose(M[:,:2],np.array(mass)[:,None])
omega=np.sqrt(o.eigen('-fullGenLapack',18))
T=2*np.pi/omega
assert abs(T[0]-float(r['Tx']))<1e-6
P=[]
for i in range(1,19):
 v=np.array([o.nodeEigenvector(n,i) for n in range(1001,1007)])[:,[0,1,5]]
 P.append(100*(M*v).sum(0)**2/((M*v*v).sum()*M.sum(0)))
assert np.allclose(np.sum(P,0),100)
assert tuple(np.argmax(P,axis=0)[:2])==(0,1)
np.savetxt(out/'modos.csv',np.c_[T,P],delimiter=',',header='T_s,X_pct,Y_pct,Rz_pct',comments='')
a,b=omega[0],omega[1]
alpha=.1*a*b/(a+b);beta=.1/(a+b)
o.wipeAnalysis()
for j,z in enumerate(Z,1):
 o.timeSeries('Path',j+1,'-dt',dt,'-values',*z,0.,'-factor',factor)
 o.pattern('UniformExcitation',j+1,j,'-accel',j+1)
o.constraints('Transformation');o.numberer('RCM');o.system('FullGeneral');o.test('NormDispIncr',1e-9,35);o.algorithm('Newton');o.integrator('Newmark',.50,.25);o.analysis('Transient')
np.testing.assert_allclose(np.sqrt(o.eigen("-fullGenLapack",18)),omega)
o.modalDamping(0.05)
ends=list(csv.DictReader((out/'asignaciones.csv').open()))
pairs=[(int(u['Elemento']),int(u['Sección'])) for u in ends]
lp=np.array([float(u['Lp m']) for u in ends])
beam=np.array([u['Eje']!='Z' for u in ends])
import os
from seleccion import Maximos,existentes,elegir
mx=Maximos()
datos=existentes(out.parent)
full=False
raw=[]
nodes=sorted(o.getNodeTags())
def flush():
 if not raw:return
 path=out/('bloque_%06d.npz'%flush.i)
 temp=path.with_suffix('.tmp')
 with temp.open('wb') as f:
  np.savez_compressed(f,t=[a[0] for a in raw],u=np.array([a[1] for a in raw]),v=np.array([a[2] for a in raw]),nodos=nodes,pares=pairs,lp=lp)
 temp.replace(path)
 raw.clear()
 flush.i+=1
flush.i=0
peak=np.zeros(len(lp)); first=np.full(len(lp),np.nan)
limite=m.imk()[2]
def state():
 v=np.array([o.eleResponse(i,'section',j,'force')+o.eleResponse(i,'section',j,'deformation') for i,j in pairs])
 assert v.shape==(len(pairs),8)
 assert np.isfinite(v).all()
 u=np.array([o.nodeDisp(n) for n in nodes])
 assert np.isfinite(u).all()
 raw.append((o.getTime(),u,v))
 mx.agregar(u,v)
 th=lp*v[:,5]
 peak[:]=np.maximum(peak,abs(th))
 first[beam & np.isnan(first) & (abs(th)>=limite)]=o.getTime()
 pl=th-np.where(beam,v[:,1]/m.K,lp*v[:,1]/(m.E*m.Izc))
 return np.column_stack([v[:,:3],v[:,5:7],th,pl])
initial=state();prev=initial.copy();maxpl=np.zeros(len(initial));work=np.zeros(len(initial))
history=[];ids=[m.nodo(k,i,j) for k in range(1,7) for i in [0,3] for j in [0,3]]
def disps():return np.array([o.nodeDisp(n)[:2] for n in ids]).reshape(6,4,2)
def centro():return np.array([o.nodeDisp(n)[:2] for n in range(1001,1007)])
c0=centro()
picos=[]
d0=disps();iters=[]
fallos=[]
from adaptativo import avanzar
MAX_NIVEL=5
def registrar_fallo(t,h,nivel,codigo,actual,metodo,iteraciones):
 ruta=out/'intentos.csv'
 nuevo=not ruta.exists()
 with ruta.open('a',newline='') as f:
  w=csv.writer(f)
  if nuevo:w.writerow(['t_s','paso_s','nivel','codigo','tiempo_devuelto_s','metodo','iteraciones_reportadas'])
  w.writerow([t,h,nivel,codigo,actual,metodo,iteraciones])
 if codigo:
  fallos.append(dict(t=t,paso=h,nivel=nivel,codigo=codigo,tiempo_devuelto=actual,metodo=metodo))
  (out/'reintentos.json').write_text(json.dumps(fallos,indent=2))
class Limite(Exception): pass
corte=False
def guardar():
 global work,maxpl,prev
 iters.append(o.testIter())
 d=disps()-d0;d[1:]-=d[:-1].copy();d/=3
 c=centro()-c0;c[1:]-=c[:-1].copy();c/=3
 norma=np.linalg.norm(d,axis=2)
 i,j=np.unravel_index(norma.argmax(),norma.shape)
 picos.append([o.getTime(),i+1,ids[4*i+j],*d[i,j],norma.max(),abs(d).max(),np.linalg.norm(c,axis=1).max()])
 cur=state()
 work+=.5*(cur[:,1]+prev[:,1])*(cur[:,5]-prev[:,5])
 maxpl=np.maximum(maxpl,abs(cur[:,6]-initial[:,6]))
 history.append([o.getTime(),*abs(d).max(axis=1).flatten(),np.linalg.norm(d,axis=2).max(),max(maxpl),work.sum()])
 prev=cur
 if np.isfinite(first).any() or norma.max()>=.10:
  raise Limite()
try:
 for step in range(steps):
  avanzar(o,dt/sub,guardar,registrar_fallo,MAX_NIVEL)
  if step%500==0:print(step,history[-1],flush=True)
except Limite:
 corte=True
except Exception as exc:
 (out/'incompleto.json').write_text(json.dumps(dict(error=str(exc),tiempo=history[-1][0] if history else 0,limites_IPN=int(np.isfinite(first).sum()),max_giro_IPN=float(peak[beam].max()),deriva_max=max((p[5] for p in picos),default=0))))
 raise
finally:
 mx.escribir(out,nodes,pairs,lp)
h=np.array(history);assert np.isfinite(h).all() and (corte or abs(h[-1,0]-steps*dt/sub)<1e-7)
datos[float(im)]=float(h[:,13].max())
full=float(im) in elegir(datos).values()
if full:
 muestras=raw
 for ini in range(0,len(muestras),512):
  raw=muestras[ini:ini+512]
  flush()
 del muestras
raw.clear()
if full:np.savetxt(out/'historia.csv',h,delimiter=',',header='s,X1,Y1,X2,Y2,X3,Y3,X4,Y4,X5,Y5,X6,Y6,resultante_max,theta_inel_z_max_acum,trabajo_Mz_kJ',comments='')
with open(out/'extremos.csv','w') as f:
 w=csv.writer(f);w.writerow(['elemento','nodo','perfil','max_incremento_theta_inel_z_rad','trabajo_Mz_kJ'])
 for r,p,e in zip(m.rotulas(),maxpl,work):w.writerow([*r[:3],p,e])
if full:np.savetxt(out/'derivas.csv',picos,delimiter=',',header='s,piso,nodo_superior,X,Y,resultante,envolvente,centro',comments='')
def evento(u):
 t,i,n,a,b,v,env,cen=u
 return dict(t=t,piso=int(i),nodo=int(n),X=a,Y=b,resultante=v,dominante='X' if abs(a)>=abs(b) else 'Y')
res=dict(RSN=k,caso=mode,IM_g=float(im),factor=factor,Tx=T[0],Ty=T[1],masa_t=mass,R_kN=R,pasos=len(h),reintentos=len(fallos),max_iter=max(iters),dt=dt/sub,version=o.version(),pico=evento(max(picos,key=lambda u:u[5])),PGA_ms2=(abs(Z).max(1)*factor).tolist(),picos_XY=h[:,1:13].max(0).tolist())
for j,lim in enumerate([.012,.025,.045,.06,.08,.10],1):
 res[['DS1','DS2','DS3','D6','D8','D10'][j-1]]=next((evento(u) for u in picos if u[5]>=lim),None)
res['cortes_IPN']=int(np.isfinite(first).sum())
with open(out/'limites.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Elemento','Seccion','Giro_abs_max_rad','Primer_limite_s'])
 for n in np.where(beam)[0]:w.writerow([*pairs[n],peak[n],first[n] if np.isfinite(first[n]) else ''])
res['bloques']=flush.i
res.update(fin_s=h[-1,0],duracion_s=steps*dt/sub,parada_anticipada=corte,theta_u_rad=limite,max_IPN_rad=float(max(peak[beam])),extremos_limite=[pairs[i] for i in np.flatnonzero(np.isfinite(first))])
res['modo']='selectivo_v1'
if full:
 (out/'candidato.tmp').write_text(json.dumps(['historia.csv','derivas.csv']+['bloque_%06d.npz'%i for i in range(flush.i)]))
res['estado']='ambos' if res['D10'] and res['cortes_IPN'] else 'deriva10' if res['D10'] else 'limite_local' if res['cortes_IPN'] else 'completa'
o.wipe()
(out/'ok.tmp').write_text(json.dumps(res,indent=2));(out/'ok.tmp').replace(out/'ok.json')
