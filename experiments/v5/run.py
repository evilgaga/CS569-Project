"""Independent LLM source stage plus strict-mechanism code trials, T4–T10."""
import argparse,ast,copy,csv,importlib.util,json,re,statistics,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'v2'))
import runner as v2
from runner import shared,read,save,digest
import backend
import api
shared.api_call=api.api_call
spec=importlib.util.spec_from_file_location('mandatory_v3',ROOT/'v3/run.py');v3=importlib.util.module_from_spec(spec);spec.loader.exec_module(v3)
TASKS=['T'+str(i) for i in range(4,11)]

def paths(task):return HERE/'prepared'/task,ROOT/'runs'/('formal_'+task.lower()+'_v5_llmc1')
def old_prep(task):return v2.paths(task)[0] if task in ['T4','T5'] else HERE/'inputs'/task
def old_run(task):return v2.paths(task)[1] if task in ['T4','T5'] else None
def definition(task):
    if task=='T1':return {'function':'small_nnum','interface':'small_nnum(list1, n)','mbpp_id':10,'title':'选择最小的 k 个值','contract':shared.CONTRACT}
    return v2.TASKS[task] if task in ['T4','T5'] else read(old_prep(task)/'task.json') if (old_prep(task)/'task.json').exists() else backend.TASKS[task]
def original(task):return next(x for x in read(ROOT/'evidence/selected_tasks.json') if x['task_id']==definition(task)['mbpp_id'])
def evaluate(task,code,heldout=False):return v2.evaluate(task,code,heldout) if task in ['T4','T5'] else backend.evaluate(task,code,heldout)
def child(task,code,mode,**kw):return v2.child(task,code,mode,**kw) if task in ['T4','T5'] else backend.child(task,code,mode,**kw)
def source(task,arm,trial):
    if arm=='C0':return None
    if arm=='C1':return read(paths(task)[0]/'c1_source.json')
    return backend.distant(task,trial)

def old_snapshot():
    return {str(p.relative_to(ROOT)):digest(p) for run in ROOT.joinpath('runs').glob('formal_*') if '_v5_' not in run.name for p in run.rglob('*') if p.is_file()}

def source_messages(task):
    t=definition(task)
    return [{'role':'system','content':'You are the analogy-source generator in an experiment. Generate one computing-domain source mechanism for a separate code-writing model. You do not write target code. You will not receive generated implementations, evaluation feedback or performance results.'},{'role':'user','content':'Target task: '+original(task)['text']+'\nInterface: '+t['interface']+'\nContract: '+t['contract']+'\nPublic examples:\n'+'\n'.join(original(task)['test_list'])+'\nPropose ONE source mechanism from a computing subsystem or computational process with structurally corresponding objects, relations and actions. It should be a source description rather than target Python pseudocode or a mere renamed restatement. Do not give multiple candidates or Python code. Return exactly one fenced JSON object with string fields source_domain (must be computing), source_title, description, core_mechanism, mapping_rationale. description must be 45–65 whitespace-delimited words total and use the format Objects: ... Relations: ... Actions: ... . It must be self-contained: this exact description alone will be passed to the code model. core_mechanism may use at most 100 words and mapping_rationale at most 120. No examples of previous sources are supplied; select one source without access to target implementations or benchmarks.'}]

def parse_source(response):
    text=shared.response_text(response);blocks=re.findall(r'```json\s*\n(.*?)```',text,re.S|re.I)
    if len(blocks)!=1:raise ValueError('Expected one fenced source JSON')
    s=json.loads(blocks[0]);fields=['source_domain','source_title','description','core_mechanism','mapping_rationale']
    if not isinstance(s,dict) or any(not isinstance(s.get(k),str) or not s[k].strip() for k in fields):raise ValueError('Missing source string fields')
    if s['source_domain'].strip().lower()!='computing':raise ValueError('source_domain must be computing')
    count=len(s['description'].split())
    if not 45<=count<=65:raise ValueError('description word count '+str(count)+' outside 45–65')
    if not all(k in s['description'] for k in ['Objects:','Relations:','Actions:']):raise ValueError('Description must include Objects/Relations/Actions')
    if len(s['core_mechanism'].split())>100 or len(s['mapping_rationale'].split())>120:raise ValueError('Source metadata length limit')
    return s

