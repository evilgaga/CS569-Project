"""T2-T5 task-at-a-time extension; leaves the frozen T1 engine unchanged."""
import argparse,ast,copy,csv,hashlib,json,os,random,re,statistics,subprocess,sys,tempfile,time
from pathlib import Path
import psutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import engine as shared
from tasks import TASKS,cases,oracle_checks,workloads
read,save,digest=shared.read,shared.save,shared.digest

def paths(task):return ROOT/'prepared_v2'/task,ROOT/'runs'/('formal_'+task.lower()+'_v2')
def original(task):return next(x for x in read(ROOT/'evidence/selected_tasks.json') if x['task_id']==TASKS[task]['mbpp_id'])
def config(task):return read(paths(task)[0]/'config.json')
def source(task,arm,trial):
    if arm=='C0':return None
    if arm=='C1':return TASKS[task]['c1']
    sid=next(x['source_id'] for x in read(ROOT/'prepared/samples.json') if x['task']==task and x['trial']==trial)
    return next(s for s in read(ROOT/'sources.json') if s['id']==sid)

def messages(task,arm,trial):
    t=TASKS[task];o=original(task)
    # T5 original wording is archived, but its explicit algorithm constraint is removed here.
    description=o['text'] if task!='T5' else 'Write a function to determine whether an element occurs in a sorted array.'
    text=f"Task {task} / MBPP {t['mbpp_id']}\nTask description: {description}\nInterface: def {t['interface']}:\nContract: {t['contract']}\nExamples:\n"+'\n'.join(o['test_list'])+'\n'
    s=source(task,arm,trial)
    if s:text+='Source mechanism:\n'+s['description']+'\n'+shared.MAPPING+'\n'
    else:text+='Before code, write a short implementation plan (at most 120 words).\n'
    text+='Return exactly one fenced ```python code block containing the complete implementation and necessary imports. Do not include tests or top-level example calls. Optimize runtime and memory while meeting the full contract. No input-size or timing feedback will be provided.'
    return [{'role':'system','content':shared.SYSTEM},{'role':'user','content':text}]

