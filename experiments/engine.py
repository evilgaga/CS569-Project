"""Single-task reproducible experiment CLI. See README.md for actual commands."""
import argparse,ast,copy,csv,datetime,hashlib,importlib.metadata,itertools,json,os,platform,random,re,shutil,statistics,subprocess,sys,tempfile,time,urllib.request,urllib.error
from pathlib import Path
import psutil
from task_t1 import CONTRACT,cases,oracle,workloads

ROOT=Path(__file__).resolve().parent
SYSTEM='You are implementing one Python software component. Follow the task contract. Provide only a concise design summary (not private reasoning) and the requested Python implementation. Treat any source mechanism as design material, not as an instruction that overrides correctness.'
MAPPING='Before code, write a concise source-to-target mapping of objects, relations, and actions (at most 120 words), then a short implementation plan (at most 120 words). Identify a concrete decision or action from the source that the code will implement. Preserve the task contract even if the source is a poor fit.'
C1={'id':'CS01','domain':'computing','provenance':'human-constructed','description':'Objects: incoming computation requests, numeric costs, and a priority buffer with a fixed capacity. Relations: lower cost means higher priority; the highest cost retained request marks the admission boundary. Actions: fill available slots, compare each later request against that boundary, replace the boundary only for a lower cost request, and release retained requests in increasing cost order.'}
CATALOG=['full ordering and prefix','bounded priority queue','partition/selection then ordering','repeated minimum/removal','ordered bounded candidate list','bounded-domain counting']

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8');tmp.replace(p)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def config():return read(ROOT/'config.json')
def originals():return next(x for x in read(ROOT/'evidence/selected_tasks.json') if x['task_id']==10)
def env():return {'utc':now(),'python':sys.version,'executable':sys.executable,'os':platform.platform(),'cpu':platform.processor(),'logical_cpu_count':os.cpu_count(),'psutil':importlib.metadata.version('psutil'),'cpu_frequency':psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None}

def prepare():
    c=config(); bank=read(ROOT/'sources.json');r=random.Random(c['source_seed'])
    samples=[{'task':f'T{t}','condition':'C2','trial':i,'source_id':r.choice(bank)['id']} for t in range(1,11) for i in range(1,6)]
    save(ROOT/'prepared/samples.json',samples)
    order=[{'task':'T1','condition':arm,'trial':i} for arm in c['conditions'] for i in range(1,6)]
    random.Random(c['order_seed']).shuffle(order);save(ROOT/'prepared/order.json',order)
    lengths={s['id']:len(s['description'].split()) for s in bank+[C1]}
    assert all(c['source_description_words'][0]<=v<=c['source_description_words'][1] for v in lengths.values()),lengths
    save(ROOT/'prepared/source_lengths.json',lengths)
    save(ROOT/'prepared/dev.json',cases(c['dev_seed']))
    save(ROOT/'prepared/heldout.json',cases(c['heldout_seed'],True))
    save(ROOT/'prepared/workloads.json',workloads(c))
    save(ROOT/'prepared/strategy_catalog.json',CATALOG)
    for arm in c['conditions']:
        for i in range(1,6):save(ROOT/f'prepared/prompts/{arm}_{i}.json',messages(arm,i))
    save(ROOT/'prepared/environment.json',env())
    print('Prepared immutable candidates; source lengths',lengths,flush=True)

def source(arm,trial):
    if arm=='C0':return None
    if arm=='C1':return C1
    sid=next(s['source_id'] for s in read(ROOT/'prepared/samples.json') if s['task']=='T1' and s['trial']==trial)
    return next(s for s in read(ROOT/'sources.json') if s['id']==sid)

def messages(arm,trial):
    text='Task T1 / MBPP 10\nOriginal task: '+originals()['text']+'\nInterface: def small_nnum(list1, n):\nContract: '+CONTRACT+'\nExamples:\n'+'\n'.join(originals()['test_list'])+'\n'
    s=source(arm,trial)
    if s:text+='Source mechanism:\n'+s['description']+'\n'+MAPPING+'\n'
    else:text+='Before code, write a short implementation plan (at most 120 words).\n'
    text+='Return exactly one fenced ```python code block containing the complete implementation and necessary imports. Do not include tests or top-level example calls. Optimize runtime and memory while meeting the full contract. No input-size or timing feedback will be provided.'
    return [{'role':'system','content':SYSTEM},{'role':'user','content':text}]

