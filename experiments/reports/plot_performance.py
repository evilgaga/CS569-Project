"""Plot saved formal measurements only; no API calls or repeated benchmarks."""
import hashlib,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ARMS=['C0','C1','C2']
COLORS=['#666666','#0072B2','#D55E00']
DISTS=[('wide_random','Wide random','o',-.18),('duplicates','Duplicate-heavy','D',.18)]
PANELS=[(1000,10),(1000,100),(100000,10),(100000,100)]

def build_figures(run):
    run=Path(run);source=run/'summary.json';data=json.loads(source.read_text(encoding='utf-8'))
    rows=[r for r in data['rows'] if r['correct']]
    out=run/'figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':11,'axes.labelsize':11,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    specs=[('runtime','median_ns',1e-6,'Runtime per call (ms; log scale)','Runtime across five correct implementations',True),('speedup','speedup',1,'Speedup relative to C0','Speedup relative to the C0 baseline',False),('memory','peak_mib',1,'Peak process working set (MiB)','Peak memory in independent subprocesses',False)]
    plotted=[]
    for name,field,factor,ylabel,title,logscale in specs:
        fig,axes=plt.subplots(2,2,figsize=(10.4,7.6),sharey=True,layout='constrained')
        fig.suptitle(title,fontsize=15,fontweight='bold')
        for j,((size,k),ax) in enumerate(zip(PANELS,axes.flat)):
            ax.set_title(f'({chr(65+j)}) size = {size:,}, k = {k}',loc='left',pad=11)
            for arm_i,(arm,color) in enumerate(zip(ARMS,COLORS)):
                for dist,label,marker,offset in DISTS:
                    workload=f'n{size}_k{k}_{dist}'
                    selected=sorted([r for r in rows if r['condition']==arm and r['workload']==workload],key=lambda r:r['trial'])
                    values=np.array([r[field]*factor for r in selected if r[field] is not None],dtype=float)
                    if len(values)!=5:raise ValueError(f'Expected 5 measurements: {name} {workload} {arm}')
                    assert np.isfinite(values).all() and (values>0).all()
                    q1,median,q3=np.percentile(values,[25,50,75])
                    x=arm_i+offset
                    ax.scatter(x+np.linspace(-.065,.065,len(values)),values,s=31,marker=marker,color=color,alpha=.55,edgecolors='white',linewidths=.35,zorder=3)
                    ax.errorbar(x,median,yerr=np.array([[median-q1],[q3-median]]),fmt='none',ecolor=color,elinewidth=2,capsize=4,zorder=4)
                    ax.plot([x-.095,x+.095],[median,median],color=color,lw=2.6,zorder=5)
                    plotted.append({'figure':name,'workload':workload,'condition':arm,'trial_values':values.tolist(),'median':float(median),'q1':float(q1),'q3':float(q3)})
            ax.set_xticks(range(3),ARMS);ax.set_xlim(-.5,2.5)
            ax.tick_params(axis='both',length=3)
            if logscale:
                ax.set_yscale('log');ax.set_ylim(.012,10)
                ax.set_yticks([.02,.05,.1,.2,.5,1,2,5,10],['0.02','0.05','0.1','0.2','0.5','1','2','5','10'])
            elif name=='speedup':
                ax.axhline(1,color='#333333',ls='--',lw=1,zorder=1)
                ax.set_ylim(0,2.1)
            else:ax.set_ylim(19,28)
            if j%2==0:ax.set_ylabel(ylabel)
        handles=[Line2D([],[],linestyle='none',marker=m,color='#333333',label=lab,markersize=6) for _,lab,m,_ in DISTS]
        handles.append(Line2D([],[],color='#333333',lw=2,label='Median + IQR across implementations'))
        fig.legend(handles=handles,loc='outside lower center',ncol=3,frameon=False,fontsize=9)
        for suffix in ['png','svg']:fig.savefig(out/f't1_{name}.{suffix}',dpi=300)
        plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps({'source':'summary.json','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'point_unit':'One implementation; runtime is median of five timed repeats, memory is one independent subprocess measurement.','interval':'25th to 75th percentile across five implementations; not a confidence interval.','speedup':'The same workload-specific median C0 baseline is used for all candidates; C0 points can differ from 1.','rows':plotted},indent=2),encoding='utf-8')
    return out

if __name__=='__main__':
    print(build_figures(Path(__file__).resolve().parents[1]/'runs/formal_t1_v1'))
