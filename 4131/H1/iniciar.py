print('Modelo 4131 H1 | A36 nominal | salidas independientes',flush=True)
import os,sys,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
lock=open('ejecucion.lock','a+b')
if os.name=='nt':
 import msvcrt
 lock.seek(0)
 try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 except OSError: sys.exit('No se pudo reservar la carpeta. Comprueba si el lote ya esta abierto.')
from procesos import activos
if activos():sys.exit('Quedan simulaciones activas en esta carpeta. Espere antes de reiniciar.')
def run(*args):
 subprocess.run([sys.executable,'-B',*args],check=True)
run('control4131.py')
print('Piloto 126 en dos orientaciones',flush=True)
run('ida10.py','--rsn','126','--hasta','0.1','--procesos','16','--salida','piloto')
run('comparar.py')
run('verificar4131.py')
if '--solo-piloto' in sys.argv:sys.exit(0)
print('Piloto OK. Lote de 44 curvas con hasta 16 procesos.',flush=True)
try:
 run('ida10.py','--procesos','16','--salida','resultados')
finally:
 if Path('resultados').is_dir():run('revisar_limites.py')
print('Lote terminado. Revisar cruces y limites locales.')