def prepare(task):
    prep,run=paths(task)
    if (run/'manifest.json').exists():freeze(task);print('Already frozen',task);return
    if not (HERE/'old_formal_hashes.json').exists():save(HERE/'old_formal_hashes.json',old_snapshot())
    backend.prepare_inputs(task)
    c=copy.deepcopy(read(ROOT/'config.json'));c.update(task=task,mbpp_id=definition(task)['mbpp_id'],version=task.lower()+'-v5-llmc1',source_stage='one_independent_LLM_context_per_task',source_repair_budget=1)
    save(prep/'config.json',c);save(prep/'source_generator_prompt.json',source_messages(task));save(prep/'environment.json',shared.env())
    catalog=read(old_prep(task)/'strategy_catalog.json')
    if task=='T2':catalog+=['ordered forbidden symbols and binary membership','restoration-guided filtering','task-relevant typed LIFO filtering']
    save(prep/'strategy_catalog.json',catalog)
    # No new correctness/performance inputs; reuse existing validated evaluator/data.
    probe='import heapq\ndef small_nnum(list1,n):\n return heapq.nsmallest(n,list1)\n' if task=='T1' else definition(task)['probe']
    validation={'kind':'handwritten_fixture_no_model_evidence','dev':evaluate(task,probe),'heldout':evaluate(task,probe,True),'old_input_manifest':digest(old_run(task)/'manifest.json') if old_run(task) else None}
    assert validation['dev']['status']=='pass' and validation['heldout']['status']=='pass';save(prep/'validation.json',validation)
    print(task,'source stage prepared and original evaluator smoke passed',flush=True)

def generate_source(task):
    prep,run=paths(task)
    if (prep/'c1_source.json').exists():return read(prep/'c1_source.json')
    stage_manifest=run/'source_generation/manifest.json'
    stage_files=[HERE/'run.py',HERE/'PROTOCOL.md',prep/'config.json',prep/'source_generator_prompt.json',ROOT/'config.json']
    if stage_manifest.exists():
        for rel,h in read(stage_manifest)['hashes'].items():
            if digest(ROOT/rel)!=h:raise RuntimeError('Source-stage freeze drift: '+rel)
    else:save(stage_manifest,{'stage':'independent_source_generation','task':task,'utc':shared.now(),'hashes':{str(p.relative_to(ROOT)):digest(p) for p in stage_files}})
    initial=read(prep/'source_generator_prompt.json');msgs=initial
    for attempt in range(2):
        folder=run/'source_generation'/f'attempt_{attempt}';response=shared.api_call(folder,msgs)
        try:s=parse_source(response);break
        except ValueError as e:
            save(folder/'validation.json',{'status':'invalid_source_format','error':str(e)})
            if attempt==1 or response.get('error'):save(run/'source_generation/final.json',{'status':'source_generation_failure','attempt':attempt,'error':str(e)});raise RuntimeError('Unusable source; no assistant-authored fallback')
            msgs=initial+[{'role':'assistant','content':shared.response_text(response)},{'role':'user','content':'One format-only repair: '+str(e)+'. Preserve the same selected source mechanism, supply the required JSON/lengths, no new candidate and no Python code.'}]
    record={'id':'LLM_'+task+'_C1_01','domain':'computing','provenance':'llm-generated-independent-context','description':s['description'],'title':s['source_title'],'core_mechanism':s['core_mechanism'],'mapping_rationale':s['mapping_rationale'],'provider':'OpenAI','model':response.get('model'),'response_id':response.get('id'),'request_path':str((folder/'request.json').relative_to(ROOT)),'response_path':str((folder/'response.json').relative_to(ROOT)),'source_response_sha256':digest(folder/'response.json'),'generation_attempt':attempt,'word_count':len(s['description'].split()),'utc':shared.now()}
    save(prep/'c1_source.json',record);save(run/'source_generation/final.json',{'status':'source_generated','source_id':record['id'],'selected_attempt':attempt,'source_sha256':digest(prep/'c1_source.json')})
    print(task,'independent C1 source:',record['title'],flush=True);return record

def mapping_instruction(task):
    if task=='T2':return v3.MAPPING
    return v3.MAPPING.replace('computation that decides which characters survive','computation that produces the required task result').replace('filtering logic','task logic')

def messages(task,arm,trial):
    msgs=copy.deepcopy(read(old_prep(task)/f'prompts/{arm}_{trial}.json'))
    if arm=='C0':return msgs
    text=msgs[1]['content'];prefix=text[:text.index('Source mechanism:')];s=source(task,arm,trial)
    prefix=prefix.replace('choose any strategy.','choose any strategy that preserves the mandatory source mechanism below.').replace('Choose any strategy.','Choose any strategy that preserves the mandatory source mechanism below.')
    msgs[0]['content']+=v3.SYSTEM_APPEND;msgs[1]['content']=prefix+'Source mechanism:\n'+s['description']+'\n'+mapping_instruction(task)
    return msgs

