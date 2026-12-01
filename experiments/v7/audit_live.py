"""Audit real exploratory outputs, preserve old results, account all paid stages."""
import argparse,json,collections,hashlib,re
from pathlib import Path
import workflow as w
import transport

def task_audit(t):
    root=w.HERE/'runs'/t;assert (root/(t+'_V7_REPORT.md')).exists();stats=collections.Counter();fail=[]
    for block in [x for x in w.read(w.HERE/'schedule.json') if x['task']==t]:
        folder=w.rdir(t,block['block'])
        for stage in ['source','initial','A0','A1','A2','B0','B1']:
            dest=folder/stage
            if (dest/'commit.json').exists():
                commit=w.read(dest/'commit.json');assert w.digest(dest/'response.json')==commit['raw_sha256'] and w.digest(dest/'parsed.json')==commit['parsed_sha256'];raw=w.read(dest/'response.json');assert raw.get('usage') and raw.get('model','').startswith('gpt-6.1');stats['committed_'+stage]+=1
            else:assert (dest/'failure.json').exists(),str(dest)+' neither committed nor failed';fail.append(dict(block=block['block'],stage=stage,outcome=w.read(dest/'failure.json')))
        for path in [folder/'material_review.json']:
            if path.exists():assert w.read(path)['human_reviewed'] is False
        for stage in ['A0','A1','A2']:
            req=folder/stage/'request_messages.json'
            if req.exists():
                text=json.dumps(w.read(req));assert 'median_ns' not in text and 'heldout.json' not in text
                expected=w.read(folder/'initial/parsed.json');assert json.dumps(expected) in w.read(req)[1]['content']
        for path in folder.glob('*/evaluation/candidate_*/correctness.json'):
            x=w.read(path);proposal=w.read(path.parents[2]/'parsed.json')['candidates'][int(path.parent.name.split('_')[-1])-1]['code'];assert hashlib.sha256(proposal.encode()).hexdigest()==x['code_sha256'];assert (path.parent/'source.py').read_text(encoding='utf-8')==proposal.replace('\r\n','\n').replace('\r','\n');stats['candidate_implementations']+=1;stats['correct_implementations']+=x['correct']
            measurements=list((path.parent/'measurements').glob('*.json'))
            if x['correct']:assert len(measurements)==10
            else:assert not measurements
        for path in list(folder.glob('*/evaluation/*/measurements/*.json'))+list(folder.glob('reference_measurements/*/*.json')):
            m=w.read(path);stats['measurement_records']+=1
            if m['timing']['status']=='pass':assert len(m['timing']['samples'])==5;stats['raw_timing_samples']+=5
            else:stats['timing_failures']+=1
            if m['memory']['status']!='pass':stats['memory_failures']+=1
        for path in [folder/'review/strategy_scores.json',folder/'review/mechanism_scores.json']:assert w.read(path)['human_reviewed'] is False
    assert w.read(root/'figures/plot_data.json')['summary_sha256']==w.digest(root/'summary.json')
    for metric in ['outcomes','runtime','memory']:
        assert (root/'figures'/(t.lower()+'_'+metric+'.png')).exists() and (root/'figures'/(t.lower()+'_'+metric+'.svg')).exists()
    for stage in ['B0','B1']:assert stats['committed_'+stage]+sum(x['stage']==stage for x in fail)==10
    result=dict(status='pass',task=t,stats=dict(stats),failures=fail,human_reviewed=False,exploratory=True,source_review_amendment=True)
    w.save(root/'audit.json',result);return result

def budget():
    ledger=[json.loads(x) for x in (w.ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];ex,settled=transport.exposure(ledger);known=sum(x['cost_upper_estimate_usd'] for x in settled);new=sum(x['cost_upper_estimate_usd'] for x in settled if x['request'].replace('\\','/').startswith('v7/'));rows=[]
    for x in settled:
        path=x['request'].replace('\\','/')
        if path.startswith('v7/'):rows.append(x)
    assert ex<=w.read(w.ROOT/'config.json')['budget_usd'];obj=dict(cumulative_known_estimate_usd=known,v7_known_estimate_usd=new,conservative_total_exposure_usd=ex,total_project_budget_usd=10,not_a_bill=True,cost_rows=rows);w.save(w.HERE/'actual_budget.json',obj);return obj

def main(t=None):
    if t:print(task_audit(t));budget();return
    assert w.snapshot()==w.read(w.HERE/'prior_formal_hashes.json');assert w.digest(w.HERE/'preparation_manifest.json')==w.read(w.HERE/'execution_amendment.json')['old_manifest_sha256'];tasks=[task_audit(x) for x in ['T9','T10']];b=budget()
    key=re.search(r'sk-[\w-]+',Path(w.read(w.ROOT/'config.json')['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
    for p in w.HERE.rglob('*'):
        if p.is_file() and p.suffix in ['.json','.jsonl','.csv','.md','.py','.svg']:assert key not in p.read_bytes(),'credential in '+str(p)
    old=w.read(w.HERE/'preparation_manifest.json')['environment'];current=w.engine.env();fields=['python','executable','cpu','logical_cpu_count','os'];assert all(old.get(k)==current.get(k) for k in fields);w.save(w.HERE/'execution_environment.json',current)
    w.save(w.HERE/'final_execution_audit.json',dict(status='pass',old_formal_records_unchanged=True,original_preparation_manifest_unchanged=True,same_cpu_python_as_preparation=True,credential_contents_not_logged=True,tasks=tasks,budget={k:v for k,v in b.items() if k!='cost_rows'},all_human_reviews_pending=True,amendment=w.read(w.HERE/'execution_amendment.json')));print('v7 real execution audit passed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',choices=['T9','T10']);main(p.parse_args().task)
