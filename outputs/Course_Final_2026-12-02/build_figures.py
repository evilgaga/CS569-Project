"""Submission figures from immutable recorded results; no model calls or retiming."""
from pathlib import Path
import hashlib,json,math,csv,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];EXP=ROOT/'experiments'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
inputs=[];historical=[]
for i in range(1,11):
    folder=f'formal_t{i}_v4_llmc1' if i<=3 else ('formal_t9_v5_1_llmc1' if i==9 else f'formal_t{i}_v5_llmc1')
    p=EXP/'runs'/folder/'summary.json';inputs.append(p);q=read(p)
    historical.append(dict(task='T'+str(i),version=folder,**{a:q['counts'][a]['correct_code'] for a in ['C0','C1','C2']}))
with (HERE/'historical_correctness.csv').open('w',encoding='utf-8',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(historical[0]));wr.writeheader();wr.writerows(historical)
fig,axes=plt.subplots(1,2,figsize=(9.2,3.5),layout='constrained');effects=[]
for ax,t in zip(axes,['T9','T10']):
    p=EXP/'v8/runs'/t/'summary.json';inputs.append(p);q=read(p)
    for y,e,color in zip([2,1,0],q['effects'],['#D55E00','#009E73','#882255']):
        v=e['geometric_speedup'];lo,hi=[math.exp(z) for z in e['paired_log_speedup']['bootstrap_95']]
        ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o',color=color,capsize=4,ms=6)
        effects.append(dict(task=t,contrast=e['contrast'],speedup=v,bootstrap_low=lo,bootstrap_high=hi,exact_p=e['paired_log_speedup']['exact_p']))
    ax.set_yticks([2,1,0],['A / D','M / D','A / M']);ax.set_ylim(-.5,2.5);ax.axvline(1,color='#555555',ls='--',lw=1);ax.set_xlabel('Paired geometric speedup');ax.set_title(t+' (5 paired runs)');ax.grid(axis='x',alpha=.15)
for ext in ['pdf','png','svg']:fig.savefig(HERE/'figures'/('paired_effects.'+ext),dpi=300)
plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(9.2,3.7),layout='constrained');runtime=[]
colors={'D':'#0072B2','A':'#D55E00','M':'#009E73'}
for ax,t,profiles,size in zip(axes,['T9','T10'],[['dense','disjoint'],['random','increasing','descending']],[300,3000]):
    p=EXP/'v8/runs'/t/'candidate_results.json';inputs.append(p);rows=read(p)
    for j,prof in enumerate(profiles):
        for k,a in enumerate(['D','A','M']):
            values=[v['time_ns']/1e6 for x in rows if x['selected'] and x['correct'] and x['arm']==a and x['profile']==prof for v in x['performance'] if v['size']==size];x=j+(k-1)*.21
            ax.scatter([x+(z-(len(values)-1)/2)*.035 for z in range(len(values))],values,color=colors[a],s=25,label=a if j==0 else None);ax.plot([x-.07,x+.07],[statistics.median(values)]*2,color=colors[a],lw=2)
            runtime.append(dict(task=t,profile=prof,size=size,arm=a,values_ms=values))
    ax.set_xticks(range(len(profiles)),profiles);ax.set_yscale('log');ax.set_ylabel('Selected runtime (ms)');ax.set_title(t+f' (input length {size})');ax.legend(ncol=3,frameon=False,fontsize=9);ax.grid(axis='y',alpha=.15)
for ext in ['pdf','png','svg']:fig.savefig(HERE/'figures'/('selected_runtime.'+ext),dpi=300)
plt.close(fig)
(HERE/'figure_data.json').write_text(json.dumps(dict(effects=effects,runtime=runtime),indent=2)+'\n',encoding='utf-8')
for p in [EXP/'v8/final_audit.json',EXP/'v8/paired_multiple_comparisons.json',EXP/'v8/resume_check.json']:inputs.append(p)
(HERE/'evidence_manifest.json').write_text(json.dumps(dict(no_new_model_calls=True,no_retiming=True,inputs={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}),indent=2)+'\n',encoding='utf-8')
print('Figures and evidence manifest generated from recorded results.')
