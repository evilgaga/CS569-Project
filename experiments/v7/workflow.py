"""Offline preparation and response-driven stages. No network or credential access."""
import argparse,ast,copy,hashlib,importlib.util,json,os,random,statistics,subprocess,sys,tempfile,time
from pathlib import Path
import psutil
from references import CODE,FAMILIES
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import engine
spec=importlib.util.spec_from_file_location('v7_task_library',ROOT/'v5/tasks.py');tasks=importlib.util.module_from_spec(spec);spec.loader.exec_module(tasks)
read,save,digest=engine.read,engine.save,engine.digest
CONFIG=read(HERE/'config.json')
PROFILES={'T9':{'dense':'Shared small alphabet, both prefix lengths 30 and 300 matter equally.','disjoint':'Disjoint alphabets, both prefix lengths 30 and 300 matter equally.'},'T10':{'random':'Random integers with duplicates, lengths 100 and 3000 matter equally.','increasing':'Strictly increasing values, lengths 100 and 3000 matter equally.','descending':'Strictly decreasing values, lengths 100 and 3000 matter equally.'}}

def pdir(t):return HERE/'prepared'/t
def rdir(t,b):return HERE/'runs'/t/f'block_{b:03}'
def snapshot():return {str(p.relative_to(ROOT)):digest(p) for r in (ROOT/'runs').glob('formal_*') for p in r.rglob('*') if p.is_file()}
def parse(raw):
    if isinstance(raw,dict) and 'choices' in raw:raw=raw['choices'][0]['message']['content']
    if isinstance(raw,str):
        text=raw.strip()
        if text.startswith('```json') and text.endswith('```'):text=text[7:-3].strip()
        return json.loads(text)
    return raw

