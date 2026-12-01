"""Re-audit fixed v7 material, supplement only missing A1/A2; never edit old v7."""
import argparse,ast,copy,csv,hashlib,json,shutil,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'v7';ROOT=HERE.parent
sys.path.insert(0,str(OLD))
import workflow as w,live_api,transport
import evaluate as ev
import results as old_results
import report_live as old_report
import human_export
read,save,digest=w.read,w.save,w.digest

def configure():
    w.HERE=HERE;w.pdir=lambda t:OLD/'prepared'/t;w.rdir=lambda t,b:HERE/'runs'/t/f'block_{b:03}'
    w.verify=verify;transport.api_call=live_api.api_call

def verify():
    for rel,h in read(OLD/'preparation_manifest.json')['hashes'].items():assert digest(ROOT/rel)==h,'old frozen drift '+rel
    if (HERE/'input_manifest.json').exists():
        for rel,h in read(HERE/'input_manifest.json')['hashes'].items():assert digest(ROOT/rel)==h,'revision input drift '+rel

def original_hashes():
    files=[p for p in OLD.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    files += [ROOT/'V7_PILOT_RESULTS.md']
    return {str(p.relative_to(ROOT)):digest(p) for p in files}

def prepare():
    if (HERE/'input_manifest.json').exists():verify();return
    save(HERE/'old_v7_hashes.json',original_hashes());ledger=ROOT/'budget_ledger.jsonl';raw=ledger.read_bytes();save(HERE/'prior_ledger.json',dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    save(HERE/'config.json',dict(version='v7.1-review-separated',provider='OpenAI',model=w.CONFIG['model'],temperature=1,reasoning_effort='low',max_completion_tokens=4096,workers=2,original_budget_usd=10,material_sets=24,format_repairs=1,weak_valid_allowed=True,source_material_regeneration=False,existing_target_regeneration=False,rerun_affected_measurements=True,human_reviewed=False))
    for name in ['schedule.json','calibration/summary.json']:
        dest=HERE/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OLD/name,dest)
    paths=[HERE/'run.py',HERE/'PROTOCOL.md',HERE/'config.json',HERE/'schedule.json',OLD/'preparation_manifest.json',ROOT/'config.json']
    save(HERE/'input_manifest.json',dict(utc=w.engine.now(),post_observation_amendment=True,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths}))

def materials():
    items=[]
    for t in ['T9','T10']:
        for b in range(1,11):items.append(dict(task=t,block=b,name=f'block_{b:03}',path=OLD/'runs'/t/f'block_{b:03}/source/parsed.json',old_review=OLD/'runs'/t/f'block_{b:03}/material_review.json'))
        items += [dict(task=t,block=0,name='B_original',path=OLD/'prepared'/t/'B_materials.json',old_review=OLD/'prepared'/t/'B_material_review.json'),dict(task=t,block=0,name='B_v2',path=OLD/'runs'/t/'B_materials_v2.json',old_review=OLD/'runs'/t/'B_material_review_v2.json')]
    return items

def parse_review(raw,bundle):
    q=w.parse(raw);rows=q['candidates'];assert len(rows)==3 and {x['id'] for x in rows}=={x['id'] for x in bundle['candidates']}
    for x in rows:
        assert x['mapping_correctness'] in ['correct','incorrect','uncertain']
        assert x['source_sufficiency'] in ['grounded','weak','invalid','uncertain']
        assert x['information_equivalence'] in ['equivalent','unequal','uncertain']
        assert type(x['public_information_safe']) is bool
        for k in ['mapping_evidence','source_evidence','equivalence_evidence','public_information_evidence']:assert isinstance(x.get(k),str) and x[k].strip()
        x['admissible']=x['mapping_correctness']=='correct' and x['source_sufficiency'] in ['grounded','weak'] and x['information_equivalence']=='equivalent' and x['public_information_safe']
        x['class']='weak_valid' if x['admissible'] and x['source_sufficiency']=='weak' else 'grounded_valid' if x['admissible'] else 'incorrect_or_unequal' if x['mapping_correctness']=='incorrect' or x['source_sufficiency']=='invalid' or x['information_equivalence']=='unequal' or not x['public_information_safe'] else 'pending'
    q['eligible']=all(x['admissible'] for x in rows);return q

