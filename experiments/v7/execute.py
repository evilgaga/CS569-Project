"""2026-11-27 exploratory execution amendment; frozen preparation files untouched."""
import argparse,json,hashlib
import workflow as w
import model as m
import transport
import evaluate
from concurrent.futures import ThreadPoolExecutor

def accepted(review,sha):
    assert review['status']=='provisional_accepted' and review['human_reviewed'] is False
    assert review['raw_response_sha256']==sha and review['review_method']=='independent_LLM_plus_schema'
    assert all(review['checks'].values()) and set(review['checks'])==set(w.read(w.HERE/'material_review_template.json')['checks'])

def fast_verify():
    for rel,h in w.read(w.HERE/'preparation_manifest.json')['hashes'].items():assert w.digest(w.ROOT/rel)==h,'frozen drift '+rel

def review(t,b,fixed=False,revision=False):
    folder=w.HERE/'runs'/t if revision else w.pdir(t) if fixed else w.rdir(t,b)
    dest=folder/('B_material_review_v2.json' if revision else 'B_material_review.json' if fixed else 'material_review.json')
    if dest.exists():return w.read(dest)
    if not fixed and (folder/'source/failure.json').exists():return None
    bundle=w.read(folder/'B_materials_v2.json' if revision else folder/'B_materials.json' if fixed else folder/'source/parsed.json')
    sha=w.digest(folder/'B_materials_v2.json' if revision else folder/'B_materials.json') if fixed else w.read(folder/'source/commit.json')['raw_sha256']
    checks=list(w.read(w.HERE/'material_review_template.json')['checks'])
    msgs=[dict(role='system',content='You independently audit paired experimental stimuli. You see no target-model outputs or measured times. Be critical. This is provisional LLM review, never human approval.'),dict(role='user',content='Audit the following three paired stimuli for task '+t+'. Return ONLY JSON {checks:{'+','.join(k+':boolean' for k in checks)+'}, evidence:{candidate_id:brief evidence}, issues:[strings]}. Check semantic information equivalence, not merely matching clause IDs. Both receive the same canonical core, so algorithm information in that identical core is shared. Direct descriptions must convey the same actionable mechanism as analogy descriptions. Sources may be computing-domain; flag merely renamed target tasks and asymmetric formulas/names/assumptions. A false check rejects the set, with no outcome-based replacement. Task contract: '+w.tasks.TASKS[t]['contract']+'\nMaterials: '+json.dumps(bundle))]
    raw=transport.api_call(folder/('B_semantic_audit_v2' if revision else 'B_semantic_audit' if fixed else 'semantic_audit')/'api_0',msgs)
    try:
        q=w.parse(raw);cc=q['checks'];assert set(cc)==set(checks) and all(type(v) is bool for v in cc.values())
    except Exception as e:
        q=dict(checks={k:False for k in checks},issues=['review_parse_failure:'+type(e).__name__],evidence={});cc=q['checks']
    result=dict(status='provisional_accepted' if all(cc.values()) else 'provisional_rejected',human_reviewed=False,review_method='independent_LLM_plus_schema',raw_response_sha256=sha,checks=cc,evidence=q.get('evidence'),issues=q.get('issues'),utc=w.engine.now())
    w.save(dest,result)
    if not fixed and result['status']!='provisional_accepted':w.save(folder/'source/failure.json',dict(status='provisional_semantic_rejection',included_in_denominator=True,review_path=str(dest)))
    print(t,b,'material review',result['status'],flush=True);return result

