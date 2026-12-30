"""Ejecutar en la carpeta del arquetipo. Solo lee puntos guardados."""
from pathlib import Path
import csv,json,math,os
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
base=Path(__file__).resolve().parent
casos=['XY0','XY90']
colors=['#006d78','#9345a4']
with (base/'plan.csv').open(encoding='utf-8-sig') as f:
 jobs=list(dict.fromkeys((r['RSN'],r['caso']) for r in csv.DictReader(f) if r['caso'] in casos))
assert len(jobs)==44
curves={};status={};errors=[]
for k,c in jobs:
 d=base/'resultados'/k/c
 pts=[]
 for file in d.glob('*/ok.json'):
  try:
   im=float(file.parent.name)
  except ValueError:continue
  try:
   r=json.loads(file.read_text(encoding='utf-8-sig'))
   dr=100*float(r['pico']['resultante'])
   if str(r['RSN'])!=k or r['caso']!=c or not math.isclose(float(r['IM_g']),im,abs_tol=1e-9) or not math.isfinite(dr):raise ValueError('Identidad o deriva')
   pts.append((im,dr,int(r['cortes_IPN']),r['estado']))
  except Exception as err:errors.append(str(file)+' '+str(err))
 curves[k,c]=sorted(pts)
 try:s=(d/'estado.txt').read_text(encoding='utf-8',errors='replace')
 except OSError:s=''
 status[k,c]='terminada' if s.startswith('barrido terminado') and pts else 'incompleta' if 'incompleto' in s else 'en curso' if pts else 'pendiente'
if not any(curves.values()):raise SystemExit('Sin puntos de lote disponibles. Espere al primer punto posterior al piloto.')
out=base/'Graficas_IDA'/datetime.now().strftime('%Y%m%d_%H%M%S')
out.mkdir(parents=True)
def save(name,h,rows):
 with (out/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
save('puntos.csv','RSN orientacion Sa_Tx_g deriva_pct cortes_IPN estado',[(k,c,*p) for (k,c),pts in curves.items() for p in pts])
save('estado.csv','RSN orientacion estado puntos Sa_max_g',[(k,c,status[k,c],len(p),p[-1][0] if p else '') for (k,c),p in curves.items()])
(out/'avisos.txt').write_text('\n'.join(errors),encoding='utf-8')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18})
def panel(ax,keys):
 for k,c in keys:
  p=curves[k,c]
  if not p:continue
  im,dr,cut,st=zip(*p)
  ax.plot(dr,im,color=colors[casos.index(c)],lw=1 if len(keys)>2 else 1.7,alpha=.68 if len(keys)>2 else 1,marker='.',ms=3)
  for j in range(len(p)):
   if cut[j]:ax.scatter(dr[j],im[j],marker='x',color='#bd4018',s=32,zorder=6)
   if dr[j]>=10:ax.scatter(dr[j],im[j],facecolors='none',edgecolors='#172a47',s=35,zorder=5)
 for i,x in enumerate([1.2,2.5,4.5]):
  ax.axvline(x,ls='--',color='#8091a1',lw=.9)
  ax.text(x,.985,' DS'+str(i+1),va='top',transform=ax.get_xaxis_transform(),fontsize=8)
 ax.set_xlim(0,max(10.5,max([p[1]*1.04 for key in keys for p in curves[key]]+[0])))
 ax.set_ylim(bottom=0,top=max(.2,max([p[0]*1.13 for key in keys for p in curves[key]]+[0])))
 ax.set_xlabel('Deriva máxima resultante (%)');ax.set_ylabel('Sa(Tx) [g]')
def top(fig,label):
 fig.text(.07,.932,label,fontsize=16,weight='bold',color='#172a47')
 fig.text(.07,.875,'XY0  (X, Y)',color=colors[0],weight='bold');fig.text(.24,.875,'XY90  (Y, −X)',color=colors[1],weight='bold')
 fig.text(.46,.875,'×  límite IPN     ○  deriva ≥ 10 %',fontsize=10)
 fig.text(.07,.025,'Puntos en orden de intensidad. Los límites indican eventos del modelo y no demuestran colapso global.',fontsize=9)
 fig.subplots_adjust(left=.085,right=.96,top=.79,bottom=.15,wspace=.25)
n=sum(v=='terminada' for v in status.values())
with PdfPages(out/'IDA.pdf') as pdf:
 for split in [False,True]:
  fig,axs=plt.subplots(1,2 if split else 1,figsize=(12,6.6),squeeze=False)
  top(fig,f'{base.name}   |   {n}/44 barridos terminados   ·   {sum(map(len,curves.values()))} puntos')
  for i,ax in enumerate(axs[0]):
   panel(ax,[key for key in jobs if not split or key[1]==casos[i]])
   if split:ax.set_title(casos[i],color=colors[i])
  pdf.savefig(fig);fig.savefig(out/('Orientaciones.png' if split else 'IDA.png'),dpi=210);plt.close(fig)
 for k in dict.fromkeys(k for k,c in jobs):
  fig,ax=plt.subplots(figsize=(11,6.5))
  top(fig,base.name+'   |   RSN '+k)
  ax.set_title('     '.join(c+' · '+status[k,c] for c in casos),fontsize=10)
  panel(ax,[(k,c) for c in casos]);pdf.savefig(fig);plt.close(fig)
print('Archivos guardados en',out,'| avisos:',len(errors))
import subprocess,sys
subprocess.run([sys.executable,"-B",str(base/"figura_articulo.py")],check=True)
if os.name=='nt':os.startfile(str(out))
