from pathlib import Path
import json,csv,sys,math
def revisar(root):
 for f in root.glob('*/XY*/[0-9]*/ok.json'):
  v=json.loads(f.read_text())
  if not v['cortes_IPN']:continue
  for ds in ('DS1','DS2','DS3','D10'):
   e=v[ds]
   estado='sin cruce antes del limite' if not e else ('coincide con limite local' if math.isclose(e['t'],v['fin_s'],abs_tol=1e-9) else 'cruce previo')
   yield [v['RSN'],v['caso'],v['IM_g'],ds,v['fin_s'],e['t'] if e else '',estado,v['cortes_IPN']]
if __name__=='__main__':
 root=Path(sys.argv[1] if len(sys.argv)>1 else 'resultados')
 rows=list(revisar(root))
 with (root/'control_limites.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['RSN','caso','IM_g','umbral','t_limite_s','t_cruce_s','revision','extremos_IPN']);w.writerows(rows)
 print('Intensidades con limite local:',len(rows)//4,'| Ver control_limites.csv')
