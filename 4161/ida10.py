from seleccion import publicar
import os,sys,csv,json,subprocess,hashlib,math,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']='1'
p=argparse.ArgumentParser()
p.add_argument('--rsn',nargs='+',default=['todos'])
p.add_argument('--casos',nargs='+',default=['XY0','XY90'],choices=['XY0','XY90','X','Y'])
p.add_argument('--paso',type=float,default=.1)
p.add_argument('--hasta',type=float,default=5.0)
p.add_argument('--procesos',type=int,default=16)
p.add_argument('--salida',default='resultados')
p.add_argument('--sub',type=int,default=1)
a=p.parse_args()
if a.sub<1:p.error('sub debe ser positivo')
if not 0<a.paso<=a.hasta or not math.isfinite(a.hasta) or a.procesos<1:p.error('Revise los límites')
rsns=list(dict.fromkeys(r['RSN'] for r in csv.DictReader(open('plan.csv'))))
if a.rsn==['todos']:a.rsn=sorted(rsns,key=lambda k:k!='126')
if not set(a.rsn)<=set(rsns):p.error('RSN desconocido')
root=Path(a.salida);root.mkdir(exist_ok=True,parents=True)
sig=hashlib.sha256()
for f in ['adaptativo.py','Modelo3.py','ida10.py','motor.py','geometria.csv','parametros.csv','masas.json','nodal.json','Registros.zip','plan.csv']:sig.update(Path(f).read_bytes())
sig.update(Path('punto10.py').read_bytes())
sig.update(Path('seleccion.py').read_bytes())
sig.update(str(a.paso).encode())
sig.update(str(a.sub).encode())
stamp=root/'huella.txt'
if stamp.exists() and stamp.read_text()!=sig.hexdigest():sys.exit('Cambiaron las entradas. Use otra carpeta --salida')
stamp.write_text(sig.hexdigest())
def csvout(file,rows):
 if not rows:return
 tmp=file.with_suffix('.tmp')
 with tmp.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 tmp.replace(file)
def curva(par):
 k,c=par;d=root/k/c;d.mkdir(exist_ok=True,parents=True);cache={};cruces=[]
 def punto(im):
  im=round(im,10)
  if im==0:return 0
  if im not in cache:
   u=d/f'{im:.10f}';u.mkdir(exist_ok=True);ok=u/'ok.json'
   if not ok.exists() and any(u.iterdir()):
    import time
    u.rename(d/('intento_'+u.name+'_'+str(time.time_ns())))
    u.mkdir()
   if not ok.exists():
    import shutil
    if shutil.disk_usage(root).free<500_000_000+a.procesos*200_000_000:raise RuntimeError("Espacio insuficiente")
    with (u/'solver.log').open('w') as log:
     ret=subprocess.run([sys.executable,'punto10.py',k,c,str(im),str(u),str(a.sub)],stdout=log,stderr=subprocess.STDOUT)
    if ret.returncode or not ok.exists():raise RuntimeError(str(u))
   r=json.loads(ok.read_text());assert r['caso']==c and r['RSN']==k and r['IM_g']==im
   publicar(d) if r.get('modo')=='selectivo_v1' and (u/'candidato.tmp').exists() else None
   cache[im]=r
   csvout(d/'curva.csv',[dict(IM_g=x,factor=y['factor'],**y['pico'],reintentos=y['reintentos'],cortes_IPN=y.get('cortes_IPN'),estado=y['estado'],fin_s=y['fin_s'],parada=y['parada_anticipada'],max_IPN_rad=y['max_IPN_rad']) for x,y in sorted(cache.items())])
   print(k,c,im,round(100*r['pico']['resultante'],5),'%',flush=True)
  return cache[im]['pico']['resultante']
 def actualizar():
  cruces=[]
  for j,lim in enumerate([.012,.025,.045],1):
   ds=['DS1','DS2','DS3','D6','D8','D10'][j-1];lo=0;hi=None
   for x in sorted(cache):
    if punto(x)>=lim:hi=x;break
    if cache[x]["cortes_IPN"]:break
    lo=x
   if hi is not None:
    while hi-lo>.01*(hi+lo)/2:
     mid=round((hi+lo)/2,10)
     if mid in (hi,lo):raise RuntimeError('Precisión insuficiente')
     if punto(mid)>=lim:hi=mid
     elif cache[mid]["cortes_IPN"]:
      hi=None;break
     else:lo=mid
   if hi is not None:
    estim=lo+(hi-lo)*(lim-punto(lo))/(punto(hi)-punto(lo))
    ev=cache[hi][ds]
   else:estim=None;ev={}
   cruces.append(dict(RSN=k,caso=c,DS=ds,IM_inf_g=lo,IM_sup_g=hi,IM_interp_g=estim,estado='interpolado' if hi else ('censurado por limite local' if any(v['cortes_IPN'] for v in cache.values()) else 'sin cruce observado'),piso_sup=ev.get('piso'),direccion_sup=ev.get('dominante'),nodo_sup=ev.get('nodo'),tiempo_sup=ev.get('t')))
   csvout(d/'cruces.csv',cruces)
  return cruces
 try:
  for i in range(1,math.ceil(a.hasta/a.paso)+1):
   x=round(min(a.hasta,i*a.paso),10)
   punto(x)
   cruces=actualizar()
   if any(y['cortes_IPN'] or y['pico']['resultante']>=.10 for y in cache.values()):break
  publicar(d)
  (d/'estado.txt').write_text('barrido terminado hasta '+str(x)+' g')
  return cruces
 except Exception as ex:
  (d/'estado.txt').write_text('incompleto '+repr(ex))
  print('INCOMPLETO',k,c,repr(ex),flush=True)
  return cruces
jobs=[(k,c) for k in dict.fromkeys(a.rsn) for c in dict.fromkeys(a.casos)]
with ThreadPoolExecutor(a.procesos) as pool:out=list(pool.map(curva,jobs))
csvout(root/'ultimo_lote.csv',[r for block in out for r in block])
if not all(out) or any((root/k/c/'estado.txt').read_text().startswith('incompleto') for k,c in jobs):sys.exit('Lote incompleto. Consultar solver.log. No clasificar como colapso.')
