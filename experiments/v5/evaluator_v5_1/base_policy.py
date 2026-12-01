"""Private subprocess evaluator. Input JSON via stdin; output JSON via stdout."""
import ast,builtins,gc,json,sys,time,statistics
from pathlib import Path
sys.path.insert(0,sys.argv[1]) # trusted psutil installation path supplied by parent
import psutil

ALLOWED={'heapq','collections','bisect','math','itertools','functools','operator','statistics','array','typing','random'}
class PolicyError(Exception): pass

def load(code):
    tree=ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            names=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module or '']
            if any(n.split('.')[0] not in ALLOWED for n in names): raise PolicyError('import outside allowed standard-library set')
        if isinstance(node,ast.Attribute) and node.attr.startswith('_') and node.attr != '__getitem__': raise PolicyError('private attribute access')
        if isinstance(node,ast.Name) and node.id.startswith('__'): raise PolicyError('dunder access')
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in {'exec','eval','open','compile','input','breakpoint','globals','locals','vars','getattr','setattr','delattr','dir','help','exit','quit','__import__'}: raise PolicyError('external state or reflection')
    safe=dict(vars(builtins))
    for n in ['open','exec','eval','compile','input','breakpoint','globals','locals','vars','getattr','setattr','delattr','dir','help','exit','quit']: safe.pop(n,None)
    real_import=builtins.__import__
    def guarded(name,*args,**kwargs):
        if name.split('.')[0] not in ALLOWED: raise PolicyError('import outside policy')
        return real_import(name,*args,**kwargs)
    safe['__import__']=guarded
    ns={'__builtins__':safe,'__name__':'candidate'}
    exec(compile(tree,'candidate.py','exec'),ns)
    f=ns.get('small_nnum')
    if not callable(f): raise ValueError('missing callable small_nnum')
    return f,ns

def check(f,case):
    a=case['values'].copy(); result=f(a,case['n'])
    if type(result) is not list or result!=case['expected'] or any(type(x) is not int for x in result):
        raise AssertionError('output mismatch: expected '+repr(case['expected'])[:300]+'; got '+repr(result)[:300])
    if a!=case['values']: raise AssertionError('input mutation')
    return result

def main(p):
    f,ns=load(p['code']); mode=p['mode']
    if mode=='test':
        failures=[]; passed=0
        for i,case in enumerate(p['cases']):
            try: check(f,case);passed+=1
            except Exception as e:
                if len(failures)<8: failures.append({'case':i,'values':case['values'][:100],'n':case['n'],'error':type(e).__name__+': '+str(e)[:500]})
        for t in p.get('original_tests',[]):
            try:exec(t,ns);passed+=1
            except Exception as e:failures.append({'original_test':t,'error':type(e).__name__+': '+str(e)[:500]})
        total=len(p['cases'])+len(p.get('original_tests',[]))
        return {'status':'pass' if passed==total else 'fail','passed':passed,'total':total,'failures':failures}
    w=p['workload'];case={'values':w['values'],'n':w['k'],'expected':w['expected']}
    proc=psutil.Process()
    if mode=='memory':
        before=proc.memory_info().rss
        result=check(f,case)
        info=proc.memory_info();peak=getattr(info,'peak_wset',info.rss)
        return {'status':'pass','peak_working_set_bytes':peak,'peak_mib':peak/1048576,'before_call_rss_bytes':before,'method':'Windows process peak working set, including interpreter, inputs, expected and output','unit':'bytes','result_length':len(result)}
    check(f,case) # one warmup and validation, untimed
    samples=[]
    for _ in range(p['repeats']):
        args=[w['values'].copy() for _ in range(w['batch'])]
        gc.collect()
        results=[None]*len(args)
        start=time.perf_counter_ns()
        for j,a in enumerate(args): results[j]=f(a,w['k'])
        elapsed=time.perf_counter_ns()-start
        for a,result in zip(args,results):
            if a!=w['values'] or type(result) is not list or result!=w['expected']:raise AssertionError('timed output mismatch or mutation')
        samples.append({'elapsed_ns':elapsed,'batch':w['batch'],'per_call_ns':elapsed/w['batch']})
        del args,results
    return {'status':'pass','samples':samples,'median_ns':statistics.median(x['per_call_ns'] for x in samples),'clock':'perf_counter_ns','warmups':1}

if __name__=='__main__':
    try:result=main(json.load(sys.stdin))
    except Exception as e:result={'status':'evaluator_policy_rejection' if isinstance(e,PolicyError) else 'exception','error_type':type(e).__name__,'error':str(e)[:1000]}
    print(json.dumps(result))
