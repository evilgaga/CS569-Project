"""Read-only provenance and completeness audit of the revised experiment."""
import argparse,hashlib,json,re
import run as r

def audit_task(t):
    root=r.HERE/'runs'/t;counts=dict(candidates=0,correct=0,new_contexts=0,reused_contexts=0,measurements=0,timing_samples=0);failures=[]
    for b in range(1,11):
        folder=r.w.rdir(t,b);old=r.OLD/'runs'/t/f'block_{b:03}'
        assert r.digest(folder/'source/parsed.json')==r.digest(old/'source/parsed.json')
        for stage in ['initial','A0','A1','A2','B0','B1']:
            p=folder/stage;op=old/stage
            if (op/'commit.json').exists():
                counts['reused_contexts']+=1
                for name in ['commit.json','parsed.json']:
                    assert r.digest(p/name)==r.digest(op/name),(t,b,stage,name)
            elif (p/'commit.json').exists():
                assert stage in ['A1','A2'];counts['new_contexts']+=1
                inp=r.read(p/'input_commit.json');review=r.HERE/'reviews'/t/f'block_{b:03}'/'review.json'
                assert r.read(review)['eligible']
                assert inp['initial_sha256']==r.digest(folder/'initial/parsed.json')
                assert inp['source_sha256']==r.digest(folder/'source/parsed.json')
                assert inp['review_sha256']==r.digest(review)
                schedule=next(x for x in r.read(r.HERE/'schedule.json') if x['task']==t and x['block']==b)
                expected=r.w.messages(t,schedule['profile'],stage,r.read(folder/'initial/parsed.json'),r.w.presented(r.read(folder/'source/parsed.json'),stage,schedule['candidate_order']))
                assert r.read(p/'api_0/request.json')['messages']==expected
                assert r.read(review)['utc']<=inp['utc']<=r.read(p/'api_0/attempt_1.json')['utc']
            else:assert (p/'failure.json').exists(),str(p)
            if stage.startswith('B'):continue
            if not (p/'parsed.json').exists():continue
            for i,c in enumerate(r.read(p/'parsed.json')['candidates'],1):
                counts['candidates']+=1;e=p/'evaluation'/f'candidate_{i}';q=r.read(e/'correctness.json')
                assert q['code_sha256']==hashlib.sha256(c['code'].encode()).hexdigest()
                assert (e/'source.py').read_text(encoding='utf-8')==c['code'].replace('\r\n','\n')
                ms=list((e/'measurements').glob('*.json'))
                if q['correct']:counts['correct']+=1;assert len(ms)==10
                else:assert not ms
        ref=list((folder/'reference_measurements').rglob('*.json'));assert len(ref)==30
        for p in list(folder.glob('*/evaluation/*/measurements/*.json'))+ref:
            q=r.read(p);counts['measurements']+=1
            if q['timing']['status']=='pass':assert len(q['timing']['samples'])==5;counts['timing_samples']+=5
            else:failures.append(dict(path=str(p),kind='timing',status=q['timing']['status']))
            if q['memory']['status']!='pass':failures.append(dict(path=str(p),kind='memory',status=q['memory']['status']))
    assert r.read(root/'B_choices.json')==r.read(r.OLD/'runs'/t/'B_choices.json')
    assert (root/(t+'_V7_1_REPORT.md')).exists()
    out=dict(task=t,status='passed',counts=counts,measurement_failures=failures,human_reviewed=False)
    r.save(root/'execution_audit.json',out);return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--task',choices=['T9','T10']);a=ap.parse_args();r.configure();r.verify()
    for rel,h in r.read(r.HERE/'old_v7_hashes.json').items():assert r.digest(r.ROOT/rel)==h,'OLD CHANGED '+rel
    for rel,h in r.read(r.HERE/'review_manifest.json')['hashes'].items():assert r.digest(r.ROOT/rel)==h,'REVIEW CHANGED '+rel
    for item in r.materials():
        q=r.read(r.HERE/'reviews'/item['task']/item['name']/'review.json');assert not q['human_reviewed'];assert q['material_sha256']==r.digest(item['path'])
        for c in q['candidates']:
            assert c['admissible']==(c['mapping_correctness']=='correct' and c['source_sufficiency'] in ['grounded','weak'] and c['information_equivalence']=='equivalent' and c['public_information_safe'])
    prior=r.read(r.HERE/'prior_ledger.json');raw=(r.ROOT/'budget_ledger.jsonl').read_bytes();assert hashlib.sha256(raw[:prior['bytes']]).hexdigest()==prior['sha256']
    ledger=[json.loads(x) for x in raw.decode().splitlines()];exposure,settled=r.transport.exposure(ledger);known=sum(x['cost_upper_estimate_usd'] for x in settled);increment=sum(x['cost_upper_estimate_usd'] for x in settled if x['request'].replace('\\','/').startswith('v7_1/'));assert exposure<=10
    r.save(r.HERE/'actual_budget.json',dict(known_total_estimate_usd=round(known,6),conservative_exposure_usd=round(exposure,6),revision_increment_estimate_usd=round(increment,6),original_cap_usd=10,not_provider_bill=True))
    env=r.w.engine.env();original=r.read(r.OLD/'preparation_manifest.json')['environment']
    for k in ['python','executable','os','cpu','logical_cpu_count','psutil']:assert env[k]==original[k],('environment changed',k)
    r.save(r.HERE/'environment.json',dict(current=env,compared_with=str(r.OLD/'preparation_manifest.json'),stable_fields_match=True))
    tasks=[a.task] if a.task else ['T9','T10'];out=[audit_task(t) for t in tasks]
    if not a.task:
        for rel,h in r.read(r.OLD/'prior_formal_hashes.json').items():assert r.digest(r.ROOT/rel)==h,'EARLIER FORMAL RESULT CHANGED '+rel
        models=set();requests=0
        for p in r.HERE.rglob('request.json'):
            q=r.read(p);assert q['model']==r.w.CONFIG['model'] and q['temperature']==1 and q['reasoning_effort']=='low' and q['max_completion_tokens']==4096;requests+=1
            response=p.parent/'response.json'
            if response.exists():models.add(r.read(response).get('model','missing'))
        secret=re.search(r'sk-[\w-]+',r.w.Path(r.transport.config()['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
        scanned=0
        for p in r.HERE.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.json','.jsonl','.py','.md','.csv','.svg']:
                assert secret not in p.read_bytes(),'credential exposure in artifact';scanned+=1
        r.save(r.HERE/'final_execution_audit.json',dict(status='passed',tasks=out,old_files_unchanged=len(r.read(r.HERE/'old_v7_hashes.json')),ledger_append_only=True,human_reviewed=False,request_count_including_reused=requests,returned_models=sorted(models),credential_scan_files=scanned,credential_exposure=False))
    print(json.dumps(out))
if __name__=='__main__':main()