def fixed_selection(t,block,stage):
    b=block['block'];folder=w.rdir(t,b);dest=folder/stage;root=w.HERE/'runs'/t
    if (dest/'commit.json').exists():return
    revision=(root/'B_materials_v2.json').exists()
    review_path=root/'B_material_review_v2.json' if revision else w.pdir(t)/'B_material_review.json'
    check=w.read(review_path)
    if check['status']!='provisional_accepted':w.save(dest/'failure.json',dict(status='fixed_material_rejected',included_in_denominator=True,review_path=str(review_path)));return
    path=root/'B_materials_v2.json' if revision else w.pdir(t)/'B_materials.json';accepted(check,w.digest(path));cards=w.presented(w.read(path),stage,block['candidate_order']);msgs=w.messages(t,block['profile'],stage,cards=cards);w.save(dest/'request_messages.json',msgs);raw=transport.api_call(dest/'api_0',msgs)
    try:w.validate_selection(raw,['C1','C2','C3']);w.ingest(t,b,stage,dest/'api_0/response.json')
    except (ValueError,TypeError,KeyError) as e:w.save(dest/'failure.json',dict(status='invalid_response',error=str(e)))

def export_branches(t,b):
    folder=w.rdir(t,b);block=next(x for x in w.read(w.HERE/'schedule.json') if x['task']==t and x['block']==b)
    if (folder/'initial/failure.json').exists():
        for a in ['A0','A1','A2']:w.save(folder/a/'failure.json',dict(status='initial_unavailable',included_in_denominator=True))
        return
    initial=w.read(folder/'initial/parsed.json');assert w.digest(folder/'initial/parsed.json')==w.read(folder/'initial/commit.json')['parsed_sha256']
    files=[folder/'initial/commit.json']
    unavailable=(folder/'source/failure.json').exists()
    if unavailable:files.append(folder/'source/failure.json')
    else:
        accepted(w.read(folder/'material_review.json'),w.read(folder/'source/commit.json')['raw_sha256']);bundle=w.check_material(w.read(folder/'source/parsed.json'));files += [folder/'source/commit.json',folder/'material_review.json']
    for a in ['A0','A1','A2']:
        if unavailable and a!='A0':w.save(folder/a/'failure.json',dict(status='source_unavailable',included_in_denominator=True));continue
        path=folder/a/'request_messages.json';msg=w.messages(t,block['profile'],a,initial,w.presented(bundle,a,block['candidate_order']) if a!='A0' else None)
        if path.exists():assert w.read(path)==msg
        else:w.save(path,msg)
        files.append(path)
    path=folder/'branch_manifest.json';obj=dict(hashes={str(p.relative_to(w.HERE)):w.digest(p) for p in files})
    if path.exists():assert w.read(path)==obj
    else:w.save(path,obj)

def run(t,phase):
    fast_verify();m.approved=accepted;w.verify=fast_verify
    blocks=[x for x in w.read(w.HERE/'schedule.json') if x['task']==t]
    if phase=='sources':
        import live_api
        transport.api_call=live_api.api_call
        def source_block(block):
            b=block['block'];folder=w.rdir(t,b)
            if not (folder/'source/failure.json').exists():m.main(t,b,'source',True)
        with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(source_block,blocks))
        with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda block:review(t,block['block']),blocks))
        fixed=review(t,0,True)
        if fixed['status']!='provisional_accepted':
            import b_material_revision
            b_material_revision.create(t);review(t,0,True,True)
    elif phase=='generate':
        import live_api
        transport.api_call=live_api.api_call
        m.source_gate(t)
        def generate_block(block):
            b=block['block'];folder=w.rdir(t,b)
            if not (folder/'initial/failure.json').exists():m.main(t,b,'initial',True)
            export_branches(t,b)
            for a in block['a_order']:
                if not (folder/a/'failure.json').exists():m.main(t,b,a,True)
            for a in block['b_order']:
                if not (folder/a/'failure.json').exists():fixed_selection(t,block,a)
            print(t,'block generated',b,flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(generate_block,blocks))
    elif phase=='evaluate':
        for block in blocks:evaluate.evaluate(t,block['block']);print(t,'block evaluated',block['block'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=['T9','T10']);p.add_argument('--phase',required=True,choices=['sources','generate','evaluate']);a=p.parse_args();run(a.task,a.phase)
