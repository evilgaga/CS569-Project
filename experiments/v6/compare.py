"""Descriptive workload comparisons; no pooling across input sizes or tasks."""
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import run
from run import HERE,ROOT,paths,read,save,digest

def main():
    data=[];selection=[];reviews=[];hashes={}
    for task in run.TASKS:
        _,r=paths(task)
        if not (r/'completion.json').exists():continue
        s=read(r/'summary.json');hashes[task]=digest(r/'summary.json')
        workloads=list(dict.fromkeys(x['workload'] for x in s['aggregated']))
        for w in workloads:
            a={x['condition']:x for x in s['aggregated'] if x['workload']==w}
            times={k:v['median_ns'] for k,v in a.items()}
            paired=[]
            for trial in range(1,6):
                p={x['condition']:x for x in s['rows'] if x['workload']==w and x['trial']==trial}
                if p['S1']['median_ns'] and p['M3']['median_ns']:
                    paired.append(dict(trial=trial,s1_over_m3=p['S1']['median_ns']/p['M3']['median_ns']))
            data.append(dict(task=task,workload=w,m3_vs_s1=times['S1']/times['M3'] if times['S1'] and times['M3'] else None,m3_vs_d3=times['D3']/times['M3'] if times['D3'] and times['M3'] else None,valid_n={k:v['measured'] for k,v in a.items()},median_ns=times,paired_s1_m3=paired,paired_m3_faster=sum(x['s1_over_m3']>1 for x in paired)))
        for f in s['finals']:
            folder=r/f"{f['condition']}_{f['trial']}"
            selection.append(dict(task=task,condition=f['condition'],trial=f['trial'],outcome=f['outcome'],**read(folder/'selection.json')))
        for v in read(r/'review/scores.json'):
            reviews.append({k:v.get(k) for k in ['task','implementation','condition','trial','selected_id','strategy','novelty','core_relation_present','source_actions_preserved','committed_core_realized','mechanism_adherence','grading_ambiguity','source_file','reason']})
    out=HERE/'comparison';out.mkdir(exist_ok=True)
    save(out/'plot_data.json',dict(definition='ratio of group median runtimes for each fixed workload; descriptive, not paired estimator or confidence interval',summary_sha256=hashes,rows=data))
    (out/'selection_records.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in selection),encoding='utf-8')
    reviewfile=out/'human_review.csv'
    previous={}
    if reviewfile.exists():
        with reviewfile.open(encoding='utf-8-sig',newline='') as f:
            previous={(x['task'],x['implementation']):x for x in csv.DictReader(f)}
    for row in reviews:
        old=previous.get((row['task'],row['implementation']),{})
        for k in ['reviewer','human_novelty','human_mechanism_adherence','human_comment','review_date']:
            row[k]=old.get(k,'')
    with reviewfile.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(reviews[0]));writer.writeheader();writer.writerows(reviews)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(12,7),layout='constrained',sharey=True)
    colors={'T6':'#0072B2','T9':'#D55E00','T10':'#009E73'}
    labels=[x['task']+' / '+x['workload'].replace('near_periodic','near-periodic')+'  [n='+('/'.join(str(x['valid_n'][a]) for a in run.ARMS))+']' for x in data]
    for ax,field,title in zip(axes,['m3_vs_s1','m3_vs_d3'],['M3 vs random single analogy (S1)','M3 vs no-analogy 3-plan control (D3)']):
        for i,row in enumerate(data):
            val=row[field]
            if val is not None:
                ax.scatter(val,i,color=colors[row['task']],s=45,zorder=3)
                ax.annotate(f'{val:.3g}x',(val,i),xytext=(6,0),textcoords='offset points',va='center',fontsize=9)
        ax.axvline(1,color='#555555',ls='--',lw=1);ax.set_xscale('log');ax.set_title(title);ax.set_xlabel('Reference median time / M3 median time (>1 favors M3)');ax.grid(axis='x',alpha=.2)
        vals=[x[field] for x in data if x[field] is not None]
        ax.set_xlim(min(min(vals)*.55,.7),max(max(vals)*2,1.4))
    axes[0].set_yticks(range(len(data)),labels);axes[0].invert_yaxis()
    fig.suptitle('Multiple-analogy selection: fixed-workload results',fontweight='bold',fontsize=15)
    fig.supxlabel('Five generated implementations per group; n = timed D3 / S1 / M3 (correct only).\nRatios are descriptive group medians, not confidence intervals. See per-task plots for individual results.',fontsize=9)
    for ext in ['png','svg']:fig.savefig(out/f'multicandidate_comparison.{ext}',dpi=240)
    plt.close(fig)
    print(out)

if __name__=='__main__':main()
