"""Export primary-only results and separate blinded/source-visible review interfaces."""
import collections,csv,json
from pathlib import Path
import evaluator_v5_1 as correction
correction.install()
from run import ROOT,HERE,TASKS,paths,read,save,digest
def csvout(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and any(any(k.startswith('human_') for k in r) for r in rows):
  with p.open(encoding='utf-8-sig',newline='') as f:prior=list(csv.DictReader(f))
  index={(x.get('task'),x.get('implementation',x.get('blind_id')),x.get('code_file')):x for x in prior}
  for r in rows:
   old=index.get((r.get('task'),r.get('implementation',r.get('blind_id')),r.get('code_file')),{} )
   for k in r:
    if k.startswith('human_') or k in ['reviewer','review_date']:
     if old.get(k):r[k]=old[k]
 with p.open('w',newline='',encoding='utf-8-sig') as f:
  keys=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def main():
 results=[];mechanisms=[];novelty=[];counts=collections.Counter();measurements=0;samples=0
 for t in TASKS:
  _,r=paths(t);s=read(r/'summary.json');scores=read(r/'review/scores.json');keys=read(r/'review/private_key.json');refs=[x['blind_id'] for x in keys if x['implementation'].startswith('C0_') and read(r/x['implementation']/'final.json')['correct']];save(r/'review/blind/reference_ids.json',refs)
  for row in s['rows']:results.append({**row,'primary_run':str(r),'evaluation_version':s.get('evaluator_version','v2-unchanged' if t in ['T4','T5'] else 'v5-task-specific')})
  for x in scores:
   p=r/x['implementation']/'final.py'
   if p.exists():
    if not x.get('key_code_verbatim'):x['review_code_locator']=x['key_code']
    x['key_code']=p.read_text(encoding='utf-8');x['key_code_verbatim']=True;x['source_file']=str(p);x['source_sha256']=digest(p)
   mechanisms.append(dict(task=t,implementation=x['implementation'],source_id=x['source_id'],correct=x['correct'],core_relation_present=x['core_relation_present'],provisional_reliability=x['mechanism_adherence'],evidence_file=str(r/'review/scores.json'),code_file=str(p) if p.exists() else '',human_reliability='',human_reason='',reviewer='',review_date=''))
   counts['correct_code']+=x['correct'];counts['C1_true']+=x['condition']=='C1' and x['mechanism_adherence'] is True;counts['C2_true']+=x['condition']=='C2' and x['mechanism_adherence'] is True;counts['C2_false']+=x['condition']=='C2' and x['mechanism_adherence'] is False;counts['C2_uncertain']+=x['condition']=='C2' and x['mechanism_adherence'] is None;counts['C2_NA']+=x['condition']=='C2' and x['mechanism_adherence']=='N/A'
  save(r/'review/scores.json',scores)
  by_id={x['blind_id']:x for x in read(r/'review/blind_strategy_inventory.json')}
  for x in keys:
   b=x['blind_id'];item=by_id[b];passed=next(v['correct'] for v in scores if v['implementation']==x['implementation']);novelty.append(dict(task=t,blind_id=b,is_reference=b in refs,passed_final_tests=passed,code_file=str(r/'review/blind'/(b+'.py')),catalog_file=str(r/'review/blind/catalog.json'),provisional_strategy=item['strategy'],human_strategy='',human_novelty='',human_reason='',reviewer=''))
  ms=[read(p) for p in r.glob('C*/measurements/*.json')];measurements+=len(ms)
  for m in ms:
   if m['timing']['status']=='pass':samples+=len(m['timing']['samples'])
   else:counts['timing_phase_failures']+=1
   if m['memory']['status']!='pass':counts['memory_phase_failures']+=1
  for f in s['finals']:
   counts['unmappable']+=f['outcome']=='unmappable';counts['heldout_timeout']+=f['heldout']['status']=='timeout'
 csvout(HERE/'all_task_results.csv',results);(HERE/'all_task_results.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in results),encoding='utf-8');csvout(HERE/'human_mechanism_review.csv',mechanisms);csvout(HERE/'blind_novelty_review.csv',novelty);save(HERE/'primary_result_counts.json',dict(counts,formal_trials=105,result_rows=len(results),measurement_records=measurements,raw_timing_samples=samples,human_review_status='all provisional',primary_T9='v5.1 correction, existing outputs reused'))
 print(dict(counts));print('rows',len(results),'measurements',measurements,'raw timing samples',samples)
if __name__=='__main__':main()
