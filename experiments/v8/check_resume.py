import subprocess,sys
import run as r

def snapshot():
    paths=[]
    for base in [r.HERE/'materials',r.HERE/'runs']:
        for p in base.rglob('*'):
            if p.is_file() and (p.name in ['gate.json','request.json','response.json','parsed.json','commit.json','source.py','correctness.json'] or p.name.startswith('attempt_') or p.name.startswith('http_response_') or 'measurements' in p.parts or 'reference_measurements' in p.parts):paths.append(p)
    paths.append(r.ROOT/'budget_ledger.jsonl');return {str(p.relative_to(r.ROOT)):r.digest(p) for p in paths}
if __name__=='__main__':
    before=snapshot();subprocess.run([sys.executable,'-u',str(r.HERE/'pipeline.py')],check=True);after=snapshot();assert before==after
    r.save(r.HERE/'resume_check.json',dict(status='passed',immutable_artifact_count=len(before),ledger_unchanged=True,no_regeneration=True,no_retiming=True,gate_timestamps_unchanged=True));print('RESUME VERIFIED',len(before))
