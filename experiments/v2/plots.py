"""Small-n dot plots from recorded v2 measurements; no reruns."""
import json,hashlib
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

def figures(run):
    run=Path(run);data=json.loads((run/'summary.json').read_text(encoding='utf-8'));rows=data['rows'];out=run/'figures';out.mkdir(exist_ok=True);task=data['task'];saved=[]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
    specs=[('runtime','median_ns',1e-6,'Runtime per call (ms)'),('speedup','speedup',1,'Speedup relative to C0'),('memory','peak_mib',1,'Peak process working set (MiB)')]
    distributions=list(dict.fromkeys(r['distribution'] for r in rows));markers=['o','D','s','^'];colors=['#666666','#0072B2','#D55E00']
    for name,field,factor,label in specs:
        fig,axs=plt.subplots(1,2,figsize=(11.4,4.5),layout='constrained',sharey=True);fig.suptitle(task+' / '+label,fontweight='bold',fontsize=15)
        allvalues=[r[field]*factor for r in rows if r[field] is not None and r['correct']];upper=max(allvalues) if allvalues else 1;lower=min(allvalues) if allvalues else .1
        for size,ax in zip([1000,100000],axs):
            ax.set_title(f'size = {size:,}',loc='left')
            for j,arm in enumerate(['C0','C1','C2']):
                for d,dist in enumerate(distributions):
                    selected=sorted([r for r in rows if r['size']==size and r['distribution']==dist and r['condition']==arm and r['correct'] and r[field] is not None],key=lambda r:r['trial']);vals=np.array([r[field]*factor for r in selected])
                    if not len(vals):continue
                    pos=j+(d-(len(distributions)-1)/2)*.17;quant=np.percentile(vals,[25,50,75]);median=quant[1]
                    ax.scatter(pos+np.linspace(-.025,.025,len(vals)),vals,color=colors[j],marker=markers[d],alpha=.55,s=30,zorder=3)
                    ax.errorbar(pos,median,yerr=[[median-quant[0]],[quant[2]-median]],fmt='none',ecolor=colors[j],capsize=3,lw=1.5,zorder=4);ax.plot([pos-.055,pos+.055],[median,median],color=colors[j],lw=2.6,zorder=5)
                    saved.append({'figure':name,'size':size,'condition':arm,'distribution':dist,'trials':[r['trial'] for r in selected],'values':vals.tolist(),'median':float(median),'q1':float(quant[0]),'q3':float(quant[2])})
            ax.set_xticks(range(3),['C0','C1','C2']);ax.set_xlim(-.6,2.6)
            if name=='runtime':ax.set_yscale('log');ax.set_ylim(lower*.65,upper*1.5)
            elif name=='speedup':ax.axhline(1,color='#333333',ls='--',lw=1);ax.set_yscale('log' if upper/max(lower,1e-9)>100 else 'linear');ax.set_ylim((max(.01,lower*.7) if upper/max(lower,1e-9)>100 else 0),max(1.2,upper*1.15))
            else:ax.set_ylim(max(0,lower-1.5),upper+1.5)
        axs[0].set_ylabel(label)
        handles=[Line2D([],[],color='#333333',marker=markers[i],linestyle='none',label=d.replace('_',' ')) for i,d in enumerate(distributions)];handles.append(Line2D([],[],color='#333333',lw=2,label='Median + IQR'))
        fig.legend(handles=handles,loc='outside lower center',ncol=min(5,len(handles)),frameon=False,fontsize=9)
        for suffix in ['png','svg']:fig.savefig(out/(task.lower()+'_'+name+'.'+suffix),dpi=300)
        plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps({'source_sha256':hashlib.sha256((run/'summary.json').read_bytes()).hexdigest(),'interval':'IQR across correct implementations, not confidence interval','rows':saved},indent=2),encoding='utf-8')
