print('Modelo 4131 | A36 nominal | salidas independientes',flush=True)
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
model_directory = Path(__file__).resolve().parent
support_directory = model_directory.parent / 'support'
sys.path.insert(0, str(support_directory))
from procesos import activos
if activos(model_directory):sys.exit('Quedan simulaciones activas en esta carpeta. Espere antes de reiniciar.')
def run(*args):
 subprocess.run([sys.executable,'-B',*args],check=True)
run(str(support_directory / model_directory.name / 'control.py'))
try:
 run('ida10.py','--procesos','16','--salida','resultados')
finally:
 if Path('resultados').is_dir():run(str(support_directory / 'revisar_limites.py'))
print('Lote terminado. Revisar cruces y limites locales.')
