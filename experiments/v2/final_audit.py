"""Cross-task artifact, review, provenance and secret-content audit."""
import argparse,json,re,sys
from pathlib import Path
from runner import ROOT,paths,read,save,digest,freeze,shared

def snapshot():
    files=[]
    for task in ['T2','T3','T4','T5']:
        _,run=paths(task);files+=list(run.glob('C*/generation_*/response.json'))+list(run.glob('C*/measurements/*.json'))
    return {'budget_ledger_sha256':digest(ROOT/'budget_ledger.jsonl'),'raw_records_sha256':{str(p.relative_to(ROOT)):digest(p) for p in files}}

def audit():
    tasks=[];environment=[]
    for task in ['T2','T3','T4','T5']:
        prep,run=paths(task);freeze(task);s=read(run/'summary.json');a=read(run/'audit.json');assert a['status']=='pass' and not a['errors']
        assert all(c['generated']==5 and c['correct']==5 for c in s['counts'].values())
        assert read(run/'completion.json')['status']=='complete_local_pending_human'
        scores=read(run/'review/scores.json');assert len(scores)==15 and all(x['execution_result']['status']=='pass' and not x['human_reviewed'] for x in scores)
        assert all(x.get('novelty') in [1,2,3] for x in scores)
        reviews=[read(p) for p in (run/'preliminary').glob('*/review.json')];assert len(reviews)==5 and all(all(type(x[k]) is bool for k in ['outside_computing','relations_fit','inspectable_action']) and not x['human_reviewed'] for x in reviews)
        report=(run/(task+'_REPORT.md')).read_text(encoding='utf-8');assert report.index('## 任务介绍')<report.index('## 性能')<report.index('### 结果分析')<report.index('### 完整数值表')
        images=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',report);assert len(images)==3 and all(Path(p).exists() for p in images)
        assert read(run/'figures/plot_data.json')['source_sha256']==digest(run/'summary.json')
        environment.append({k:read(run/'manifest.json')['environment'][k] for k in ['python','executable','os','cpu','logical_cpu_count']})
        tasks.append({'task':task,**a})
    assert all(e==environment[0] for e in environment)
    key=re.search(r'sk-[\w-]+',Path(read(ROOT/'config.json')['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
    for p in ROOT.rglob('*'):
        if p.is_file() and p.suffix in ['.json','.jsonl','.csv','.md','.py','.txt','.svg']:assert key not in p.read_bytes(),'Credential content in '+str(p)
    before=read(ROOT/'validation/v2_formal_resume_before.json');after=snapshot();assert before==after,'Resume changed raw results or budget ledger'
    result={'status':'pass','tasks':tasks,'formal_implementations':sum(x['formal_implementations'] for x in tasks),'correct_implementations':sum(x['correct'] for x in tasks),'measurement_records':sum(x['measurement_records'] for x in tasks),'raw_timing_samples':sum(x['raw_timing_samples'] for x in tasks),'preliminary_outputs':20,'reviews':'all provisional, pending human','same_python_cpu_os':True,'resume_no_new_paid_attempts':True,'raw_responses_and_measurements_unchanged_on_resume':True,'no_credential_contents_in_artifacts':True}
    save(ROOT/'v2/final_audit.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshot',action='store_true');a=p.parse_args()
    if a.snapshot:save(ROOT/'validation/v2_formal_resume_before.json',snapshot());print('Resume audit snapshot recorded')
    else:audit()