def review(item):
    t,b=item['task'],item['block'];dest=HERE/'reviews'/t/item['name'];out=dest/'review.json'
    if out.exists():return read(out)
    bundle=read(item['path']);profile=next(x['profile'] for x in read(OLD/'schedule.json') if x['task']==t and x['block']==b) if b else None
    public=w.public(t,profile) if profile else '\n'.join(w.public(t,p) for p in w.PROFILES[t])
    text='Review the fixed paired material WITHOUT target outputs, timings, or previous decisions. Common information actually supplied to BOTH conditions:\n'+public+'\nBoth sides also receive the IDENTICAL shared_core of each candidate plus their respective analogy/direct presentation. information_alignment is AUDITOR METADATA, not extra information exclusive to either target arm.\nRules: mapping_correctness is structural/functional correspondence, separate from source richness. Same algorithm/data structure in source and target is desirable shared mechanism, NOT grounds for rejection. source_sufficiency=weak for name-only framing, unspecified independent source goal, or a coherent abstract mechanism lacking real-system grounding. Weak is NOT incorrect. invalid requires a specific contradiction/false assertion that cannot be reasonably read as an abstract constructed process; provide a counterexample. Do not demand a different source algorithm. information_equivalence compares total shared+side input: require substantive extra operations/formulas/assumptions/cost cues for unequal, not merely source storytelling or missing source grounding. Public lengths/families above are not hidden data. Distinguish the three target candidates being distinct from the within-pair framing.\nReturn only JSON {candidates:[{id,mapping_correctness:correct|incorrect|uncertain,source_sufficiency:grounded|weak|invalid|uncertain,information_equivalence:equivalent|unequal|uncertain,public_information_safe:boolean,mapping_evidence:string,source_evidence:string,equivalence_evidence:string,public_information_evidence:string}]}. Give concise evidence per dimension, <=45 words each. No human approval claims. Material:\n'+json.dumps(bundle)
    initial=[dict(role='system',content='Independent fresh-context material auditor under explicitly separated v7.1 criteria. All judgments provisional. Do not infer validity from model code/performance; none are provided.'),dict(role='user',content=text)];msgs=initial
    for attempt in range(2):
        call=dest/f'api_{attempt}';raw=live_api.api_call(call,msgs)
        try:q=parse_review(raw,bundle);break
        except Exception as e:
            save(call/'validation.json',dict(status='format_failure',error=str(e)))
            if attempt==0 and raw.get('choices'):msgs=initial+[dict(role='assistant',content=raw['choices'][0]['message']['content']),dict(role='user',content='Format-only repair. Preserve your judgments and evidence, fix required schema only. Error: '+str(e))]
            else:q=dict(eligible=False,candidates=[],status='review_format_failure_pending');break
    q.update(task=t,block=b,material=item['name'],material_path=str(item['path']),material_sha256=digest(item['path']),public_profile=profile or 'all task profiles',human_reviewed=False,utc=w.engine.now(),review_version='v7.1-separated')
    save(out,q);print('REVIEW',t,item['name'],q['eligible'],[(x['id'],x['class']) for x in q['candidates']],flush=True);return q

def review_all():
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(review,materials()))
    paths=[HERE/'reviews'/x['task']/x['name']/'review.json' for x in materials()];save(HERE/'review_manifest.json',dict(utc=w.engine.now(),hashes={str(p.relative_to(ROOT)):digest(p) for p in paths}))
    rows=[]
    for item in materials():
        q=read(HERE/'reviews'/item['task']/item['name']/'review.json');old=read(item['old_review']);rows.append(dict(task=item['task'],material=item['name'],old_status=old['status'],new_eligible=q['eligible'],candidate_classes=[x['class'] for x in q['candidates']],new_review=str(HERE/'reviews'/item['task']/item['name']/'review.json'),old_review=str(item['old_review'])))
    save(HERE/'review_comparison.json',rows)