def freeze(task):
    prep,run=paths(task);run.mkdir(parents=True,exist_ok=True);file=run/'manifest.json'
    if file.exists():
        for rel,h in read(file)['hashes'].items():
            if digest(ROOT/rel)!=h:raise RuntimeError('Frozen drift: '+rel)
        return
    if not (prep/'source_review.json').exists():raise RuntimeError('Local source review before code stage required; never rewrite or select favorable sources')
    assert read(prep/'source_review.json')['description_preserved_exactly']
    for a in ['C0','C1','C2']:
        for i in range(1,6):save(prep/f'prompts/{a}_{i}.json',messages(task,a,i))
    inputs=old_prep(task);core=[HERE/'run.py',HERE/'PROTOCOL.md',HERE/'selftest.py',HERE/'backend.py',HERE/'api.py',HERE/'worker.py',HERE/'tasks.py',HERE/'old_formal_hashes.json',ROOT/'engine.py',ROOT/'worker.py',ROOT/'task_t1.py',ROOT/'v2/runner.py',ROOT/'v2/worker.py',ROOT/'v2/tasks.py',ROOT/'v3/run.py',ROOT/'config.json',ROOT/'sources.json',*prep.rglob('*.json'),*inputs.rglob('*.json'),* (run/'source_generation').rglob('*.json')]
    save(file,{'task':task,'kind':'real','utc':shared.now(),'environment':shared.env(),'config':read(prep/'config.json'),'C1_source_id':source(task,'C1',1)['id'],'source_generation_response':source(task,'C1',1)['response_path'],'hashes':{str(p.relative_to(ROOT)):digest(p) for p in core}})

def parse(task,arm,response):
    if arm=='C0':return {'mapping_status':'N/A'},shared.parse(shared.response_text(response)) if task=='T1' else backend.parse(task,response)
    # Metadata semantics are exactly v3, with task-specific entrypoint parsing.
    text=shared.response_text(response);blocks=re.findall(r'```json\s*\n(.*?)```',text,re.S|re.I)
    if len(blocks)!=1:raise ValueError('Expected one JSON metadata block')
    meta=json.loads(blocks[0]);keys=['mapping_status','source_core_mechanism','mapping','plan','reason']
    if not isinstance(meta,dict) or any(not isinstance(meta.get(k),str) for k in keys):raise ValueError('Missing metadata fields')
    if meta['mapping_status'] not in ['MAPPED','UNMAPPABLE']:raise ValueError('Invalid mapping_status')
    if any(len(meta[k].split())>120 for k in ['mapping','plan']):raise ValueError('Mapping or plan exceeds 120 words')
    if meta['mapping_status']=='UNMAPPABLE':
        if re.search(r'```(?:python|py)\b',text,re.I) or not meta['reason'].strip():raise ValueError('UNMAPPABLE requires reason and no code')
        return meta,None
    if not meta['source_core_mechanism'].strip():raise ValueError('Missing core mechanism')
    return meta,shared.parse(text) if task=='T1' else backend.parse(task,response)

def trial(task,arm,i):
    prep,run=paths(task);folder=run/f'{arm}_{i}';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'final.json').exists():return read(folder/'final.json')
    initial=read(prep/f'prompts/{arm}_{i}.json');msgs=initial;records=[];meta={};code=None
    for repair in range(2):
        response=shared.api_call(folder/f'generation_{repair}',msgs)
        try:
            meta,code=parse(task,arm,response);dev={'status':'unmappable','reason':meta['reason']} if code is None else evaluate(task,code)
        except (ValueError,SyntaxError) as e:meta={};code=None;dev={'status':'parse_failure','error':str(e)}
        save(folder/f'dev_{repair}.json',dev);save(folder/f'mapping_{repair}.json',meta);records.append(dev)
        if code:(folder/f'candidate_{repair}.py').write_text(code,encoding='utf-8')
        if dev['status'] in ['pass','unmappable'] or response.get('error'):break
        previous=shared.response_text(response) if response.get('choices') else ''
        msgs=initial+[{'role':'assistant','content':previous},{'role':'user','content':'One repair is allowed. Development I/O or format feedback only:\n'+json.dumps(dev)+'\nPreserve original task/output-format requirements and, when supplied, the mandatory source core. Do not receive or infer held-out feedback. An analogy trial may instead return UNMAPPABLE with incompatibility reason and no fallback code.'}]
    held=evaluate(task,code,True) if code else {'status':'not_run','reason':dev['status']};save(folder/'heldout.json',held)
    if code:(folder/'final.py').write_text(code,encoding='utf-8')
    correct=dev['status']=='pass' and held['status']=='pass';s=source(task,arm,i);outcome='unmappable' if dev['status']=='unmappable' else 'code_correct_pending_review' if correct else 'code_incorrect' if code else 'generation_or_parse_failure'
    f={'task':task,'mbpp_id':definition(task)['mbpp_id'],'condition':arm,'trial':i,'source_id':s['id'] if s else None,'kind':'real','config_version':task.lower()+'-v5-llmc1','mapping_status':meta.get('mapping_status','PARSE_FAILURE'),'mapping_metadata':meta,'outcome':outcome,'correct':correct,'code_generated':code is not None,'selected_generation':repair,'initial_dev':records[0],'final_dev':dev,'heldout':held,'utc':shared.now()};save(folder/'final.json',f);print(task,folder.name,outcome,'repair=',repair,flush=True);return f

