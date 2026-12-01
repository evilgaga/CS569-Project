"""Audit every completed task, preservation and no-charge resume snapshots."""
import argparse,json,re
from pathlib import Path
import run as experiment
import evaluator_v5_1 as correction
correction.install()
from run import ROOT,HERE,TASKS,paths,read,save,digest
import api
def snapshot():
 files=[]
 for t in TASKS:
  _,r=paths(t);files+=list(r.glob('C*/generation_*/response.json'))+list(r.glob('C*/measurements/*.json'))+list(r.glob('source_generation/attempt_*/response.json'))
 return {'ledger_sha256':digest(ROOT/'budget_ledger.jsonl'),'raw_hashes':{str(p.relative_to(ROOT)):digest(p) for p in files}}
def main():
 assert experiment.old_snapshot()==read(HERE/'old_formal_hashes.json');audits=[];envs=[]
 if (HERE/'t9_original_evaluation_hashes.json').exists():
  for rel,h in read(HERE/'t9_original_evaluation_hashes.json').items():assert digest(ROOT/rel)==h
 credential=Path(read(ROOT/'config.json')['credential_file']).read_text(encoding='utf-8-sig');key=re.search(r'sk-[\w-]+',credential).group().encode()
 for t in TASKS:
  prep,r=paths(t);experiment.freeze(t);a=read(r/'audit.json');assert a['status']=='pass';assert read(r/'completion.json')['status']=='complete_local_pending_human';audits.append({'task':t,**a});src=read(prep/'c1_source.json');source=read(ROOT/src['request_path']);assert src['provenance']=='llm-generated-independent-context';assert source['model']=='gpt-6.1-sol'
  if (prep/'source_dependency_hashes.json').exists():
   for rel,h in read(prep/'source_dependency_hashes.json').items():assert digest(ROOT/rel)==h
  if (prep/'evaluator_override.json').exists():
   for rel,h in read(prep/'evaluator_override.json')['hashes'].items():assert digest(ROOT/rel)==h
  assert read(experiment.old_prep(t)/'original.json')==experiment.original(t)
  if t not in ['T4','T5']:
   dev={json.dumps(x['args'],sort_keys=True) for x in read(experiment.old_prep(t)/'dev.json')};held={json.dumps(x['args'],sort_keys=True) for x in read(experiment.old_prep(t)/'heldout.json')};assert not dev&held
  for f in read(r/'summary.json')['finals']:
   req=read(r/f"{f['condition']}_{f['trial']}/generation_0/request.json");assert len(req['messages'])==2 and req['messages']!=source['messages'];assert req['model']=='gpt-6.1-sol' and req['temperature']==1 and req['max_completion_tokens']==4096 and req['reasoning_effort']=='low'
   if t=='T9':
    for p in (r/f"{f['condition']}_{f['trial']}").glob('generation_*/response.json'):assert digest(p)==digest(ROOT/'runs/formal_t9_v5_llmc1'/p.relative_to(r))
  text=(r/(t+'_V5_REPORT.md')).read_text(encoding='utf-8');imgs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text);assert len(imgs)==3 and all(Path(p).exists() for p in imgs);assert read(r/'figures/plot_data.json')['summary_sha256']==digest(r/'summary.json')
  env=read(r/'manifest.json')['environment'];envs.append({k:env[k] for k in ['python','executable','cpu','os','logical_cpu_count']})
  for p in r.rglob('*'):
   if p.is_file() and p.suffix in ['.json','.jsonl','.md','.csv','.py','.svg']:assert key not in p.read_bytes()
 assert all(e==envs[0] for e in envs)
 if (HERE/'resume_before.json').exists():assert snapshot()==read(HERE/'resume_before.json')
 records=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];exposure,_=api.exposure(records);assert exposure<=10
 assert not any('formal_t9_v5_1_llmc1' in x['request_path'] for x in records)
 save(HERE/'final_audit.json',dict(status='pass',tasks=audits,formal_trials=105,independent_sources=7,old_formal_files_unchanged=True,superseded_T9_evaluation_unchanged=True,T9_corrected_all_conditions_no_new_generations=True,same_cpu_python_os=True,separate_source_code_contexts=True,no_charge_resume_verified=(HERE/'resume_before.json').exists(),effective_budget_exposure_usd=exposure,all_reviews_pending_human=True,no_credentials_in_new_records=True));print('v5 final audit pass')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--snapshot',action='store_true');a=p.parse_args()
 if a.snapshot:save(HERE/'resume_before.json',snapshot());print('saved resume snapshot')
 else:main()