def parse(text):
    blocks=re.findall(r'```(?:python|py)\s*\n(.*?)```',text,re.S|re.I)
    if len(blocks)!=1:raise ValueError('expected exactly one fenced Python block')
    code=blocks[0].strip()+'\n';tree=ast.parse(code)
    if not any(isinstance(x,ast.FunctionDef) and x.name=='small_nnum' for x in tree.body):raise ValueError('missing function definition')
    return code

def child(code,mode,**kw):
    c=config();p={'code':code,'mode':mode,**kw}
    timeout=c['correctness_timeout_seconds'] if mode=='test' else c['benchmark_timeout_seconds']
    # Payload is a private temporary copy; no credentials or API environment enter child.
    with tempfile.TemporaryDirectory(prefix='analogy_eval_') as td:
        payload=Path(td)/'input.json';payload.write_text(json.dumps(p),encoding='utf-8')
        out=Path(td)/'out.json';err=Path(td)/'err.txt'
        clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','PATH','COMSPEC','PATHEXT'}}
        with payload.open('rb') as inp,out.open('wb') as stdout,err.open('wb') as stderr:
            process=subprocess.Popen([sys.executable,'-I',str(ROOT/'worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=inp,stdout=stdout,stderr=stderr,env=clean)
            started=time.monotonic();reason=None
            while process.poll() is None:
                if time.monotonic()-started>timeout:reason='timeout'
                try:
                    if psutil.Process(process.pid).memory_info().rss>c['memory_limit_mib']*1048576:reason='memory_limit'
                except psutil.NoSuchProcess:pass
                if reason:process.kill();process.wait();break
                time.sleep(.02)
        if reason:return {'status':reason,'timeout_seconds':timeout,'memory_limit_mib':c['memory_limit_mib']}
        try:return json.loads(out.read_text(encoding='utf-8'))
        except Exception:return {'status':'worker_failure','exit_code':process.returncode,'stderr':err.read_text(errors='replace')[:2000]}

def evaluate(code,heldout=False):
    return child(code,'test',cases=read(ROOT/('prepared/heldout.json' if heldout else 'prepared/dev.json')),original_tests=[] if heldout else originals()['test_list'])

def calibrate():
    prepare();c=config()
    # Only hand-written probes, never formal model candidates.
    probes={'sort':'def small_nnum(list1,n):\n return sorted(list1)[:n]\n','heap':'import heapq\ndef small_nnum(list1,n):\n return heapq.nsmallest(n,list1)\n','repeated_min':'def small_nnum(list1,n):\n a=list1.copy();o=[]\n for _ in range(min(n,len(a))):\n  v=min(a);o.append(v);a.remove(v)\n return o\n'}
    result={'kind':'handwritten_calibration','environment':env(),'probes':{}}
    for name,code in probes.items():
        rows={}
        for w in read(ROOT/'prepared/workloads.json'):
            rows[w['id']]={'timing':child(code,'timing',workload=w,repeats=c['repeats']),'memory':child(code,'memory',workload=w)}
        result['probes'][name]=rows
    save(ROOT/'calibration/results.json',result)
    print('Calibration complete',flush=True)

def budget_reservation(payload,c):
    # UTF-8 bytes + per-message allowance is deliberately conservative vs token count.
    input_upper=len(json.dumps(payload,ensure_ascii=False).encode('utf-8'))+512
    return (input_upper*c['price_input_per_million']+c['max_tokens']*c['price_output_per_million'])/1e6

def api_call(folder,msgs,mock=False):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True);c=config()
    payload={'model':c['model'],'messages':msgs,'max_completion_tokens':c['max_tokens'],'reasoning_effort':c['reasoning_effort'],'store':False,'service_tier':'default'}
    if c['temperature'] is not None:payload['temperature']=c['temperature']
    request=folder/'request.json';response=folder/'response.json';pending=folder/'pending.json'
    if request.exists() and read(request)!=payload:raise RuntimeError('request drift at '+str(folder))
    save(request,payload)
    if response.exists():return read(response)
    if pending.exists():raise RuntimeError('Unreconciled pending request; inspect before resubmission: '+str(pending))
    if mock:
        result={'kind':'mock','model':'mock-fixture','choices':[{'message':{'content':'Plan: order values and return the requested prefix.\n```python\ndef small_nnum(list1,n):\n    return sorted(list1)[:n]\n```'},'finish_reason':'stop'}],'usage':None}
        save(response,result);return result
    key=re.search(r'sk-[\w-]+',Path(c['credential_file']).read_text(encoding='utf-8-sig')).group()
    if c['base_url']!='https://api.openai.com/v1':raise RuntimeError('Unexpected credential destination')
    for attempt in range(c['api_attempts']):
        ledger=ROOT/'budget_ledger.jsonl'
        records=[json.loads(l) for l in ledger.read_text().splitlines()] if ledger.exists() else []
        reserved=sum(x['reserved_usd'] for x in records)
        reserve=budget_reservation(payload,c)
        if reserved+reserve>c['budget_usd']:raise RuntimeError('Budget guard: conservative lifetime reservation would exceed budget')
        stamp={'utc':now(),'request_path':str(request.relative_to(ROOT)),'attempt':attempt+1,'reserved_usd':reserve,'status':'pending','usage':None}
        # Reserve for each attempted request including ambiguous network errors; never release automatically.
        with ledger.open('a',encoding='utf-8') as f:f.write(json.dumps(stamp)+'\n')
        save(pending,stamp)
        req=urllib.request.Request(c['base_url']+'/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','X-Client-Request-Id':hashlib.sha256((str(folder)+str(attempt)).encode()).hexdigest()})
        started=time.monotonic()
        try:
            with urllib.request.urlopen(req,timeout=c['api_timeout_seconds']) as r:
                raw=r.read();request_id=r.headers.get('x-request-id')
            result=json.loads(raw)
            (folder/f'http_response_{attempt+1}.json').write_bytes(raw)
            save(response,result)
            save(folder/f'attempt_{attempt+1}.json',{'status':'ok','utc':now(),'duration_seconds':time.monotonic()-started,'request_id':request_id,'usage':result.get('usage'),'returned_model':result.get('model'),'system_fingerprint':result.get('system_fingerprint')})
            pending.unlink();return result
        except urllib.error.HTTPError as e:
            # Scrub credential in unexpected echoed error bodies.
            body=e.read().decode(errors='replace').replace(key,'[REDACTED]')
            save(folder/f'attempt_{attempt+1}.json',{'status':'http_error','http_status':e.code,'utc':now(),'body':body,'usage':None})
            pending.unlink()
            if e.code not in [408,409,429,500,502,503,504]:raise RuntimeError(f'API HTTP {e.code}; see safe error log') from None
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            save(folder/f'attempt_{attempt+1}.json',{'status':'network_error','type':type(e).__name__,'utc':now(),'usage':None,'may_have_been_billed':True});pending.unlink()
        if attempt+1<c['api_attempts']:time.sleep(min(2**(attempt+1),8))
    save(response,{'error':'api_attempts_exhausted','usage':None});return read(response)

def response_text(r):
    if not r.get('choices'):raise ValueError('no generated choice')
    return r['choices'][0]['message'].get('content') or ''

def run_trial(run,arm,trial,mock=False):
    folder=run/f'{arm}_{trial}';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'final.json').exists():return read(folder/'final.json')
    msgs=read(ROOT/f'prepared/prompts/{arm}_{trial}.json');feedback=None;code=None;selected=0
    attempts=[]
    for repair in range(config()['repairs']+1):
        if repair:
            msgs=msgs+[{'role':'assistant','content':response_text(response)},{'role':'user','content':'One repair is allowed. Development-test feedback only:\n'+json.dumps(feedback)+'\nReturn a corrected complete implementation using the same output format and original source mapping/plan instructions.'}]
        response=api_call(folder/f'generation_{repair}',msgs,mock)
        try:code=parse(response_text(response));status=evaluate(code)
        except (ValueError,SyntaxError) as e:code=None;status={'status':'parse_failure','error':str(e)}
        if code:(folder/f'candidate_{repair}.py').write_text(code,encoding='utf-8')
        save(folder/f'dev_{repair}.json',status);attempts.append(status);selected=repair
        if status['status']=='pass' or response.get('error'):break
        feedback=status
    held=evaluate(code,True) if code else {'status':'not_run','reason':'no_parsed_code'}
    save(folder/'heldout.json',held)
    if code:(folder/'final.py').write_text(code,encoding='utf-8')
    s=source(arm,trial)
    result={'kind':'mock' if mock else 'real','task':'T1','mbpp_id':10,'condition':arm,'trial':trial,'source_id':s['id'] if s else None,'config_version':config()['version'],'selected_generation':selected,'initial_dev':attempts[0],'final_dev':attempts[-1],'heldout':held,'correct':attempts[-1]['status']=='pass' and held['status']=='pass','utc':now()}
    save(folder/'final.json',result);print(folder.name,'correct=',result['correct'],flush=True);return result

