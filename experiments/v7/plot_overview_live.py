"""Separate material availability, initial ceiling and fixed-choice outcomes."""
import statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import workflow as w

def build():
    tasks=['T9','T10'];data=[]
    for t in tasks:
        root=w.HERE/'runs'/t;s=w.read(root/'summary.json');b=w.read(root/'B_choices.json')
        data.append(dict(task=t,summary_sha256=w.digest(root/'summary.json'),accepted_materials=len(s['accepted_material_blocks']),initial_near=s['initial_near_blocks'],added={a:s['accepted_subset_descriptive'][a] for a in ['A0','A1','A2']},B={a:dict(near=sum(x.get('near_fastest') is True for x in b if x['stage']==a),valid=sum(x['status']=='pass' for x in b if x['stage']==a)) for a in ['B0','B1']}))
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for ax,key,title,color in [(axes[0,0],'accepted_materials','Source bundles provisionally accepted / 10','#009E73'),(axes[0,1],'initial_near','Initial near-optimal coverage / 10','#777777')]:
        ax.bar(tasks,[x[key] for x in data],color=color,width=.5);ax.set_ylim(0,11);ax.set_title(title)
        for i,x in enumerate(data):ax.text(i,x[key]+.2,str(x[key])+'/10',ha='center')
    ax=axes[1,0]
    for i,x in enumerate(data):
        for j,a in enumerate(['A0','A1','A2']):
            d=x['added'][a];pos=i+(j-1)*.22
            if d['denominator']:
                ax.bar(pos,d['added_near']/d['denominator'],width=.2,color=['#0072B2','#D55E00','#009E73'][j],label=a if i==0 else None);ax.text(pos,d['added_near']/d['denominator']+.03,f"{d['added_near']}/{d['denominator']}",ha='center',fontsize=9)
            else:ax.text(pos,.08,'N/A',ha='center',rotation=90,color='#666666',fontsize=9)
    ax.set_xticks(range(2),tasks);ax.set_ylim(0,1.15);ax.set_ylabel('Proportion');ax.set_title('Any added near-optimal code / eligible material blocks');ax.legend(frameon=False,ncol=3)
    ax=axes[1,1]
    for i,x in enumerate(data):
        for j,a in enumerate(['B0','B1']):
            d=x['B'][a];pos=i+(j-.5)*.24;ax.bar(pos,d['near'],width=.22,color=['#0072B2','#D55E00'][j],label=a if i==0 else None);ax.text(pos,d['near']+.2,f"{d['near']}/{d['valid']}",ha='center',fontsize=9)
    ax.set_xticks(range(2),tasks);ax.set_ylim(0,11);ax.set_title('Fixed-choice near-fastest selection / 10');ax.legend(frameon=False)
    fig.suptitle('v7 exploratory pilot: availability and ceiling matter',fontsize=15,fontweight='bold');fig.supxlabel('All review is provisional; unavailable material is not a failed target model. No end-to-end equal-budget C experiment was run.',fontsize=9)
    out=w.HERE/'figures';out.mkdir(exist_ok=True)
    for ext in ['png','svg']:fig.savefig(out/f'v7_overview.{ext}',dpi=240)
    plt.close(fig);w.save(out/'plot_data.json',dict(rows=data));return out/'v7_overview.png'
