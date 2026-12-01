"""Portable, offline reproduction of the course results. No API key is read."""
import argparse,csv,datetime,hashlib,importlib.util,json,math,os,platform,random,statistics,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;EXP=ROOT/'experiments'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,x):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def original(t):return next(x for x in read(EXP/'evidence/selected_tasks.json') if x['task_id']=={'T1':10,'T2':18,'T3':13,'T4':771,'T5':492,'T6':9,'T7':895,'T8':1,'T9':187,'T10':548}[t])
def historical_dir(i):return EXP/'runs'/(f'formal_t{i}_v4_llmc1' if i<=3 else 'formal_t9_v5_1_llmc1' if i==9 else f'formal_t{i}_v5_llmc1')
def dataset(t,scope):
    if scope=='final':p=EXP/'v7/prepared'/t;function='longest_common_subsequence' if t=='T9' else 'longest_increasing_subsequence'
    elif t=='T1':p=EXP/'prepared';function='small_nnum'
    else:p=EXP/'prepared_v2'/t if int(t[1:])<=5 else EXP/'v5/inputs'/t;function=read(p/'task.json')['function']
    def normalize(c):return c if 'args' in c else dict(args=[c['values'],c.get('n',c.get('k'))],expected=c['expected'])
    return dict(function=function,dev=[normalize(c) for c in read(p/'dev.json')],heldout=[normalize(c) for c in read(p/'heldout.json')],workloads=read(p/('workloads_private.json' if scope=='final' else 'workloads.json')))

def replay(out):
    historical=[]
    for i in range(1,11):
        q=read(historical_dir(i)/'summary.json');historical.append(dict(task='T'+str(i),version=historical_dir(i).name,**{a:q['counts'][a]['correct_code'] for a in ['C0','C1','C2']}))
    assert [sum(x[a] for x in historical) for a in ['C0','C1','C2']]==[50,50,45]
    save(out/'historical_correctness.json',historical)
    final=[];measurement_inputs=0;raw_samples=0
    for t in ['T9','T10']:
        rows=[]
        for b in range(1,6):
            folder=EXP/'v8/runs'/t/f'block_{b:03}'
            for a in ['D','A','M']:
                p=folder/a;q=read(p/'generation/parsed.json');commit=read(p/'commit.json');assert sha(p/'generation/parsed.json')==commit['parsed_sha256'];assert q['selected_id']==commit['selected_id']
                for i,c in enumerate(q['candidates'],1):
                    e=p/'evaluation'/f'candidate_{i}';correct=read(e/'correctness.json');assert correct['code_sha256']==hashlib.sha256(c['code'].encode()).hexdigest();assert (e/'source.py').read_text(encoding='utf-8')==c['code'].replace('\r\n','\n')
                    by={}
                    for fp in (e/'measurements').glob('*.json'):
                        m=read(fp);assert len(m['timing']['samples'])==5
                        ns=statistics.median(x['per_call_ns'] for x in m['timing']['samples']);assert ns==m['timing']['median_ns'];by.setdefault(m['workload']['size'],[]).append(ns);measurement_inputs+=1;raw_samples+=5
                    times={z:statistics.median(v) for z,v in by.items()};assert not correct['correct'] or len(times)==2 and all(len(v)==5 for v in by.values())
                    rows.append(dict(task=t,block=b,arm=a,candidate=i,selected=c['id']==q['selected_id'],correct=correct['dev']['status']==correct['heldout']['status']=='pass',times_ns=times))
            for fp in (folder/'reference_measurements').rglob('*.json'):
                m=read(fp);assert len(m['timing']['samples'])==5;measurement_inputs+=1;raw_samples+=5
        selected={(x['block'],x['arm']):x for x in rows if x['selected']};effects=[]
        for a,baseline in [('A','D'),('M','D'),('A','M')]:
            logs=[statistics.mean(math.log(selected[b,baseline]['times_ns'][z]/selected[b,a]['times_ns'][z]) for z in selected[b,a]['times_ns']) for b in range(1,6)]
            effects.append(dict(contrast=a+' vs '+baseline,geometric_speedup=math.exp(statistics.mean(logs))))
        counts={a:dict(selected_correct=sum(x['selected'] and x['correct'] and x['arm']==a for x in rows),correct_candidates=sum(x['correct'] and x['arm']==a for x in rows),candidates=sum(x['arm']==a for x in rows)) for a in ['D','A','M']}
        archived=read(EXP/'v8/runs'/t/'summary.json')
        for a,c in counts.items():assert c['selected_correct']==archived['counts'][a]['selected_correct'] and c['correct_candidates']==archived['counts'][a]['correct_candidates']
        for e in effects:assert math.isclose(e['geometric_speedup'],next(x['geometric_speedup'] for x in archived['effects'] if x['contrast']==e['contrast']),rel_tol=1e-10)
        final.append(dict(task=t,counts=counts,effects=effects));save(out/(t+'_reconstructed.json'),dict(rows=rows,counts=counts,effects=effects))
    assert measurement_inputs==800 and raw_samples==4000
    save(out/'verification.json',dict(status='passed',historical_passing=145,historical_trials=150,final_passing_candidates=sum(c['correct_candidates'] for x in final for c in x['counts'].values()),final_selected_passing=30,measurement_inputs=measurement_inputs,raw_timing_samples=raw_samples,api_calls=0))
    print(json.dumps(dict(status='passed',historical_correct=[50,50,45],final=final,raw_timing_samples=raw_samples),indent=2))

