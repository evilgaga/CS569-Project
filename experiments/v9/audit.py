"""Audit freezes, pre-test commits, raw measurements and prior-version preservation."""
import hashlib,json,subprocess,sys,statistics,datetime
from pathlib import Path
import run as r
from reproduce import portable
portable()
def main():
    r.verify();h=r.HERE;rows=[]
    for stage in ['extension','new']:
        print('AUDIT STAGE',stage,flush=True)
        cs=list(r.items(stage));complete=r.read(h/'evaluation'/stage/'complete.json');assert complete['candidates']==len(cs)
        for c in cs:
            d=h/'evaluation'/stage/c['id'];q=r.read(d/'correctness.json');assert q['code_sha256']==hashlib.sha256(c['code'].encode()).hexdigest()
        records=list((h/'evaluation'/stage).glob('*/measurements/*.json'));good=0;samples=0;bad=[]
        for p in records:
            q=r.read(p)
            source=(p.parent.parent/'source.py').read_text(encoding='utf-8') if (p.parent.parent/'source.py').exists() else r.w.CODE['T9'][p.parent.parent.name.removeprefix('ref_')]
            assert q['code_sha256']==hashlib.sha256(source.encode()).hexdigest()
            if q['timing']['status']=='pass' and q['memory']['status']=='pass':
                good+=1;samples+=len(q['timing']['samples']);assert len(q['timing']['samples'])==5
                assert q['timing']['median_ns']==statistics.median(x['per_call_ns'] for x in q['timing']['samples'])
                assert all(x['per_call_ns']>0 for x in q['timing']['samples'])
                if stage=='new' and not p.parent.parent.name.startswith('ref_'):
                    block,arm,_=p.parent.parent.name.split('_');commit=r.read(h/'runs'/f'block_{int(block[1:]):03}'/arm/'commit.json');assert datetime.datetime.fromisoformat(q['utc'])>=datetime.datetime.fromisoformat(commit['utc'])
            else:bad.append(str(p.relative_to(h)))
        assert len(records)==complete['measurement_inputs'];rows.append(dict(stage=stage,candidates=len(cs),correct=sum(r.read(h/'evaluation'/stage/c['id']/'correctness.json')['correct'] for c in cs),measurement_records=len(records),successful_measurements=good,raw_samples=samples,failed=bad))
        print('VERIFIED MEASUREMENTS',stage,len(records),flush=True)
    # A pre-test commit is necessary for every generated run, regardless of speed.
    for b in r.read(h/'schedule.json'):
        for a in ['D','A','M']:
            d=h/'runs'/f"block_{b['block']:03}"/a;commit=r.read(d/'commit.json');assert commit['before_evaluation'] and commit['parsed_sha256']==r.digest(d/'generation/parsed.json')
    repo=r.ROOT/'.publish/CS569-Project';changed=[];checked=0;ledger_preserved=None
    if (repo/'.git').exists():
        files=[x for x in subprocess.check_output(['git','ls-files','-z','experiments'],cwd=repo).decode('utf-8').split('\0') if x]
        print('PRIOR FILES',len(files),flush=True)
        for rel in files:
            old=repo/rel;new=r.ROOT/rel
            if rel=='experiments/budget_ledger.jsonl':ledger_preserved=new.read_bytes().startswith(old.read_bytes());assert ledger_preserved;continue
            if rel.startswith(('experiments/v9/','experiments/v10_analogy_probe/')):continue
            checked+=1
            if old.read_bytes()!=new.read_bytes():changed.append(rel)
            if checked%1000==0:print('PRIOR VERIFIED',checked,flush=True)
        assert not changed,'prior experiment changed'
    budget=r.costs();assert budget['exposure_usd']<=10
    result=dict(status='passed',utc=r.w.engine.now(),stages=rows,all_pretest_commits_verified=True,prior_files_checked=checked,prior_changed=changed,old_ledger_is_prefix=ledger_preserved,budget=budget,new_model_calls_this_audit=0)
    r.save(h/'audit.json',result);r.save(h/'budget_final.json',budget);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
