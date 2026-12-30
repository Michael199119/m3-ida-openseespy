"""Figura en formato del articulo. No combina carpetas H1 con las de base."""
from pathlib import Path
import csv, math, os,sys,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator
from datetime import datetime
here=Path(__file__).resolve().parent
codes='2131 2161 4131 4161 6131 6161'.split()
inside=here.name in ['IDA'+k+s for k in codes for s in ('','_H1')]
root=here.parent if inside else here
suffix='_H1' if '--h1' in sys.argv or here.name.endswith('_H1') else ''
dest=(here/'Graficas_IDA'/('Articulo'+(suffix or '_original')+'_'+datetime.now().strftime('%Y%m%d_%H%M%S')))
dest.mkdir(parents=True)
log=[]
def load(code,c):
 d=root/('IDA'+code+suffix)
 data={}
 def add(r,i,x):
  if i>0 and x>=0 and math.isfinite(i) and math.isfinite(x):
   data.setdefault(r,{})[i]=x
 f=d/'refinamiento_DS'/'curvas.csv'
 if f.exists():
  for v in csv.DictReader(f.open(encoding='utf-8-sig')):
   if v['caso']==c:add(v['RSN'],float(v['Sa_g']),float(v['deriva_pct']))
 else:
  for f in (d/'resultados').glob('*/'+c+'/*/ok.json'):
   try:
    if not f.parent.name.replace('.','',1).isdigit():continue
    v=json.loads(f.read_text(encoding='utf-8-sig'))
    if v['caso']!=c or str(v['RSN'])!=f.parents[2].name or not math.isclose(float(v['IM_g']),float(f.parent.name)):raise ValueError('identidad')
    add(str(v['RSN']),float(v['IM_g']),100*float(v['pico']['resultante']))
   except Exception as err:log.append(str(f)+' '+str(err))
 if len(data)>22:raise ValueError('Mas de 22 pares en '+str(d))
 log.append(f'{d.name} {c} {len(data)} pares')
 return data
plt.rcParams.update({'font.family':'serif','font.size':9,'axes.linewidth':.8,'pdf.fonttype':42})
styles=[':', '-', '--']
handles=[Line2D([],[],color='.65',lw=.75)]+[Line2D([],[],color='k',ls=s,lw=1.4) for s in styles]
grid=np.linspace(0,10,201)
total=0
for c in ['XY0','XY90']:
 fig,axs=plt.subplots(3,2,figsize=(7.65,9.6),sharex=False)
 fig.subplots_adjust(left=.115,right=.978,bottom=.112,top=.962,wspace=.21,hspace=.36)
 stats=[];allpoints=[];big=0
 for ax,k,letter in zip(axs.flat,codes,'abcdef'):
  data=load(k,c);total+=len(data);ys=[]
  ax.set_title(f'({letter}) {k}',weight='bold',pad=6)
  for rsn,pts in data.items():
   seq=sorted(pts.items());big=max(big,seq[-1][0])
   im,dr=map(np.array,zip(*([(0.,0.)]+seq)))
   allpoints.extend((k,rsn,i,x) for i,x in seq)
   ax.plot(dr,im,color='.71',lw=.55,marker='.' if len(seq)==1 else None,ms=2)
   y=np.full(len(grid),np.nan);y[0]=0.
   for i in range(1,len(im)):
    if dr[i]<=dr[i-1]:continue
    mask=np.isnan(y)&(grid>=dr[i-1])&(grid<=dr[i])
    y[mask]=im[i-1]+(im[i]-im[i-1])*(grid[mask]-dr[i-1])/(dr[i]-dr[i-1])
   ys.append(y)
  if ys:
   mat=np.array(ys);n=np.isfinite(mat).sum(axis=0)
   valid=n==22
   q=np.full((3,len(grid)),np.nan)
   if valid.any():q[:,valid]=np.percentile(mat[:,valid],[16,50,84],axis=0)
   for z,s in zip(q,styles):ax.plot(grid,z,color='black',ls=s,lw=1.35)
   for j,x in enumerate(grid):stats.append([k,round(x,2),n[j],*[round(v,7) if np.isfinite(v) else '' for v in q[:,j]]])
   if len(ys)<22:ax.text(.98,.03,f'{len(ys)}/22 pairs',transform=ax.transAxes,ha='right',fontsize=8)
  else:ax.text(.5,.5,'Pending',color='.45',transform=ax.transAxes,ha='center')
  ax.set_xlim(0,10);ax.xaxis.set_major_locator(MultipleLocator(2));ax.grid(color='.9',linewidth=.45);ax.set_axisbelow(True)
  ax.tick_params(direction='out',length=3,pad=3)
 for ax in axs.flat:
  ax.set_ylim(0,max(2.75,math.ceil(big*2)/2+.12));ax.yaxis.set_major_locator(MultipleLocator(.5))
 fig.text(.021,.54,r'$S_a(T_x,5\%)$ (g)',rotation=90,va='center',fontsize=12)
 fig.text(.55,.064,'Maximum interstory drift (%)',ha='center',fontsize=12)
 fig.legend(handles,['Individual pair','16% IDA','50% IDA','84% IDA'],ncol=4,loc='lower center',bbox_to_anchor=(.53,.008),frameon=False)
 stem='IDA_'+c
 for ax,k in zip(axs.flat,codes):
  if ax.lines:
   from matplotlib.transforms import Bbox
   fig.canvas.draw()
   box=ax.get_tightbbox(fig.canvas.get_renderer()).transformed(fig.dpi_scale_trans.inverted()).padded(.08)
   for fmt in ['pdf','png']:fig.savefig(dest/(k+'_'+c+'.'+fmt),bbox_inches=box,dpi=350)
 fig.savefig(dest/(stem+'.png'),dpi=350);fig.savefig(dest/(stem+'.pdf'));plt.close(fig)
 for name,h,r in [('percentiles','arquetipo deriva_pct n P16_g P50_g P84_g',stats),('puntos','arquetipo RSN Sa_g deriva_pct',allpoints)]:
  with (dest/(name+'_'+c+'.csv')).open('w',newline='') as f:
   w=csv.writer(f);w.writerow(h.split());w.writerows(r)
(dest/'control.txt').write_text('\n'.join(log)+'\nPrimer cruce lineal desde el origen en orden de Sa. Percentiles solo donde los 22 pares alcanzan la deriva. Sin extrapolar. Revisar antes de publicar los puntos censurados o con limite local. Las graficas son instantaneas del avance.',encoding='utf-8')
print(*log,sep='\n');print(dest)
if not total:print('No hay datos. Revise las carpetas o espere al primer punto del lote.')
if os.name=='nt':os.startfile(str(dest))