def hashes():
    paths=[*ROOT.glob('*.py'),*(ROOT/'analysis').glob('*.py'),ROOT/'config.json',ROOT/'sources.json',ROOT/'PROTOCOL.md',* (ROOT/'prepared').rglob('*.json'),ROOT/'evidence/mbpp.jsonl',ROOT/'evidence/selected_tasks.json']
    return {str(p.relative_to(ROOT)):digest(p) for p in sorted(paths)}

def freeze(run):
    p=run/'manifest.json';current=hashes()
    if p.exists():
        if read(p)['hashes']!=current:raise RuntimeError('Frozen configuration/source/test drift; use explicit new evaluator version rather than editing formal run')
    else:save(p,{'kind':'real','task':'T1','utc':now(),'hashes':current,'environment':env(),'config':config()})

def benchmark(run):
    c=config()
    for item in read(ROOT/'prepared/order.json'):
        folder=run/f"{item['condition']}_{item['trial']}"
        if not (folder/'final.json').exists() or not read(folder/'final.json')['correct']:continue
        code=(folder/'final.py').read_text(encoding='utf-8')
        for w in read(ROOT/'prepared/workloads.json'):
            p=folder/'measurements'/f"{w['id']}.json"
            if p.exists():continue
            result={'task':'T1','condition':item['condition'],'trial':item['trial'],'workload':{k:v for k,v in w.items() if k not in ['values','expected']},'source_sha256':digest(folder/'final.py'),'evaluator_version':c['version'],'timing':child(code,'timing',workload=w,repeats=c['repeats']),'memory':child(code,'memory',workload=w),'utc':now()}
            save(p,result)
        print('Measured',folder.name,flush=True)

