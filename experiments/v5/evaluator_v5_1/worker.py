"""Generic task worker, reuses unchanged T1 AST/import policy."""
import copy,gc,json,statistics,sys,time
from pathlib import Path
sys.path.insert(0,sys.argv[1]);sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import psutil
import importlib.util
_policy_spec=importlib.util.spec_from_file_location("corrected_base_policy",Path(__file__).resolve().parent/"base_policy.py")
base=importlib.util.module_from_spec(_policy_spec);_policy_spec.loader.exec_module(base)
base.ALLOWED.update({'re','string'})

def validate(task,result,expected):
    if task=='T2':return type(result) is str and result==expected
    if task=='T3':return type(result) is list and all(type(x) is tuple and len(x)==2 and type(x[0]) is str and type(x[1]) is int for x in result) and [list(x) for x in result]==expected
    return type(result) is int and result==expected

def invoke(f,task,case):
    args=copy.deepcopy(case['args']);result=f(*args)
    if args!=case['args']:raise AssertionError('input mutation')
    if not validate(task,result,case['expected']):raise AssertionError('expected '+repr(case['expected'])[:400]+'; got '+repr(result)[:400])
    return result

def main(p):
    f,ns=base.load(p['code']+'\nsmall_nnum = '+p['function']+'\n')
    task=p['task'];mode=p['mode']
    if mode=='test':
        failures=[];passed=0
        for i,c in enumerate(p['cases']):
            try:invoke(f,task,c);passed+=1
            except Exception as e:
                if len(failures)<8:failures.append({'case':i,'args':c['args'] if len(repr(c['args']))<800 else repr(c['args'])[:800],'error':type(e).__name__+': '+str(e)[:600]})
        for t in p.get('original_tests',[]):
            try:exec(t,ns);passed+=1
            except Exception as e:failures.append({'original_test':t,'error':type(e).__name__+': '+str(e)[:600]})
        total=len(p['cases'])+len(p.get('original_tests',[]))
        return {'status':'pass' if passed==total else 'fail','passed':passed,'total':total,'failures':failures}
    w=p['workload'];proc=psutil.Process()
    if mode=='memory':
        before=proc.memory_info().rss;result=invoke(f,task,w);info=proc.memory_info();peak=getattr(info,'peak_wset',info.rss)
        return {'status':'pass','peak_working_set_bytes':peak,'peak_mib':peak/1048576,'before_call_rss_bytes':before,'method':'Windows process peak working set including interpreter, input, expected and result','unit':'bytes'}
    invoke(f,task,w)
    samples=[]
    for _ in range(p['repeats']):
        args=[copy.deepcopy(w['args']) for _ in range(w['batch'])];results=[None]*len(args);gc.collect()
        start=time.perf_counter_ns()
        for j,a in enumerate(args):results[j]=f(*a)
        elapsed=time.perf_counter_ns()-start
        for a,r in zip(args,results):
            if a!=w['args'] or not validate(task,r,w['expected']):raise AssertionError('timed validation failed')
        samples.append({'elapsed_ns':elapsed,'batch':w['batch'],'per_call_ns':elapsed/w['batch']});del args,results
    return {'status':'pass','samples':samples,'median_ns':statistics.median(x['per_call_ns'] for x in samples),'clock':'perf_counter_ns','warmups':1}

if __name__=='__main__':
    try:result=main(json.load(sys.stdin))
    except Exception as e:result={'status':'evaluator_policy_rejection' if isinstance(e,base.PolicyError) else 'exception','error_type':type(e).__name__,'error':str(e)[:1000]}
    print(json.dumps(result))
