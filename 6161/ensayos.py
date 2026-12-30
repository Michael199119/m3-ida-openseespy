from pathlib import Path
import motor as m, numpy as np,json
base=Path('Comprobaciones');base.mkdir(exist_ok=True)
for perfil,p,r in [('IPN400',0.,0.),('HEB900',.4,.5)]:
 m.configurar(m.geo[perfil],6 if perfil=='IPN400' else 3)
 d,s=m.ensayo(perfil=='IPN400',p,r,.00025)
 print(perfil,d.shape,s)
 np.savetxt(base/(perfil+'.csv'),d,delimiter=',',header='ciclo,dy_L,dz_neg_L,P_kN,Mz_kNm,My_kNm,kz_m-1,ky_m-1,Lp_kz_rad,error_rad,error_equilibrio',comments='')
 (base/(perfil+'.json')).write_text(json.dumps(s,indent=2))
o=m.o
m.configurar(m.geo['IPN400'],6)
o.wipe();o.model('basic','-ndm',3,'-ndf',6);m.seccion(True);o.testUniaxialMaterial(11)
curva=[]
for i in range(802):
 t=i/10000
 o.setStrain(t/m.LpV)
 curva.append([t,o.getStress()])
np.savetxt(base/'limite_IPN400.csv',curva,delimiter=',',header='Lp_kz_rad,Mz_kNm',comments='')
print(curva[-3:],m.imk(),m.K)
from matplotlib import pyplot as plt
fig,axs=plt.subplots(1,3,figsize=(14,4.6),layout='constrained')
for ax,p,t in zip(axs,['IPN400','HEB900'],['IPN400 · IMKBilin','HEB900 · fibras, P/Py = 0,40']):
 a=np.loadtxt(base/(p+'.csv'),delimiter=',',skiprows=1)
 ax.plot(a[:,8],a[:,4],color='#005c85',lw=1.45)
 ax.set_title(t)
ax=axs[2]
ax.plot(*np.array(curva).T,color='#b64820',lw=2)
ax.axhline(m.imk()[3]*m.imk()[5],ls='--',color='gray',label='Residual nominal')
ax.axvline(m.tu,ls=':',color='#ad3945',label='Límite de 0,08 rad')
ax.set_title('IPN400 · control del límite');ax.legend(loc='lower left')
for ax in axs:
 ax.grid(alpha=.2);ax.set(xlabel='Giro equivalente Lp κz (rad)',ylabel='Mz (kN·m)')
fig.suptitle('6161   |   Ensayos numéricos de componentes',fontsize=16)
fig.savefig(base/'Rotulas_6161.png',dpi=160)
