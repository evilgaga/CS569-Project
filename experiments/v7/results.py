"""Empirical v7 summarization, provisional independent code review, and figures."""
import argparse,ast,csv,json,math,random,statistics
import workflow as w
import transport
from analysis_stats import paired_summary,combined_log_loss,holm

def code_reviews(t,only_block=None):
    blocks=[x for x in w.read(w.HERE/'schedule.json') if x['task']==t and (only_block is None or x['block']==only_block)]
    for block in blocks:
        b=block['block'];folder=w.rdir(t,b);key=w.read(folder/'review/private_key.json')
        packet=[dict(id=x['blind_id'],code=(folder/'review/blind'/(x['blind_id']+'.py')).read_text(encoding='utf-8')) for x in key]
        msgs=[dict(role='system',content='Classify actual code in a blinded experiment. Conditions, supplied sources and performance are hidden. All judgments are provisional pending human review.'),dict(role='user',content='Task '+t+' contract: '+w.tasks.TASKS[t]['contract']+'\nCatalog: '+json.dumps(w.tasks.TASKS[t]['catalog'])+'\nReturn JSON {items:[{id,families:[exact catalog labels or other_pending],features:[strings],evidence:short quoted operations}]}. Base families on executed state and updates. Minor implementation changes, orientation, empty checks, early disjoint/monotone checks are features, not new families. Multiple true base mechanisms may have multiple labels. Do not classify code from its comments or function names alone. Code:\n'+json.dumps(packet))]
        path=folder/'review/strategy_scores.json'
        if not path.exists():
            raw=transport.api_call(folder/'review/strategy_api',msgs)
            try:
                q=w.parse(raw);assert {x['id'] for x in q['items']}=={x['id'] for x in packet};assert len(q['items'])==len(packet)
                for x in q['items']:assert isinstance(x['families'],list) and x['families'] and all(f in w.tasks.TASKS[t]['catalog']+['other_pending'] for f in x['families'])
                w.save(path,dict(human_reviewed=False,status='provisional',items=q['items']))
            except Exception as e:w.save(path,dict(human_reviewed=False,status='parse_failure',error=str(e),items=[dict(id=x['id'],families=['other_pending'],features=[],evidence='review failed') for x in packet]))
        path=folder/'review/mechanism_scores.json'
        if not path.exists():
            if (folder/'source/failure.json').exists():w.save(path,dict(status='source_unavailable',human_reviewed=False,items=[]));continue
            source=w.read(folder/'source/parsed.json');entries=[]
            for x in key:
                if x['stage'] not in ['A1','A2']:continue
                proposal=w.read(folder/x['stage']/'parsed.json')['candidates'][x['candidate_index']-1]
                entries.append(dict(id=x['blind_id'],presentation=x['stage'],proposal_mechanism=proposal['mechanism'],code=(folder/'review/blind'/(x['blind_id']+'.py')).read_text(encoding='utf-8')))
            msgs=[dict(role='system',content='Audit source-to-code mechanism realization. You see no measured performance. Keep relations/actions/decisions separate; do not infer from source name or comments. Provisional AI review, not human review.'),dict(role='user',content='Source bundle: '+json.dumps(source)+'\nA1 received analogy+shared core; A2 received direct+same core. Source display order indices '+json.dumps(block['candidate_order'])+'. Review each code; return JSON {items:[{id,source_ids:[original source IDs],relations_preserved:true/false/null,actions_preserved:true/false/null,decisions_preserved:true/false/null,committed_core_realized:true/false/null,primary:true/false/null,evidence:quoted code operations,execution_example:brief valid example,ambiguity:reason or empty}]}. primary null if preserving relations but replacing distinctive actions is ambiguous. Missing use of a source is false, comments alone insufficient. Correctness is evaluated separately. Entries: '+json.dumps(entries))]
            raw=transport.api_call(folder/'review/mechanism_api',msgs)
            try:
                q=w.parse(raw);assert len(q['items'])==len(entries) and {x['id'] for x in q['items']}=={x['id'] for x in entries}
                for x in q['items']:
                    for k in ['relations_preserved','actions_preserved','decisions_preserved','committed_core_realized','primary']:assert x.get(k) is None or type(x[k]) is bool
                w.save(path,dict(human_reviewed=False,status='provisional',items=q['items']))
            except Exception as e:w.save(path,dict(human_reviewed=False,status='parse_failure',error=str(e),items=[]))
        print(t,'block reviewed',b,flush=True)

