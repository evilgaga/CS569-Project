"""Reuse frozen v7 labels by unchanged candidate identity; score new code only."""
import argparse,copy,json
from concurrent.futures import ThreadPoolExecutor
import run as r
w=r.w

def block(t,b):
    folder=w.rdir(t,b);keys=r.read(folder/'review/private_key.json');old=r.OLD/'runs'/t/f'block_{b:03}';okeys=r.read(old/'review/private_key.json');identity={(x['stage'],x['candidate_index']):x for x in okeys};old_s={x['id']:x for x in r.read(old/'review/strategy_scores.json')['items']};old_m={x['id']:x for x in r.read(old/'review/mechanism_scores.json').get('items',[])}
    reused_s=[];reused_m=[];new=[]
    for x in keys:
        prior=identity.get((x['stage'],x['candidate_index']))
        if prior:
            proposal=r.read(folder/x['stage']/'parsed.json')['candidates'][x['candidate_index']-1]['code'];original=r.read(old/x['stage']/'parsed.json')['candidates'][x['candidate_index']-1]['code'];assert proposal==original
            item=copy.deepcopy(old_s[prior['blind_id']]);item.update(id=x['blind_id'],score_origin='v7_reused_unchanged_code');reused_s.append(item)
            if prior['blind_id'] in old_m:
                item=copy.deepcopy(old_m[prior['blind_id']]);item.update(id=x['blind_id'],score_origin='v7_reused_unchanged_code_and_source');reused_m.append(item)
        else:new.append(x)
    dest=folder/'review/strategy_scores.json'
    if not dest.exists():
        packet=[dict(id=x['blind_id'],code=(folder/'review/blind'/(x['blind_id']+'.py')).read_text(encoding='utf-8')) for x in new]
        items=[]
        if packet:
            msgs=[dict(role='system',content='Blinded code-only strategy classification. No source, condition, model proposal labels or performance. Provisional pending human review.'),dict(role='user',content='Task: '+w.tasks.TASKS[t]['contract']+'\nCatalog: '+json.dumps(w.tasks.TASKS[t]['catalog'])+'\nReturn JSON {items:[{id,families:[exact catalog label or other_pending],features:[strings],evidence:string}]}. Classify actual executed state/updates, not comments. Early gates, orientation, local caching and minor implementation differences are features, not new base families. Multiple genuine mechanisms may have multiple labels. Code: '+json.dumps(packet))]
            raw=r.live_api.api_call(folder/'review/new_strategy_api',msgs)
            try:
                items=w.parse(raw)['items'];assert len(items)==len(packet) and {x['id'] for x in items}=={x['id'] for x in packet}
                for x in items:assert x['families'] and all(f in w.tasks.TASKS[t]['catalog']+['other_pending'] for f in x['families']);x['score_origin']='v7_1_new_code_LLM_provisional'
            except Exception as e:items=[dict(id=x['id'],families=['other_pending'],features=[],evidence='review_parse_failure:'+str(e),score_origin='v7_1_review_failure_pending') for x in packet]
        r.save(dest,dict(human_reviewed=False,status='provisional_mixed_reused_and_new',items=reused_s+items))
    dest=folder/'review/mechanism_scores.json'
    if not dest.exists():
        entries=[]
        for x in new:
            if x['stage'] not in ['A1','A2']:continue
            p=r.read(folder/x['stage']/'parsed.json')['candidates'][x['candidate_index']-1]
            entries.append(dict(id=x['blind_id'],presentation=x['stage'],proposal_mechanism=p['mechanism'],code=(folder/'review/blind'/(x['blind_id']+'.py')).read_text(encoding='utf-8')))
        items=[]
        if entries:
            bundle=r.read(folder/'source/parsed.json');order=next(x['candidate_order'] for x in r.read(r.HERE/'schedule.json') if x['task']==t and x['block']==b)
            msgs=[dict(role='system',content='Source-visible mechanism-to-code audit, independent context, no measured timings or correctness outcomes. All judgments provisional, not human.'),dict(role='user',content='Source: '+json.dumps(bundle)+'\nDisplay order indices: '+json.dumps(order)+'\nA1 received analogy+shared_core, A2 direct+same shared_core. Return JSON {items:[{id,source_ids:[original source IDs],relations_preserved:true/false/null,actions_preserved:true/false/null,decisions_preserved:true/false/null,committed_core_realized:true/false/null,primary:true/false/null,evidence:quoted operations,execution_example:brief illustration,ambiguity:string}]}. Keep source-specific relations/actions/decisions separate. Merely restating task constraints or comments is not realization. primary null for unresolved preservation-of-relations but replacement-of-distinctive-actions. Do not infer implementation from source names. Source richness and code realization are different dimensions; weak source is not automatically unrealized. Evaluate actual code. Entries: '+json.dumps(entries))]
            raw=r.live_api.api_call(folder/'review/new_mechanism_api',msgs)
            try:
                items=w.parse(raw)['items'];assert len(items)==len(entries) and {x['id'] for x in items}=={x['id'] for x in entries}
                for x in items:
                    for k in ['relations_preserved','actions_preserved','decisions_preserved','committed_core_realized','primary']:assert x.get(k) is None or type(x[k]) is bool
                    x['score_origin']='v7_1_new_code_LLM_provisional'
            except Exception as e:items=[dict(id=x['id'],source_ids=[],primary=None,evidence='review_failure:'+str(e),ambiguity='pending',score_origin='v7_1_review_failure_pending') for x in entries]
        r.save(dest,dict(human_reviewed=False,status='provisional_mixed_reused_and_new',items=reused_m+items))
    print('SCORED',t,b,'reused',len(reused_s),'new',len(new),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=['T9','T10']);a=p.parse_args();r.configure();r.verify()
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda b:block(a.task,b),range(1,11)))
    r.old_results.summarize(a.task)
    out=r.HERE/'runs'/a.task;rows=r.read(out/'candidate_results.json')
    for x in rows:
        x['generation_origin']='reused_v7' if (r.OLD/'runs'/a.task/f"block_{x['block']:03}"/x['stage']/'commit.json').exists() else 'supplement_v7_1'
        qc=r.read(r.HERE/'reviews'/a.task/f"block_{x['block']:03}"/'review.json');x['new_material_eligible']=qc['eligible'];x['material_strength']='weak_valid' if qc['eligible'] and any(c['source_sufficiency']=='weak' for c in qc['candidates']) else 'grounded_valid' if qc['eligible'] else 'not_admitted'
    r.save(out/'candidate_results.json',rows)
if __name__=='__main__':main()
