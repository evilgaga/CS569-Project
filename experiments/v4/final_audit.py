"""Verify independent contexts, preservation, resume and cross-task artifacts."""
import argparse,re,sys
from pathlib import Path
import run as experiment
from run import ROOT,HERE,TASKS,paths,read,save,digest

def snapshot():
    files=[]
    for task in TASKS:
        _,run=paths(task);files+=list(run.glob('C*/generation_*/response.json'))+list(run.glob('C*/measurements/*.json'))+list(run.glob('source_generation/attempt_*/response.json'))
    return {'ledger_sha256':digest(ROOT/'budget_ledger.jsonl'),'raw_hashes':{str(p.relative_to(ROOT)):digest(p) for p in files}}

def audit():
    assert experiment.old_snapshot()==read(HERE/'old_formal_hashes.json')
    all_audits=[];source_contexts=[];envs=[]
    for task in TASKS:
        prep,run=paths(task);experiment.freeze(task);a=read(run/'audit.json');assert a['status']=='pass';assert read(run/'completion.json')['status']=='complete_local_pending_human';s=read(run/'summary.json');src=read(prep/'c1_source.json');source_request=read(ROOT/src['request_path']);source_contexts.append(source_request['messages']);assert source_request['messages'][:2]==read(prep/'source_generator_prompt.json');assert src['provenance']=='llm-generated-independent-context';assert src['model']=='gpt-6.1-sol'
        assert len(read(run/'review/scores.json'))==15
        for f in s['finals']:
            req=read(run/f"{f['condition']}_{f['trial']}/generation_0/request.json");assert len(req['messages'])==2 and req['messages']!=source_request['messages']
            if f['condition']=='C1':assert src['description'] in req['messages'][1]['content']
            assert req['model']=='gpt-6.1-sol' and req['temperature']==1 and req['reasoning_effort']=='low' and req['max_completion_tokens']==4096
        text=(run/(task+'_V4_COMPARISON_REPORT.md')).read_text(encoding='utf-8');imgs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text);assert len(imgs)==3 and all(Path(p).exists() for p in imgs)
        assert read(run/'figures/plot_data.json')['summary_sha256']==digest(run/'summary.json')
        env=read(run/'manifest.json')['environment'];envs.append({k:env[k] for k in ['python','executable','os','cpu','logical_cpu_count']});all_audits.append({'task':task,**a})
    assert all(e==envs[0] for e in envs);assert snapshot()==read(HERE/'resume_before.json')
    key=re.search(r'sk-[\w-]+',Path(read(ROOT/'config.json')['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
    for task in TASKS:
        for p in paths(task)[1].rglob('*'):
            if p.is_file() and p.suffix in ['.json','.jsonl','.csv','.md','.py','.svg']:assert key not in p.read_bytes()
    save(HERE/'final_audit.json',{'status':'pass','tasks':all_audits,'formal_trials':45,'independent_C1_sources':3,'same_model_separate_contexts':True,'same_cpu_python_os':True,'all_old_formal_files_unchanged':True,'resume_no_new_paid_attempts':True,'raw_source_code_responses_and_timings_preserved_on_resume':True,'review_status':'all provisional pending human','no_credential_contents_in_new_records':True})
    print('v4 final audit passed; independent source contexts, old preservation and no-charge resume verified')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshot',action='store_true');a=p.parse_args()
    if a.snapshot:save(HERE/'resume_before.json',snapshot());print('Resume snapshot saved')
    else:audit()
