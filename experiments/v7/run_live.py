"""Sequential task coordinator; individual stages have resumable raw records."""
import subprocess,sys
from pathlib import Path

def call(script,*args):
    print('STAGE',script,*args,flush=True)
    subprocess.run([sys.executable,'-u',str(Path(__file__).parent/script),*args],check=True)

def main():
    for t in ['T9','T10']:
        for phase in ['sources','generate','evaluate']:call('execute.py','--task',t,'--phase',phase)
        for phase in ['review','summarize']:call('results.py','--task',t,'--phase',phase)
        call('report_live.py','--task',t);call('audit_live.py','--task',t)
        print('TASK COMPLETE',t,flush=True)
    call('overview_live.py');call('audit_live.py')

if __name__=='__main__':main()
