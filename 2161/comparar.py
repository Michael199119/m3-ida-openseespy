from pathlib import Path
import json, math
for c in ('XY0','XY90'):
 r=json.loads(Path('piloto/126',c,'0.1000000000/ok.json').read_text())
 ref=json.loads(Path('referencia',c+'.json').read_text())
 assert r['estado']=='completa' and not r['parada_anticipada']
 for k in ['Tx','Ty','factor','R_kN']:
  assert math.isclose(r[k],ref[k],rel_tol=1e-6),k
 assert math.isclose(r['pico']['resultante'],ref['pico']['resultante'],rel_tol=.001),c
 print(c,100*r['pico']['resultante'],'% OK')