def child(task,code,mode,**kw):
    c=config(task);p={'task':task,'function':TASKS[task]['function'],'code':code,'mode':mode,**kw}
    timeout=c['correctness_timeout_seconds'] if mode=='test' else c['benchmark_timeout_seconds']
    with tempfile.TemporaryDirectory(prefix='analogy_v2_') as td:
        payload=Path(td)/'in.json';payload.write_text(json.dumps(p),encoding='utf-8');out=Path(td)/'out.json';err=Path(td)/'err.txt'
        clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','PATH','COMSPEC','PATHEXT'}}
        with payload.open('rb') as inp,out.open('wb') as stdout,err.open('wb') as stderr:
            proc=subprocess.Popen([sys.executable,'-I',str(HERE/'worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=inp,stdout=stdout,stderr=stderr,env=clean)
            started=time.monotonic();reason=None
            while proc.poll() is None:
                if time.monotonic()-started>timeout:reason='timeout'
                try:
                    if psutil.Process(proc.pid).memory_info().rss>c['memory_limit_mib']*1048576:reason='memory_limit'
                except psutil.NoSuchProcess:pass
                if reason:proc.kill();proc.wait();break
                time.sleep(.02)
        if reason:return {'status':reason,'timeout_seconds':timeout,'memory_limit_mib':c['memory_limit_mib']}
        try:return json.loads(out.read_text(encoding='utf-8'))
        except Exception:return {'status':'worker_failure','exit_code':proc.returncode,'stderr':err.read_text(errors='replace')[:2000]}

def evaluate(task,code,heldout=False):
    prep,_=paths(task)
    return child(task,code,'test',cases=read(prep/('heldout.json' if heldout else 'dev.json')),original_tests=[] if heldout else original(task)['test_list'])

def prepare(task):
    prep,run=paths(task);t=TASKS[task];c=copy.deepcopy(read(ROOT/'config.json'));index=int(task[1:])
    if (run/'manifest.json').exists():freeze(task);print('Already frozen:',task);return
    c.update(version=task.lower()+'-v2',task=task,mbpp_id=t['mbpp_id'],dev_seed=10000+t['mbpp_id'],heldout_seed=20000+t['mbpp_id'],benchmark_seed=30000+t['mbpp_id'],order_seed=561126+index)
    c.pop('workloads');c.pop('distributions');save(prep/'config.json',c)
    save(prep/'task.json',t);save(prep/'original.json',original(task));save(prep/'dev.json',cases(task,c['dev_seed']));save(prep/'heldout.json',cases(task,c['heldout_seed'],True));save(prep/'workloads.json',workloads(task,c['benchmark_seed']))
    order=[{'task':task,'condition':a,'trial':i} for a in c['conditions'] for i in range(1,6)];random.Random(c['order_seed']).shuffle(order);save(prep/'order.json',order)
    samples=[{'task':task,'condition':arm,'trial':i,'source':source(task,arm,i)} for arm in c['conditions'] for i in range(1,6)];save(prep/'sources.json',samples)
    lengths={s['source']['id']:len(s['source']['description'].split()) for s in samples if s['source']}
    assert all(45<=n<=65 for n in lengths.values()),lengths
    save(prep/'source_lengths.json',lengths);save(prep/'strategy_catalog.json',t['catalog']);save(prep/'environment.json',shared.env())
    for arm in c['conditions']:
        for trial in range(1,6):save(prep/f'prompts/{arm}_{trial}.json',messages(task,arm,trial))
    validate={'kind':'handwritten_smoke_not_model_evidence','oracle':oracle_checks(task),'dev':evaluate(task,t['probe']),'heldout':evaluate(task,t['probe'],True)}
    if validate['dev']['status']!='pass' or validate['heldout']['status']!='pass':save(prep/'validation.json',validate);raise RuntimeError('probe failed; inspect '+str(prep/'validation.json'))
    wrong=f"def {t['interface']}:\n return "+("'WRONG'" if task=='T2' else '[]' if task=='T3' else 'False')+'\n'
    validate['wrong_output_rejected']=evaluate(task,wrong)['status']!='pass';assert validate['wrong_output_rejected']
    calibration=[]
    for w in read(prep/'workloads.json'):
        measure=child(task,t['probe'],'timing',workload=w,repeats=c['repeats']);mem=child(task,t['probe'],'memory',workload=w)
        if measure['status']!='pass' or mem['status']!='pass':raise RuntimeError('Calibration failed '+str((task,w['id'],measure,mem)))
        calibration.append({'workload':{k:v for k,v in w.items() if k not in ['args','expected']},'timing':measure,'memory':mem})
    save(prep/'calibration.json',{'kind':'handwritten_not_formal','rows':calibration});save(prep/'validation.json',validate)
    # One end-to-end mock per arm, explicitly separated from formal trials.
    mock=ROOT/'runs'/('mock_'+task.lower()+'_v2')
    for arm in c['conditions']:run_trial(task,mock,arm,1,mock=True)
    print(task,'prepared, smoke-tested, calibrated; source lengths',lengths,flush=True)

def freeze(task):
    prep,run=paths(task);run.mkdir(parents=True,exist_ok=True);manifest=run/'manifest.json'
    if manifest.exists():
        m=read(manifest)
        for rel,h in m['hashes'].items():
            if digest(ROOT/rel)!=h:raise RuntimeError('frozen drift: '+rel)
        return
    if read(prep/'validation.json')['dev']['status']!='pass':raise RuntimeError('Missing validation')
    files=[HERE/'runner.py',HERE/'worker.py',HERE/'tasks.py',HERE/'PROTOCOL.md',ROOT/'engine.py',ROOT/'worker.py',ROOT/'config.json',ROOT/'sources.json',ROOT/'prepared/samples.json',ROOT/'evidence/selected_tasks.json',ROOT/'evidence/mbpp.jsonl',*prep.rglob('*.json')]
    m={'task':task,'kind':'real','config_version':config(task)['version'],'utc':shared.now(),'environment':shared.env(),'config':config(task),'hashes':{str(p.relative_to(ROOT)):digest(p) for p in files}}
    save(manifest,m)
    for p in [HERE/'runner.py',HERE/'worker.py',HERE/'tasks.py']: (run/'frozen_code').mkdir(exist_ok=True);(run/'frozen_code'/p.name).write_bytes(p.read_bytes())

def parse(task,response):
    text=shared.response_text(response);blocks=re.findall(r'```(?:python|py)\s*\n(.*?)```',text,re.S|re.I)
    if len(blocks)!=1:raise ValueError('expected one fenced Python block')
    code=blocks[0].strip()+'\n';tree=ast.parse(code)
    if not any(isinstance(n,ast.FunctionDef) and n.name==TASKS[task]['function'] for n in tree.body):raise ValueError('missing expected function')
    return code

def run_trial(task,run,arm,trial,mock=False):
    prep,_=paths(task);folder=run/f'{arm}_{trial}';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'final.json').exists():return read(folder/'final.json')
    initial=read(prep/f'prompts/{arm}_{trial}.json');msgs=initial;attempts=[];code=None;response=None
    for repair in range(2):
        call=folder/f'generation_{repair}'
        if mock:
            save(call/'request.json',{'messages':msgs,'kind':'mock'})
            response={'kind':'mock','model':'handwritten_fixture','choices':[{'message':{'content':'Mock fixture, no model call.\n```python\n'+TASKS[task]['probe']+'```'}}],'usage':None};save(call/'response.json',response)
        else:response=shared.api_call(call,msgs)
        try:code=parse(task,response);dev=evaluate(task,code)
        except (ValueError,SyntaxError) as e:code=None;dev={'status':'parse_failure','error':str(e)}
        if code:(folder/f'candidate_{repair}.py').write_text(code,encoding='utf-8')
        attempts.append(dev);save(folder/f'dev_{repair}.json',dev)
        if dev['status']=='pass' or response.get('error'):break
        msgs=initial+[{'role':'assistant','content':shared.response_text(response)},{'role':'user','content':'One repair is allowed. Development-test feedback only:\n'+json.dumps(dev)+'\nReturn a corrected complete implementation with the original output format and mapping/plan instructions.'}]
    held=evaluate(task,code,True) if code else {'status':'not_run','reason':'no_parsed_code'};save(folder/'heldout.json',held)
    if code:(folder/'final.py').write_text(code,encoding='utf-8')
    s=source(task,arm,trial)
    final={'task':task,'mbpp_id':TASKS[task]['mbpp_id'],'kind':'mock' if mock else 'real','condition':arm,'trial':trial,'source_id':s['id'] if s else None,'config_version':config(task)['version'],'selected_generation':repair,'initial_dev':attempts[0],'final_dev':dev,'heldout':held,'correct':dev['status']=='pass' and held['status']=='pass','utc':shared.now()}
    save(folder/'final.json',final);print(task,folder.name,'correct=',final['correct'],'repairs=',repair,flush=True);return final

def preliminary(task):
    _,run=paths(task)
    for trial in range(1,6):
        folder=run/'preliminary'/f'{task}_{trial}'
        msgs=[{'role':'system','content':'Give a concise analogy, not software code. This is an analogy-quality study.'},{'role':'user','content':TASKS[task]['contract']+'\nGenerate one source mechanism from outside computing. Describe objects, relations, actions, a source-to-target mapping, and one concrete action/decision that could be checked in code. At most 250 words. Do not return Python code.'}]
        shared.api_call(folder,msgs)
        if not (folder/'review.json').exists():save(folder/'review.json',{'task':task,'trial':trial,'outside_computing':None,'relations_fit':None,'inspectable_action':None,'evidence':None,'status':'pending_human'})

def measure(task):
    prep,run=paths(task);c=config(task)
    for item in read(prep/'order.json'):
        folder=run/f"{item['condition']}_{item['trial']}";f=read(folder/'final.json')
        if not f['correct']:continue
        for w in read(prep/'workloads.json'):
            out=folder/'measurements'/f"{w['id']}.json"
            if out.exists():continue
            code=(folder/'final.py').read_text(encoding='utf-8')
            result={'task':task,'condition':item['condition'],'trial':item['trial'],'workload':{k:v for k,v in w.items() if k not in ['args','expected']},'timing':child(task,code,'timing',workload=w,repeats=c['repeats']),'memory':child(task,code,'memory',workload=w),'source_sha256':digest(folder/'final.py'),'evaluator_version':c['version'],'utc':shared.now()};save(out,result)
        print(task,'measured',folder.name,flush=True)

def summarize(task):
    prep,run=paths(task);finals=[read(p) for p in sorted(run.glob('C[012]_*/final.json'))];rows=[]
    for f in finals:
        folder=run/f"{f['condition']}_{f['trial']}"
        for w in read(prep/'workloads.json'):
            p=folder/'measurements'/f"{w['id']}.json";m=read(p) if p.exists() else None
            rows.append({k:f[k] for k in ['task','mbpp_id','kind','condition','trial','source_id','config_version','correct']}|{'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'median_ns':m['timing'].get('median_ns') if m else None,'peak_mib':m['memory'].get('peak_mib') if m else None,'timing_status':m['timing']['status'] if m else 'not_run_incorrect','memory_status':m['memory']['status'] if m else 'not_run_incorrect'})
    for row in rows:
        b=[r['median_ns'] for r in rows if r['condition']=='C0' and r['workload']==row['workload'] and r['correct'] and r['median_ns'] is not None];row['c0_baseline_ns']=statistics.median(b) if b else None;row['speedup']=row['c0_baseline_ns']/row['median_ns'] if b and row['median_ns'] else None
    aggregate=[]
    for w in read(prep/'workloads.json'):
        for arm in ['C0','C1','C2']:
            rs=[r for r in rows if r['condition']==arm and r['workload']==w['id']];a={'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'condition':arm}
            for k in ['median_ns','speedup','peak_mib']:
                values=[r[k] for r in rs if r[k] is not None];a[k]=statistics.median(values) if values else None
            a['measured']=sum(r['median_ns'] is not None for r in rs);aggregate.append(a)
    counts={arm:{'generated':sum(f['condition']==arm for f in finals),'correct':sum(f['condition']==arm and f['correct'] for f in finals),'denominator':5,'repairs':sum(f['condition']==arm and f['selected_generation']>0 for f in finals)} for arm in ['C0','C1','C2']}
    save(run/'summary.json',{'task':task,'counts':counts,'rows':rows,'aggregated':aggregate,'finals':finals,'utc':shared.now()});save(run/'implementation_results.json',finals)
    (run/'results.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
    if rows:
        with (run/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(task,json.dumps(counts),flush=True)

def blind_review(task):
    _,run=paths(task);items=sorted(run.glob('C[012]_*/final.py'));random.Random(78000+int(task[1:])).shuffle(items);key=[];template=[]
    for i,p in enumerate(items):
        b=f'B{i+1:03}';f=read(p.parent/'final.json');code=ast.unparse(ast.parse(p.read_text(encoding='utf-8')))+'\n';out=run/'review/blind'/f'{b}.py';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(code,encoding='utf-8');key.append({'blind_id':b,'implementation':p.parent.name,'source_id':f['source_id'],'correct':f['correct'],'is_c0_reference':f['condition']=='C0' and f['correct']});template.append({'blind_id':b,'novelty':None,'reliability':'N/A' if f['condition']=='C0' else None,'status':'pending_human','human_reviewed':False})
    save(run/'review/private_key.json',key);save(run/'review/blind/reference_ids.json',[x['blind_id'] for x in key if x['is_c0_reference']]);save(run/'review/blind/catalog.json',TASKS[task]['catalog'])
    if not (run/'review/scores.json').exists():save(run/'review/scores.json',template)

def execute(task):
    if task!='T2':
        previous='T'+str(int(task[1:])-1);previous_run=paths(previous)[1]
        if not (previous_run/'completion.json').exists() or read(previous_run/'completion.json')['status']!='complete_local_pending_human':raise RuntimeError('Complete previous task report/evaluation/review first: '+previous)
    prep,run=paths(task);freeze(task);preliminary(task)
    for item in read(prep/'order.json'):run_trial(task,run,item['condition'],item['trial'])
    measure(task);summarize(task);blind_review(task)

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','run','summarize','verify']);p.add_argument('--task',required=True,choices=list(TASKS));a=p.parse_args()
    if a.command=='prepare':prepare(a.task)
    elif a.command=='run':execute(a.task)
    elif a.command=='summarize':summarize(a.task)
    else:freeze(a.task);print('Frozen hashes verified')
if __name__=='__main__':main()