def summarize(t):
    records=[];blocks=[];brows=[];reviews=[]
    for block in [x for x in w.read(w.HERE/'schedule.json') if x['task']==t]:
        b=block['block'];folder=w.rdir(t,b);key=w.read(folder/'review/private_key.json');ss=w.read(folder/'review/strategy_scores.json');families={x['id']:x['families'] for x in ss['items']};ms=w.read(folder/'review/mechanism_scores.json');mechanisms={x['id']:x for x in ms.get('items',[])};refs={}
        for p in folder.glob('reference_measurements/*/*.json'):
            x=w.read(p);refs.setdefault((x['workload']['size'],p.parent.name),[]).append(x)
        ref_times={}
        for (size,family),rr in refs.items():
            vals=[x['timing'].get('median_ns') for x in rr if x['timing']['status']=='pass'];ref_times.setdefault(size,{})[family]=statistics.median(vals) if len(vals)==5 else None
        for x in key:
            stage=x['stage'];i=x['candidate_index'];p=folder/stage/'evaluation'/f'candidate_{i}';correct=w.read(p/'correctness.json')['correct'];measurement=[];sizes={}
            for fp in (p/'measurements').glob('*.json'):
                m=w.read(fp);measurement.append(m);sizes.setdefault(m['workload']['size'],[]).append(m)
            ratios=[];detail=[]
            for size,rr in sorted(sizes.items()):
                vv=[m['timing'].get('median_ns') for m in rr if m['timing']['status']=='pass'];mem=[m['memory'].get('peak_mib') for m in rr if m['memory']['status']=='pass'];baseline=ref_times.get(size,{});valid=all(v is not None for v in baseline.values()) and len(baseline)==3;best=min(baseline.values()) if valid else None;ns=statistics.median(vv) if len(vv)==5 else None;ratio=ns/best if ns and best else None
                if ratio is not None:ratios.append(ratio)
                detail.append(dict(size=size,time_ns=ns,ratio_to_reference_best=ratio,peak_mib=statistics.median(mem) if len(mem)==5 else None,timed_inputs=len(vv),memory_inputs=len(mem)))
            fam=families.get(x['blind_id'],['other_pending']);near=all(v<=1.1 for v in ratios) if correct and len(ratios)==2 else False if not correct else None;mechanism=mechanisms.get(x['blind_id']);row=dict(task=t,block=b,profile=block['profile'],stage=stage,candidate=i,blind_id=x['blind_id'],families=fam,correct=correct,near_optimal=near,performance=detail,mechanism=mechanism,source_file=x['source_path'],human_reviewed=False)
            check=w.read(p/'correctness.json');row['dev_status']=check['dev']['status'];row['heldout_status']=check['heldout']['status'];example=next((c for c in w.read(w.pdir(t)/'dev.json') if c['expected']>0),None);row['verified_dev_example']=example if check['dev']['status']=='pass' else None
            row['reliability_correct_code']=False if stage in ['A1','A2'] and not correct else mechanism.get('primary') if mechanism and correct else None
            records.append(row);reviews.append(row)
        rr=[x for x in records if x['block']==b];initial=[x for x in rr if x['stage']=='initial'];initial_fam={f for x in initial for f in x['families'] if f!='other_pending'};unknown_initial=any('other_pending' in x['families'] for x in initial);initial_near=any(x['near_optimal'] is True for x in initial);initial_pending=any(x['near_optimal'] is None for x in initial)
        for x in rr:
            x['novelty']=None if not x['correct'] or unknown_initial or 'other_pending' in x['families'] else 1 if all(f in initial_fam for f in x['families']) else 2
            x['novelty_status']='provisional; directory-outside/unclassified pending, not an invention claim'
        for stage in ['A0','A1','A2']:
            rows=[x for x in rr if x['stage']==stage];known_success=any(x['near_optimal'] is True and any(f not in initial_fam and f!='other_pending' for f in x['families']) for x in rows);possible=[x for x in rows if x['correct'] and x['near_optimal'] is not False];pending=bool(possible) and (unknown_initial or any('other_pending' in x['families'] or x['near_optimal'] is None for x in possible));failure=(folder/stage/'failure.json').exists();discovery=True if known_success and not unknown_initial else None if pending and not failure else False
            blocks.append(dict(task=t,block=b,stage=stage,profile=block['profile'],submitted=len(rows),correct=sum(x['correct'] for x in rows),initial_near_optimal=initial_near,initial_near_pending=initial_pending,initial_families=sorted(initial_fam),discovery=discovery,added_near_optimal=any(x['near_optimal'] is True for x in rows),failure=w.read(folder/stage/'failure.json') if failure else None))
        summary=w.read(w.HERE/'calibration/summary.json')
        for stage in ['B0','B1']:
            if not (folder/stage/'parsed.json').exists():brows.append(dict(task=t,block=b,stage=stage,status='failure',failure=w.read(folder/stage/'failure.json') if (folder/stage/'failure.json').exists() else 'missing'));continue
            q=w.read(folder/stage/'parsed.json');family=list(w.CODE[t])[block['candidate_order'][int(q['selected_id'][1:])-1]];ref=[x for x in summary['rows'] if x['task']==t and x['profile']==block['profile']];loss=[x['median_ns'][family]/x['best_measured_ns'] for x in ref if x['ranking_status']=='complete'];brows.append(dict(task=t,block=b,stage=stage,status='pass' if len(loss)==2 else 'pending',family=family,losses=loss,combined_loss=combined_log_loss(loss) if len(loss)==2 else None,near_fastest=all(x<=1.05 for x in loss) if len(loss)==2 else None,reason=q.get('reason')))
    out=w.HERE/'runs'/t;w.save(out/'candidate_results.json',records);w.save(out/'A_blocks.json',blocks);w.save(out/'B_choices.json',brows)
    with (out/'candidate_results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        rows=[{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in x.items()} for x in records];writer=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['task']);writer.writeheader();writer.writerows(rows)
    effects=[]
    for contrast in ['A0','A2']:
        left=[x for x in blocks if x['stage']=='A1'];right=[x for x in blocks if x['stage']==contrast]
        if all(x['discovery'] is not None for x in left+right):effects.append(dict(contrast='A1-'+contrast,**paired_summary([int(x['discovery']) for x in left],[int(x['discovery']) for x in right],binary=True)))
    counts={s:dict(submitted=sum(x['stage']==s for x in records),correct=sum(x['stage']==s and x['correct'] for x in records),blocks_success=sum(x['stage']==s and x['discovery'] is True for x in blocks),blocks_pending=sum(x['stage']==s and x['discovery'] is None for x in blocks),added_near_blocks=sum(x['stage']==s and x['added_near_optimal'] for x in blocks)) for s in ['initial','A0','A1','A2']}
    contexts={}
    for stage in ['initial','A0','A1','A2']:
        info=dict(planned_blocks=10,committed=0,zero_candidate_exhaustion=0,failures=[])
        for b in range(1,11):
            folder=w.rdir(t,b)/stage
            if (folder/'commit.json').exists():
                info['committed']+=1
                if not w.read(folder/'parsed.json')['candidates']:info['zero_candidate_exhaustion']+=1
            elif (folder/'failure.json').exists():info['failures'].append(dict(block=b,**w.read(folder/'failure.json')))
        contexts[stage]=info
    accepted=[b for b in range(1,11) if (w.rdir(t,b)/'material_review.json').exists() and w.read(w.rdir(t,b)/'material_review.json')['status']=='provisional_accepted']
    subset={a:dict(denominator=len(accepted),discovery=sum(x['block'] in accepted and x['stage']==a and x['discovery'] is True for x in blocks),pending=sum(x['block'] in accepted and x['stage']==a and x['discovery'] is None for x in blocks),added_near=sum(x['block'] in accepted and x['stage']==a and x['added_near_optimal'] for x in blocks)) for a in ['A0','A1','A2']}
    for effect in effects:
        contrast=effect['contrast'].split('-')[1];effect['target_comparison_observed']=contexts['A1']['committed']>0 and contexts[contrast]['committed']>0;effect['material_eligible_blocks']=len(accepted);effect['inference_scope']='planned-block protocol availability/discovery; includes material failure, not a pure target-model analogy effect'
        if not effect['target_comparison_observed']:
            effect['planned_pipeline_difference']=effect.pop('mean_difference');effect.pop('exact_p',None);effect.pop('bootstrap_95',None);effect['status']='not_estimable_no_target_observations'
    by_b={(x['block'],x['stage']):x for x in brows};valid_b=[b for b in range(1,11) if all(by_b[b,a]['status']=='pass' for a in ['B0','B1'])];b_effect=None;b_near=None
    if len(valid_b)==10:
        b_effect=paired_summary([math.log(by_b[b,'B1']['combined_loss']) for b in valid_b],[math.log(by_b[b,'B0']['combined_loss']) for b in valid_b]);b_near=paired_summary([int(by_b[b,'B1']['near_fastest']) for b in valid_b],[int(by_b[b,'B0']['near_fastest']) for b in valid_b],binary=True)
    w.save(out/'summary.json',dict(task=t,counts=counts,contexts=contexts,accepted_material_blocks=accepted,accepted_subset_descriptive=subset,A_effects=effects,B_paired_logloss_effect=b_effect,B_paired_nearfast_effect=b_near,B_same_choice_pairs=sum(by_b[b,'B0'].get('family')==by_b[b,'B1'].get('family') for b in valid_b),initial_near_blocks=sum(any(x['block']==b and x['stage']=='initial' and x['near_optimal'] is True for x in records) for b in range(1,11)),human_reviewed=False,exploratory_material_review=True));print(t,'summarized',counts,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=['T9','T10']);p.add_argument('--phase',choices=['review','summarize'],required=True);a=p.parse_args()
    if a.phase=='review':
        import execute,live_api
        from concurrent.futures import ThreadPoolExecutor
        execute.fast_verify();transport.api_call=live_api.api_call
        with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda b:code_reviews(a.task,b),range(1,11)))
    else:summarize(a.task)
