import argparse,datetime,json,re
import run
from run import ROOT,HERE,read,save,paths,digest
import transport
def snapshot():
 fs=[]
 for t in run.TASKS:
  _,r=paths(t);fs+=list(r.glob('*/selection/response.json'))+list(r.glob('*/selection_commit.json'))+list(r.glob('*/generation_*/response.json'))+list(r.glob('*/measurements/*.json'))+list(r.glob('source_generation/bundle_*/attempt_*/response.json'))
 return dict(ledger_sha256=digest(ROOT/'budget_ledger.jsonl'),raw_hashes={str(p.relative_to(ROOT)):digest(p) for p in fs})
def main():
 assert run.old_snapshot()==read(HERE/'old_formal_hashes.json');ledger=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];envs=[];audits=[]
 key=re.search(r'sk-[\w-]+',__import__('pathlib').Path(read(ROOT/'config.json')['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
 for t in run.TASKS:
  run.verify(t);prep,r=paths(t);assert read(r/'completion.json')['status']=='complete_local_pending_human';a=read(r/'audit.json');assert a['status']=='pass';audits.append(dict(task=t,**a));s=read(r/'summary.json');assert len(s['finals'])==15
  env=read(r/'manifest.json')['environment'];envs.append({k:env[k] for k in ['python','executable','cpu','os','logical_cpu_count']})
  dev={json.dumps(x['args'],sort_keys=True) for x in read(prep/'dev.json')};held={json.dumps(x['args'],sort_keys=True) for x in read(prep/'heldout.json')};assert not dev&held
  for i in range(1,6):
   b=read(prep/f'bundles/{i}.json');assert len(b['candidates'])==3;req=read(ROOT/b['request_path']);assert req['messages'][:2]==run.source_messages(t)
   response=read(ROOT/b['response_path']);assert response.get('kind')!='mock' and response.get('usage') and response.get('model','').startswith('gpt-6.1')
  for f in s['finals']:
   folder=r/f"{f['condition']}_{f['trial']}";req=read(folder/'selection/request.json');assert req['model']=='gpt-6.1-sol' and req['max_completion_tokens']==4096 and req['temperature']==1 and req['reasoning_effort']=='low'
   response=read(folder/'selection/response.json');assert response.get('kind')!='mock' and response.get('usage') and response.get('model','').startswith('gpt-6.1')
   if f['code_generated']:
    rq=folder/'generation_0/request.json';stamp=[x for x in ledger if x['request_path']==str(rq.relative_to(ROOT))];assert stamp;commit=read(folder/'selection_commit.json');assert datetime.datetime.fromisoformat(commit['utc'])<=datetime.datetime.fromisoformat(stamp[0]['utc']);assert read(rq)['messages'][:2]==req['messages'];assert f['selected_id']==read(folder/'selection.json')['selected_id']
    for responsepath in folder.glob('generation_*/response.json'):
     response=read(responsepath);assert response.get('kind')!='mock' and response.get('usage') and response.get('model','').startswith('gpt-6.1')
  text=(r/(t+'_V6_REPORT.md')).read_text(encoding='utf-8');imgs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text);assert len(imgs)==3 and all(__import__('pathlib').Path(p).exists() for p in imgs)
  assert read(r/'figures/plot_data.json')['summary_sha256']==digest(r/'summary.json')
  for p in r.rglob('*'):
   if p.is_file() and p.suffix in ['.json','.jsonl','.csv','.md','.py','.svg']:assert key not in p.read_bytes()
 assert all(e==envs[0] for e in envs);ex,_=transport.exposure(ledger);assert ex<=10
 if (HERE/'resume_before.json').exists():assert snapshot()==read(HERE/'resume_before.json')
 save(HERE/'final_audit.json',dict(status='pass',formal_trials=45,independent_source_bundles=15,generated_source_candidates=45,tasks=audits,all_old_formal_files_unchanged=True,same_cpu_python=True,selection_committed_before_code_and_feedback=True,source_selection_code_contexts_recorded=True,raw_resume_preserved=(HERE/'resume_before.json').exists(),no_new_paid_calls_on_resume=(HERE/'resume_before.json').exists(),credential_contents_not_logged=True,effective_budget_exposure_usd=ex,all_human_reviews_pending=True));print('v6 final audit pass')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--snapshot',action='store_true');a=p.parse_args()
 if a.snapshot:save(HERE/'resume_before.json',snapshot());print('resume snapshot saved')
 else:main()
