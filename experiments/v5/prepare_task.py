"""Pre-source resource choice for new tasks only; never changes formal inputs."""
import argparse,json
import run
from run import HERE,paths,old_prep,read,save,digest
def main(t):
 prep,r=paths(t)
 if (r/'source_generation/manifest.json').exists() or (r/'manifest.json').exists():run.freeze(t) if (r/'manifest.json').exists() else None;print('already source/formal frozen; no changes');return
 run.prepare(t)
 save(prep/'fixed_distant_assignments.json',[dict(task=t,trial=i,source_id=run.backend.distant(t,i)['id'],description=run.backend.distant(t,i)['description']) for i in range(1,6)])
 save(prep/'source_dependency_hashes.json',{str(p.relative_to(run.ROOT)):digest(p) for p in [run.ROOT/'prepared/samples.json',run.ROOT/'sources.json']})
 if t=='T5':
  p=prep/'source_generator_prompt.json';messages=read(p);messages[1]['content']=messages[1]['content'].replace('Write a function to search an element in the given array by using binary search.','Write a function to determine whether an element occurs in a sorted array.');save(p,messages)
  save(prep/'source_prompt_clarification.json',dict(original_text_archived=True,explicit_binary_search_strategy_removed_for_source_generator=True,function_name_retained_as_required=True,selected_before_source_generation=True))
 if t not in ['T4','T5']:
  # New splits must not expose a held-out input through development repair feedback.
  dev=read(old_prep(t)/'dev.json');held=read(old_prep(t)/'heldout.json');seen={json.dumps(x['args'],ensure_ascii=False,sort_keys=True) for x in dev};unique=[x for x in held if json.dumps(x['args'],ensure_ascii=False,sort_keys=True) not in seen];save(old_prep(t)/'heldout.json',unique)
  result=run.evaluate(t,run.definition(t)['probe'],True);assert result['status']=='pass';save(prep/'heldout_split_audit.json',dict(selected_before_source=True,removed_development_duplicates=len(held)-len(unique),heldout_cases=len(unique),exact_args_disjoint=True,fixture_validation=result))
  # Uniform across all conditions, selected before the source or code is generated.
  for p in [old_prep(t)/'config.json',prep/'config.json']:
   c=read(p);c['benchmark_timeout_seconds']=15;save(p,c)
  if t=='T6':
   p=old_prep(t)/'workloads.json';workloads=read(p)
   for w in workloads:
    if w['size']==100:w['batch']=100
   save(p,workloads);cal=[]
   for w in workloads:
    result=run.child(t,run.definition(t)['probe'],'timing',workload=w,repeats=5);assert result['status']=='pass';cal.append(dict(workload=w['id'],batch=w['batch'],timing=result))
   save(prep/'pre_source_batch_calibration.json',dict(kind='handwritten_not_model',rows=cal))
  save(prep/'resource_choice.json',dict(benchmark_timeout_seconds=15,correctness_timeout_seconds=15,selected_before_any_source_or_code=True,reason='Bound slow implementations while measuring five repeats; identical rule for every condition. Original T4/T5 keep their prior 60s budget.',preparation_script_sha256=digest(HERE/'prepare_task.py')))
 print(t,'pre-source configuration ready')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',required=True);main(p.parse_args().task)
