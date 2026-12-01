"""Evidence completeness/consistency audit, no API or candidate execution."""
import hashlib,json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];run=root/'runs/formal_t1_v1'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
errors=[];checks=[]
manifest=read(run/'manifest.json')
for rel,expected in manifest['hashes'].items():
    if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=expected:errors.append('frozen hash changed: '+rel)
checks.append('frozen file hashes')
original=next(x for x in read(root/'evidence/selected_tasks.json') if x['task_id']==10)
sample={x['trial']:x['source_id'] for x in read(root/'prepared/samples.json') if x['task']=='T1'}
summary=read(run/'summary.json')
for arm in ['C0','C1','C2']:
    for i in range(1,6):
        p=run/f'{arm}_{i}'
        f=read(p/'final.json')
        if not f['correct'] or f['heldout']['total']!=327 or f['final_dev']['total']!=72:errors.append('incorrect/incomplete '+p.name)
        expected=None if arm=='C0' else 'CS01' if arm=='C1' else sample[i]
        if f['source_id']!=expected:errors.append('source mismatch '+p.name)
        request=read(p/'generation_0/request.json')
        if request['messages']!=read(root/f'prepared/prompts/{arm}_{i}.json'):errors.append('prompt drift '+p.name)
        if len(request['messages'])!=2:errors.append('context not fresh '+p.name)
        if any(t not in request['messages'][1]['content'] for t in original['test_list']):errors.append('missing original examples '+p.name)
        response=read(p/'generation_0/response.json')
        if response['model']!='gpt-6.1-sol':errors.append('returned model drift '+p.name)
        block=re.findall(r'```(?:python|py)\s*\n(.*?)```',response['choices'][0]['message']['content'],re.S|re.I)[0].strip()+'\n'
        if (p/'final.py').read_text(encoding='utf-8')!=block:errors.append('source/response mismatch '+p.name)
        measurements=list((p/'measurements').glob('*.json'))
        if len(measurements)!=8:errors.append('measurement count '+p.name)
        for m in measurements:
            x=read(m)
            if x['timing']['status']!='pass' or x['memory']['status']!='pass':errors.append('failed measure '+str(m))
            samples=x['timing']['samples']
            if len(samples)!=5:errors.append('repeat count '+str(m))
            if x['timing']['warmups']!=1:errors.append('warmup count '+str(m))
            if x['source_sha256']!=hashlib.sha256((p/'final.py').read_bytes()).hexdigest():errors.append('measured source mismatch '+str(m))
checks+=['15 real fresh-context trials','original examples retained','dev 72 and heldout 327 each','all source draws retained','120 timing/memory workload records','600 raw timing samples','final sources match raw model responses']
for row in summary['rows']:
    if abs(row['speedup']-row['c0_baseline_ns']/row['median_ns'])>1e-12:errors.append('speedup formula')
checks.append('speedup formula')
scores=read(run/'review/scores.json')
if len(scores)!=15 or any(x.get('human_reviewed') is not False for x in scores):errors.append('score status/count')
for p in (run/'review/model_calls').glob('novelty_*/request.json'):
    text=p.read_text()
    if 'source_description' in text or 'source_id' in text or '"condition"' in text:errors.append('novelty blind labels leaked')
checks.append('provisional score status and blinded novelty request fields')
local=read(run/'review/local_blind_novelty.json')
if len(local['scores'])!=15 or local['input_labels']!='blind IDs only; no condition/source/private key read in pass A':errors.append('local novelty pass provenance')
checks.append('offline blind strategy classification evidence')
pre=list((run/'preliminary').glob('T1_*/response.json'))
if len(pre)!=5:errors.append('preliminary count')
checks.append('5 separate preliminary outputs')
key=re.search(r'sk-[\w-]+',Path(read(root/'config.json')['credential_file']).read_text(encoding='utf-8-sig')).group().encode()
for p in root.rglob('*'):
    if p.is_file() and p.suffix in ['.json','.jsonl','.csv','.md','.txt','.py'] and key in p.read_bytes():errors.append('credential contents leaked at '+str(p.relative_to(root)))
checks.append('no supplied credential contents in experiment artifacts')
out={'status':'pass' if not errors else 'fail','checks':checks,'errors':errors,'formal_implementations':15,'measurements':120,'raw_timing_samples':600,'review_pending_human':15,'preliminary_pending_human':5}
(run/'audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2));sys.exit(bool(errors))
