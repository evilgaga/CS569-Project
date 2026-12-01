import collections,csv,json,statistics
import run as r
from analysis_stats import holm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    material_rows=[];csvpath=r.HERE/'material_human_review.csv';prior={}
    if csvpath.exists():
        with csvpath.open(encoding='utf-8-sig',newline='') as f:prior={(x['task'],x['source_id']):x for x in csv.DictReader(f)}
    for t in ['T9','T10']:
        audit=r.materialdir(t)/'pair_audit/parsed.json'
        if not audit.exists():continue
        for c in r.read(audit)['cards']:
            source=next(x for x in r.read(r.HERE/'sources.json') if x['id']==c['source_id']);row=dict(task=t,source_id=c['source_id'],**{k:v for k,v in c.items() if k!='source_id'},url=source['provenance'],human_reviewed=False)
            for k in ['reviewer','human_source','human_mapping','human_equivalence','human_comment']:row[k]=prior.get((t,c['source_id']),{}).get(k,'')
            material_rows.append(row)
    if material_rows:
        with csvpath.open('w',encoding='utf-8-sig',newline='') as f:writer=csv.DictWriter(f,fieldnames=list(material_rows[0]));writer.writeheader();writer.writerows(material_rows)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained');data=[];lines=['# v8：独立来源、允许保留策略的规划实验','','D=直接多策略规划；A=有独立来源的类比；M=等价直接机制提示。每任务每组5次全新上下文。最终代码由模型在测试/计时前选择，不采用外部oracle挑选最快候选。材料均为独立LLM暂定审核，非人工已确认。','', '|任务|D所选正确|A所选正确|M所选正确|A/D 配对几何speedup|A/M 配对几何speedup|报告|','|---|---:|---:|---:|---:|---:|---|']
    for j,t in enumerate(['T9','T10']):
        gate=r.read(r.materialdir(t)/'gate.json')
        if not gate['eligible']:lines+=['|'+t+'|待运行|待运行|待运行|N/A|N/A|材料未通过|'];continue
        if not (r.HERE/'runs'/t/'summary.json').exists():lines+=['|'+t+'|待运行|待运行|待运行|N/A|N/A|材料通过，实验待完成|'];continue
        root=r.HERE/'runs'/t;s=r.read(root/'summary.json');effects={x['contrast']:x for x in s['effects']}
        vals=[s['counts'][a]['selected_correct'] for a in ['D','A','M']]
        for k,a in enumerate(['D','A','M']):axes[0].bar(j+(k-1)*.22,vals[k],width=.20,color=['#0072B2','#D55E00','#009E73'][k],label=a if j==0 else None);axes[0].text(j+(k-1)*.22,vals[k]+.10,str(vals[k])+'/5',ha='center',fontsize=9)
        for k,contrast in enumerate(['A vs D','M vs D','A vs M']):
            effect=effects[contrast];v=effect['geometric_speedup'];off=j+(k-1)*.22
            if v:axes[1].scatter(off,v,color=['#D55E00','#009E73','#882255'][k],s=65,label=contrast if j==0 else None);axes[1].text(off,v*1.04,f'{v:.2f}',ha='center',fontsize=9)
        def fmt(contrast):
            x=effects[contrast];return (f"{x['geometric_speedup']:.3f} ({len(x['valid_pairs'])}/5对)" if x['geometric_speedup'] else 'N/A')
        lines.append('|'+t+'|'+'|'.join(str(v)+'/5' for v in vals)+'|'+fmt('A vs D')+'|'+fmt('A vs M')+'|['+t+']('+str((root/(t+'_V8_REPORT.md')).as_posix())+')|');data.append(dict(task=t,summary=s))
    axes[0].set_ylim(0,5.8);axes[0].set_ylabel('Correct committed selections / 5');axes[0].legend(ncol=3,frameon=False);axes[0].set_title('Final selected-code correctness');axes[1].set_yscale('log');axes[1].margins(y=.25);axes[1].axhline(1,ls='--',color='gray');axes[1].set_ylabel('Paired geometric speedup (>1 favors numerator)');axes[1].set_title('Correct selected pairs / both sizes');axes[1].legend(fontsize=8,frameon=False)
    for ax in axes:ax.set_xticks([0,1],['T9','T10'])
    fig.suptitle('v8 grounded-source exploratory pilot',fontweight='bold');fig.supxlabel('Same $0.12 solver allowance per arm/block, including amortized material API cost; actual spend differs. N=5, provisional review.',fontsize=8)
    out=r.HERE/'figures';out.mkdir(exist_ok=True)
    for ext in ['png','svg']:fig.savefig(out/('overview.'+ext),dpi=230)
    plt.close(fig);r.save(out/'plot_data.json',data)
    lines+=['','![总图]('+str((out/'overview.png').as_posix())+')','','运行时间按公开输入族/规模分开报告；本表是同block正确所选对、两个规模等权几何汇总，不是跨族绝对时间平均。缺失对见每任务报告。A对M隔离类比表述/映射的额外作用；A对D同时包含获得机制提示的作用。不能把来源质量提高等同于代码性能提高。','', '采用同一美元上限并核算材料准备费用，不是实际花费精确相等；未消耗额度不补花，不按结果延长预算。所有评分暂定，目录外标签与关系/动作歧义待人工复核。','', '[来源卡]('+str((r.HERE/'sources.json').as_posix())+') · [冻结协议]('+str((r.HERE/'PROTOCOL.md').as_posix())+') · [复现说明]('+str((r.HERE/'README.md').as_posix())+')','']
    for t in ['T9','T10']:
        extra=r.HERE/f'interpretation_{t}.json'
        if extra.exists():lines+=['## '+t+'分析','']+list(r.read(extra).values())+['']
    if (r.HERE/'budget.json').exists():lines+=['预算为既有价格配置估算、非账单：','```json',json.dumps(r.read(r.HERE/'budget.json'),indent=2),'```']
    comparisons=[dict(task=x['task'],contrast=e['contrast'],exact_p=e['paired_log_speedup']['exact_p'],valid_pairs=len(e['valid_pairs'])) for x in data for e in x['summary']['effects'] if e['paired_log_speedup']]
    if comparisons:
        for e,p in zip(comparisons,holm([e['exact_p'] for e in comparisons])):e['holm_p']=p
        r.save(r.HERE/'paired_multiple_comparisons.json',dict(exploratory=True,comparisons=comparisons));lines+=['','配对比较多重校正（仅探索性；每任务最多5对，不把bootstrap区间或未校正p当确认性证据）：','```json',json.dumps(comparisons,indent=2),'```']
    dest=r.ROOT/'V8_GROUNDED_SOURCE_RESULTS.md';dest.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(dest,flush=True)
if __name__=='__main__':main()
