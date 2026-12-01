"""Frozen supplementary T9 experiment; offline stages never read credentials."""
import argparse,ast,csv,hashlib,importlib.util,json,math,random,statistics,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;EXP=HERE.parent;ROOT=EXP.parent
sys.path.insert(0,str(EXP/'v7'));sys.path.insert(0,str(EXP/'v8'))
import workflow as w,transport,api
w.HERE=HERE
w.CONFIG=dict(w.CONFIG,benchmark_timeout_seconds=60)
read,save,digest=w.read,w.save,w.digest
PROFILES=['dense','medium','sparse','disjoint','asymmetric']
def costs():
    rs=[json.loads(x) for x in (EXP/'budget_ledger.jsonl').read_text().splitlines()]
    exposure,settled=transport.exposure(rs)
    return dict(exposure_usd=exposure,known_usd=sum(x['cost_upper_estimate_usd'] for x in settled),v9_exposure=transport.exposure([r for r in rs if r['request_path'].replace('\\','/').startswith('v9/')])[0],probe_exposure=transport.exposure([r for r in rs if r['request_path'].replace('\\','/').startswith('v10_analogy_probe/')])[0])
def ask(folder,msgs,tokens=4096,cap=.09):
    folder=Path(folder)
    if (folder/'parsed.json').exists():return read(folder/'parsed.json')
    if not (folder/'response.json').exists():
        c=costs();probe='v10_analogy_probe' in folder.parts
        assert c['probe_exposure' if probe else 'v9_exposure']+cap<=(1.40 if probe else 2.10),'supplement cap'
    upper=len(json.dumps(msgs,ensure_ascii=False).encode())+2048
    tokens=min(tokens,int((cap-upper*2/1e6)*1e6/10))
    assert tokens>=512
    raw=api.api_call(folder,msgs,max_tokens=tokens)
    try:q=w.parse(raw);assert isinstance(q,dict)
    except Exception as e:save(folder/'parse_failure.json',dict(error=type(e).__name__));raise
    save(folder/'parsed.json',q);return q
def oracle(args):
    X,Y,m,n=args;row=[0]*(n+1)
    for x in X[:m]:
        olddiag=0
        for j,y in enumerate(Y[:n],1):
            old=row[j];row[j]=olddiag+1 if x==y else max(row[j],row[j-1]);olddiag=old
    return row[n]
def table(args):
    X,Y,m,n=args;dp=[[0]*(n+1) for _ in range(m+1)]
    for i in range(1,m+1):
        for j in range(1,n+1):dp[i][j]=dp[i-1][j-1]+1 if X[i-1]==Y[j-1] else max(dp[i-1][j],dp[i][j-1])
    return dp[m][n]
