"""Charts and task reports for real exploratory v7 outputs, not preparation mocks."""
import argparse,collections,csv,json,math,statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import workflow as w

COLORS={'initial':'#777777','A0':'#0072B2','A1':'#D55E00','A2':'#009E73','B0':'#0072B2','B1':'#D55E00'}
def plots(t):
    root=w.HERE/'runs'/t;out=root/'figures';out.mkdir(exist_ok=True);s=w.read(root/'summary.json');rr=w.read(root/'candidate_results.json');bb=w.read(root/'A_blocks.json');bc=w.read(root/'B_choices.json');data=[]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path','axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    for i,a in enumerate(['A0','A1','A2']):
        rows=[x for x in bb if x['stage']==a];v=sum(x['discovery'] is True for x in rows);p=sum(x['discovery'] is None for x in rows);n=sum(x['added_near_optimal'] for x in rows)
        axes[0].bar(i-.17,v,.32,color=COLORS[a]);axes[0].bar(i-.17,p,.32,bottom=v,color=COLORS[a],alpha=.25,hatch='//');axes[0].bar(i+.17,n,.32,color=COLORS[a],alpha=.45);axes[0].text(i, max(v+p,n)+.25,f'{v} / {n}'+(f' (+{p}?)' if p else ''),ha='center',fontsize=9)
        data.append(dict(metric='A_coverage',stage=a,discovery=v,pending=p,added_near=n,denominator=10))
    labels=[name+'\nvalid responses '+str(s.get('contexts',{}).get(a,{}).get('committed',0))+'/10' for a,name in [('A0','A0 direct'),('A1','A1 analogy'),('A2','A2 direct hints')]]
    axes[0].set_xticks(range(3),labels);axes[0].set_ylim(0,11);axes[0].set_ylabel('Blocks / 10');axes[0].set_title('New-family discovery / any added near-optimal code');axes[0].axhline(s['initial_near_blocks'],ls='--',color='#555555',label='Initial near-optimal coverage');axes[0].legend(fontsize=8)
    for i,a in enumerate(['B0','B1']):
        vals=[x['combined_loss'] for x in bc if x['stage']==a and x['status']=='pass'];axes[1].scatter(i+np.linspace(-.08,.08,len(vals)),vals,color=COLORS[a],s=28,alpha=.7)
        if vals:axes[1].plot([i-.15,i+.15],[statistics.median(vals)]*2,color=COLORS[a],lw=3)
        data.append(dict(metric='B_loss',stage=a,values=vals))
    axes[1].set_xticks([0,1],['B0 direct','B1 analogy']);axes[1].set_ylabel('Selected / fastest fixed-reference time\nGeometric mean over two sizes');axes[1].axhline(1,ls='--',color='#555555');axes[1].set_title('Fixed-implementation selection loss')
    vals=[x['combined_loss'] for x in bc if x.get('combined_loss')]
    if vals and max(vals)>5:axes[1].set_yscale('log')
    fig.suptitle(t+' v7 exploratory pilot / paired blocks',fontweight='bold');fig.supxlabel('Left bars: confirmed lower bound + hatched pending / any added near-optimal code. Material-unavailable blocks are not model failures.',fontsize=8)
    for ext in ['png','svg']:fig.savefig(out/f'{t.lower()}_outcomes.{ext}',dpi=240)
    plt.close(fig)
    profiles=list(w.PROFILES[t]);sizes=[30,300] if t=='T9' else [100,3000]
    for metric,field,label,scale in [('runtime','time_ns','Runtime per call (ms)',1e-6),('memory','peak_mib','Peak process working set (MiB)',1)]:
        fig,axes=plt.subplots(len(profiles),2,figsize=(11,3*len(profiles)),layout='constrained',squeeze=False)
        for j,profile in enumerate(profiles):
            for k,size in enumerate(sizes):
                ax=axes[j,k]
                for i,a in enumerate(['initial','A0','A1','A2']):
                    vals=[p[field]*scale for x in rr if x['profile']==profile and x['stage']==a and x['correct'] for p in x['performance'] if p['size']==size and p[field] is not None]
                    if vals:
                        q1,med,q3=np.percentile(vals,[25,50,75]);ax.scatter(i+np.linspace(-.12,.12,len(vals)),vals,color=COLORS[a],alpha=.45,s=16);ax.errorbar(i,med,yerr=[[med-q1],[q3-med]],fmt='_',color=COLORS[a],capsize=4,lw=2)
                    ax.text(i,.01,f'n={len(vals)}',transform=ax.get_xaxis_transform(),ha='center',fontsize=8)
                    data.append(dict(metric=metric,profile=profile,size=size,stage=a,values=vals))
                ax.set_title(profile+f' / n={size}');ax.set_xticks(range(4),['initial','A0','A1','A2']);ax.set_ylabel(label)
                if metric=='runtime':ax.set_yscale('log')
        fig.suptitle(t+' v7 / '+label+' / all correct candidates',fontweight='bold');fig.supxlabel('Points are candidate implementations, not independent trials. Medians/IQR are descriptive; no best-of-K pipeline claim.',fontsize=9)
        for ext in ['png','svg']:fig.savefig(out/f'{t.lower()}_{metric}.{ext}',dpi=240)
        plt.close(fig)
    w.save(out/'plot_data.json',dict(summary_sha256=w.digest(root/'summary.json'),rows=data))

