import subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
def call(script,*args):
    print('STAGE',script,*args,flush=True);subprocess.run([sys.executable,'-u',str(BASE/script),*args],check=True)
if __name__=='__main__':
    for task in ['T9','T10']:
        call('run.py','prep','--task',task)
        import run as r
        if not r.read(r.materialdir(task)/'gate.json')['eligible']:
            print('MATERIAL REJECTED: preserve, no target calls',task,flush=True);continue
        call('run.py','generate','--task',task);call('run.py','evaluate','--task',task);call('analyze.py','score','--task',task);call('analyze.py','report','--task',task);call('audit.py','--task',task)
    call('overview.py');call('audit.py')