def measure(task):
    prep,run=paths(task)
    for item in read(old_prep(task)/'order.json'):
        folder=run/f"{item['condition']}_{item['trial']}";f=read(folder/'final.json')
        if not f['correct']:continue
        for w in read(old_prep(task)/'workloads.json'):
            p=folder/'measurements'/f"{w['id']}.json"
            if p.exists():continue
            code=(folder/'final.py').read_text(encoding='utf-8');exclude=['values','expected'] if task=='T1' else ['args','expected']
            save(p,{'task':task,'condition':f['condition'],'trial':f['trial'],'workload':{k:v for k,v in w.items() if k not in exclude},'timing':child(task,code,'timing',workload=w,repeats=5),'memory':child(task,code,'memory',workload=w),'source_sha256':digest(folder/'final.py'),'evaluator_version':'original-'+task,'prompt_version':'v5-llmc1','utc':shared.now()})
        print(task,'measured',folder.name,flush=True)

def summarize(task):
    _,run=paths(task);finals=[read(p) for p in sorted(run.glob('C[012]_*/final.json'))];rows=[];workloads=read(old_prep(task)/'workloads.json')
    for f in finals:
        for w in workloads:
            p=run/f"{f['condition']}_{f['trial']}"/'measurements'/f"{w['id']}.json";m=read(p) if p.exists() else None
            rows.append({k:f[k] for k in ['task','mbpp_id','condition','trial','source_id','kind','config_version','outcome','mapping_status','correct']}|{'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'median_ns':m['timing'].get('median_ns') if m else None,'peak_mib':m['memory'].get('peak_mib') if m else None,'timing_status':m['timing']['status'] if m else 'not_run_'+f['outcome'],'memory_status':m['memory']['status'] if m else 'not_run_'+f['outcome']})
    for r in rows:
        b=[x['median_ns'] for x in rows if x['condition']=='C0' and x['workload']==r['workload'] and x['correct'] and x['median_ns'] is not None];r['c0_baseline_ns']=statistics.median(b) if b else None;r['speedup']=r['c0_baseline_ns']/r['median_ns'] if b and r['median_ns'] else None
    aggregate=[]
    for w in workloads:
        for arm in ['C0','C1','C2']:
            rs=[r for r in rows if r['condition']==arm and r['workload']==w['id']];a={'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'condition':arm,'measured':sum(r['median_ns'] is not None for r in rs)}
            for field in ['median_ns','speedup','peak_mib']:
                vs=[r[field] for r in rs if r[field] is not None];a[field]=statistics.median(vs) if vs else None
            aggregate.append(a)
    counts={a:{'trials':5,'completed':sum(f['condition']==a for f in finals),'correct_code':sum(f['condition']==a and f['correct'] for f in finals),'unmappable':sum(f['condition']==a and f['outcome']=='unmappable' for f in finals),'incorrect_code':sum(f['condition']==a and f['outcome']=='code_incorrect' for f in finals),'generation_or_parse_failure':sum(f['condition']==a and f['outcome']=='generation_or_parse_failure' for f in finals),'repairs':sum(f['condition']==a and f['selected_generation']>0 for f in finals)} for a in ['C0','C1','C2']}
    save(run/'summary.json',{'task':task,'version':'v5-llmc1','counts':counts,'rows':rows,'aggregated':aggregate,'finals':finals});save(run/'implementation_results.json',finals);(run/'results.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='utf-8')
    with (run/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(task,json.dumps(counts),flush=True)

def execute(task):
    if task!='T1':
        prev=(ROOT/'runs/formal_t3_v4_llmc1/completion.json') if task=='T4' else paths('T'+str(int(task[1:])-1))[1]/'completion.json'
        if not prev.exists() or read(prev)['status']!='complete_local_pending_human':raise RuntimeError('Complete previous task local review/report first')
    freeze(task)
    for i in read(old_prep(task)/'order.json'):trial(task,i['condition'],i['trial'])
    measure(task);summarize(task)

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','source','run','summarize','verify']);p.add_argument('--task',required=True,choices=TASKS);a=p.parse_args()
    if a.command=='prepare':prepare(a.task)
    elif a.command=='source':generate_source(a.task)
    elif a.command=='run':execute(a.task)
    elif a.command=='summarize':summarize(a.task)
    else:freeze(a.task);print('Frozen hashes verified')
if __name__=='__main__':main()
