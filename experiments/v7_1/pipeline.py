"""Task-sequential supplement coordinator; resume uses existing responses."""
import subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
def call(script,*args):
    print('STAGE',script,*args,flush=True);subprocess.run([sys.executable,'-u',str(BASE/script),*args],check=True)
def main():
    for t in ['T9','T10']:
        call('run.py','generate','--task',t);call('run.py','evaluate','--task',t);call('score.py','--task',t);call('report.py','--task',t);call('audit.py','--task',t);print('COMPLETE',t,flush=True)
    call('report.py','--all');call('audit.py')
if __name__=='__main__':main()
