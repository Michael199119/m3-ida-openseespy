from pathlib import Path
import time,shutil,sys,csv
base=Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent / 'support'))
from procesos import activos
jobs=[(r['RSN'],r['caso']) for r in csv.DictReader((base/'plan.csv').open()) if r['caso'] in ('XY0','XY90')]
assert len(set(jobs))==len(jobs)==44
t=time.monotonic()
start=None
while True:
    en_curso=activos(base)
    print('Simulaciones activas en esta carpeta:',len(en_curso),'/ 12')
    if en_curso:print(' | '.join(f'{tipo} {k} {c} {float(im):g}g' for tipo,k,c,im in en_curso))
    n=done=0
    err=[]
    for k,c in jobs:
        d=base/'resultados'/k/c
        n+=sum(1 for f in d.glob('[0-9]*/ok.json'))
        try:s=(d/'estado.txt').read_text()
        except OSError:continue
        done+=s.startswith('barrido terminado')
        if s.startswith('incompleto'):err.append(k+' '+c)
    if start is None:start=n
    elapsed=time.monotonic()-t
    rate=f'{3600*(n-start)/elapsed:.1f} puntos/h' if elapsed>=30 else 'calculando ritmo'
    print(time.strftime('%H:%M:%S'),f'| Puntos {n} | Barridos terminados {done}/44 | Incompletos {len(err)} | {rate} | Libre {shutil.disk_usage(base).free/1e9:.1f} GB',flush=True)
    if err:print('Revisar solver.log:',', '.join(err))
    if '--una' in sys.argv or done==44:break
    time.sleep(30)
