"""Independent candidate bundles, committed LLM selection, one implementation/trial."""
import argparse,ast,copy,csv,hashlib,importlib.util,json,os,random,re,statistics,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import engine as shared
import psutil
import transport
read,save,digest=shared.read,shared.save,shared.digest
spec=importlib.util.spec_from_file_location('v6_tasks',ROOT/'v5/tasks.py');tasks=importlib.util.module_from_spec(spec);spec.loader.exec_module(tasks)
TASKS=['T6','T9','T10'];ARMS=['D3','S1','M3']
PROFILE={'T6':'Lengths 100 and 10000. Both repeated-block strings and strings with no short restoring period matter. Exact Unicode equality.','T9':'Two prefixes each of lengths 30 or 300. Both shared small alphabets and disjoint alphabets matter. Prefix lengths may differ on correctness tests.','T10':'Lengths 100 and 10000. Random values with duplicates, strictly decreasing inputs, and strictly increasing inputs all matter.'}
def paths(t):return HERE/'prepared'/t,ROOT/'runs'/f'formal_{t.lower()}_v6_multicandidate'
def original(t):return next(x for x in read(ROOT/'evidence/selected_tasks.json') if x['task_id']==tasks.TASKS[t]['mbpp_id'])
def previous(t):return ROOT/'runs'/('formal_t9_v5_1_llmc1' if t=='T9' else f'formal_{t.lower()}_v5_llmc1')
def old_snapshot():return {str(p.relative_to(ROOT)):digest(p) for r in (ROOT/'runs').glob('formal_*') if '_v6_' not in r.name for p in r.rglob('*') if p.is_file()}
def child(t,code,mode,**kw):
 c=read(paths(t)[0]/'config.json');p=dict(task=t,function=tasks.TASKS[t]['function'],code=code,mode=mode,**kw);timeout=c['correctness_timeout_seconds'] if mode=='test' else c['benchmark_timeout_seconds']
 with tempfile.TemporaryDirectory(prefix='analogy_v6_') as td:
  ip=Path(td)/'in.json';ip.write_text(json.dumps(p),encoding='utf-8');op=Path(td)/'out.json';ep=Path(td)/'err.txt';clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','PATH','COMSPEC','PATHEXT'}}
  with ip.open('rb') as inp,op.open('wb') as out,ep.open('wb') as err:
   proc=subprocess.Popen([sys.executable,'-I',str(ROOT/'v5/evaluator_v5_1/worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=inp,stdout=out,stderr=err,env=clean);start=time.monotonic();reason=None
   while proc.poll() is None:
    if time.monotonic()-start>timeout:reason='timeout'
    try:
     if psutil.Process(proc.pid).memory_info().rss>c['memory_limit_mib']*1048576:reason='memory_limit'
    except psutil.NoSuchProcess:pass
    if reason:proc.kill();proc.wait();break
    time.sleep(.02)
  if reason:return dict(status=reason,timeout_seconds=timeout,memory_limit_mib=c['memory_limit_mib'])
  try:return json.loads(op.read_text(encoding='utf-8'))
  except Exception:return dict(status='worker_failure',exit_code=proc.returncode,stderr=ep.read_text(errors='replace')[:1200])
def evaluate(t,code,held=False):return child(t,code,'test',cases=read(paths(t)[0]/('heldout.json' if held else 'dev.json')),original_tests=[] if held else original(t)['test_list'])
def parse_json(response):
 text=shared.response_text(response);blocks=re.findall(r'```json\s*\n(.*?)```',text,re.S|re.I)
 if len(blocks)!=1:raise ValueError('Expected exactly one JSON block')
 return json.loads(blocks[0])
def parse_code(t,response):
 blocks=re.findall(r'```(?:python|py)\s*\n(.*?)```',shared.response_text(response),re.S|re.I)
 if len(blocks)!=1:raise ValueError('Expected one Python block')
 code=blocks[0].strip()+'\n';tree=ast.parse(code)
 if not any(isinstance(n,ast.FunctionDef) and n.name==tasks.TASKS[t]['function'] for n in tree.body):raise ValueError('Missing task entrypoint')
 return code
def public(t):return 'Task: '+original(t)['text']+'\nInterface: '+tasks.TASKS[t]['interface']+'\nContract: '+tasks.TASKS[t]['contract']+'\nPublic examples:\n'+'\n'.join(original(t)['test_list'])+'\nPublic workload profile (no actual inputs or timing): '+PROFILE[t]
def prepare(t):
 prep,r=paths(t)
 if (r/'input_manifest.json').exists():verify(t,False);print(t,'already prepared');return
 if not (HERE/'old_formal_hashes.json').exists():save(HERE/'old_formal_hashes.json',old_snapshot())
 c=copy.deepcopy(read(ROOT/'config.json'));idx=int(t[1:]);c.update(version='v6-multicandidate',task=t,mbpp_id=tasks.TASKS[t]['mbpp_id'],conditions=ARMS,trials=5,candidates=3,selector_repair_budget=0,source_format_repairs=1,correctness_timeout_seconds=15,benchmark_timeout_seconds=15,dev_seed=60000+idx,heldout_seed=70000+idx,benchmark_seed=80000+idx,selection_seed=90000+idx,order_seed=100000+idx)
 for k in ['workloads','distributions','source_seed']:c.pop(k,None)
 save(prep/'config.json',c);save(prep/'task.json',tasks.TASKS[t]);save(prep/'original.json',original(t));save(prep/'strategy_catalog.json',tasks.TASKS[t]['catalog']);dev=tasks.cases(t,c['dev_seed']);held=tasks.cases(t,c['heldout_seed'],True);seen={json.dumps(x['args'],sort_keys=True) for x in dev}
 for text in original(t)['test_list']:
  call=ast.parse(text).body[0].test.left;seen.add(json.dumps([ast.literal_eval(x) for x in call.args],sort_keys=True))
 held=[x for x in held if json.dumps(x['args'],sort_keys=True) not in seen];save(prep/'dev.json',dev);save(prep/'heldout.json',held)
 workloads=tasks.workloads(t,c['benchmark_seed'])
 for w in workloads:
  if t=='T6' and w['size']==100:w['batch']=100
 save(prep/'workloads.json',workloads);order=[dict(condition=a,trial=i) for a in ARMS for i in range(1,6)];random.Random(c['order_seed']).shuffle(order);save(prep/'order.json',order);rng=random.Random(c['selection_seed']);sampling=[]
 for i in range(1,6):
  display=[0,1,2];rng.shuffle(display);sampling.append(dict(trial=i,single_index=rng.randrange(3),multi_display_indices=display))
 save(prep/'sampling.json',sampling)
 validation=dict(kind='handwritten_not_model',oracle=tasks.checks(t),dev=evaluate(t,tasks.TASKS[t]['probe']),heldout=evaluate(t,tasks.TASKS[t]['probe'],True),heldout_exact_dev_disjoint=True);assert validation['dev']['status']==validation['heldout']['status']=='pass';validation['wrong_rejected']=evaluate(t,f"def {tasks.TASKS[t]['interface']}:\n return -12345\n")['status']!='pass';assert validation['wrong_rejected'];save(prep/'validation.json',validation)
 cal=[]
 for w in workloads:
  q=child(t,tasks.TASKS[t]['probe'],'timing',workload=w,repeats=5);assert q['status']=='pass';cal.append(dict(workload=w['id'],timing=q))
 save(prep/'calibration.json',dict(kind='handwritten_not_model',rows=cal))
 core=[HERE/'run.py',HERE/'transport.py',HERE/'PROTOCOL.md',HERE/'selftest.py',ROOT/'config.json',ROOT/'engine.py',ROOT/'v5/tasks.py',ROOT/'v5/evaluator_v5_1/worker.py',ROOT/'v5/evaluator_v5_1/base_policy.py',HERE/'old_formal_hashes.json',*prep.glob('*.json')]
 save(r/'input_manifest.json',dict(version='v6-input-source-stage',environment=shared.env(),utc=shared.now(),hashes={str(p.relative_to(ROOT)):digest(p) for p in core}));print(t,'prepared, independent oracle and calibration pass',flush=True)
def verify(t,formal=True):
 _,r=paths(t)
 for name in ['input_manifest.json']+(['manifest.json'] if formal else []):
  for rel,h in read(r/name)['hashes'].items():assert digest(ROOT/rel)==h,'Frozen drift '+rel
def source_messages(t):
 return [dict(role='system',content='You generate analogy-source candidates for an experiment in a fresh context. You never write target code or receive generated code, hidden tests, measured performance, or previous source examples.'),dict(role='user',content=public(t)+'\nGenerate exactly THREE distinct computing-domain source mechanisms from different computing subsystems/processes. They must offer meaningfully different computational decisions or state representations, not three names for one algorithm. Each must plausibly map to this task. Do not hide already-solved target output in an artificial encoding. Provide no target code. Return exactly one fenced JSON object with candidates: a list of exactly 3 objects. Each object has string fields source_domain (computing), title, description, core_mechanism, mapping_rationale. Each description must be 45–65 whitespace-delimited words with Objects: ... Relations: ... Actions: ... . Only description/title/ID reach the code model. core_mechanism <=70 words; mapping_rationale <=80 words. Be candid about mechanisms; no claims of measured advantage. The first valid set will be used without outcome-based resampling.')]
def parse_sources(response,t,i):
 obj=parse_json(response);cs=obj.get('candidates') if isinstance(obj,dict) else None
 if not isinstance(cs,list) or len(cs)!=3:raise ValueError('Need three candidates')
 for j,s in enumerate(cs):
  if not isinstance(s,dict):raise ValueError('Candidate must be object')
  if any(not isinstance(s.get(k),str) or not s[k].strip() for k in ['source_domain','title','description','core_mechanism','mapping_rationale']):raise ValueError('Source missing string fields')
  if s['source_domain'].lower().strip()!='computing':raise ValueError('Need computing domain')
  wc=len(s['description'].split())
  if not 45<=wc<=65 or not all(k in s['description'] for k in ['Objects:','Relations:','Actions:']):raise ValueError(f'Source {j+1} description length/format {wc}')
  if len(s['core_mechanism'].split())>70 or len(s['mapping_rationale'].split())>80:raise ValueError('Metadata too long')
  s.update(id=f'{t}_B{i}_A{j+1}',word_count=wc,provenance='independent_LLM_generated_candidate')
 return cs
def sources(t):
 verify(t,False);prep,r=paths(t)
 for i in range(1,6):
  p=prep/f'bundles/{i}.json'
  if p.exists():continue
  initial=source_messages(t);msgs=initial
  for attempt in range(2):
   folder=r/'source_generation'/f'bundle_{i}'/f'attempt_{attempt}';response=transport.api_call(folder,msgs)
   try:cs=parse_sources(response,t,i);break
   except (ValueError,TypeError) as e:
    save(folder/'validation.json',dict(status='source_format_failure',error=str(e)))
    if attempt or not response.get('choices'):save(r/'source_generation'/f'bundle_{i}'/'failure.json',dict(status='source_generation_failure',error=str(e)));raise RuntimeError('No valid source bundle; no manual fallback')
    msgs=initial+[dict(role='assistant',content=shared.response_text(response)),dict(role='user',content='One format-only repair: '+str(e)+'. Preserve the same three source mechanisms. Fix formatting/word limits only.')]
  save(p,dict(task=t,bundle=i,candidates=cs,request_path=str((folder/'request.json').relative_to(ROOT)),response_path=str((folder/'response.json').relative_to(ROOT)),response_sha256=digest(folder/'response.json'),format_repair=attempt));print(t,'source bundle',i,'saved',flush=True)
def packet(t,a,i):
 if a=='D3':return []
 cs=read(paths(t)[0]/f'bundles/{i}.json')['candidates'];s=read(paths(t)[0]/'sampling.json')[i-1];ids=[s['single_index']] if a=='S1' else s['multi_display_indices']
 return [{k:cs[j][k] for k in ['id','title','description']} for j in ids]
def selection_messages(t,a,i):
 desc=public(t)+'\n'
 if a=='D3':desc+='No source analogy is supplied. Propose THREE meaningfully different correct implementation strategies (not renamed versions), assign IDs P1,P2,P3, compare them, and select one.'
 else:desc+='Source candidate(s):\n'+json.dumps(packet(t,a,i),ensure_ascii=False)+'\nCompare EVERY supplied source. Select one whose distinctive computational core can coherently produce the required result efficiently, or declare UNMAPPABLE if none fits. The eventual code MUST realize the selected core, not merely mention it. Do not pick by title, position or familiarity alone. No unrelated fallback code.'
 desc+='\nCommit your selection BEFORE any implementation. Do not output Python code. Give concise design evidence, not private reasoning. Compare exact structural/contract fit, anticipated time and auxiliary-space complexity, CPython/library overhead, applicability to EACH public workload family, and unnecessary work. Costs are predictions, not measurements. Output exactly one fenced JSON object with status (SELECTED or UNMAPPABLE), selected_id (empty if unmappable), evaluations (list of objects with id, mechanism, fit_reason, time_complexity, space_complexity, python_cost, applicable_regimes, rejection_or_advantage; each string <=60 words), ranking (list of all evaluated IDs best first), selection_reason (<=120 words), selected_core (<=80 words), mapping (<=120 words), plan (<=120 words). D3 must evaluate exactly P1/P2/P3; source arms exactly their supplied IDs. SELECTED ID must be first in ranking. UNMAPPABLE requires a substantive incompatibility reason. No implementation or tests.'
 return [dict(role='system',content='You are the code-writing model in the selection stage. Select using the public contract and cost analysis only. Your committed selected strategy/core cannot change after tests. Predictions may be wrong; do not fabricate benchmarks.'),dict(role='user',content=desc)]
def parse_selection(t,a,i,response):
 text=shared.response_text(response)
 if re.search(r'```(?:python|py)\b',text,re.I):raise ValueError('Selection stage must not output code')
 q=parse_json(response);required=['selected_id','selection_reason','selected_core','mapping','plan']
 if not isinstance(q,dict) or q.get('status') not in ['SELECTED','UNMAPPABLE'] or any(not isinstance(q.get(k),str) for k in required):raise ValueError('Bad selection fields')
 ev=q.get('evaluations');ids=['P1','P2','P3'] if a=='D3' else [s['id'] for s in packet(t,a,i)]
 if not isinstance(ev,list) or len(ev)!=len(ids) or any(not isinstance(x,dict) for x in ev) or {x.get('id') for x in ev}!=set(ids):raise ValueError('Evaluate every candidate exactly once')
 for e in ev:
  for k in ['mechanism','fit_reason','time_complexity','space_complexity','python_cost','applicable_regimes','rejection_or_advantage']:
   if not isinstance(e.get(k),str) or not e[k].strip() or len(e[k].split())>60:raise ValueError('Bad comparative evaluation '+k)
 if not isinstance(q.get('ranking'),list) or len(q['ranking'])!=len(ids) or set(q['ranking'])!=set(ids):raise ValueError('Invalid complete ranking')
 for k,limit in [('selection_reason',120),('selected_core',80),('mapping',120),('plan',120)]:
  if len(q[k].split())>limit:raise ValueError('Selection length limit '+k)
 if q['status']=='SELECTED':
  if q['selected_id']!=q['ranking'][0] or not q['selected_core'].strip() or not q['plan'].strip():raise ValueError('Invalid committed winner')
 elif a=='D3' or q['selected_id'] or not q['selection_reason'].strip():raise ValueError('Invalid UNMAPPABLE')
 return q
def freeze(t):
 verify(t,False);prep,r=paths(t);p=r/'manifest.json'
 if p.exists():verify(t);return
 assert all((prep/f'bundles/{i}.json').exists() for i in range(1,6));assert (prep/'source_review.json').exists()
 for a in ARMS:
  for i in range(1,6):save(prep/f'selector_prompts/{a}_{i}.json',selection_messages(t,a,i))
 files=[*prep.rglob('*.json'),*(r/'source_generation').rglob('*.json')];hashes=read(r/'input_manifest.json')['hashes']|{str(p.relative_to(ROOT)):digest(p) for p in files};save(p,dict(version='v6-multicandidate',utc=shared.now(),environment=shared.env(),hashes=hashes,source_bundles_per_task=5,source_candidates_per_bundle=3))
def trial(t,a,i):
 prep,r=paths(t);folder=r/f'{a}_{i}';final=folder/'final.json'
 if final.exists():return read(final)
 initial=read(prep/f'selector_prompts/{a}_{i}.json');response=transport.api_call(folder/'selection',initial)
 try:q=parse_selection(t,a,i,response)
 except (ValueError,TypeError,SyntaxError) as e:
  f=dict(task=t,condition=a,trial=i,correct=False,outcome='selection_or_format_failure',code_generated=False,selected_id=None,code_repair=0,error=str(e),utc=shared.now());save(final,f);print(t,folder.name,f['outcome'],flush=True);return f
 if (folder/'selection.json').exists():assert read(folder/'selection.json')==q
 else:save(folder/'selection.json',q)
 if (folder/'selection_commit.json').exists():
  commit=read(folder/'selection_commit.json');assert commit['selection_sha256']==digest(folder/'selection.json') and commit['raw_response_sha256']==digest(folder/'selection/response.json') and commit['selected_id']==q['selected_id']
 else:save(folder/'selection_commit.json',dict(selection_sha256=digest(folder/'selection.json'),raw_response_sha256=digest(folder/'selection/response.json'),selected_id=q['selected_id'],utc=shared.now()))
 if q['status']=='UNMAPPABLE':
  f=dict(task=t,condition=a,trial=i,correct=False,outcome='unmappable',code_generated=False,selected_id=None,code_repair=0,selection=q,heldout={'status':'not_run'},utc=shared.now());save(final,f);print(t,folder.name,'unmappable',flush=True);return f
 prompt='Implement ONLY the committed winner '+q['selected_id']+'. Preserve the complete task contract and committed plan. '+('The selected strategy may use any correct optimization.' if a=='D3' else 'Implement the selected source DISTINCTIVE core in task-relevant executable computation. Generic scanning/comparison, source vocabulary, unused or vacuous wrappers are insufficient. You may optimize operations/library use while preserving that core. Do not switch to another source or unrelated fallback.')+' Write a short plan <=120 words then exactly one fenced Python code block, complete implementation/imports, no tests or top-level examples. No benchmark/held-out feedback is available.'
 msgs=initial+[dict(role='assistant',content=shared.response_text(response)),dict(role='user',content=prompt)];code=None;first=None;dev=None
 for attempt in range(2):
  answer=transport.api_call(folder/f'generation_{attempt}',msgs)
  try:code=parse_code(t,answer);dev=evaluate(t,code)
  except (ValueError,SyntaxError) as e:code=None;dev=dict(status='parse_failure',error=str(e))
  if first is None:first=dev
  save(folder/f'dev_{attempt}.json',dev)
  if code:(folder/f'candidate_{attempt}.py').write_text(code,encoding='utf-8')
  if dev['status']=='pass' or answer.get('error'):break
  msgs=initial+[dict(role='assistant',content=shared.response_text(response)),dict(role='user',content=prompt),dict(role='assistant',content=shared.response_text(answer) if answer.get('choices') else ''),dict(role='user',content='One development-only code repair. Keep the SAME selected ID and core/strategy. Feedback:\n'+json.dumps(dev)+'\nReturn complete repaired Python block; no source switching, no new selection.')]
 held=evaluate(t,code,True) if code else {'status':'not_run'};correct=dev['status']=='pass' and held['status']=='pass';save(folder/'heldout.json',held)
 if code:(folder/'final.py').write_text(code,encoding='utf-8')
 f=dict(task=t,condition=a,trial=i,correct=correct,outcome='code_correct' if correct else 'code_not_verified' if code else 'generation_or_parse_failure',code_generated=code is not None,selected_id=q['selected_id'],source_id=None if a=='D3' else q['selected_id'],selection=q,code_repair=attempt,initial_dev=first,final_dev=dev,heldout=held,kind='real',config_version='v6-multicandidate',utc=shared.now());save(final,f);print(t,folder.name,f['outcome'],'repair',attempt,flush=True);return f
def measure(t):
 prep,r=paths(t)
 for item in read(prep/'order.json'):
  folder=r/f"{item['condition']}_{item['trial']}";f=read(folder/'final.json')
  if not f['correct']:continue
  for w in read(prep/'workloads.json'):
   p=folder/'measurements'/f"{w['id']}.json"
   if p.exists():continue
   code=(folder/'final.py').read_text(encoding='utf-8');save(p,dict(task=t,condition=f['condition'],trial=f['trial'],workload={k:v for k,v in w.items() if k not in ['args','expected']},timing=child(t,code,'timing',workload=w,repeats=5),memory=child(t,code,'memory',workload=w),source_sha256=digest(folder/'final.py'),evaluator_version='v5.1-safe-getitem',utc=shared.now()))
  print(t,'measured',folder.name,flush=True)
def summarize(t):
 prep,r=paths(t);fs=[read(r/f'{a}_{i}/final.json') for a in ARMS for i in range(1,6)];rows=[]
 for f in fs:
  for w in read(prep/'workloads.json'):
   p=r/f"{f['condition']}_{f['trial']}"/'measurements'/f"{w['id']}.json";m=read(p) if p.exists() else None;rows.append(dict(task=t,condition=f['condition'],trial=f['trial'],selected_id=f.get('selected_id'),source_id=f.get('source_id'),correct=f['correct'],outcome=f['outcome'],code_repair=f['code_repair'],workload=w['id'],size=w['size'],distribution=w['distribution'],median_ns=m['timing'].get('median_ns') if m else None,peak_mib=m['memory'].get('peak_mib') if m else None,timing_status=m['timing']['status'] if m else 'not_run',memory_status=m['memory']['status'] if m else 'not_run'))
 for row in rows:
  bs=[v['median_ns'] for v in rows if v['condition']=='D3' and v['workload']==row['workload'] and v['median_ns'] is not None];b=statistics.median(bs) if bs else None;row.update(d3_baseline_ns=b,speedup=b/row['median_ns'] if b and row['median_ns'] else None)
 agg=[]
 for w in read(prep/'workloads.json'):
  for a in ARMS:
   rr=[x for x in rows if x['condition']==a and x['workload']==w['id']];q=dict(workload=w['id'],size=w['size'],distribution=w['distribution'],condition=a,measured=sum(x['median_ns'] is not None for x in rr))
   for k in ['median_ns','peak_mib','speedup']:
    vs=[x[k] for x in rr if x[k] is not None];q[k]=statistics.median(vs) if vs else None
   agg.append(q)
 counts={a:dict(correct=sum(f['correct'] for f in fs if f['condition']==a),unmappable=sum(f['outcome']=='unmappable' for f in fs if f['condition']==a),failed=sum(not f['correct'] and f['outcome']!='unmappable' for f in fs if f['condition']==a),repairs=sum(f['code_repair'] for f in fs if f['condition']==a)) for a in ARMS};save(r/'summary.json',dict(task=t,version='v6-multicandidate',counts=counts,finals=fs,rows=rows,aggregated=agg));(r/'results.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='utf-8')
 with (r/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(t,counts,flush=True)
def execute(t):
 idx=TASKS.index(t)
 if idx:assert read(paths(TASKS[idx-1])[1]/'completion.json')['status']=='complete_local_pending_human'
 freeze(t)
 for x in read(paths(t)[0]/'order.json'):trial(t,x['condition'],x['trial'])
 measure(t);summarize(t)
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','sources','run','summarize','verify']);p.add_argument('--task',required=True,choices=TASKS);a=p.parse_args()
 {'prepare':prepare,'sources':sources,'run':execute,'summarize':summarize,'verify':verify}[a.command](a.task)
if __name__=='__main__':main()
