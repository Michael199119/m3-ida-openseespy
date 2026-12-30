import argparse,os,sys,math,csv,io,zipfile,json,hashlib,subprocess,time,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
if not __debug__:sys.exit('Usar Python sin -O')
ap=argparse.ArgumentParser()
ap.add_argument('--procesos',type=int,default=max(1,min(10,(os.cpu_count() or 2)-2)))
ap.add_argument('--salida',default='refinados')
ap.add_argument('--estado',action='store_true')
ap.add_argument('--piloto',action='store_true')
args=ap.parse_args()
root=Path(args.salida).resolve();root.mkdir(exist_ok=True,parents=True)
if not args.estado:
 lock=open(root/'ejecucion.lock','a+b');lock.seek(0)
 if os.name=='nt':
  import msvcrt
  msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 else:
  import fcntl
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
sig=hashlib.sha256()
for f in 'base.zip plan.csv parametros.csv geometria.csv masas.json nodal.json Modelo3.py motor.py Registros.zip punto10.py adaptativo.py'.split():
 sig.update(Path(f).read_bytes().replace(b'\r\n',b'\n') if not f.endswith('.zip') else Path(f).read_bytes())
stamp=root/'huella.txt'
if stamp.exists() and stamp.read_text()!=sig.hexdigest():sys.exit('Cambios en entradas. Use otra salida.')
if not stamp.exists():stamp.write_text(sig.hexdigest())
plan={(r['RSN'],r['caso']):r for r in csv.DictReader(open('plan.csv'))}
base={};data={};meta={};targets=[.012,.025,.045];mutex=threading.Lock()
def read(n):return csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig')))
with zipfile.ZipFile('base.zip') as z:
 for r in read('resumen.csv'):
  k,c=r['RSN'],r['caso'];key=k,c;meta[key]=r;P=plan[key]
  rows=list(read(f'{k}/{c}/curva.csv'));u={float(a['IM_g']):float(a['resultante']) for a in rows}
  assert len(u)==len(rows)==int(r['puntos']) and max(u)==float(r['max_g'])
  for a in rows:
   x=float(a['IM_g']);assert math.isclose(float(a['factor']),x/float(P['Sa0_g']),rel_tol=1e-8) and math.isclose(u[x],math.hypot(float(a['X']),float(a['Y'])),abs_tol=1e-9)
  base[key]=u;data[key]=u.copy()
assert len(base)==44 and sum(map(len,base.values()))==1595
def interval(u,t):
 l=0
 for h in sorted(u):
  if u[h]>=t:
   assert l>0
   return l,h,200*(h-l)/(h+l),l+(h-l)*(t-u[l])/(u[h]-u[l])
  l=h
 raise ValueError('Falta cruce')
def validate(a,key,x):
 r=meta[key];v=a['pico'];assert (a['RSN'],a['caso'])==key and a['IM_g']==x and a['version']=='3.8.0'
 for n in ['Tx','Ty','R_kN']:assert math.isclose(a[n],float(r[n]),rel_tol=1e-6)
 assert math.isclose(a['factor'],x/float(plan[key]['Sa0_g']),rel_tol=1e-8)
 assert math.isclose(v['resultante'],math.hypot(v['X'],v['Y']),abs_tol=1e-9)
 return v['resultante']
def folder(key):return root/key[0]/key[1]
for key in data:
 for q in folder(key).glob('[0-9]*/ok.json'):
  x=float(q.parent.name);assert x not in base[key]
  data[key][x]=validate(json.loads(q.read_text()),key,x)
def table(name,rows):
 file=root/name;tmp=file.with_suffix('.tmp')
 with tmp.open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
 tmp.replace(file)
def report():
 rows=[['RSN','caso','DS','inf_g','sup_g','ancho_pct','IM_interpolada_g','control','siguiente_g','fallo_original_g']]
 points=[['RSN','caso','Sa_g','deriva_pct','origen']]
 pending=0;mn=mx=0
 for key,u in data.items():
  for x in sorted(u):points.append([*key,x,u[x]*100,'original' if x in base[key] else 'nuevo'])
  for i,t in enumerate(targets,1):
   l,h,w,v=interval(u,t);bad=w>1+1e-9;pending+=bad
   if bad:
    mn+=math.ceil(math.log2((h-l)/(.01*h)));mx+=math.ceil(math.log2((h-l)/(.01*l)))
   rows.append([*key,'DS'+str(i),l,h,w,v,'refinar' if bad else 'cumple',round((l+h)/2,10) if bad else '',meta[key]['revisar_g']])
 table('cruces.csv',rows);table('curvas.csv',points)
 print(f'{132-pending}/132 cruces al 1%. Nuevos: {len(points)-1596}. Pendientes: {pending}. Bisecciones previstas: {mn}-{mx}',flush=True)
 return pending
def run(key,x,p):
 if p.exists():p.rename(p.with_name('intento_'+p.name+'_'+str(time.time_ns())))
 p.mkdir(parents=True)
 with (p/'solver.log').open('w') as f:
  rc=subprocess.call([sys.executable,'-B','punto10.py',*key,str(x),str(p), '1'],stdout=f,stderr=subprocess.STDOUT)
 if rc:raise RuntimeError(str(p/'solver.log'))
 return validate(json.loads((p/'ok.json').read_text()),key,x)
def worker(key):
 for i in [2,1,0]:
  if args.piloto and i!=2:continue
  while True:
   l,h,w,v=interval(data[key],targets[i])
   if w<=1+1e-9:break
   x=round((l+h)/2,10);assert l<x<h and x not in data[key]
   try:y=run(key,x,folder(key)/f'{x:.10f}')
   except Exception as e:
    print('REVISAR',key,x,e,flush=True);break
   with mutex:
    data[key][x]=y;print(*key,x,100*y,flush=True);report()
pending=report()
if args.estado or not pending:sys.exit()
key=('126','XY0');test=root/'control'
v=validate(json.loads((test/'ok.json').read_text()),key,.1) if (test/'ok.json').exists() else run(key,.1,test)
assert math.isclose(v,base[key][.1],rel_tol=.0001),'No coincide el punto de control'
jobs=[k for k in data if any(interval(data[k],t)[2]>1+1e-9 for t in targets)]
jobs.sort(key=lambda k: (k!=('126','XY0'),k!=('495','XY90'),float(plan[k]['N'])*math.ceil(float(plan[k]['dt'])/.005)))
with ThreadPoolExecutor(args.procesos) as pool:list(pool.map(worker,[key] if args.piloto else jobs))
if report() and not args.piloto:sys.exit('Quedan cruces pendientes. Consulte solver.log')