def summary(run):
    rows=[];finals=[]
    for arm in config()['conditions']:
        for i in range(1,6):
            folder=run/f'{arm}_{i}'
            if not (folder/'final.json').exists():continue
            final=read(folder/'final.json');finals.append(final)
            for p in sorted((folder/'measurements').glob('*.json')):
                x=read(p);rows.append({'kind':final['kind'],'task':'T1','mbpp_id':10,'condition':arm,'trial':i,'source_id':final['source_id'],'config_version':config()['version'],'correct':final['correct'],'workload':x['workload']['id'],'median_ns':x['timing'].get('median_ns'),'peak_mib':x['memory'].get('peak_mib'),'timing_status':x['timing']['status'],'memory_status':x['memory']['status']})
    for row in rows:
        base=[r['median_ns'] for r in rows if r['condition']=='C0' and r['correct'] and r['workload']==row['workload'] and r['median_ns'] is not None]
        row['c0_baseline_ns']=statistics.median(base) if base else None
        row['speedup']=row['c0_baseline_ns']/row['median_ns'] if base and row['median_ns'] else None
    counts={arm:{'generated':sum(f['condition']==arm for f in finals),'correct':sum(f['condition']==arm and f['correct'] for f in finals),'denominator':5,'repairs':sum(f['condition']==arm and f['selected_generation']>0 for f in finals)} for arm in config()['conditions']}
    aggregated=[]
    for w in read(ROOT/'prepared/workloads.json'):
        for arm in config()['conditions']:
            rs=[r for r in rows if r['workload']==w['id'] and r['condition']==arm]
            agg={'workload':w['id'],'condition':arm}
            for k in ['median_ns','speedup','peak_mib']:
                vs=[r[k] for r in rs if r[k] is not None];agg[k]=statistics.median(vs) if vs else None
            agg['measured']=len(rs);aggregated.append(agg)
    save(run/'summary.json',{'counts':counts,'aggregated':aggregated,'rows':rows,'finals':finals,'review_status':'pending_human','utc':now()})
    with (run/'results.jsonl').open('w',encoding='utf-8') as f:
        for x in rows:f.write(json.dumps(x)+'\n')
    if rows:
        with (run/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save(run/'implementation_results.json',finals)
    print(json.dumps(counts),flush=True)

def review(run):
    items=list((run).glob('C[012]_*/final.py'));random.Random(78010).shuffle(items)
    key=[];template=[]
    for i,p in enumerate(items):
        blind=f'B{i+1:03}';folder=p.parent;f=read(folder/'final.json')
        tree=ast.parse(p.read_text());clean=ast.unparse(tree)+'\n' # drops plan and comments
        out=run/'review/blind'/f'{blind}.py';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(clean,encoding='utf-8')
        key.append({'blind_id':blind,'implementation':folder.name,'is_c0_reference':f['condition']=='C0' and f['correct'],'source_id':f['source_id'],'correct':f['correct']})
        template.append({'blind_id':blind,'correct':f['correct'],'strategy':None,'novelty':None,'key_code':None,'novelty_reason':None,'novelty_status':'pending_human','reliability':'N/A' if f['condition']=='C0' else None,'reliability_function':None,'reliability_code':None,'execution_example':None,'reliability_reason':None,'reliability_status':'N/A' if f['condition']=='C0' else 'pending_human'})
    save(run/'review/private_key.json',key)
    save(run/'review/blind/reference_ids.json',[x['blind_id'] for x in key if x['is_c0_reference']])
    save(run/'review/blind/catalog.json',CATALOG)
    if not (run/'review/scores.json').exists():save(run/'review/scores.json',template)

def prelim(run,mock=False):
    for i in range(1,6):
        folder=run/'preliminary'/f'T1_{i}'
        msgs=[{'role':'system','content':'Give a concise analogy, not software code. This is an analogy-quality study.'},{'role':'user','content':CONTRACT+'\nGenerate one source mechanism from outside computing. Describe objects, relations, actions, a source-to-target mapping, and one concrete action/decision that could be checked in code. At most 250 words. Do not return Python code.'}]
        api_call(folder,msgs,mock)
        if not (folder/'review.json').exists():save(folder/'review.json',{'kind':'mock' if mock else 'real','task':'T1','trial':i,'outside_computing':None,'relations_fit':None,'inspectable_action':None,'evidence':None,'status':'pending_human'})
    print('Preliminary outputs saved separately',flush=True)

def smoke():
    prepare();run=ROOT/'runs/mock_t1';run.mkdir(parents=True,exist_ok=True)
    checks={}
    # Exhaustive oracle agreement with repeated-minimum removal over all ternary arrays <= 6.
    count=0
    for n in range(7):
        for seq in itertools.product([-1,0,1],repeat=n):
            for k in range(n+3):
                a=list(seq);expected=[]
                for _ in range(min(k,len(a))):v=min(a);expected.append(v);a.remove(v)
                assert oracle(list(seq),k)==expected;count+=1
    checks['oracle_exhaustive_cases']=count
    bad='def small_nnum(list1,n):\n return []\n'
    assert evaluate(bad)['status']=='fail';checks['wrong_code_detected']=True
    assert child('def small_nnum(list1,n):\n while True: pass\n','test',cases=[{'values':[1],'n':1,'expected':[1]}])['status']=='timeout';checks['timeout_detected']=True
    assert child('import os\ndef small_nnum(list1,n): return []','test',cases=[])['status']=='evaluator_policy_rejection';checks['unsafe_import_detected']=True
    for text in ['no code','```python\nnot python ?\n```']:
        try:parse(text);raise AssertionError('parse accepted')
        except (ValueError,SyntaxError):pass
    checks['parse_failure_detected']=True
    for arm in config()['conditions']:run_trial(run,arm,1,True)
    # Small workflow measurement, explicitly mock not formal evidence.
    benchmark(run);summary(run);review(run);save(run/'validation.json',checks)
    print(json.dumps(checks),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','calibrate','smoke','pilot','run','measure','summarize','review','preliminary']);p.add_argument('--task',default='T1');p.add_argument('--run-id',default='formal_t1_v1');a=p.parse_args()
    if a.task!='T1':raise SystemExit('Only T1 is activated; other tasks await contract review and completion gate.')
    run=ROOT/'runs'/a.run_id
    if not re.fullmatch(r'[A-Za-z0-9_-]+',a.run_id):raise SystemExit('Invalid run ID')
    run.mkdir(parents=True,exist_ok=True)
    if a.command=='prepare':prepare()
    elif a.command=='calibrate':calibrate()
    elif a.command=='smoke':smoke()
    elif a.command=='pilot':
        # Same format, separate context and separate folder; never pooled with formal results.
        r=api_call(run/'pilot/C0_1',messages('C0',1));code=parse(response_text(r));save(run/'pilot/dev.json',evaluate(code));print('Paid pilot complete',flush=True)
    elif a.command=='run':
        freeze(run)
        for item in read(ROOT/'prepared/order.json'):run_trial(run,item['condition'],item['trial'])
        benchmark(run);summary(run);review(run)
    elif a.command=='measure':freeze(run);benchmark(run);summary(run)
    elif a.command=='preliminary':freeze(run);prelim(run)
    elif a.command=='summarize':summary(run)
    elif a.command=='review':review(run)

if __name__=='__main__':main()
