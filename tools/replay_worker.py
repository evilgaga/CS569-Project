"""Offline isolated replay. Reuse the archived corrected AST policy; never call an API."""
import copy,gc,importlib.util,json,platform,statistics,sys,time
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import psutil
spec=importlib.util.spec_from_file_location('archived_policy',Path(__file__).resolve().parents[1]/'experiments/v5/evaluator_v5_1/base_policy.py')
policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy);policy.ALLOWED.update({'re','string'})

def valid(task,result,expected):
    if task=='T1':return type(result) is list and result==expected
    if task=='T2':return type(result) is str and result==expected
    if task=='T3':return type(result) is list and all(type(v) is tuple and len(v)==2 and type(v[0]) is str and type(v[1]) is int for v in result) and [list(v) for v in result]==expected
    if task in ['T4','T5']:return type(result) is bool and result==expected
    return type(result) is int and result==expected

def invoke(f,task,case):
    args=copy.deepcopy(case['args']);value=f(*args)
    if args!=case['args']:raise AssertionError('input mutation')
    if not valid(task,value,case['expected']):raise AssertionError('wrong return value/type')
    return value

def main(p):
    assert p['function'].isidentifier();f,ns=policy.load(p['code']+'\nsmall_nnum = '+p['function']+'\n');task=p['task']
    if p['mode']=='test':
        passed=0;failures=[]
        for i,c in enumerate(p['cases']):
            try:invoke(f,task,c);passed+=1
            except Exception as e:
                if len(failures)<8:failures.append(dict(case=i,error=type(e).__name__,detail=str(e)[:200]))
        for text in p.get('original_tests',[]):
            try:exec(text,ns);passed+=1
            except Exception as e:failures.append(dict(original_test=text,error=type(e).__name__))
        total=len(p['cases'])+len(p.get('original_tests',[]));return dict(status='pass' if passed==total else 'fail',passed=passed,total=total,failures=failures)
    w=p['workload']
    if p['mode']=='memory':
        proc=psutil.Process();invoke(f,task,w);info=proc.memory_info()
        if platform.system()!='Windows':return dict(status='unsupported_peak_method',rss_bytes=info.rss,peak_mib=None,method='RSS snapshot only; not comparable to original Windows peak working set')
        peak=info.peak_wset;return dict(status='pass',peak_working_set_bytes=peak,peak_mib=peak/1048576,method='Windows peak working set including interpreter, input, expected and result')
    invoke(f,task,w);samples=[]
    for _ in range(5):
        args=[copy.deepcopy(w['args']) for _ in range(w['batch'])];results=[None]*len(args);gc.collect();start=time.perf_counter_ns()
        for i,a in enumerate(args):results[i]=f(*a)
        elapsed=time.perf_counter_ns()-start
        for a,value in zip(args,results):
            if a!=w['args'] or not valid(task,value,w['expected']):raise AssertionError('timed validation failed')
        samples.append(dict(elapsed_ns=elapsed,batch=w['batch'],per_call_ns=elapsed/w['batch']));del args,results
    return dict(status='pass',samples=samples,median_ns=statistics.median(x['per_call_ns'] for x in samples),warmups=1)

if __name__=='__main__':
    try:result=main(json.load(sys.stdin))
    except Exception as e:result=dict(status='exception',error=type(e).__name__,detail=str(e)[:500])
    print(json.dumps(result))
