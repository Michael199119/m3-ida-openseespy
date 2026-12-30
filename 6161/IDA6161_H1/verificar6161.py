"""Comprobación independiente sobre desplazamientos guardados en el piloto."""
import numpy as np,csv,json
from pathlib import Path
from collections import Counter
plan=list(csv.DictReader(open('plan.csv')))
assert len({r['RSN'] for r in plan})==22
assert Counter(r['caso'] for r in plan)=={'XY0':22,'XY90':22,'X':22,'Y':22}
modal=json.load(open('modal3.json'))
for r in plan:
 assert np.isclose(float(r['Tx']),modal['Tx']) and np.isclose(float(r['Sa0_g'])*float(r['factor_010g']),.1)
for c in ('XY0','XY90'):
 d=Path('piloto/126')/c/'0.1000000000'
 r=json.loads((d/'ok.json').read_text())
 assert r['estado']=='completa' and r['pasos']>=4268 and not r['parada_anticipada']
 assert np.isclose(r['R_kN'],1148.6004*9.80665)
 a=list(csv.DictReader((d/'asignaciones.csv').open()))
 assert Counter((int(x['Piso']),x['Tipo']) for x in a)=={(k,s):n for k in range(1,7) for s,n in [('IPN400_6m',36),('HEB900_3m',32)]}
 peaks=[];times=[]
 for f in sorted(d.glob('bloque_*.npz')):
  with np.load(f) as z:
   nodes=z['nodos'].tolist()
   idx=[[nodes.index(100*k+10*i+j+1) for i in range(4) for j in range(4)] for k in range(7)]
   u=z['u'][:,idx,:2]
   if not peaks:ref=u[0].copy()
   rel=np.diff(u-ref,axis=1)/3
   peaks.extend(np.linalg.norm(rel,axis=3).max(axis=(1,2)))
   times.extend(z['t'])
   assert z['v'].shape[1:]==(408,8)
 assert len(peaks)==r['pasos']+1 and np.isclose(max(peaks),r['pico']['resultante'],rtol=1e-8,atol=1e-12)
 assert np.allclose(np.loadtxt(d/'historia.csv',delimiter=',',skiprows=1)[:,13],peaks[1:])
 print(c,'pasos',len(peaks)-1,'deriva %',max(peaks)*100,'piso',r['pico']['piso'],'reintentos',r['reintentos'])