def report(t):
    import human_export
    root=w.HERE/'runs'/t;s=w.read(root/'summary.json');rr=w.read(root/'candidate_results.json');bb=w.read(root/'A_blocks.json');bc=w.read(root/'B_choices.json');plots(t)
    family={a:collections.Counter(f for x in rr if x['stage']==a for f in x['families']) for a in ['initial','A0','A1','A2']}
    mat=[w.read(w.rdir(t,b)/'material_review.json') if (w.rdir(t,b)/'material_review.json').exists() else None for b in range(1,11)];rejected=sum(x is None or x['status']!='provisional_accepted' for x in mat)
    lines=[f'# {t} v7：类比发现与选择预实验','','## 任务与实验设计','',w.tasks.TASKS[t]['title']+f"，MBPP/{w.tasks.TASKS[t]['mbpp_id']}，接口 `{w.tasks.TASKS[t]['interface']}`。",'',w.tasks.TASKS[t]['contract'],'','10个配对block。每块冻结无类比初始最多3个策略/代码，再分出A0继续思考、A1结构化类比、A2等价直接提示；最多各3个追加候选。B0/B1独立比较同一组固定手写实现的直接/类比表述。模型gpt-6.1-sol，temperature=1，reasoning=low，上限4096；本轮A代码不修复。初始与分支共享信息及追加上限，不代表包含来源成本的全流程等预算。C未运行。','','用户于2026-11-27确认采用独立LLM+schema暂定材料审核，全部human_reviewed=false。'+f'10包来源中{10-rejected}包暂定接受、{rejected}包失败/拒绝；不按效果重抽。语义等价和来源质量尚未经人工确认。B为人工构建的最小框架干预，不是LLM来源，不能代表所有丰富类比。','','## 正确性与策略','', '|阶段|提交候选|正确|正确率|新增族且近优的block/10|任意追加近优block/10|','|---|---:|---:|---:|---:|---:|']
    for a,c in s['counts'].items():
        rate=f"{c['correct']/c['submitted']:.1%}" if c['submitted'] else 'N/A';discovery='N/A' if a=='initial' else f"{c['blocks_success']} (+{c['blocks_pending']} pending)";added='N/A' if a=='initial' else str(c['added_near_blocks']);lines.append(f"|{a}|{c['submitted']}|{c['correct']}|{rate}|{discovery}|{added}|")
    lines+=['','上表候选分母只包含成功解析的提交；不能替代全部计划block分母。','','|阶段|计划block|有效响应|合法零候选耗尽|失败/不可用|','|---|---:|---:|---:|---:|']
    for a,c in s.get('contexts',{}).items():lines.append(f"|{a}|10|{c['committed']}|{c['zero_candidate_exhaustion']}|{len(c['failures'])}|")
    if s.get('contexts',{}).get('A1',{}).get('committed')==0:lines+=['','**A1/A2没有实际有效目标响应：不能作类比对直接提示的目标模型效应比较；材料失败的计划分母描述不是类比效能检验。**']
    lines+=['','仅在暂定材料合格的共同block上作描述（不能删除完整分母、不能视为独立确认样本）：','','|阶段|合格材料block数|新族且近优|pending|任意追加近优|','|---|---:|---:|---:|---:|']
    for a,c in s.get('accepted_subset_descriptive',{}).items():lines.append(f"|{a}|{c['denominator']}|{c['discovery']}|{c['pending']}|{c['added_near']}|")
    lines+=['','全部候选、零候选耗尽、解析失败和材料失败均保留；候选不是独立统计试次。以下代码族由隐藏来源/条件的独立LLM暂定归类，所有评分待人工复核。','','|阶段|实际代码策略族计数（混合可多标签）|','|---|---|']
    for a,c in family.items():lines.append('|'+a+'|'+'; '.join(f'{k}: {v}' for k,v in c.items())+'|')
    bad=[x for x in rr if not x['correct']]
    if bad:
        lines+=['','### 未通过实现明细','','|block|阶段|候选|开发状态|held-out状态|','|---|---|---|---|---|']
        for x in bad:lines.append(f"|{x['block']}|{x['stage']}|{x['candidate']}|{x.get('dev_status')}|{x.get('heldout_status')}|")
        lines+=['','timeout表示资源预算内未完成验证，不等同已经发现错误返回值；这些实现不进入性能汇总。']
    lines+=['','### 机制遵循（暂定）','','|阶段|正确且遵循true|false|pending|关系保留true|动作保留true|','|---|---:|---:|---:|---:|---:|']
    for a in ['A1','A2']:
        rows=[x for x in rr if x['stage']==a];lines.append(f"|{a}|{sum(x['reliability_correct_code'] is True for x in rows)}|{sum(x['reliability_correct_code'] is False for x in rows)}|{sum(x['reliability_correct_code'] is None for x in rows)}|{sum((x['mechanism'] or {}).get('relations_preserved') is True for x in rows)}|{sum((x['mechanism'] or {}).get('actions_preserved') is True for x in rows)}|")
    lines+=['','分母为实际提交候选；材料不可用/零候选另计block失败，不能被候选分母隐藏。A2是直接机制提示的实现遵循，不是类比reliability。仅注释提及不算；代码关系保留但具体动作替换时维持pending。']
    lines+=['',f"初始代码双规模近优覆盖：{s['initial_near_blocks']}/10。主发现指标要求实际基础族初始未出现，且正确、双规模时间均不超过同期固定参照最小值1.10倍；同族实现变快另计，不能称发现新族。",'', '## 图表与分析','']
    for metric in ['outcomes','runtime','memory']:lines += [f'![{metric}]({(root/"figures"/(t.lower()+"_"+metric+".png")).as_posix()})','']
    lines+=['图表保留所有正确候选，而非外部从三份代码择优的运行流水线。每代码每规模5输入、每输入预热1次计时5次取中位数，再汇总5输入；运行时间与内存按公开输入族/规模分开。样本散点不是独立模型重复，IQR不是置信区间。峰值working set含解释器、输入、预期及结果。错误/超时不填0，具体缺失见原始记录。', '', '### 从代码解释结果','',f"初始族分布：{dict(family['initial'])}。A1族分布：{dict(family['A1'])}；A2：{dict(family['A2'])}。如果追加与初始使用同一基础族，运行时间变化只能支持实现或特殊分支差异，不能当作策略发现。当前代码目录中的位并行、稀疏匹配、二分前沿、坐标树都是已知策略，不是算法创新证据。",'', 'A1比A0更好至多支持外部机制材料有帮助；必须同时比较A2，才能讨论类比表述的额外作用。canonical条款相同也不能自动保证整体信息完全等价；暂定材料审核限制因果结论。初始已覆盖高效族时，新增族指标会有天花板；近优代码覆盖又受实现常数和10%阈值影响，二者必须分开解释。', '', '## B：固定实现选择','','|条件|有效选择/10|双规模近最快/10|几何损失中位数|','|---|---:|---:|---:|']
    for a in ['B0','B1']:
        rows=[x for x in bc if x['stage']==a];vv=[x['combined_loss'] for x in rows if x.get('combined_loss') is not None];lines.append(f"|{a}|{len(vv)}|{sum(x.get('near_fastest') is True for x in rows)}|{statistics.median(vv) if vv else 'N/A'}|")
    lines+=['','B损失针对准备阶段冻结的3份手写实现及同一输入集，逐规模所选/最快，两规模几何汇总；不代表模型生成对应策略必有同一速度。<=5%作为实用并列而非显著性。当前固定参照存在持续领先策略，B更像避免慢候选的诊断，不能外推复杂最优策略切换。','','## 配对效应与人工复核','',json.dumps(s['A_effects'],ensure_ascii=False,indent=2),'','N=10为可行性pilot；每个任务分开，主发现以block计。若初始遗漏子集不足5，只作描述；不事后降低K或换任务直到阳性。跨任务四个A对比的Holm校正在两个任务均完成后汇总，不能把这里的未校正p当确认性显著。所有策略族、关系/动作/决策和主机制评分均暂定；歧义维持null/pending。', '',f'[逐候选结果与源码路径]({(root/"candidate_results.json").as_posix()}) · [CSV]({(root/"candidate_results.csv").as_posix()}) · [配对block]({(root/"A_blocks.json").as_posix()}) · [B选择依据]({(root/"B_choices.json").as_posix()})','',f'[冻结协议]({(w.HERE/"PROTOCOL.md").as_posix()}) · [执行修订]({(w.HERE/"execution_amendment.json").as_posix()}) · [复现说明]({(w.HERE/"README.md").as_posix()})']
    if s.get('B_paired_logloss_effect'):
        i=lines.index('## 配对效应与人工复核');lines[i:i]=['',f"B0/B1实际选择相同：{s['B_same_choice_pairs']}/10对。配对log损失差（B1-B0，负值有利于类比）：",'', '```json',json.dumps(s['B_paired_logloss_effect'],ensure_ascii=False,indent=2),'```','','这里的区间仅表示固定参照与输入集下的选择波动；相同选择不证明所有任务都无效。跨任务两项B检验的Holm校正见总表。','']
    human=human_export.export(t);lines+=['',f'[可填写人工复核CSV]({human.as_posix()})。先看每block review/blind目录做策略归类，再看来源字段；CSV保留人工填写列，重导出不覆盖已有人工意见。']
    if (root/'B_revision_record.json').exists():lines+=['',f'[B材料目标调用前质量修订记录]({(root/"B_revision_record.json").as_posix()})：原稿、拒绝记录、修订稿和复审均保留；canonical条款与固定实现不变。']
    interpretation=w.HERE/f'interpretation_{t}.json'
    if interpretation.exists():
        extra=['','### 实测与代码的具体解读','']
        for k,v in w.read(interpretation).items():extra += [v,'']
        i=lines.index('## B：固定实现选择');lines[i:i]=extra
    out=root/(t+'_V7_REPORT.md');out.write_text('\n'.join(lines)+'\n',encoding='utf-8');w.save(root/'completion.json',dict(status='complete_local_pending_human',task=t,report=str(out),counts=s['counts'],human_reviewed=False));print(out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=['T9','T10']);report(p.parse_args().task)
