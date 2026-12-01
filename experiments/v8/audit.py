import argparse,hashlib,json,re
from pathlib import Path
import run as r

def task(t):
    gate=r.read(r.materialdir(t)/'gate.json')
    if not gate['eligible']:return dict(task=t,status='not_run_material_rejected')
    assert not gate['human_reviewed']
    assert r.digest(r.materialdir(t)/'mapping/parsed.json')==gate['mapping_sha256']
    assert r.digest(r.materialdir(t)/'pair_audit/parsed.json')==gate['audit_sha256']
    for q in r.read(r.materialdir(t)/'pair_audit/parsed.json')['cards']:
        assert q['source_sufficiency']=='grounded' and q['mapping_correctness']=='correct' and q['information_equivalence']=='equivalent' and q['public_information_safe'] is True
    counts=dict(contexts=0,candidates=0,correct=0,selected_correct=0,measurements=0,samples=0);failed=[]
    for b in range(1,6):
        root=r.blockdir(t,b)
        for arm in ['D','A','M']:
            p=root/arm
            if not (p/'commit.json').exists():assert (p/'failure.json').exists();continue
            counts['contexts']+=1;commit=r.read(p/'commit.json');assert commit['solver_cost_usd']<=commit['cap_usd']==.12
            parsed=r.read(p/'generation/parsed.json');assert r.digest(p/'generation/parsed.json')==commit['parsed_sha256']
            assert commit['selected_id']==parsed['selected_id'] and parsed['selected_id'] in {x['id'] for x in parsed['candidates']}
            assert gate['utc']<=commit['utc']
            if arm!='D':assert commit['material_sha256']==gate['mapping_sha256']
            plan=r.read(p/'planning/parsed.json');assert 1<=len(plan['plans'])<=3
            for stage in ['planning','generation']:
                request=r.read(p/stage/'request.json');assert request['model']=='gpt-6.1-sol' and request['temperature']==1 and request['reasoning_effort']=='low' and request['max_completion_tokens']<=4096
                response=r.read(p/stage/'response.json');assert response.get('usage') and response.get('model')=='gpt-6.1-sol'
            actual=r.cost(str(p.relative_to(r.ROOT)).replace('\\','/')+'/')+commit['allocated_prep_usd'];assert abs(actual-commit['solver_cost_usd'])<1e-8
            for i,c in enumerate(parsed['candidates'],1):
                counts['candidates']+=1;e=p/'evaluation'/f'candidate_{i}';q=r.read(e/'correctness.json');assert q['code_sha256']==hashlib.sha256(c['code'].encode()).hexdigest();assert (e/'source.py').read_text(encoding='utf-8')==c['code'].replace('\r\n','\n')
                if q['correct']:counts['correct']+=1;counts['selected_correct']+=c['id']==commit['selected_id'];assert len(list((e/'measurements').glob('*.json')))==10
                else:assert not list((e/'measurements').glob('*.json'))
        assert len(list((root/'reference_measurements').rglob('*.json')))==30
        for p in list(root.glob('*/evaluation/*/measurements/*.json'))+list((root/'reference_measurements').rglob('*.json')):
            q=r.read(p);counts['measurements']+=1
            if q['timing']['status']=='pass':assert len(q['timing']['samples'])==5;counts['samples']+=5
            else:failed.append(dict(path=str(p),kind='timing',status=q['timing']['status']))
            if q['memory']['status']!='pass':failed.append(dict(path=str(p),kind='memory',status=q['memory']['status']))
    assert (r.HERE/'runs'/t/(t+'_V8_REPORT.md')).exists()
    result=dict(task=t,status='passed',counts=counts,measurement_failures=failed,human_reviewed=False);r.save(r.HERE/'runs'/t/'execution_audit.json',result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task');a=p.parse_args();r.verify()
    for rel,h in r.read(r.OLD/'preparation_manifest.json')['hashes'].items():assert r.digest(r.ROOT/rel)==h,'original evaluator/task drift '+rel
    for rel,h in r.read(r.HERE/'old_hashes.json').items():assert r.digest(r.ROOT/rel)==h,'old artifact drift '+rel
    if (r.HERE/'rejected_material_hashes.json').exists():
        for rel,h in r.read(r.HERE/'rejected_material_hashes.json').items():assert r.digest(r.HERE/rel)==h,'rejected original material drift '+rel
    for rel,h in r.read(r.OLD/'prior_formal_hashes.json').items():assert r.digest(r.ROOT/rel)==h,'prior formal drift '+rel
    raw=(r.ROOT/'budget_ledger.jsonl').read_bytes();prefix=r.read(r.HERE/'ledger_prefix.json');assert hashlib.sha256(raw[:prefix['bytes']]).hexdigest()==prefix['sha256']
    records=[json.loads(x) for x in raw.decode().splitlines()];ex,settled=r.transport.exposure(records);known=sum(x['cost_upper_estimate_usd'] for x in settled);assert ex<=10
    budget=dict(known_total_estimate_usd=round(known,6),conservative_exposure_usd=round(ex,6),v8_increment_estimate_usd=round(r.cost('v8/'),6),cap_usd=10,not_provider_bill=True);r.save(r.HERE/'budget.json',budget)
    env=r.w.engine.env();old=r.read(r.OLD/'preparation_manifest.json')['environment']
    for k in ['python','executable','cpu','os','psutil']:assert env[k]==old[k]
    r.save(r.HERE/'environment.json',env);results=[task(t) for t in ([a.task] if a.task else ['T9','T10'])]
    if not a.task:
        key=re.search(r'sk-[\w-]+',Path(r.transport.config()['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
        checked=0
        for p in r.HERE.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.py','.json','.jsonl','.md','.csv','.svg']:
                assert key not in p.read_bytes(),'credential in artifact';checked+=1
        r.save(r.HERE/'final_audit.json',dict(status='passed',results=results,old_unchanged_files=len(r.read(r.HERE/'old_hashes.json')),ledger_append_only=True,budget=budget,human_reviewed=False,credential_scan_files=checked,credential_exposure=False))
    print(json.dumps(results),flush=True)