def freeze():
    if (HERE/'manifest.json').exists():verify();print('FROZEN, no changes');return
    save(HERE/'budget_before.json',costs())
    config=dict(version='v9-t9-fixed-three',seed=912026,profiles=PROFILES,sizes=[100,1000],input_replicates=3,blocks=5,arms=['D','A','M'],candidates=3,repeats=5,solver_cap_usd=.12,planning_cap_usd=.03,generation_cap_usd=.09,model=read(EXP/'config.json')['model'],human_reviewed=False)
    save(HERE/'config.json',config)
    rng=random.Random(config['seed']);schedule=[]
    for b in range(1,6):
        arms=['D','A','M'];rng.shuffle(arms);schedule.append(dict(block=b,order=arms))
    save(HERE/'schedule.json',schedule)
    work=[]
    for profile in PROFILES:
        for n in config['sizes']:
            for rep in range(1,4):
                r=random.Random(919000+PROFILES.index(profile)*10000+n*10+rep);m=n;ny=n//10 if profile=='asymmetric' else n
                sigma=4 if profile in ['dense','disjoint'] else 4096 if profile=='sparse' else 64
                abc=[chr(0x1000+i) for i in range(sigma)];other=[chr(0x5000+i) for i in range(sigma)] if profile=='disjoint' else abc
                x=''.join(r.choices(abc,k=m));y=''.join(r.choices(other,k=ny))
                if profile not in ['disjoint','dense']:y=x[0]+y[1:]
                args=[x,y,m,ny];expected=oracle(args)
                from collections import Counter
                cx,cy=Counter(x),Counter(y);matches=sum(v*cy.get(k,0) for k,v in cx.items())
                work.append(dict(id=f'{profile}_n{n}_r{rep}',profile=profile,size=n,replicate=rep,args=args,expected=expected,batch=5 if n==100 else 1,matching_pairs=matches,match_density=matches/(m*ny)))
    for _ in range(100):
        x=''.join(rng.choices('abc',k=rng.randrange(12)));y=''.join(rng.choices('abc',k=rng.randrange(12)));a=[x,y,len(x),len(y)];assert oracle(a)==table(a)
    save(HERE/'workloads_private.json',work);save(HERE/'oracle_selftest.json',dict(passed=100,independent='full table vs rolling DP'))
    old=[]
    for row in csv.DictReader((EXP/'v8/runs/T9/candidate_results.csv').open(encoding='utf-8-sig')):
        p=Path(row['source_file']);code=p.read_text(encoding='utf-8');ident=f"b{int(row['block']):02}_{row['arm']}_c{row['candidate']}"
        dest=HERE/'frozen_v8_candidates'/f'{ident}.py';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(code,encoding='utf-8')
        old.append(dict(id=ident,arm=row['arm'],block=int(row['block']),candidate=row['candidate'],selected=row['selected']=='True',families=json.loads(row['families']),path=str(dest.relative_to(HERE)),sha256=digest(p)))
    assert len(old)==30;save(HERE/'existing_candidates.json',old)
    src=read(EXP/'v8/materials/T9/mapping/parsed.json');save(HERE/'materials.json',src)
    save(HERE/'task.json',w.tasks.TASKS['T9'])
    # Freeze literal prompts, not only a prompt generator.
    for block in schedule:
        for a in block['order']:save(HERE/'prompts'/f"b{block['block']:02}_{a}.json",messages(a))
    frozen=[HERE/'config.json',HERE/'schedule.json',HERE/'workloads_private.json',HERE/'materials.json',HERE/'task.json',HERE/'PROTOCOL.md',HERE/'run.py',EXP/'v10_analogy_probe/PROTOCOL.md']+list((HERE/'prompts').glob('*.json'))+list((HERE/'frozen_v8_candidates').glob('*.py'))
    save(HERE/'manifest.json',dict(utc=w.engine.now(),hashes={str(p.relative_to(EXP)):digest(p) for p in frozen}))
    print('FROZEN',len(work),'inputs',len(old),'old candidates',flush=True)
def verify():
    for p,h in read(HERE/'manifest.json')['hashes'].items():assert digest(EXP/p)==h,'Frozen drift '+p
def messages(arm):
    public='Task: '+w.tasks.TASKS['T9']['contract']+'\nInterface: '+w.tasks.TASKS['T9']['interface']+'\nExamples: '+json.dumps(read(EXP/'v7/prepared/T9/original.json')['test_list'])+'\nPublic workload: equal-weight geometric runtime over five families and both sizes 100 and 1000. Both string prefixes have size n except asymmetric Y has n//10. Families: dense random common alphabet size4; medium common alphabet64; sparse common alphabet4096 with at least one match; disjoint alphabets size4 each; asymmetric common alphabet64 with at least one match. No measured results or exact evaluation inputs are available. One selected implementation serves the entire distribution.'
    if arm!='D':public+='\nOptional mechanism material: '+json.dumps([dict(id=c['source_id'],mechanism=c['analogy' if arm=='A' else 'direct']) for c in read(HERE/'materials.json')['cards']])
    system=dict(role='system',content='Controlled software experiment. Use only this fresh context. Provide concise design justifications, not private reasoning. No measured claims. Known efficient algorithms, adaptive dispatch and constant-factor variants are allowed. Do not force a novel family or an unsuitable mapping. No test feedback or repair.')
    return [system,dict(role='user',content=public)]
