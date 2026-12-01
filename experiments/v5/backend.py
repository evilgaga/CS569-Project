import ast,copy,importlib.util,json,os,random,re,subprocess,sys,tempfile,time
from pathlib import Path
import psutil,engine as shared
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('v5tasks',HERE/'tasks.py');tasks=importlib.util.module_from_spec(spec);spec.loader.exec_module(tasks);TASKS=tasks.TASKS
read,save,digest=shared.read,shared.save,shared.digest
def inputs(t):return HERE/'inputs'/t
def distant(t,i):
 sid=next(x['source_id'] for x in read(ROOT/'prepared/samples.json') if x['task']==t and x['trial']==i)
 return next(x for x in read(ROOT/'sources.json') if x['id']==sid)
def parse(t,response):
 blocks=re.findall(r'```(?:python|py)\s*\n(.*?)```',shared.response_text(response),re.S|re.I)
 if len(blocks)!=1:raise ValueError('expected one Python block')
 code=blocks[0].strip()+'\n';tree=ast.parse(code)
 name=TASKS[t]['function'] if t in TASKS else {'T4':'check_expression','T5':'binary_search'}[t]
 if not any(isinstance(n,ast.FunctionDef) and n.name==name for n in tree.body):raise ValueError('missing function')
 return code
def child(t,code,mode,**kw):
 c=read(inputs(t)/'config.json');p=dict(task=t,function=TASKS[t]['function'],code=code,mode=mode,**kw);timeout=c['correctness_timeout_seconds'] if mode=='test' else c['benchmark_timeout_seconds']
 with tempfile.TemporaryDirectory(prefix='analogy_v5_') as td:
  payload=Path(td)/'in.json';payload.write_text(json.dumps(p),encoding='utf-8');out=Path(td)/'out.json';err=Path(td)/'err.txt'
  clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','PATH','COMSPEC','PATHEXT'}}
  with payload.open('rb') as inp,out.open('wb') as stdout,err.open('wb') as stderr:
   proc=subprocess.Popen([sys.executable,'-I',str(HERE/'worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=inp,stdout=stdout,stderr=stderr,env=clean);start=time.monotonic();reason=None
   while proc.poll() is None:
    if time.monotonic()-start>timeout:reason='timeout'
    try:
     if psutil.Process(proc.pid).memory_info().rss>c['memory_limit_mib']*1048576:reason='memory_limit'
    except psutil.NoSuchProcess:pass
    if reason:proc.kill();proc.wait();break
    time.sleep(.02)
  if reason:return dict(status=reason,timeout_seconds=timeout,memory_limit_mib=c['memory_limit_mib'])
  try:return json.loads(out.read_text(encoding='utf-8'))
  except Exception:return dict(status='worker_failure',exit_code=proc.returncode,stderr=err.read_text(errors='replace')[:1500])
def original(t):return next(x for x in read(ROOT/'evidence/selected_tasks.json') if x['task_id']==TASKS[t]['mbpp_id'])
def evaluate(t,code,heldout=False):return child(t,code,'test',cases=read(inputs(t)/('heldout.json' if heldout else 'dev.json')),original_tests=[] if heldout else original(t)['test_list'])
def prepare_inputs(t):
 if t in ['T4','T5']:return
 if t=='T7':
  choice=read(HERE/'T7_contract_choice.json') if (HERE/'T7_contract_choice.json').exists() else None
  if not choice or choice['policy']!='nonempty_required':raise RuntimeError('T7 contract confirmation pending')
  TASKS[t]['contract']='Implement max_sum_subseq(A). A is a Python list of integers, including negative values. Return the maximum sum of a nonempty subsequence containing no adjacent input positions. For empty A return 0. For nonempty A at least one element must be selected, so an all-negative list returns its largest element. Return an int.'+tasks.COMMON
 p=inputs(t)
 if (p/'validation.json').exists():return
 c=copy.deepcopy(read(ROOT/'config.json'));c.update(task=t,mbpp_id=TASKS[t]['mbpp_id'],dev_seed=10000+TASKS[t]['mbpp_id'],heldout_seed=20000+TASKS[t]['mbpp_id'],benchmark_seed=30000+TASKS[t]['mbpp_id'],order_seed=561126+int(t[1:]))
 save(p/'config.json',c);save(p/'task.json',TASKS[t]);save(p/'original.json',original(t));save(p/'strategy_catalog.json',TASKS[t]['catalog']);save(p/'dev.json',tasks.cases(t,c['dev_seed']));save(p/'heldout.json',tasks.cases(t,c['heldout_seed'],True));save(p/'workloads.json',tasks.workloads(t,c['benchmark_seed']))
 order=[dict(task=t,condition=a,trial=i) for a in ['C0','C1','C2'] for i in range(1,6)];random.Random(c['order_seed']).shuffle(order);save(p/'order.json',order)
 text=f"Task {t} / MBPP {TASKS[t]['mbpp_id']}\nTask description: {original(t)['text']}\nInterface: def {TASKS[t]['interface']}:\nContract: {TASKS[t]['contract']}\nExamples:\n"+'\n'.join(original(t)['test_list'])+'\n'
 for a in ['C0','C1','C2']:
  for i in range(1,6):
   tail='Before code, write a short implementation plan (at most 120 words).\n' if a=='C0' else 'Source mechanism:\n'+('SOURCE_PENDING' if a=='C1' else distant(t,i)['description'])+'\n'
   tail+='Return exactly one fenced ```python code block containing the complete implementation and necessary imports. Do not include tests or top-level example calls. Optimize runtime and memory while meeting the full contract. No input-size or timing feedback will be provided.'
   save(p/f'prompts/{a}_{i}.json',[dict(role='system',content=shared.SYSTEM),dict(role='user',content=text+tail)])
 probe=TASKS[t]['probe'];validation=dict(kind='handwritten_not_model',oracle=tasks.checks(t),dev=evaluate(t,probe),heldout=evaluate(t,probe,True));assert validation['dev']['status']==validation['heldout']['status']=='pass',validation
 validation['wrong_rejected']=evaluate(t,f"def {TASKS[t]['interface']}:\n return -999999\n")['status']!='pass';assert validation['wrong_rejected']
 calibration=[]
 for w in read(p/'workloads.json'):
  result=child(t,probe,'timing',workload=w,repeats=5);assert result['status']=='pass',result;calibration.append(dict(workload=w['id'],timing=result))
 save(p/'calibration.json',calibration);save(p/'validation.json',validation)
 print(t,'inputs/oracles/calibration pass',flush=True)