def candidates(scope,task=None,all_candidates=True):
    if scope=='final':
        for t in ['T9','T10']:
            if task and task!=t:continue
            for b in range(1,6):
                for a in ['D','A','M']:
                    p=EXP/'v8/runs'/t/f'block_{b:03}'/a;q=read(p/'generation/parsed.json')
                    for i,c in enumerate(q['candidates'],1):
                        if not all_candidates and c['id']!=q['selected_id']:continue
                        yield dict(task=t,id=f'{t}/block_{b:03}/{a}/candidate_{i}',code=c['code'],expected_correct=read(p/'evaluation'/f'candidate_{i}'/'correctness.json')['correct'],profile=next(x['profile'] for x in read(EXP/'v8/schedule.json') if x['task']==t and x['block']==b))
    else:
        for i in range(1,11):
            t='T'+str(i)
            if task and task!=t:continue
            for a in ['C0','C1','C2']:
                for trial in range(1,6):
                    p=historical_dir(i)/f'{a}_{trial}';final=read(p/'final.json');code=(p/'final.py').read_text(encoding='utf-8') if (p/'final.py').exists() else None
                    yield dict(task=t,id=f'{historical_dir(i).name}/{a}_{trial}',code=code,expected_correct=final['correct'])

def child(payload):
    import psutil
    clean={k:v for k,v in os.environ.items() if k.upper() in ['SYSTEMROOT','WINDIR','PATH','TEMP','TMP','COMSPEC','PATHEXT','HOME','LANG','LC_ALL']}
    with tempfile.TemporaryDirectory(prefix='cs569_replay_') as td:
        inp=Path(td)/'in.json';output=Path(td)/'out.json';err=Path(td)/'error.txt';inp.write_text(json.dumps(payload,ensure_ascii=True),encoding='ascii')
        with inp.open('rb') as fi,output.open('wb') as fo,err.open('wb') as fe:
            proc=subprocess.Popen([sys.executable,'-I',str(ROOT/'tools/replay_worker.py'),str(Path(psutil.__file__).parent.parent)],cwd=td,stdin=fi,stdout=fo,stderr=fe,env=clean);start=time.monotonic();reason=None
            while proc.poll() is None:
                if time.monotonic()-start>15:reason='timeout'
                try:
                    if psutil.Process(proc.pid).memory_info().rss>1024*1048576:reason='memory_limit'
                except psutil.NoSuchProcess:pass
                if reason:proc.kill();proc.wait();break
                time.sleep(.02)
        if reason:return dict(status=reason)
        try:return read(output)
        except (OSError,ValueError):return dict(status='worker_failure',detail=err.read_text(errors='replace')[-800:])

