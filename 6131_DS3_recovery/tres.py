from pathlib import Path
import csv,json,hashlib,os,sys,time,subprocess,shutil,zipfile
from concurrent.futures import ThreadPoolExecutor,as_completed
os.chdir(Path(__file__).resolve().parent)
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',MPLBACKEND='Agg')
out=Path('Salida')
jobs={('1787','XY90'):1.80,('2114','XY0'):.50625,('2114','XY90'):.65625}
def point(key,x,n):
 k,c=key
 p=out/k/c/str(n)/f'{x:.10f}'
 f=p/'ok.json'
 if not f.exists() and not (p/'incompleto.json').exists():
  if shutil.disk_usage(out).free<4e9:raise RuntimeError('Espacio libre inferior a 4 GB')
  if p.exists():p.rename(p.with_name('prev_'+str(time.time_ns())))
  p.mkdir(parents=True)
  print(k,c,x,'g  sub',n,flush=True)
  with (p/'solver.log').open('w') as log:
   code=subprocess.call([sys.executable,'-B','punto10.py',k,c,str(x),str(p),str(n)],stdout=log,stderr=subprocess.STDOUT)
  if code and not (p/'incompleto.json').exists():raise RuntimeError('Ver '+str(p/'solver.log'))
 if not f.exists():return None
 r=json.loads(f.read_text())
 if (str(r['RSN']),r['caso'],r['IM_g'])!=(k,c,x) or abs(r['dt']-.005/n)>1e-10:raise ValueError('Identidad o dt incorrecto')
 y=r['pico']['resultante']
 if r['estado']=='completa' and not r['parada_anticipada'] and not r['cortes_IPN'] and abs(r['fin_s']-r['duracion_s'])<=1e-6 and 0<=y<.1 and 0<=r['max_IPN_rad']<.08:return y
 return None
def solve(key):
 for n in (2,4):
  lo=jobs[key];a=point(key,lo,n)
  if a is None or a>=.045:continue
  cap=None;hi=None
  for i in range(90):
   x=round((lo+cap)/2 if cap else min(5.,lo+.05),10)
   if x-lo<.00005:break
   b=point(key,x,n)
   if b is None:
    cap=x;hi=None
   elif b<.045:lo,a=x,b
   else:cap=hi=x;upper=b
   if hi and hi-lo<=.005*(hi+lo):
    return [*key,'DS3',lo,hi,lo+(hi-lo)*(.045-a)/(upper-a),'Recuperado',a,upper],n
 return [*key,'DS3','','','','Sin intervalo fiable','',''],0
def main():
 lock=open('tres.lock','a+b')
 if os.name=='nt':
  import msvcrt
  msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 sig=hashlib.sha256()
 for n in 'adaptativo.py Modelo3.py ida10.py motor.py geometria.csv parametros.csv masas.json nodal.json Registros.zip plan.csv punto10.py seleccion.py'.split():sig.update(Path(n).read_bytes())
 sig.update(b'0.11')
 if sig.hexdigest()!='b4fceb6801e9c26265e1cae22b4047c80baaebff7744d736077000ee1e9bf3ae':sys.exit('Modelo distinto')
 with open('Base129.csv',encoding='utf-8-sig') as f:head,*rows=csv.reader(f)
 ids={(r[0],r[1]):i for i,r in enumerate(rows) if not r[5] and r[2]=='DS3'}
 assert set(ids)==set(jobs) and len(rows)==132 and sum(bool(r[5]) for r in rows)==129
 print('6131 DS3 4.5%',list(ids),flush=True)
 if '--plan' in sys.argv:return
 out.mkdir(exist_ok=True)
 report=[head+['sub','estado_ejecucion']]
 with ThreadPoolExecutor(3) as pool:
  tasks={pool.submit(solve,k):k for k in jobs}
  for f in as_completed(tasks):
   key=tasks[f];i=ids[key]
   try:rows[i],n=f.result();msg=rows[i][6]
   except Exception as exc:n=0;msg=repr(exc)
   print(key,msg,flush=True);report.append(rows[i]+[n,msg])
   for name,data in [('Tres.csv',report),('Cruces_consolidados.csv',[head]+rows)]:
    with (out/name).open('w',newline='',encoding='utf-8-sig') as h:csv.writer(h).writerows(data)
 with zipfile.ZipFile('Enviar_6131.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in out.rglob('*'):
   if p.name in ('ok.json','incompleto.json','Tres.csv','Cruces_consolidados.csv','solver.log'):z.write(p)
 print(sum(bool(r[5]) for r in rows),'/132. Revisar Enviar_6131.zip')
if __name__=='__main__':main()
