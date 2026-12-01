"""Versioned safe __getitem__ correction; reuse generations, never edit frozen v5 core."""
import argparse,copy,csv,inspect,json,shutil,sys
from pathlib import Path
import run as experiment
from run import ROOT,HERE,read,save,digest
VERSION='v5.1-safe-getitem'
POLICY=HERE/'evaluator_v5_1'
_paths=experiment.paths;_child=experiment.backend.child;_freeze=experiment.freeze
def paths(t):
 p,r=_paths(t)
 if t=='T9' and (HERE/'primary_evaluation_T9.json').exists():return p,ROOT/'runs/formal_t9_v5_1_llmc1'
 return p,r
def corrected_child(t,code,mode,**kw):
 if t not in ['T9','T10']:return _child(t,code,mode,**kw)
 # Same isolated process, resource policy and validation. Only policy module differs.
 ns=dict(vars(experiment.backend));src=inspect.getsource(_child).replace("str(HERE/'worker.py')","str(HERE/'evaluator_v5_1/worker.py')")
 exec(src,ns);return ns['child'](t,code,mode,**kw)
def freeze(t):
 _freeze(t)
 if t not in ['T9','T10']:return
 _,r=paths(t);p=r/'manifest.json';m=read(p)
 if m.get('evaluator_version')==VERSION:return
 for f in [HERE/'evaluator_v5_1.py',POLICY/'worker.py',POLICY/'base_policy.py']:m['hashes'][str(f.relative_to(ROOT))]=digest(f)
 m.update(evaluator_version=VERSION,evaluator_change='Allow explicit __getitem__ method reference; all other private attributes remain forbidden.')
 save(p,m)
def install():
 experiment.paths=paths;experiment.backend.child=corrected_child;experiment.freeze=freeze
def annotate(t):
 _,r=paths(t);p=r/'summary.json';s=read(p);s['evaluator_version']=VERSION
 for f in s['finals']:f['evaluator_version']=VERSION
 for row in s['rows']:row['evaluator_version']=VERSION
 save(p,s);save(r/'implementation_results.json',s['finals']);(r/'results.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in s['rows']),encoding='utf-8')
 with (r/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(s['rows'][0]));w.writeheader();w.writerows(s['rows'])
 for f in s['finals']:
  p=r/f"{f['condition']}_{f['trial']}"/'final.json';save(p,f)
 for p in r.glob('C*/measurements/*.json'):
  m=read(p);m['evaluator_version']=VERSION;save(p,m)
def correct_t9():
 old=_paths('T9')[1];assert (old/'summary.json').exists()
 snapshot=HERE/'t9_original_evaluation_hashes.json'
 if not snapshot.exists():save(snapshot,{str(p.relative_to(ROOT)):digest(p) for p in old.rglob('*') if p.is_file()})
 else:
  for rel,h in read(snapshot).items():assert digest(ROOT/rel)==h
 save(HERE/'primary_evaluation_T9.json',dict(primary_run='runs/formal_t9_v5_1_llmc1',supersedes_evaluation_only='runs/formal_t9_v5_llmc1',reason='False rejection of Counter.__getitem__ as reflection; corrected all 15 implementations, no new generations.'))
 prep,new=paths('T9');new.mkdir(exist_ok=True)
 if not (new/'source_generation').exists():shutil.copytree(old/'source_generation',new/'source_generation')
 for folder in sorted(old.glob('C[012]_*')):
  target=new/folder.name;target.mkdir(exist_ok=True)
  for p in folder.glob('generation_*'):
   if not (target/p.name).exists():shutil.copytree(p,target/p.name)
 freeze('T9');selected=[]
 for prior in read(old/'summary.json')['finals']:
  name=f"{prior['condition']}_{prior['trial']}";dst=new/name
  if (dst/'final.json').exists():continue
  first=None;chosen=None
  for i in range(prior['selected_generation']+1):
   response=read(dst/f'generation_{i}/response.json')
   try:meta,code=experiment.parse('T9',prior['condition'],response);dev={'status':'unmappable','reason':meta['reason']} if code is None else experiment.evaluate('T9',code)
   except (ValueError,SyntaxError) as e:meta={};code=None;dev={'status':'parse_failure','error':str(e)}
   if first is None:first=dev
   save(dst/f'dev_{i}.json',dev);save(dst/f'mapping_{i}.json',meta)
   if code:(dst/f'candidate_{i}.py').write_text(code,encoding='utf-8')
   chosen=(i,meta,code,dev)
   if dev['status'] in ['pass','unmappable']:break
  i,meta,code,dev=chosen;held=experiment.evaluate('T9',code,True) if code else {'status':'not_run'};save(dst/'heldout.json',held)
  if code:(dst/'final.py').write_text(code,encoding='utf-8')
  f=copy.deepcopy(prior);correct=dev['status']=='pass' and held['status']=='pass';f.update(selected_generation=i,initial_dev=first,final_dev=dev,heldout=held,correct=correct,mapping_metadata=meta,mapping_status=meta.get('mapping_status','PARSE_FAILURE'),code_generated=code is not None,outcome='unmappable' if dev['status']=='unmappable' else 'code_correct_pending_review' if correct else 'code_incorrect' if code else 'generation_or_parse_failure',evaluator_version=VERSION,generation_reused_from=str((old/name).relative_to(ROOT)),prior_selected_generation=prior['selected_generation'],paid_repair_attempts_preserved=prior['selected_generation'],utc=experiment.shared.now())
  save(dst/'final.json',f);selected.append(dict(implementation=name,prior_selected=prior['selected_generation'],corrected_selected=i))
 selected=[dict(implementation=p.parent.name,prior_selected=read(p)['prior_selected_generation'],corrected_selected=read(p)['selected_generation']) for p in new.glob('C*/final.json')]
 save(new/'evaluator_correction.json',dict(version=VERSION,reason='Counter.__getitem__ is a safe mapping method reference, not private-state reflection.',scope='T9 all C0/C1/C2 trials re-evaluated and all correct implementations remeasured',source_and_model_outputs_unchanged=True,new_paid_calls=0,selection='Earliest existing attempt passing corrected development tests; no held-out driven selection.',prior_evaluation=str(old),changed_selection=[x for x in selected if x['prior_selected']!=x['corrected_selected']],historical_paid_repair_count=1))
 experiment.measure('T9');experiment.summarize('T9');annotate('T9');print('T9 corrected evaluation complete; no paid generation')
def prepare(t):
 import prepare_task
 prepare_task.main(t);prep,_=paths(t)
 save(prep/'evaluator_override.json',dict(version=VERSION,hashes={str(p.relative_to(ROOT)):digest(p) for p in [HERE/'evaluator_v5_1.py',POLICY/'worker.py',POLICY/'base_policy.py']}))
 for p in [prep/'config.json',experiment.old_prep(t)/'config.json']:
  c=read(p);c['evaluator_version']=VERSION;save(p,c)
def main():
 install();p=argparse.ArgumentParser();p.add_argument('command',choices=['correct-t9','prepare','source','run','verify']);p.add_argument('--task',default='T9');a=p.parse_args()
 if a.command=='correct-t9':correct_t9()
 elif a.command=='prepare':prepare(a.task)
 elif a.command=='source':experiment.generate_source(a.task)
 elif a.command=='run':experiment.execute(a.task);annotate(a.task)
 else:freeze(a.task);print('corrected frozen hashes verified')
if __name__=='__main__':main()
