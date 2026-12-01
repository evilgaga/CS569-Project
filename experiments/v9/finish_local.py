"""Wait for the serial benchmark, then audit and rebuild offline summaries."""
import subprocess,sys,time
from pathlib import Path
H=Path(__file__).resolve().parent
if __name__=='__main__':
    while not (H/'evaluation/new/complete.json').exists():time.sleep(2)
    for p,args in [(H/'audit.py',[]),(H.parent/'v10_analogy_probe/report.py',[]),(H/'analyze.py',['report']),(H/'write_reports.py',[])]:
        print('OFFLINE STAGE',p.name,*args,flush=True);subprocess.run([sys.executable,'-u',str(p),*args],check=True)
