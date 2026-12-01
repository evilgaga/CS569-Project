"""Explicit paid entry point; dry-run default. Untested with live v7 API calls."""
import argparse
from pathlib import Path
import workflow as w

def approved(review,sha):
    assert review.get('status')=='approved' and review.get('human_reviewed') is True and review.get('reviewer'),'semantic review required'
    required=set(w.read(w.HERE/'material_review_template.json')['checks'])
    assert set(review.get('checks',{}))==required and all(review['checks'][k] is True for k in required)
    assert review.get('raw_response_sha256')==sha,'review must pin exact material'

def source_gate(t):
    for b in range(1,w.CONFIG['blocks_per_task']+1):
        folder=w.rdir(t,b)
        if (folder/'source/failure.json').exists():continue
        commit=w.read(folder/'source/commit.json');assert commit['kind']=='api_response_with_usage'
        assert w.digest(folder/'source/response.json')==commit['raw_sha256'] and w.digest(folder/'source/parsed.json')==commit['parsed_sha256']
        approved(w.read(folder/'material_review.json'),commit['raw_sha256'])
    manifest=w.HERE/'runs'/t/'target_material_manifest.json'
    if manifest.exists():
        for rel,h in w.read(manifest)['hashes'].items():assert w.digest(w.HERE/rel)==h,'source drift before target call'
    else:
        files=[]
        for b in range(1,11):
            folder=w.rdir(t,b);files+=list((folder/'source').rglob('*.json'))
            if (folder/'material_review.json').exists():files.append(folder/'material_review.json')
        w.save(manifest,dict(utc=w.engine.now(),hashes={str(p.relative_to(w.HERE)):w.digest(p) for p in files}))

def main(t,b,stage,paid=False):
    w.verify();folder=w.rdir(t,b);dest=folder/stage
    if (dest/'commit.json').exists():
        commit=w.read(dest/'commit.json');assert w.digest(dest/'response.json')==commit['raw_sha256'] and w.digest(dest/'parsed.json')==commit['parsed_sha256'];print('cached committed response; no API',dest);return
    if (dest/'failure.json').exists():raise RuntimeError('recorded failure; no outcome-driven replacement')
    if stage=='source':
        assert not any((w.rdir(t,i)/'initial/commit.json').exists() for i in range(1,11)),'sources must precede all initials'
        messages=w.read(w.pdir(t)/f'prompts/block_{b:03}/source.json')
    elif stage=='initial':
        source_gate(t);messages=w.read(w.pdir(t)/f'prompts/block_{b:03}/initial.json')
    elif stage in ['A0','A1','A2']:
        source_gate(t);manifest=w.read(folder/'branch_manifest.json')
        for rel,h in manifest['hashes'].items():assert w.digest(w.HERE/rel)==h
        messages=w.read(dest/'request_messages.json')
    else:
        approved(w.read(w.pdir(t)/'B_material_review.json'),w.digest(w.pdir(t)/'B_materials.json'))
        messages=w.read(w.pdir(t)/f'prompts/block_{b:03}/{stage}.json')
    print('ready' if paid else 'DRY RUN; no network or credential access',t,b,stage)
    if not paid:return
    # Network/credentials are reachable only below the explicit CLI switch.
    import transport
    assert w.read(w.HERE/'offline_validation.json')['status']=='pass' and (w.HERE/'calibration/summary.json').exists()
    config=w.read(w.ROOT/'config.json')
    assert (config['model'],config['temperature'],config['reasoning_effort'],config['max_tokens'])==(w.CONFIG['model'],w.CONFIG['temperature'],w.CONFIG['reasoning_effort'],w.CONFIG['max_completion_tokens'])
    if t=='T10':assert (w.HERE/'runs/T9/completion.json').exists(),'complete T9 before T10'
    tries=2 if stage=='source' else 1;initial=messages
    for attempt in range(tries):
        call=dest/f'api_{attempt}';raw=transport.api_call(call,messages)
        try:
            if stage=='source':w.check_material(raw)
            elif stage in ['initial','A0','A1','A2']:w.check_candidates(raw,t)
            else:w.validate_selection(raw,['C1','C2','C3'])
            w.ingest(t,b,stage,call/'response.json');return
        except (ValueError,TypeError,KeyError,SyntaxError) as e:
            w.save(call/'validation.json',dict(status='invalid_response',error=str(e)))
            if stage=='source' and attempt==0 and raw.get('choices'):
                messages=initial+[dict(role='assistant',content=raw['choices'][0]['message']['content']),dict(role='user',content='One format-only repair. Preserve the same mechanisms and paired information. Fix this schema/length error only: '+str(e))]
            else:w.save(dest/'failure.json',dict(status='invalid_response',error=str(e),raw_path=str(call/'response.json')));return

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=w.CONFIG['tasks']);p.add_argument('--block',required=True,type=int,choices=range(1,11));p.add_argument('--stage',required=True,choices=['source','initial','A0','A1','A2','B0','B1']);p.add_argument('--execute-paid',action='store_true');a=p.parse_args();main(a.task,a.block,a.stage,a.execute_paid)
