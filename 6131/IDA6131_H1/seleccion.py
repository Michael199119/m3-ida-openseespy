"""Guardado por curva. No modifica las carpetas de datos de origen."""
import csv,json
from pathlib import Path
import numpy as np

DS={'DS1':.012,'DS2':.025,'DS3':.045}

def elegir(datos):
    # Intensidades en g y derivas en fracción. Solo puntos convergidos.
    if not datos:return {}
    etiquetas={k: min((x for x,y in datos.items() if y>=lim),default=None)
               for k,lim in DS.items()}
    etiquetas['ultimo']=max(datos)
    return etiquetas

class Maximos:
    def __init__(self):
        self.ref=None
    def agregar(self,u,v):
        if self.ref is None:
            self.ref=u.copy()
            self.u=np.zeros_like(u)
            self.v=np.zeros_like(v)
        np.maximum(self.u,np.abs(u-self.ref),out=self.u)
        np.maximum(self.v,np.abs(v),out=self.v)
    def escribir(self,p,nodos,pares,lp):
        for nombre,header,rows in [
          ('max_nodos.csv','nodo ux_m uy_m uz_m rx_rad ry_rad rz_rad',([n,*u] for n,u in zip(nodos,self.u))),
          ('max_secciones.csv','elemento seccion P_kN Mz_kNm My_kNm T_kNm epsilon kz_m-1 ky_m-1 torsion_m-1 giro_z_rad giro_y_rad',
           ([*par,*v,l*v[5],l*v[6]] for par,v,l in zip(pares,self.v,lp)))]:
            with (p/nombre).open('w',newline='') as f:
                w=csv.writer(f);w.writerow(header.split());w.writerows(rows)

def existentes(d):
    r={}
    for f in d.glob('[0-9]*.*/ok.json'):
        a=json.loads(f.read_text())
        if a.get('modo')!='selectivo_v1':raise ValueError('Se requiere una salida independiente')
        r[a['IM_g']]=a['pico']['resultante']
    return r

def publicar(d):
    datos=existentes(d)
    sel=elegir(datos)
    elegidos=set(sel.values())-{None}
    for x in elegidos:
        p=d/f'{x:.10f}'
        r=json.loads((p/'ok.json').read_text())
        if not r['bloques'] or len(list(p.glob('bloque_*.npz')))!=r['bloques']:
            raise RuntimeError(f'Falta historia seleccionada {p}')
    tmp=d/'seleccion.tmp'
    tmp.write_text(json.dumps(sel,indent=2))
    tmp.replace(d/'seleccion.json')
    # Solo los archivos propios de candidatos desplazados de este lote.
    for x in datos.keys()-elegidos:
        p=d/f'{x:.10f}'
        if p.is_symlink():raise ValueError('Ruta inesperada')
        marker=p/'candidato.tmp'
        if not marker.is_file():continue
        ok=p/'ok.json';r=json.loads(ok.read_text())
        for name in json.loads(marker.read_text()):
            if name in ('historia.csv','derivas.csv') or (name.startswith('bloque_') and name.endswith('.npz') and name[7:-4].isdigit()):
                (p/name).unlink(missing_ok=True)
        r['bloques']=0
        temp=p/'actualizar.tmp';temp.write_text(json.dumps(r,indent=2));temp.replace(ok)
        marker.unlink()
    return sel
