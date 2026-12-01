"""Blind provisional classification, complete-case metrics, and two supplementary figures."""
import argparse,ast,csv,json,math,random,statistics,sys
from pathlib import Path
import run as r
from reproduce import portable
portable()
H=r.HERE;read,save=r.read,r.save
FAMILIES=['full table dynamic programming','rolling row dynamic programming','memoized recursion','naive recursion','bitset LCS','sparse matching subsequence algorithm','other_pending']
def strip(code):
    tree=ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body=node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)
def grade():
    r.verify();items=list(r.items('new'));random.Random(919911).shuffle(items)
    key=[dict(id=f'B{i:03}',candidate=x['id'],code_sha256=r.hashlib.sha256(x['code'].encode()).hexdigest()) for i,x in enumerate(items,1)]
    save(H/'review/blind_key.json',key)
    packets=[dict(id=k['id'],code=strip(x['code'])) for k,x in zip(key,items)]
    for start in range(0,len(packets),9):
        packet=packets[start:start+9];msgs=[dict(role='system',content='Independent source/condition-blind code classifier. Judge executed operations only. No correctness or timing results. Provisional AI review, human_reviewed=false.'),dict(role='user',content='Task: '+read(H/'task.json')['contract']+'\nCatalog: '+json.dumps(FAMILIES)+'\nReturn JSON {items:[{id,families:[exact catalog labels],features:[short strings],evidence:string}]}. Variants and fast paths are features, not distinct algorithm families. Adaptive dispatch can have multiple families only if code really implements them. Quote key executed operations <=30 words per implementation. Outside-catalog methods remain other_pending, not invented algorithms. Code: '+json.dumps(packet))]
        q=r.ask(H/'review'/f'batch_{start//9+1:02}',msgs,2048,.07)
        assert {x['id'] for x in q['items']}=={x['id'] for x in packet}
        assert all(x['families'] and set(x['families'])<=set(FAMILIES) for x in q['items'])
        print('BLIND GRADED',start+len(packet),flush=True)
def geom(xs):return math.exp(statistics.mean(math.log(x) for x in xs))
def metrics(stage):
    items=list(r.items(stage));labels={}
    if stage=='new':
        key={x['id']:x['candidate'] for x in read(H/'review/blind_key.json')}
        for p in sorted((H/'review').glob('batch_*/parsed.json')):
            for x in read(p)['items']:labels[key[x['id']]]=x
    cells=[(p,n) for p in r.PROFILES for n in [100,1000]];rows=[]
    for c in items:
        root=H/'evaluation'/stage/c['id'];correct=read(root/'correctness.json')['correct'];times={};peaks={};statuses={}
        for p,n in cells:
            results=[read(root/'measurements'/f'{p}_n{n}_r{i}.json') for i in range(1,4)] if correct else []
            good=len(results)==3 and all(x['timing']['status']=='pass' and x['memory']['status']=='pass' for x in results)
            statuses[f'{p}_{n}']='pass' if good else 'failed_or_missing'
            if good:times[f'{p}_{n}']=statistics.median(x['timing']['median_ns'] for x in results);peaks[f'{p}_{n}']=statistics.median(x['memory']['peak_mib'] for x in results)
        row={k:v for k,v in c.items() if k not in ['code','path']};row.update(correct=correct,cell_times_ns=times,cell_peak_mib=peaks,measurement_status=statuses,aggregate_ns=geom(list(times.values())) if len(times)==10 else None)
        row.update(task='T9',mbpp_id=187,config_version=read(H/'config.json')['version'],phase=stage,available_source_ids=[x['source_id'] for x in read(H/'materials.json')['cards']] if c['arm'] in ['A','M'] else [],code_sha256=r.hashlib.sha256(c['code'].encode()).hexdigest())
        if stage=='new':row.update(labels.get(c['id'],dict(families=['other_pending'],evidence='missing classifier output')))
        row['human_reviewed']=False;rows.append(row)
    save(H/f'{stage}_candidate_results.json',rows)
    return rows
def ref_times(stage):
    result={}
    for p in r.PROFILES:
        for n in [100,1000]:
            ts=[]
            for family in ['grid','bits','sparse']:
                values=[read(H/'evaluation'/stage/('ref_'+family)/'measurements'/f'{p}_n{n}_r{i}.json')['timing'] for i in range(1,4)]
                if all(x['status']=='pass' for x in values):ts.append(statistics.median(x['median_ns'] for x in values))
            result[f'{p}_{n}']=min(ts) if ts else None
    return result