def fresh(args,out):
    rows=[];items=list(candidates(args.scope,args.task,all_candidates=args.all_candidates or args.mode=='tests'))
    if args.limit:items=items[:args.limit]
    if args.mode=='benchmark' and args.include_references:
        spec=importlib.util.spec_from_file_location('offline_references',EXP/'v7/references.py');refs=importlib.util.module_from_spec(spec);spec.loader.exec_module(refs)
        for block in read(EXP/'v8/schedule.json'):
            if args.task and args.task!=block['task']:continue
            for name,code in refs.CODE[block['task']].items():items.append(dict(task=block['task'],id=f"{block['task']}/block_{block['block']:03}/reference/{name}",code=code,expected_correct=True,profile=block['profile']))
    jobs={};by_id={}
    for item in items:
        if item['code'] is None:rows.append(dict(id=item['id'],status='no_code',archived_correct=item['expected_correct']));continue
        ds=dataset(item['task'],args.scope);base=dict(task=item['task'],function=ds['function'],code=item['code'])
        dev=child(dict(base,mode='test',cases=ds['dev'],original_tests=original(item['task'])['test_list']));held=child(dict(base,mode='test',cases=ds['heldout'],original_tests=[]));correct=dev['status']==held['status']=='pass';row=dict(id=item['id'],dev=dev,heldout=held,correct=correct,archived_correct=item['expected_correct'])
        if args.mode=='benchmark' and correct:
            row['measurements']=[]
            for w in ds['workloads']:
                if w['profile']!=item['profile']:continue
                group=(item['task'],int(item['id'].split('/')[1].split('_')[1]));jobs.setdefault(group,[]).append((item['id'],base,w))
        rows.append(row);by_id[item['id']]=row;print(item['id'],dev['status'],held['status'],flush=True)
    order=[]
    for (t,b),group in jobs.items():
        random.Random(188000+int(t[1:])*100+b).shuffle(group)
        for ident,base,w in group:
            order.append(dict(id=ident,workload=w['id']));by_id[ident]['measurements'].append(dict(workload={k:v for k,v in w.items() if k not in ['args','expected']},timing=child(dict(base,mode='timing',workload=w)),memory=child(dict(base,mode='memory',workload=w))))
        print('BENCHMARKED',t,b,len(group),'inputs',flush=True)
    if order:save(out/'measurement_order.json',order)
    save(out/'fresh_evaluation.json',dict(kind='new_local_evaluation_not_original_presentation_data',environment=dict(python=sys.version,os=platform.platform(),cpu=platform.processor()),scope=args.scope,rows=rows,correct=sum(x.get('correct',False) for x in rows),total=len(rows),deviations=sum(x.get('correct',False)!=x['archived_correct'] for x in rows),api_calls=0))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['recorded','figures','tests','benchmark'],default='recorded');p.add_argument('--scope',choices=['final','historical'],default='final');p.add_argument('--task',choices=['T'+str(i) for i in range(1,11)]);p.add_argument('--limit',type=int);p.add_argument('--all-candidates',action='store_true');p.add_argument('--include-references',action='store_true');p.add_argument('--out',type=Path);args=p.parse_args()
    if args.mode=='benchmark' and args.scope!='final':p.error('Fresh benchmark replay is provided for the final v8 pilot only.')
    if args.scope=='final' and args.task and args.task not in ['T9','T10']:p.error('Final pilot tasks are T9 and T10.')
    out=args.out or ROOT/'reproduction_runs'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');out=out.resolve()
    try:out.relative_to(EXP.resolve());p.error('Output must not overwrite archived experiments.')
    except ValueError:pass
    out.mkdir(parents=True,exist_ok=True)
    if args.mode in ['recorded','figures']:
        replay(out)
        if args.mode=='figures':subprocess.run([sys.executable,str(ROOT/'outputs/Course_Final_2026-12-02/build_figures.py')],check=True)
    else:fresh(args,out)
    print('Output:',out)
if __name__=='__main__':main()