def copy_stage(src,dst):
    if not src.exists():return
    def ignore(path,names):return [n for n in names if n=='measurements' or n=='failure.json' or n=='__pycache__']
    shutil.copytree(src,dst,dirs_exist_ok=True,ignore=ignore)

def view(t):
    root=HERE/'runs'/t
    if (root/'view_prepared.json').exists():return
    origins=[]
    for b in range(1,11):
        old=OLD/'runs'/t/f'block_{b:03}';new=w.rdir(t,b)
        for stage in ['source','initial','A0','A1','A2','B0','B1']:
            if (old/stage/'commit.json').exists():copy_stage(old/stage,new/stage);origins.append(dict(block=b,stage=stage,origin='reused_v7',commit_sha256=digest(old/stage/'commit.json')))
        qc=read(HERE/'reviews'/t/f'block_{b:03}'/'review.json');save(new/'material_review.json',dict(status='provisional_accepted' if qc['eligible'] else 'provisional_rejected',human_reviewed=False,review_version='v7.1-separated',source_file=str(HERE/'reviews'/t/f'block_{b:03}'/'review.json'),dimensions=qc['candidates']))
        if not qc['eligible']:save(new/'source/failure.json',dict(status='revision_material_not_admitted',review=str(HERE/'reviews'/t/f'block_{b:03}'/'review.json')))
        for stage in ['A1','A2']:
            if not (new/stage/'commit.json').exists() and not qc['eligible']:save(new/stage/'failure.json',dict(status='source_unavailable_under_v7_1',included_in_denominator=True))
        for stage in ['initial','A0','B0','B1']:
            if not (new/stage/'commit.json').exists() and (old/stage/'failure.json').exists():shutil.copyfile(old/stage/'failure.json',new/stage/'failure.json')
    for name in ['B_materials_v2.json','B_revision_record.json','B_material_review_v2.json']:
        if (OLD/'runs'/t/name).exists():shutil.copyfile(OLD/'runs'/t/name,root/name)
    save(root/'view_prepared.json',dict(origins=origins,old_measurements_retained_in_original=True,new_measurement_epoch=True,utc=w.engine.now()))

def generate(t):
    for rel,h in read(HERE/'review_manifest.json')['hashes'].items():assert digest(ROOT/rel)==h
    def block_job(block):
        b=block['block'];folder=w.rdir(t,b);qc=read(HERE/'reviews'/t/f'block_{b:03}'/'review.json')
        if not qc['eligible']:return
        initial=read(folder/'initial/parsed.json');assert digest(folder/'initial/parsed.json')==read(folder/'initial/commit.json')['parsed_sha256'];bundle=w.check_material(read(folder/'source/parsed.json'))
        for stage in block['a_order']:
            if stage=='A0' or (folder/stage/'commit.json').exists() or (folder/stage/'failure.json').exists():continue
            msgs=w.messages(t,block['profile'],stage,initial,w.presented(bundle,stage,block['candidate_order']));save(folder/stage/'request_messages.json',msgs)
            save(folder/stage/'input_commit.json',dict(initial_sha256=digest(folder/'initial/parsed.json'),source_sha256=digest(folder/'source/parsed.json'),review_sha256=digest(HERE/'reviews'/t/f'block_{b:03}'/'review.json'),utc=w.engine.now()))
            call=folder/stage/'api_0';raw=live_api.api_call(call,msgs)
            try:w.check_candidates(raw,t);w.ingest(t,b,stage,call/'response.json')
            except (ValueError,TypeError,KeyError,SyntaxError) as e:save(folder/stage/'failure.json',dict(status='supplement_generation_or_parse_failure',error=str(e)))
            print('SUPPLEMENT',t,b,stage,flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(block_job,[x for x in read(HERE/'schedule.json') if x['task']==t]))

def evaluate(t):
    for b in range(1,11):ev.evaluate(t,b);print('EVALUATED',t,b,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['prepare','review','generate','evaluate']);ap.add_argument('--task',choices=['T9','T10']);a=ap.parse_args();configure()
    if a.phase=='prepare':prepare()
    elif a.phase=='review':verify();review_all()
    else:verify();view(a.task);generate(a.task) if a.phase=='generate' else evaluate(a.task)
if __name__=='__main__':main()
