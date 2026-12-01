"""Post-hoc pool/selection diagnosis; no model calls, no new timing."""
import json,math,statistics,csv,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];EXP=ROOT/'experiments/v8/runs'
allrows=[];summary={};inputs={}
for t in ['T9','T10']:
    p=EXP/t/'candidate_results.json';inputs[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest();rr=json.loads(p.read_text(encoding='utf-8'));summary[t]={}
    for a in ['D','A','M']:
        regrets=[];families=[];oracle_times={};selected_times={}
        for b in range(1,6):
            candidates=[x for x in rr if x['arm']==a and x['block']==b and x['correct'] and len(x['performance'])==2 and all(v['time_ns'] for v in x['performance'])]
            scored=[(x,math.exp(statistics.mean(math.log(v['time_ns']) for v in x['performance']))) for x in candidates]
            selected=next(((x,v) for x,v in scored if x['selected']),None)
            if selected is None:continue
            sx,sv=selected;ox,ov=min(scored,key=lambda q:q[1]);regret=sv/ov;regrets.append(regret);families+=sx['families'];oracle_times[b]=ov;selected_times[b]=sv
            allrows.append(dict(task=t,block=b,profile=sx['profile'],arm=a,correct_fully_timed_candidates=len(candidates),selected_candidate=sx['candidate'],oracle_candidate=ox['candidate'],selection_regret=regret,selected_geometric_time_ns=sv,oracle_geometric_time_ns=ov,selected_source=sx['source_file'],oracle_source=ox['source_file']))
        summary[t][a]=dict(selected_families={f:families.count(f) for f in sorted(set(families))},regrets=regrets,geometric_regret=math.exp(statistics.mean(math.log(x) for x in regrets)),selected_within_5_percent=sum(x<=1.05 for x in regrets),oracle_geometric_times_ns=oracle_times,selected_geometric_times_ns=selected_times)
    for a in ['A','M']:
        ratios=[summary[t]['D']['oracle_geometric_times_ns'][b]/summary[t][a]['oracle_geometric_times_ns'][b] for b in range(1,6)]
        summary[t][a]['posthoc_oracle_pool_speedup_vs_D']=math.exp(statistics.mean(math.log(v) for v in ratios))
with (HERE/'selection_diagnostics.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(allrows[0]));wr.writeheader();wr.writerows(allrows)
multi=[x for x in allrows if x['correct_fully_timed_candidates']>1]
output=dict(kind='posthoc_diagnostic_not_primary_endpoint',no_model_calls=True,no_retiming=True,definition='equal-weight geometric runtime across BOTH sizes, same candidate for both; oracle never fed to generator or deployed instead of committed choice',multiple_candidate_runs=len(multi),multiple_candidate_selected_measured_best=sum(abs(x['selection_regret']-1)<1e-12 for x in multi),single_candidate_runs=len(allrows)-len(multi),results=summary,input_hashes=inputs)
(HERE/'selection_diagnostics.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8');print('Multi-candidate measured-best selections',output['multiple_candidate_selected_measured_best'],'/',len(multi))
