from pathlib import Path
import psutil
def activos(model_directory):
    base=Path(model_directory).resolve()
    jobs=set()
    for p in psutil.process_iter(['name']):
        try:
            if not (p.info['name'] or '').lower().startswith('python'):continue
            args=p.cmdline()
            if len(args)<6 or Path(args[1]).name!='punto10.py':continue
            if Path(p.cwd()).resolve()!=base:continue
            jobs.add((Path(args[5]).parts[0],args[2],args[3],args[4]))
        except (psutil.Error,OSError,ValueError,IndexError):continue
    return sorted(jobs)
