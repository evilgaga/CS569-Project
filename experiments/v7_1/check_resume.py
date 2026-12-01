"""Actual cached pipeline execution: no new request, code, correctness or timing."""
import subprocess,sys
import run as r

def snapshot():
    files=[]
    for base in [r.HERE/'reviews',r.HERE/'runs']:
        for p in base.rglob('*'):
            if not p.is_file():continue
            if p.name in ['request.json','response.json','parsed.json','commit.json','correctness.json','source.py','input_commit.json'] or 'measurements' in p.parts or 'reference_measurements' in p.parts or p.name.startswith('attempt_') or p.name.startswith('http_response_'):files.append(p)
    files.append(r.ROOT/'budget_ledger.jsonl')
    return {str(p.relative_to(r.ROOT)):r.digest(p) for p in files}

if __name__=='__main__':
    before=snapshot();subprocess.run([sys.executable,'-u',str(r.HERE/'pipeline.py')],check=True);after=snapshot();assert before==after
    r.save(r.HERE/'actual_resume_check.json',dict(status='passed',immutable_files=len(before),ledger_unchanged=True,no_new_responses=True,no_retiming=True,utc=r.w.engine.now()))
    print('ACTUAL RESUME VERIFIED',len(before))
