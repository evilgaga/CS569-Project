"""Strict-mechanism T2 pilot; original runners and formal results are read-only."""
import argparse,ast,copy,csv,json,re,statistics,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'v2'))
import runner as old
from runner import read,save,digest,shared
TASK='T2';PREP=HERE/'prepared';RUN=ROOT/'runs/formal_t2_v3_mandatory';OLD=old.paths(TASK)[1]

SYSTEM_APPEND=' In this experiment the supplied source core mechanism is a mandatory implementation constraint. Preserve the task input/output contract AND implement a coherent, task-relevant version of the source core mechanism. If you cannot satisfy both, explicitly return UNMAPPABLE without code. Do not silently replace the source mechanism with a familiar unrelated algorithm.'
MAPPING='''Mandatory source-mechanism instruction:
1. Identify the source's DISTINCTIVE core relationship, decision, or state transition, including the order/dependency/invariant that makes it that mechanism. Generic words such as inspect, compare, remember, loop, or choose are not sufficient by themselves.
2. Explain the source-to-target mapping in at most 120 words and an implementation plan in at most 120 words. The code MUST realize the distinctive core mechanism in the computation that decides which characters survive. You may adapt source objects, but must preserve the core relationship/decision. It may be implemented directly or through an inspected standard-library operation.
3. Do not discard the core mechanism because another algorithm is faster or more familiar. Do not satisfy this requirement with comments, source vocabulary, unused data structures, unreachable code, irrelevant preprocessing, or a computation whose mechanism does not contribute to the filtering logic.
4. Preserve the complete task contract. If you cannot find a coherent way to implement both the source core mechanism and the task contract, report UNMAPPABLE and explain the incompatibility. Do not output fallback code. You are not required to force a mapping.
Output exactly one fenced ```json object with fields mapping_status (MAPPED or UNMAPPABLE), source_core_mechanism, mapping, plan, reason. For MAPPED, follow it with exactly one fenced ```python block containing the complete implementation and imports. For UNMAPPABLE, provide no Python block. Do not output tests or top-level example calls. Optimize runtime and memory only among implementations preserving both requirements. No input-size or timing feedback will be provided.'''

def messages(arm,trial):
    msgs=copy.deepcopy(read(old.paths(TASK)[0]/f'prompts/{arm}_{trial}.json'))
    if arm=='C0':return msgs
    # Preserve original I/O text, source description and examples; replace the conflicting freedom clause and soft mapping.
    text=msgs[1]['content'];prefix=text[:text.index(old.shared.MAPPING)]
    prefix=prefix.replace('choose any strategy.','choose any strategy that also preserves the mandatory source mechanism specified below.')
    msgs[0]['content']+=SYSTEM_APPEND;msgs[1]['content']=prefix+MAPPING
    return msgs

def parse(arm,response):
    text=shared.response_text(response)
    if arm=='C0':return {'mapping_status':'N/A'},old.parse(TASK,response)
    blocks=re.findall(r'```json\s*\n(.*?)```',text,re.S|re.I)
    if len(blocks)!=1:raise ValueError('Expected exactly one JSON metadata block')
    meta=json.loads(blocks[0]);required={'mapping_status','source_core_mechanism','mapping','plan','reason'}
    if not isinstance(meta,dict) or not required.issubset(meta):raise ValueError('Missing metadata fields')
    if meta['mapping_status'] not in ['MAPPED','UNMAPPABLE']:raise ValueError('Invalid mapping_status')
    if any(not isinstance(meta[k],str) for k in required):raise ValueError('Metadata values must be strings')
    for field in ['mapping','plan']:
        if len(meta[field].split())>120:raise ValueError(field+' exceeds 120 words')
    if meta['mapping_status']=='UNMAPPABLE':
        if re.search(r'```(?:python|py)\b',text,re.I):raise ValueError('UNMAPPABLE must not supply Python code')
        if not meta['reason'].strip():raise ValueError('UNMAPPABLE requires reason')
        return meta,None
    if not meta['source_core_mechanism'].strip():raise ValueError('MAPPED requires core mechanism')
    return meta,old.parse(TASK,response)

def snapshot_old():
    out={}
    for name in ['formal_t1_v1','formal_t2_v2','formal_t3_v2','formal_t4_v2','formal_t5_v2']:
        for p in (ROOT/'runs'/name).rglob('*'):
            if p.is_file():out[str(p.relative_to(ROOT))]=digest(p)
    return out