def generate():
    verify()
    for b in read(HERE/'schedule.json'):
        for a in b['order']:
            dest=HERE/'runs'/f"block_{b['block']:03}"/a
            if (dest/'commit.json').exists() or (dest/'failure.json').exists():continue
            base=read(HERE/'prompts'/f"b{b['block']:02}_{a}.json")
            try:
                plan=ask(dest/'planning',base+[dict(role='user',content='Plan exactly THREE candidate implementations for the entire workload mixture. Return JSON {plans:[{id,strategy,fit}],selection_criteria}. Existing strategy variants are allowed; distinct names alone do not count as different algorithms. Each field <=35 words. No code.')],1024,.03)
                q=ask(dest/'generation',base+[dict(role='user',content='Planning output: '+json.dumps(plan)+'\nReturn JSON {candidates:[{id,strategy,mechanism,code}],selected_id,selection_reason}. Exactly THREE complete Python standard-library implementations, each implementing longest_common_subsequence(X,Y,m,n). Same core strategy with genuinely different implementation is allowed; do not force three algorithm families. Concise code; no tests, I/O or external state. Each explanation <=45 words. Declare retained/changed/rejected supplied mechanisms if any. Commit ONE candidate for equal-weight aggregate performance over ALL ten workload cells, before seeing tests/timings.')],4096,.09)
                cs=q['candidates'];assert len(cs)==3 and len({str(c['id']) for c in cs})==3 and str(q['selected_id']) in {str(c['id']) for c in cs}
                for c in cs:ast.parse(c['code'])
                save(dest/'commit.json',dict(utc=w.engine.now(),selected_id=str(q['selected_id']),parsed_sha256=digest(dest/'generation/parsed.json'),before_evaluation=True))
            except (ValueError,KeyError,TypeError,SyntaxError,AssertionError) as e:save(dest/'failure.json',dict(kind='generation_or_parse_failure',error=type(e).__name__,detail=str(e)[:200]))
            print('GENERATED',b['block'],a,flush=True)
def items(stage):
    if stage=='extension':
        for r in read(HERE/'existing_candidates.json'):yield dict(r,code=(HERE/r['path']).read_text(encoding='utf-8'))
    else:
        for b in read(HERE/'schedule.json'):
            for a in ['D','A','M']:
                d=HERE/'runs'/f"block_{b['block']:03}"/a
                if not (d/'commit.json').exists():continue
                commit=read(d/'commit.json');assert digest(d/'generation/parsed.json')==commit['parsed_sha256']
                for i,c in enumerate(read(d/'generation/parsed.json')['candidates'],1):yield dict(id=f"b{b['block']:02}_{a}_c{i}",arm=a,block=b['block'],candidate=str(c['id']),selected=str(c['id'])==commit['selected_id'],code=c['code'])
def evaluate(stage):
    verify();jobs=[];ws=read(HERE/'workloads_private.json');base=EXP/'v7/prepared/T9'
    candidates=list(items(stage))
    for family,code in w.CODE['T9'].items():candidates.append(dict(id='ref_'+family,arm='reference',block=0,candidate=family,selected=False,code=code))
    for c in candidates:
        d=HERE/'evaluation'/stage/c['id'];d.mkdir(parents=True,exist_ok=True);(d/'source.py').write_text(c['code'],encoding='utf-8')
        if not (d/'correctness.json').exists():
            dev=w.child('T9',c['code'],'test',cases=read(base/'dev.json'),original_tests=read(base/'original.json')['test_list']);held=w.child('T9',c['code'],'test',cases=read(base/'heldout.json')+ws,original_tests=[])
            save(d/'correctness.json',dict(dev=dev,heldout=held,correct=dev['status']==held['status']=='pass',code_sha256=hashlib.sha256(c['code'].encode()).hexdigest()))
        if read(d/'correctness.json')['correct']:
            for work in ws:jobs.append((c,d,work))
        print('CHECKED',stage,c['id'],read(d/'correctness.json')['correct'],flush=True)
    random.Random(919900+(stage=='new')).shuffle(jobs)
    save(HERE/'evaluation'/stage/'measurement_order.json',[dict(candidate=c['id'],workload=x['id']) for c,d,x in jobs])
    for j,(c,d,work) in enumerate(jobs):
        p=d/'measurements'/(work['id']+'.json')
        if not p.exists():save(p,dict(code_sha256=hashlib.sha256(c['code'].encode()).hexdigest(),workload={k:v for k,v in work.items() if k not in ['args','expected']},utc=w.engine.now(),timing=w.child('T9',c['code'],'timing',workload=work,repeats=5),memory=w.child('T9',c['code'],'memory',workload=work)))
        if (j+1)%30==0:print('MEASURED',stage,j+1,'/',len(jobs),flush=True)
    save(HERE/'evaluation'/stage/'complete.json',dict(candidates=len(candidates)-3,reference_candidates=3,measurement_inputs=len(jobs),utc=w.engine.now()))
def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','extension','generate','evaluate','budget']);a=p.parse_args()
    if a.stage=='freeze':freeze()
    elif a.stage=='extension':evaluate('extension')
    elif a.stage=='evaluate':evaluate('new')
    elif a.stage=='budget':print(json.dumps(costs(),indent=2))
    else:generate()
if __name__=='__main__':main()
