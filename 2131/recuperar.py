import csv,sys,os,zipfile,hashlib,subprocess,json,time,shutil,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
base=Path(__file__).resolve().parent
os.chdir(base)
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',MPLBACKEND='Agg')
sig=hashlib.sha256()
for f in 'base.zip plan.csv parametros.csv geometria.csv masas.json nodal.json Modelo3.py motor.py Registros.zip punto10.py adaptativo.py'.split():
 x=Path(f).read_bytes();sig.update(x if f.endswith('.zip') else x.replace(b'\r\n',b'\n'))
if sig.hexdigest()!='43bce95d737776dbe733a1053c55b1d59fdf8782c322617aa7f39bfb7f2c7822':sys.exit('Huella de 2131 incorrecta')
src=Path('punto10.py').read_text();assert src.count('full=False')==1
Path('con_historia.py').write_text(src.replace('full=False','full=True'),encoding='utf8')
jobs=list(csv.DictReader(open('plan91.csv')))
assert len(jobs)==91
if '--plan' in sys.argv:print('Huella OK, 91 puntos');sys.exit()
project=next((d for d in base.parents if (d/'Avance2131').exists()),base.parent)
out=base/'Detalle';out.mkdir(exist_ok=True)
def collect(p,j):
 u=json.loads((p/'ok.json').read_text());peak=u['pico']
 assert (str(u['RSN']),u['caso'],u['IM_g'])==(j['RSN'],j['Caso'],float(j['Sa_g']))
 assert u['estado']=='completa' and not u['cortes_IPN'] and abs(u['dt']-float(j['dt']))<1e-10
 assert abs(peak['resultante']-float(j['Pico']))<1e-7 and abs(peak['t']-float(j['t']))<1e-5
 assert peak['piso']==int(j['Piso']) and peak['nodo']==int(j['Nodo'])
 blocks=sorted(p.glob('bloque_*.npz'))
 assert blocks and len(blocks)==u['bloques']
 for enc in ('utf-8-sig','cp1252'):
  try:
   aa=list(csv.DictReader(io.StringIO((p/'asignaciones.csv').read_text(encoding=enc))));break
  except UnicodeDecodeError:pass
 pairs=[(int(r['Elemento']),int(r['Sección'])) for r in aa]
 lp=np.array([float(r['Lp m']) for r in aa]);count=0;last=-1;ev={};mx=np.zeros((len(aa),8))
 for f in blocks:
  with np.load(f,allow_pickle=False) as data:
   t=data['t'];v=data['v']
   assert np.array_equal(data['pares'],pairs) and np.isfinite(v).all() and t[0]>last and np.all(np.diff(t)>0)
   count+=len(t);last=t[-1];mx=np.maximum(mx,np.abs(v).max(0))
   for label,a in [('Pico',peak),('Cruce',u[j['DS']])]:
    i=int(np.argmin(abs(t-a['t'])))
    if abs(t[i]-a['t'])<1e-7:ev[label]=v[i].copy()
 assert count==u['pasos']+1 and len(ev)==2
 rows=[]
 for i,r in enumerate(aa):
  for kind,val in ev.items():
   rows.append([*list(j.values())[:5],*pairs[i],r['Piso'],r['Eje'],r['Tipo'],kind,*val[i,:3],lp[i]*val[i,5],lp[i]*val[i,6],lp[i]*mx[i,5],lp[i]*mx[i,6]])
 return rows
def task(j):
 key=[j[x] for x in ('Marco','RSN','Caso','DS')]
 p=out.joinpath(*key)
 for q in (project/j['Archivo'],p):
  if (q/'ok.json').exists():
   try:return [*key,'OK local' if q!=p else 'OK repetido'],collect(q,j)
   except Exception:pass
 if '--leer' in sys.argv:return [*key,'Sin historia local'],[]
 try:
  if shutil.disk_usage(out).free<5*10**9:raise ValueError('Menos de 5 GB libres')
  if p.exists():p.rename(p.with_name('prev_'+str(time.time_ns())))
  p.mkdir(parents=True)
  m=key[0]=='2131';cwd=base if m else base.parent/'6131'/'DS2_history_support'
  print('Punto',*key,flush=True)
  with (p/'solver.log').open('w') as log:
   subprocess.run([sys.executable,'-B','con_historia.py' if m else 'punto10.py',key[1],key[2],j['Sa_g'],str(p),'1'],cwd=cwd,check=True,stdout=log,stderr=subprocess.STDOUT)
  return [*key,'OK repetido'],collect(p,j)
 except Exception as exc:return [*key,'Revisar '+repr(exc)], []
with ThreadPoolExecutor(3) as pool:results=list(pool.map(task,jobs))
with zipfile.ZipFile('Enviar_91.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name,header,rows in [('Control','Marco RSN Caso DS Estado',[s for s,v in results]),('Secciones','Marco RSN Caso DS Sa_sup Elemento Seccion Piso Eje Perfil Instante P_kN Mz_kNm My_kNm GiroZ_rad GiroY_rad MaxZ_rad MaxY_rad',[r for _,v in results for r in v])]:
  buf=io.StringIO();w=csv.writer(buf);w.writerow(header.split());w.writerows(rows);z.writestr(name+'.csv',buf.getvalue())
print('Verificados',sum(bool(v) for s,v in results),'/91. Enviar_91.zip')