def prepare():
    if (RUN/'manifest.json').exists():freeze();print('Already frozen');return
    PREP.mkdir(parents=True,exist_ok=True);p=old.paths(TASK)[0]
    config=copy.deepcopy(read(p/'config.json'));config['version']='t2-v3-mandatory';config['protocol_amendment']='mandatory_core_or_unmappable';save(PREP/'config.json',config)
    save(PREP/'old_formal_hashes.json',snapshot_old())
    for arm in ['C0','C1','C2']:
        for i in range(1,6):save(PREP/f'prompts/{arm}_{i}.json',messages(arm,i))
    catalog=read(p/'strategy_catalog.json')+['ordered forbidden symbols and binary membership','restoration-guided filtering','task-relevant typed LIFO filtering']
    save(PREP/'strategy_catalog.json',catalog)
    save(PREP/'mechanism_rubric.json',{'CS02':'Forbidden registry exclusion; preserve allowed arrival order and occurrences.','D02':'Forbidden badge registry exclusion; preserve allowed arrival order and occurrences.','D05':'Ordered lookup, middle inspection and range elimination actively decide character exclusion; hashing alone does not qualify.','D06':'First positive restoration of the complete pattern actively participates in filtering, not just repeated scanning or counting a full cycle.','D04':'Nested LIFO completion and type matching actively participate in filtering; dummy or vacuous push/pop is insufficient.'})
    checks={}
    for arm in ['C0','C1','C2']:
        if arm=='C0':assert messages(arm,1)==read(p/f'prompts/{arm}_1.json')
        else:
            for i in range(1,6):assert old.source(TASK,arm,i)['description'] in messages(arm,i)[1]['content']
    fixture={'choices':[{'message':{'content':'```json\n'+json.dumps({'mapping_status':'UNMAPPABLE','source_core_mechanism':'nested completion','mapping':'','plan':'','reason':'No coherent mapping found'})+'\n```'}}]}
    assert parse('C2',fixture)[1] is None;checks['unmappable_no_code_record']=True
    for arm in ['C1','C2']:
        meta={'mapping_status':'MAPPED','source_core_mechanism':'forbidden registry','mapping':'Registry maps to excluded characters.','plan':'Filter in order.','reason':''}
        resp={'choices':[{'message':{'content':'```json\n'+json.dumps(meta)+'\n```\n```python\n'+old.TASKS[TASK]['probe']+'```'}}]}
        _,code=parse(arm,resp);assert old.evaluate(TASK,code)['status']=='pass';assert old.evaluate(TASK,code,True)['status']=='pass'
    checks['mapped_parse_and_existing_evaluator']=True
    checks['old_validation']=read(p/'validation.json');checks['old_calibration_reused']=digest(p/'calibration.json');checks['mock_only_not_real']=True
    save(PREP/'validation.json',checks);print('v3 prepared; C0 unchanged; fixtures pass')

def freeze():
    RUN.mkdir(parents=True,exist_ok=True);manifest=RUN/'manifest.json'
    if manifest.exists():
        for rel,h in read(manifest)['hashes'].items():
            if digest(ROOT/rel)!=h:raise RuntimeError('Frozen drift: '+rel)
        return
    p=old.paths(TASK)[0]
    files=[HERE/'run.py',HERE/'selftest.py',HERE/'PROTOCOL.md',ROOT/'v2/runner.py',ROOT/'v2/worker.py',ROOT/'v2/tasks.py',ROOT/'engine.py',ROOT/'worker.py',ROOT/'config.json',ROOT/'sources.json',ROOT/'prepared/samples.json',*PREP.rglob('*.json'),*p.rglob('*.json')]
    save(manifest,{'task':TASK,'kind':'real','config':read(PREP/'config.json'),'utc':shared.now(),'environment':shared.env(),'hashes':{str(p.relative_to(ROOT)):digest(p) for p in files},'comparison_run':str(OLD),'contemporaneous_C0':True,'old_preliminary_reused':True})

def trial(arm,i):
    folder=RUN/f'{arm}_{i}';folder.mkdir(parents=True,exist_ok=True)
    if (folder/'final.json').exists():return read(folder/'final.json')
    initial=read(PREP/f'prompts/{arm}_{i}.json');msgs=initial;records=[];code=None;meta={}
    for repair in range(2):
        response=shared.api_call(folder/f'generation_{repair}',msgs)
        try:
            meta,code=parse(arm,response)
            dev={'status':'unmappable','reason':meta['reason']} if meta['mapping_status']=='UNMAPPABLE' else old.evaluate(TASK,code)
        except (ValueError,SyntaxError) as e:meta={};code=None;dev={'status':'parse_failure','error':str(e)}
        save(folder/f'dev_{repair}.json',dev);save(folder/f'mapping_{repair}.json',meta);records.append(dev)
        if code:(folder/f'candidate_{repair}.py').write_text(code,encoding='utf-8')
        if dev['status'] in ['pass','unmappable'] or response.get('error'):break
        try:previous=shared.response_text(response)
        except ValueError:previous=''
        msgs=initial+[{'role':'assistant','content':previous},{'role':'user','content':'One repair is allowed. Development I/O or output-format feedback only:\n'+json.dumps(dev)+'\nPreserve all original source-core requirements. Return MAPPED plus code satisfying both requirements, or UNMAPPABLE with incompatibility reason and no fallback code. No further repair is available.'}]
    held=old.evaluate(TASK,code,True) if code else {'status':'not_run','reason':'unmappable' if dev['status']=='unmappable' else 'no_parsed_code'};save(folder/'heldout.json',held)
    if code:(folder/'final.py').write_text(code,encoding='utf-8')
    s=old.source(TASK,arm,i);correct=dev['status']=='pass' and held['status']=='pass'
    status='unmappable' if dev['status']=='unmappable' else 'code_correct_pending_mechanism_review' if correct else 'code_incorrect' if code else 'generation_or_parse_failure'
    final={'task':TASK,'mbpp_id':18,'condition':arm,'trial':i,'source_id':s['id'] if s else None,'kind':'real','config_version':'t2-v3-mandatory','mapping_status':meta.get('mapping_status','PARSE_FAILURE'),'mapping_metadata':meta,'outcome':status,'correct':correct,'code_generated':code is not None,'selected_generation':repair,'initial_dev':records[0],'final_dev':dev,'heldout':held,'mechanism_adherence':'N/A' if arm=='C0' else None,'utc':shared.now()};save(folder/'final.json',final)
    print(folder.name,status,'repairs=',repair,flush=True);return final