def child(t,code,mode,**kw):
    payload=dict(task=t,function=tasks.TASKS[t]['function'],code=code,mode=mode,**kw)
    limit=CONFIG['correctness_timeout_seconds'] if mode=='test' else CONFIG['benchmark_timeout_seconds']
    with tempfile.TemporaryDirectory(prefix='analogy_v7_') as td:
        ip=Path(td)/'in.json';op=Path(td)/'out.json';ep=Path(td)/'err.txt';ip.write_text(json.dumps(payload,ensure_ascii=True),encoding='ascii')
        clean={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','TEMP','TMP','PATH','COMSPEC','PATHEXT'}}
        with ip.open('rb') as inp,op.open('wb') as out,ep.open('wb') as err:
            proc=subprocess.Popen([sys.executable,'-I',str(ROOT/'v5/evaluator_v5_1/worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=inp,stdout=out,stderr=err,env=clean);start=time.monotonic();reason=None
            while proc.poll() is None:
                if time.monotonic()-start>limit:reason='timeout'
                try:
                    if psutil.Process(proc.pid).memory_info().rss>CONFIG['memory_limit_mib']*1048576:reason='memory_limit'
                except psutil.NoSuchProcess:pass
                if reason:proc.kill();proc.wait();break
                time.sleep(.02)
        if reason:return dict(status=reason,timeout_seconds=limit)
        try:return read(op)
        except (ValueError,OSError):return dict(status='worker_failure',exit_code=proc.returncode,stderr=ep.read_text(errors='replace')[:800])

def public(t,profile):
    original=read(pdir(t)/'original.json')
    return '\n'.join(['Task contract: '+tasks.TASKS[t]['contract'],'Interface: '+tasks.TASKS[t]['interface'],'Public examples: '+json.dumps(original['test_list']),'Public workload profile: '+PROFILES[t][profile]])

def messages(t,profile,stage,initial=None,cards=None):
    base=public(t,profile)
    if stage=='source':
        instruction='Generate THREE distinct computing-domain mechanism candidates in a fresh independent context. Do not write target code. Return a JSON object with candidates, each with id, shared_core, analogy, direct, analogy_clause_ids, direct_clause_ids, information_alignment. shared_core is a list of objects {id,kind,text}, kind relation/action/decision. The SAME shared_core will be supplied in both presentations. analogy and direct are English texts of 55–110 words each, paired length ratio at most 1.10. Analogy uses Objects/Relations/Actions plus source-to-target mapping from another computing subsystem; direct describes the equivalent target entities and operations without a source metaphor. Both must preserve ALL canonical clauses. Clause-ID lists must each cover all shared_core IDs. information_alignment explains correspondences and possible extra cues for review. Equalize algorithm names, formulas, assumptions, complexity hints and exceptions: nothing may occur on only one side. No measured performance claims, no actual hidden inputs, no resampling based on outcomes. Return only JSON.'
    elif stage in ['B0','B1']:
        instruction='Compare every supplied candidate for the public workload family. Commit to ONE candidate before seeing timing or implementations. Both public sizes matter equally. Return JSON {selected_id,comparisons:[{id,fit,cost_prediction,tradeoff}],reason}, with each explanation <=60 words. Costs are predictions, never claim measured speed. No code, no tests. Candidates: '+json.dumps(cards)
    else:
        instruction='Return JSON {candidates:[{id,strategy,mechanism,code}],exhaustion_reason}. Propose up to THREE meaningfully different correct strategies, each with complete Python source in code implementing the stated interface. Each strategy/mechanism <=60 words. Do not rename one strategy three times. If fewer are coherent, provide fewer and explain; no invented duplicates. No I/O, external state or tests. No measured performance claims. Code must implement the proposed mechanism; optimized changes to supplied source actions must be explicitly declared in mechanism. No source labels in code comments.'
        if stage!='initial':instruction+=' Add strategies absent from the frozen initial set; a duplicate family will not count as a discovery. Frozen initial output: '+json.dumps(initial)
        if stage=='A0':instruction+=' No external analogy or strategy hint is supplied. Use this additional planning opportunity to explore alternatives.'
        elif stage in ['A1','A2']:instruction+=' Supplied mechanism candidates: '+json.dumps(cards)+'. Use them to explore additional strategies, explicitly preserving or declaring changes to their relationships/actions/decisions; do not force an invalid mapping.'
    return [dict(role='system',content='You participate in a controlled software-planning study. Use only this context; do not claim unseen tests or timings. Give concise design justifications, not private reasoning.'),dict(role='user',content=base+'\n'+instruction)]

def check_material(q):
    q=parse(q);cs=q.get('candidates') if isinstance(q,dict) else None
    if not isinstance(cs,list) or len(cs)!=3:raise ValueError('three material candidates required')
    if len({x['id'] for x in cs})!=3:raise ValueError('duplicate source IDs')
    for c in cs:
        clauses=c.get('shared_core');ids=[x['id'] for x in clauses] if isinstance(clauses,list) else []
        if not ids or len(set(ids))!=len(ids):raise ValueError('unique canonical clauses required')
        if any(x.get('kind') not in ['relation','action','decision'] or not x.get('text') for x in clauses):raise ValueError('invalid canonical clause')
        if set(c.get('analogy_clause_ids',[]))!=set(ids) or set(c.get('direct_clause_ids',[]))!=set(ids):raise ValueError('asymmetric clause coverage')
        wc=[len(c[k].split()) for k in ['analogy','direct']]
        if min(wc)<CONFIG['card_render_words_min'] or max(wc)>CONFIG['card_render_words_max'] or max(wc)/min(wc)>CONFIG['paired_render_length_ratio_max']:raise ValueError('paired word limits')
        if not isinstance(c.get('information_alignment'),str) or not c['information_alignment'].strip():raise ValueError('alignment evidence missing')
    return q

def check_candidates(q,t):
    q=parse(q);cs=q.get('candidates') if isinstance(q,dict) else None
    if not isinstance(cs,list) or len(cs)>3:raise ValueError('up to three candidates')
    if len({x.get('id') for x in cs})!=len(cs):raise ValueError('candidate IDs must be unique')
    if len(cs)<3 and not q.get('exhaustion_reason'):raise ValueError('record missing candidates')
    for c in cs:
        for field in ['id','strategy','mechanism','code']:
            if not isinstance(c.get(field),str) or not c[field].strip():raise ValueError('missing candidate field')
        if any(len(c[k].split())>CONFIG['rationale_max_words'] for k in ['strategy','mechanism']):raise ValueError('rationale too long')
        tree=ast.parse(c['code'])
        if not any(isinstance(n,ast.FunctionDef) and n.name==tasks.TASKS[t]['function'] for n in tree.body):raise ValueError('wrong interface')
    return q

def presented(bundle,stage,order):
    field='analogy' if stage in ['A1','B1'] else 'direct'
    cs=bundle['candidates']
    return [dict(id=f'C{k+1}',shared_core=cs[j]['shared_core'],presentation=cs[j][field]) for k,j in enumerate(order)]

def validate_selection(q,ids):
    q=parse(q)
    if q.get('selected_id') not in ids:raise ValueError('unknown selection')
    rows=q.get('comparisons',[])
    if len(rows)!=len(ids) or {x.get('id') for x in rows}!=set(ids):raise ValueError('compare all candidates')
    for row in rows:
        if any(not isinstance(row.get(k),str) or not row[k].strip() or len(row[k].split())>60 for k in ['fit','cost_prediction','tradeoff']):raise ValueError('invalid comparison')
    if not q.get('reason') or len(q['reason'].split())>60:raise ValueError('selection reason limit')
    return q

def workload(t,profile,n,rep):
    rng=random.Random(CONFIG['seeds']['benchmark']+int(t[1:])*100000+n*10+rep+list(PROFILES[t]).index(profile)*1000000)
    if t=='T9':
        alphabet='abcd';other='wxyz' if profile=='disjoint' else alphabet
        x=''.join(rng.choices(alphabet,k=n));y=''.join(rng.choices(other,k=n));args=[x,y,n,n]
    elif profile=='increasing':
        offset=rng.randrange(-10000,10000);args=[[offset+2*i for i in range(n)]]
    elif profile=='descending':
        offset=rng.randrange(-10000,10000);args=[[offset-2*i for i in range(n)]]
    else:args=[[rng.randrange(-max(2,n//4),max(3,n//4)) for _ in range(n)]]
    if t=='T9':expected=tasks.oracle(t,args)
    else:
        # Coordinate-indexed recurrence independently cross-checked with exhaustive oracle.
        ns={};exec(CODE[t]['tree'],ns);expected=ns[tasks.TASKS[t]['function']](*copy.deepcopy(args))
    return dict(id=f'{profile}_n{n}_r{rep}',profile=profile,size=n,replicate=rep,args=args,expected=expected,batch=5 if n<=100 else 1)

def prepare():
    HERE.mkdir(exist_ok=True)
    if (HERE/'preparation_manifest.json').exists():verify();print('already frozen; no regeneration');return
    if not (HERE/'prior_formal_hashes.json').exists():save(HERE/'prior_formal_hashes.json',snapshot())
    originals=read(ROOT/'evidence/selected_tasks.json');schedule=[]
    for t in CONFIG['tasks']:
        p=pdir(t);save(p/'task.json',tasks.TASKS[t]);save(p/'original.json',next(x for x in originals if x['task_id']==tasks.TASKS[t]['mbpp_id']));save(p/'strategy_catalog.json',tasks.TASKS[t]['catalog'])
        dev=tasks.cases(t,CONFIG['seeds']['dev']+int(t[1:]));held=tasks.cases(t,CONFIG['seeds']['heldout']+int(t[1:]),True);seen={json.dumps(x['args'],sort_keys=True) for x in dev}
        for text in read(p/'original.json')['test_list']:
            call=ast.parse(text).body[0].test.left;seen.add(json.dumps([ast.literal_eval(x) for x in call.args],sort_keys=True))
        held=[x for x in held if json.dumps(x['args'],sort_keys=True) not in seen];save(p/'dev.json',dev);save(p/'heldout.json',held)
        for family,code in CODE[t].items():
            fp=p/'reference_code'/f'{family}.py';fp.parent.mkdir(parents=True,exist_ok=True);fp.write_text(code,encoding='utf-8')
        workloads=[workload(t,profile,n,rep) for profile in PROFILES[t] for n in ([30,300] if t=='T9' else [100,3000]) for rep in range(1,6)];save(p/'workloads_private.json',workloads)
        profiles=['dense','disjoint']*5 if t=='T9' else ['random']*4+['increasing']*3+['descending']*3
        rng=random.Random(CONFIG['seeds']['schedule']+int(t[1:]));rng.shuffle(profiles)
        for b,profile in enumerate(profiles,1):
            order=list(range(3));rng.shuffle(order);arms=CONFIG['a_conditions'][:];rng.shuffle(arms);b_arms=CONFIG['b_conditions'][:];rng.shuffle(b_arms)
            block=dict(task=t,block=b,profile=profile,a_order=arms,b_order=b_arms,candidate_order=order);schedule.append(block)
            save(p/f'prompts/block_{b:03}/source.json',messages(t,profile,'source'));save(p/f'prompts/block_{b:03}/initial.json',messages(t,profile,'initial'))
    save(HERE/'schedule.json',schedule)
    save(HERE/'material_review_template.json',dict(status='pending',reviewer='',human_reviewed=False,checks={k:None for k in ['same_canonical_information','equivalent_mapping_information','no_extra_algorithm_or_formula','same_names_assumptions_exceptions','distinct_mechanisms','source_is_computing','no_hidden_input_or_timing','no_code_or_answer_encoding']},notes='',raw_response_sha256=''))
    fields=['task','block','stage','candidate_id','blind_id','strategy_family','correct','near_optimal','new_vs_initial','relations_preserved','actions_preserved','decisions_preserved','committed_core_realized','mechanism_primary','code_evidence','execution_example','reviewer','human_reviewed','notes']
    (HERE/'human_review_template.csv').write_text(','.join(fields)+'\n',encoding='utf-8-sig')
    import materials
    materials.main()
    core=[*list(HERE.glob('*.py')),HERE/'config.json',HERE/'PROTOCOL.md',HERE/'material_review_template.json',ROOT/'config.json',ROOT/'engine.py',ROOT/'v5/tasks.py',ROOT/'v5/evaluator_v5_1/worker.py',ROOT/'v5/evaluator_v5_1/base_policy.py',HERE/'schedule.json',HERE/'prior_formal_hashes.json',*list((HERE/'prepared').rglob('*'))]
    save(HERE/'preparation_manifest.json',dict(status='prepared_no_model_calls',environment=engine.env(),hashes={str(p.relative_to(ROOT)):digest(p) for p in core if p.is_file()}));print('prepared 20 paired blocks, source/initial prompts and private test inputs; no API calls')

def verify():
    for rel,h in read(HERE/'preparation_manifest.json')['hashes'].items():assert digest(ROOT/rel)==h,'drift '+rel
    assert snapshot()==read(HERE/'prior_formal_hashes.json'),'prior formal records changed'

def calibrate():
    verify();rows=[];validation=[]
    for t in CONFIG['tasks']:
        p=pdir(t);orig=read(p/'original.json');checks=tasks.checks(t)
        for family,code in CODE[t].items():
            result=dict(task=t,family=family,kind='handwritten_reference_not_llm',oracle_checks=checks,dev=child(t,code,'test',cases=read(p/'dev.json'),original_tests=orig['test_list']),heldout=child(t,code,'test',cases=read(p/'heldout.json'),original_tests=[]))
            assert result['dev']['status']==result['heldout']['status']=='pass',result
            validation.append(result)
        for w in read(p/'workloads_private.json'):
            for family,code in CODE[t].items():
                fp=HERE/'calibration'/t/family/(w['id']+'.json')
                if fp.exists():row=read(fp)
                else:
                    row=dict(task=t,family=family,workload={k:v for k,v in w.items() if k not in ['args','expected']},kind='handwritten_reference_not_llm',source_sha256=hashlib.sha256(code.encode()).hexdigest(),timing=child(t,code,'timing',workload=w,repeats=5),memory=child(t,code,'memory',workload=w));save(fp,row)
                rows.append(row)
        print(t,'handwritten reference calibration complete',flush=True)
    save(HERE/'calibration/validation.json',validation)
    aggregate=[]
    for t in CONFIG['tasks']:
        for profile in PROFILES[t]:
            for n in ([30,300] if t=='T9' else [100,3000]):
                times={}
                for family in CODE[t]:
                    rr=[x for x in rows if x['task']==t and x['family']==family and x['workload']['profile']==profile and x['workload']['size']==n];vv=[x['timing']['median_ns'] for x in rr if x['timing']['status']=='pass'];times[family]=statistics.median(vv) if len(vv)==5 else None
                valid=[v for v in times.values() if v is not None];best=min(valid) if len(valid)==3 else None
                aggregate.append(dict(task=t,profile=profile,size=n,median_ns=times,best_measured_ns=best,near_optimal_families=[k for k,v in times.items() if best and v/best<=CONFIG['near_optimal_ratio']],practical_ties=[k for k,v in times.items() if best and v/best<=CONFIG['practical_equivalence_ratio']],ranking_status='complete' if best else 'pending_censored'))
    save(HERE/'calibration/summary.json',dict(kind='handwritten_reference_not_llm',measurement_records=len(rows),timing_failures=sum(x['timing']['status']!='pass' for x in rows),memory_failures=sum(x['memory']['status']!='pass' for x in rows),raw_timing_samples=sum(len(x['timing'].get('samples',[])) for x in rows),rows=aggregate));print('calibration saved; not experimental LLM results')

def ingest(t,b,stage,file):
    verify();folder=rdir(t,b)/stage
    if (folder/'response.json').exists():raise ValueError('response already committed; never overwrite')
    raw=read(Path(file));assert not str(raw.get('kind','')).startswith('mock'),'mock cannot enter production records'
    q=check_material(raw) if stage=='source' else check_candidates(raw,t) if stage in ['initial','A0','A1','A2'] else validate_selection(raw,['C1','C2','C3'])
    # Import never grants material approval and never auto-executes code.
    save(folder/'response.json',raw);save(folder/'parsed.json',q);save(folder/'commit.json',dict(raw_sha256=digest(folder/'response.json'),parsed_sha256=digest(folder/'parsed.json'),utc=engine.now(),origin_file=str(Path(file).resolve()),stage=stage,kind='api_response_with_usage' if raw.get('choices') and raw.get('usage') else 'imported_unverified'))
    print('committed',folder)

def branches(t,b,reviewfile):
    verify();block=next(x for x in read(HERE/'schedule.json') if x['task']==t and x['block']==b);folder=rdir(t,b)
    if (folder/'initial/failure.json').exists():
        for stage in CONFIG['a_conditions']:save(folder/stage/'failure.json',dict(status='initial_unavailable',included_in_denominator=True))
        print('initial failed; three branches retained as unavailable');return
    initial=read(folder/'initial/parsed.json');assert digest(folder/'initial/parsed.json')==read(folder/'initial/commit.json')['parsed_sha256']
    if (folder/'source/failure.json').exists():
        for stage in ['A1','A2']:save(folder/stage/'failure.json',dict(status='source_unavailable',included_in_denominator=True))
        save(folder/'A0/request_messages.json',messages(t,block['profile'],'A0',initial))
        save(folder/'branch_manifest.json',dict(hashes={str(p.relative_to(HERE)):digest(p) for p in [folder/'initial/commit.json',folder/'source/failure.json',folder/'A0/request_messages.json']}));print('source failed; A0 exported, A1/A2 retained as unavailable');return
    assert digest(folder/'source/parsed.json')==read(folder/'source/commit.json')['parsed_sha256']
    bundle=check_material(read(folder/'source/parsed.json'));review=read(Path(reviewfile))
    assert review['status']=='approved' and review['human_reviewed'] is True and review['reviewer'] and all(v is True for v in review['checks'].values())
    assert set(review['checks'])==set(read(HERE/'material_review_template.json')['checks'])
    assert review['raw_response_sha256']==read(folder/'source/commit.json')['raw_sha256']
    for stage in CONFIG['a_conditions']:
        save(folder/stage/'request_messages.json',messages(t,block['profile'],stage,initial,presented(bundle,stage,block['candidate_order']) if stage!='A0' else None))
    save(folder/'material_review.json',review);save(folder/'branch_manifest.json',dict(hashes={str(p.relative_to(HERE)):digest(p) for p in [folder/'initial/commit.json',folder/'source/commit.json',folder/'material_review.json',*list(folder.glob('A*/request_messages.json'))]}));print('paired branches exported; no calls made')

def material_review(t,b,file,fixed=False):
    verify();review=read(Path(file));folder=pdir(t) if fixed else rdir(t,b)
    assert review.get('human_reviewed') is True and review.get('reviewer') and review['status'] in ['approved','rejected']
    sha=digest(pdir(t)/'B_materials.json') if fixed else read(folder/'source/commit.json')['raw_sha256']
    assert review['raw_response_sha256']==sha
    assert set(review['checks'])==set(read(HERE/'material_review_template.json')['checks'])
    if review['status']=='approved':assert all(v is True for v in review['checks'].values())
    stages=['B0','B1'] if fixed else ['initial']
    assert not any((rdir(t,i)/stage/'commit.json').exists() for i in range(1,11) for stage in stages),'review before target calls'
    dest=folder/('B_material_review.json' if fixed else 'material_review.json')
    if dest.exists():assert read(dest)==review
    else:save(dest,review)
    if not fixed and review['status']=='rejected':save(folder/'source/failure.json',dict(status='semantic_material_rejected',included_in_denominator=True,raw_response_sha256=sha))
    print('material review recorded without changing source',dest)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','verify','calibrate','ingest','branches','material-review']);ap.add_argument('--task',choices=CONFIG['tasks']);ap.add_argument('--block',type=int);ap.add_argument('--stage',choices=['source','initial','A0','A1','A2','B0','B1']);ap.add_argument('--file');a=ap.parse_args()
    if a.command in ['prepare','verify','calibrate']:globals()[a.command]()
    elif a.command=='ingest':ingest(a.task,a.block,a.stage,a.file)
    elif a.command=='material-review':material_review(a.task,a.block,a.file,a.stage in ['B0','B1'])
    else:branches(a.task,a.block,a.file)
if __name__=='__main__':main()