def summarize():
    old=metrics('extension');new=metrics('new');refs=ref_times('new');runs=[]
    for b in range(1,6):
        for a in ['D','A','M']:
            rows=[x for x in new if x['block']==b and x['arm']==a];valid=[x for x in rows if x['correct']];complete=[x for x in valid if x['aggregate_ns'] is not None];selected=next((x for x in rows if x['selected']),None)
            fs=set(f for x in valid for f in x['families'] if f!='other_pending');useful=set();covered=[]
            for cell,baseline in refs.items():
                matches=[x for x in valid if cell in x['cell_times_ns'] and baseline is not None and x['cell_times_ns'][cell]<=1.1*baseline]
                if matches:covered.append(cell)
                useful.update(f for x in matches for f in x['families'] if f!='other_pending')
            pool=min((x['aggregate_ns'] for x in complete),default=None);chosen=selected['aggregate_ns'] if selected else None
            runs.append(dict(block=b,arm=a,submitted=len(rows),correct=len(valid),distinct_families=len(fs),families=sorted(fs),competitive_families=len(useful),competitive_cells=len(covered),pool_best_ns=pool,selected_ns=chosen,selection_regret=chosen/pool if chosen and pool else None,human_reviewed=False))
    groups={}
    for a in ['D','A','M']:
        rr=[x for x in runs if x['arm']==a];pairs=[(x,next(y for y in runs if y['arm']=='D' and y['block']==x['block'])) for x in rr]
        groups[a]=dict(correct=sum(x['correct'] for x in rr),scheduled_candidates=15,compliant_runs=sum(x['submitted']==3 for x in rr),selected_correct=sum(next((y['correct'] for y in new if y['block']==x['block'] and y['arm']==a and y['selected']),False) for x in rr),family_mean=statistics.mean(x['distinct_families'] for x in rr),family_sd=statistics.stdev(x['distinct_families'] for x in rr),competitive_family_mean=statistics.mean(x['competitive_families'] for x in rr),competitive_cell_mean=statistics.mean(x['competitive_cells'] for x in rr),pool_speedup_vs_D=geom([d['pool_best_ns']/x['pool_best_ns'] for x,d in pairs]) if all(x['pool_best_ns'] and d['pool_best_ns'] for x,d in pairs) else None,selected_speedup_vs_D=geom([d['selected_ns']/x['selected_ns'] for x,d in pairs]) if all(x['selected_ns'] and d['selected_ns'] for x,d in pairs) else None,selection_regret=geom([x['selection_regret'] for x in rr]) if all(x['selection_regret'] for x in rr) else None)
    for a in ['D','A','M']:
        ar=[x for x in new if x['arm']==a];selected=[x for x in ar if x['selected'] and x['correct']]
        groups[a]['pooled_families']=sorted(set(f for x in ar if x['correct'] for f in x['families'] if f!='other_pending'))
        groups[a]['selected_median_worst_cell_peak_mib']=statistics.median(max(x['cell_peak_mib'].values()) for x in selected) if len(selected)==5 and all(len(x['cell_peak_mib'])==10 for x in selected) else None
    summary=dict(kind='exploratory_supplement_not_replacement',groups=groups,runs=runs,old_candidates=len(old),old_correct=sum(x['correct'] for x in old),budget=read(H/'budget_final.json') if (H/'budget_final.json').exists() else r.costs(),human_reviewed=False)
    save(H/'summary.json',summary)
    with (H/'run_results.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=list(runs[0]));wr.writeheader();wr.writerows(runs)
    print(json.dumps(groups,indent=2));figures(old,new,summary)
def figures(old,new,summary):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.size':11,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
    out=H/'figures';out.mkdir(exist_ok=True)
    fams=['rolling row dynamic programming','bitset LCS','sparse matching subsequence algorithm'];colors=['#777777','#0072B2','#D55E00'];short=['Row DP','Bitset','Sparse matching'];profiles=['disjoint','sparse','medium','dense'];fig,axs=plt.subplots(1,2,figsize=(11,4),gridspec_kw={'width_ratios':[2,1]})
    curve=[]
    for fam,color,label,marker in zip(fams,colors,short,['o','s','^']):
        values=[];low=[];high=[]
        for p in profiles:
            ts=[x['cell_times_ns'][f'{p}_1000']/1e6 for x in old if fam in x['families'] and f'{p}_1000' in x['cell_times_ns']];values.append(statistics.median(ts));low.append(np.quantile(ts,.25));high.append(np.quantile(ts,.75));curve.append(dict(family=fam,profile=p,median_ms=values[-1],q25=low[-1],q75=high[-1],candidates=len(ts)))
        axs[0].plot(range(4),values,marker=marker,linestyle='-',label=label,color=color);axs[0].fill_between(range(4),low,high,color=color,alpha=.12)
        reference={'rolling row dynamic programming':'grid','bitset LCS':'bits','sparse matching subsequence algorithm':'sparse'}[fam]
        rv=[statistics.median(read(H/'evaluation/extension'/('ref_'+reference)/'measurements'/f'{p}_n1000_r{i}.json')['timing']['median_ns'] for i in range(1,4))/1e6 for p in profiles]
        axs[0].plot(range(4),rv,color=color,linestyle='--',linewidth=1)
        for j,p in enumerate(profiles):
            ts=[x['cell_times_ns'][f'{p}_1000']/1e6 for x in old if fam in x['families'] and f'{p}_1000' in x['cell_times_ns']]
            axs[0].scatter([j+v for v in np.linspace(-.035,.035,len(ts))],ts,color=color,alpha=.30,s=9,marker=marker)
    axs[0].plot([],[],color='black',ls='--',label='Fixed references')
    axs[0].set_xticks(range(4),['Disjoint\n0','Sparse\n~1/4096','Medium\n~1/64','Dense\n~1/4']);axs[0].set_xlabel('Matching-pair density (approximate; actual values archived)');axs[0].set_ylabel('Runtime (ms), log scale');axs[0].set_yscale('log');axs[0].set_title('Frozen v8 candidates: n = 1000');axs[0].legend(fontsize=10.5)
    for i,(fam,color,label) in enumerate(zip(fams,colors,short)):
        ts=[x['cell_times_ns']['asymmetric_1000']/1e6 for x in old if fam in x['families'] and 'asymmetric_1000' in x['cell_times_ns']];axs[1].scatter([i]*len(ts),ts,color=color,alpha=.6,s=20);axs[1].plot([i-.2,i+.2],[statistics.median(ts)]*2,color='black',lw=2)
    axs[1].set_xticks(range(3),['Row DP','Bitset','Sparse']);axs[1].set_yscale('log');axs[1].set_ylabel('Runtime (ms), log scale');axs[1].set_title('Asymmetric: 1000 × 100');fig.suptitle('Expanded workloads: all 30 frozen candidates, not newly selected winners');fig.tight_layout()
    for ext in ['svg','pdf','png']:fig.savefig(out/f'workload_strategy_curves.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig);save(H/'curve_data.json',curve)
    fig,axs=plt.subplots(1,3,figsize=(12,4));arms=['D','A','M'];ac=['#333333','#0072B2','#009E73'];runs=summary['runs']
    for i,a in enumerate(arms):
        rr=[x for x in runs if x['arm']==a];jitter=np.linspace(-.04,.04,5);axs[0].scatter([i-.10+j for j in jitter],[x['distinct_families'] for x in rr],color=ac[i],s=35);axs[0].scatter([i+.10+j for j in jitter],[x['competitive_families'] for x in rr],color=ac[i],marker='x',s=40)
        for j,metric in enumerate(['pool_best_ns','selected_ns']):
            vals=[]
            for k,x in enumerate(rr):
                d=next(y for y in runs if y['arm']=='D' and y['block']==x['block']);v=d[metric]/x[metric] if d[metric] and x[metric] else None
                if v is not None:vals.append(v);axs[1].scatter(i+(j-.5)*.22+(k-2)*.012,v,color=ac[i],marker='o' if j==0 else 'x',s=35)
            if vals:axs[1].plot([i+(j-.5)*.22-.07,i+(j-.5)*.22+.07],[geom(vals)]*2,color='black',lw=2)
        vals=[x['selection_regret'] for x in rr if x['selection_regret']];axs[2].scatter([i+j for j in np.linspace(-.04,.04,len(vals))],vals,color=ac[i],s=35)
    for ax in axs:ax.set_xticks(range(3),arms)
    axs[0].set_title('Strategy coverage');axs[0].set_ylabel('Families per solver run');axs[0].set_yticks([2,3]);axs[0].plot([],[],'ko',label='All correct families');axs[0].plot([],[],'kx',label='Competitive families');axs[0].legend(fontsize=10.5)
    axs[1].axhline(1,color='gray',ls='--');axs[1].set_yscale('log');axs[1].set_title('Pool best vs committed');axs[1].set_ylabel('Paired speedup over D (>1 faster)');axs[1].plot([],[],'ko',label='Pool best');axs[1].plot([],[],'kx',label='Committed');axs[1].legend(fontsize=10.5)
    axs[2].axhline(1,color='gray',ls='--');axs[2].set_title('Selection loss');axs[2].set_ylabel('Selected time / own pool best');fig.suptitle('Fixed three-candidate pilot: five independent runs per condition');fig.tight_layout()
    for ext in ['svg','pdf','png']:fig.savefig(out/f'coverage_pool_selection.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['grade','report']);a=p.parse_args();grade() if a.stage=='grade' else summarize()