def measure():
    p=old.paths(TASK)[0];c=read(PREP/'config.json')
    for item in read(p/'order.json'):
        folder=RUN/f"{item['condition']}_{item['trial']}";f=read(folder/'final.json')
        if not f['correct']:continue
        for w in read(p/'workloads.json'):
            out=folder/'measurements'/f"{w['id']}.json"
            if out.exists():continue
            code=(folder/'final.py').read_text(encoding='utf-8');save(out,{'task':TASK,'condition':f['condition'],'trial':f['trial'],'workload':{k:v for k,v in w.items() if k not in ['args','expected']},'timing':old.child(TASK,code,'timing',workload=w,repeats=c['repeats']),'memory':old.child(TASK,code,'memory',workload=w),'source_sha256':digest(folder/'final.py'),'evaluator_version':'unchanged-t2-v2','prompt_version':'t2-v3-mandatory','utc':shared.now()})
        print('Measured',folder.name,flush=True)

def summarize():
    p=old.paths(TASK)[0];finals=[read(x) for x in sorted(RUN.glob('C[012]_*/final.json'))];rows=[]
    for f in finals:
        for w in read(p/'workloads.json'):
            file=RUN/f"{f['condition']}_{f['trial']}"/'measurements'/f"{w['id']}.json";m=read(file) if file.exists() else None
            rows.append({k:f[k] for k in ['task','mbpp_id','condition','trial','source_id','kind','config_version','correct','outcome','mapping_status']}|{'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'median_ns':m['timing'].get('median_ns') if m else None,'peak_mib':m['memory'].get('peak_mib') if m else None,'timing_status':m['timing']['status'] if m else 'not_run_'+f['outcome'],'memory_status':m['memory']['status'] if m else 'not_run_'+f['outcome']})
    for row in rows:
        vals=[r['median_ns'] for r in rows if r['condition']=='C0' and r['workload']==row['workload'] and r['correct'] and r['median_ns'] is not None];row['c0_baseline_ns']=statistics.median(vals) if vals else None;row['speedup']=row['c0_baseline_ns']/row['median_ns'] if vals and row['median_ns'] else None
    counts={a:{'trials':5,'completed':sum(f['condition']==a for f in finals),'correct_code':sum(f['condition']==a and f['correct'] for f in finals),'unmappable':sum(f['condition']==a and f['outcome']=='unmappable' for f in finals),'incorrect_code':sum(f['condition']==a and f['outcome']=='code_incorrect' for f in finals),'generation_or_parse_failure':sum(f['condition']==a and f['outcome']=='generation_or_parse_failure' for f in finals),'repairs':sum(f['condition']==a and f['selected_generation']>0 for f in finals)} for a in ['C0','C1','C2']}
    aggregate=[]
    for w in read(p/'workloads.json'):
        for a in ['C0','C1','C2']:
            rs=[r for r in rows if r['condition']==a and r['workload']==w['id']];g={'workload':w['id'],'size':w['size'],'distribution':w['distribution'],'condition':a,'measured':sum(r['median_ns'] is not None for r in rs)}
            for field in ['median_ns','speedup','peak_mib']:
                vals=[r[field] for r in rs if r[field] is not None];g[field]=statistics.median(vals) if vals else None
            aggregate.append(g)
    save(RUN/'summary.json',{'task':TASK,'version':'t2-v3-mandatory','counts':counts,'rows':rows,'aggregated':aggregate,'finals':finals});save(RUN/'implementation_results.json',finals)
    (RUN/'results.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
    with (RUN/'results.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(counts),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','run','summarize','verify']);a=p.parse_args()
    if a.command=='prepare':prepare()
    elif a.command=='verify':freeze();print('Frozen v3 core verified')
    elif a.command=='summarize':summarize()
    else:
        freeze()
        for item in read(old.paths(TASK)[0]/'order.json'):trial(item['condition'],item['trial'])
        measure();summarize()
if __name__=='__main__':main()
