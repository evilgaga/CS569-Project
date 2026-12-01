"""Plots of saved v4 results, with variable code counts and no imputation."""
import json,hashlib
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

def build(run):
    run=Path(run);s=json.loads((run/'summary.json').read_text(encoding='utf-8'));task=s['task'];rows=s['rows'];out=run/'figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
    if task=='T1':panels=[(1000,10),(1000,100),(100000,10),(100000,100)]
    else:panels=[(size,None) for size in sorted(set(r['size'] for r in rows))]
    specs=[('runtime','median_ns',1e-6,'Runtime per call (ms)'),('speedup','speedup',1,'Speedup relative to fresh D3'),('memory','peak_mib',1,'Peak process working set (MiB)')];plotrows=[]
    for metric,field,factor,label in specs:
        layout=(2,2) if task=='T1' else (1,2);fig,axes=plt.subplots(*layout,figsize=(10.7,7.7) if task=='T1' else (11.2,4.6),layout='constrained',sharey=True);axes=np.asarray(axes).reshape(-1);fig.suptitle(task+' v6 / '+label,fontsize=15,fontweight='bold');allvals=[r[field]*factor for r in rows if r['correct'] and r[field] is not None];low=min(allvals) if allvals else .1;high=max(allvals) if allvals else 1
        for (size,k),ax in zip(panels,axes):
            size_label=f'grid = {size} x {size}' if task=='T8' else f'length = {size:,} each' if task=='T9' else f'size = {size:,}'
            ax.set_title(f'({chr(65+list(panels).index((size,k)))}) '+size_label+(f', k = {k}' if k is not None else ''),loc='left')
            dists=list(dict.fromkeys(r['distribution'] for r in rows if r['size']==size));markers=['o','D','s','^']
            for a,arm in enumerate(['D3','S1','M3']):
                for j,dist in enumerate(dists):
                    selected=[r for r in rows if r['condition']==arm and r['size']==size and r['distribution']==dist and (k is None or r['workload'].startswith(f'n{size}_k{k}_')) and r['correct'] and r[field] is not None];selected.sort(key=lambda x:x['trial']);values=np.array([r[field]*factor for r in selected])
                    if not len(values):continue
                    x=a+(j-(len(dists)-1)/2)*.18;q1,med,q3=np.percentile(values,[25,50,75]);color=['#666666','#0072B2','#D55E00'][a];ax.scatter(x+np.linspace(-.045,.045,len(values)),values,marker=markers[j],color=color,alpha=.55,s=30,zorder=3);ax.errorbar(x,med,yerr=[[med-q1],[q3-med]],fmt='none',ecolor=color,capsize=3,lw=1.8,zorder=4);ax.plot([x-.08,x+.08],[med,med],color=color,lw=2.5,zorder=5)
                    plotrows.append({'metric':metric,'workload':selected[0]['workload'],'condition':arm,'trial_ids':[r['trial'] for r in selected],'values':values.tolist(),'median':float(med),'q1':float(q1),'q3':float(q3)})
            labels=[]
            for arm in ['D3','S1','M3']:
                ns=[sum(r['condition']==arm and r['size']==size and r['distribution']==dist and r['correct'] and r[field] is not None for r in rows) for dist in dists]
                labels.append(arm+'\nn='+('/'.join(map(str,ns))))
            ax.set_xticks(range(3),labels);ax.set_xlim(-.5,2.5)
            if metric=='runtime':ax.set_yscale('log');ax.set_ylim(low*.65,high*1.5)
            elif metric=='speedup':
                ax.axhline(1,color='#333333',ls='--',lw=1)
                if high/max(low,1e-12)>100:ax.set_yscale('log');ax.set_ylim(low*.7,max(1.2,high*1.3))
                else:ax.set_ylim(0,max(1.2,high*1.2))
            else:ax.set_ylim(max(0,low-1.2),high+1.2)
        for i,ax in enumerate(axes):
            if i%2==0:ax.set_ylabel(label)
        dists=list(dict.fromkeys(r['distribution'] for r in rows));handles=[Line2D([],[],color='#333333',marker=['o','D','s','^'][i],linestyle='none',label=str(i+1)+': '+d.replace('_',' ')) for i,d in enumerate(dists)];handles.append(Line2D([],[],color='#333333',lw=2,label='Median + IQR; n follows numbered workloads (correct only)'));fig.legend(handles=handles,loc='outside lower center',ncol=3,frameon=False,fontsize=9)
        for ext in ['png','svg']:fig.savefig(out/f'{task.lower()}_{metric}.{ext}',dpi=300)
        plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps({'summary_sha256':hashlib.sha256((run/'summary.json').read_bytes()).hexdigest(),'interval':'IQR across correct generated implementations, not CI; unmappable/failed values are not imputed','rows':plotrows},indent=2),encoding='utf-8')
