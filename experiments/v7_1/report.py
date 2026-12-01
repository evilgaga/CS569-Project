"""Revised-audit comparison and supplemental empirical reports; old outputs untouched."""
import argparse,ast,collections,csv,json,statistics
import run as r
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
w=r.w

def plots(t):
    # Reuse the original plotting logic, changing version captions only.
    source=ast.parse((r.OLD/'report_live.py').read_text(encoding='utf-8'));fn=next(x for x in source.body if isinstance(x,ast.FunctionDef) and x.name=='plots')
    class Caption(ast.NodeTransformer):
        def visit_Constant(self,node):
            if isinstance(node.value,str):node.value=node.value.replace(' v7 ',' v7.1 ')
            return node
    fn=Caption().visit(fn);module=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));ns=dict(r.old_report.__dict__);exec(compile(module,'reused_v7_plot_logic_version_caption_only','exec'),ns);ns['plots'](t)

def csv_materials():
    dest=r.HERE/'material_review.csv';previous={}
    if dest.exists():
        with dest.open(encoding='utf-8-sig',newline='') as f:previous={(x['task'],x['material'],x['candidate_id']):x for x in csv.DictReader(f)}
    rows=[]
    for item in r.materials():
        q=r.read(r.HERE/'reviews'/item['task']/item['name']/'review.json');old=r.read(item['old_review'])
        for c in q['candidates']:
            x=dict(task=item['task'],material=item['name'],candidate_id=c['id'],old_status=old['status'],bundle_eligible=q['eligible'],**{k:v for k,v in c.items() if k!='id'},material_file=str(item['path']),new_review_file=str(r.HERE/'reviews'/item['task']/item['name']/'review.json'),human_reviewed=False)
            prior=previous.get((x['task'],x['material'],x['candidate_id']),{})
            for k in ['reviewer','human_mapping','human_source','human_equivalence','human_comment','review_date']:x[k]=prior.get(k,'')
            rows.append(x)
    with dest.open('w',encoding='utf-8-sig',newline='') as f:writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return rows

def task(t):
    root=r.HERE/'runs'/t;s=r.read(root/'summary.json');old=r.read(r.OLD/'runs'/t/'summary.json');rows=r.read(root/'candidate_results.json');plots(t);human=r.human_export.export(t)
    # Include origin/strength fields in the flat analysis table too.
    with (root/'candidate_results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        flat=[{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in x.items()} for x in rows];writer=csv.DictWriter(f,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
    new=[x for x in rows if x['generation_origin']=='supplement_v7_1'];known=[x for x in rows if x['generation_origin']=='reused_v7'];qc=[r.read(r.HERE/'reviews'/t/f'block_{b:03}'/'review.json') for b in range(1,11)];tiers=collections.Counter(c['class'] for q in qc for c in q['candidates'])
    lines=[f'# {t} v7.1：修正审核后的缺失分支补充','','## 任务','',w.tasks.TASKS[t]['title']+f"，MBPP/{w.tasks.TASKS[t]['mbpp_id']}，接口 `{w.tasks.TASKS[t]['interface']}`。",'',w.tasks.TASKS[t]['contract'],'','## 审核修正与数据来源','',f"同一10包A材料，旧审核接受{len(old['accepted_material_blocks'])}/10，新审核接受{sum(q['eligible'] for q in qc)}/10；候选分维分类：{dict(tiers)}。这反映审核政策改变，不是重新生成了更好的材料。弱而正确、信息等价的类比允许进入实验；无证据把来源叙述薄弱当作映射错误。全部标签仍为独立上下文LLM暂定，human_reviewed=false。",'',f"复用旧代码{len(known)}份，补充新代码{len(new)}份；原初始、A0、已存在A1/A2和B选择未重新调用。所有正确旧/新代码与固定参照在v7.1目录统一新测量，原v7测试和计时仍保留。新生成较晚，因此是补全性探索，不是独立同期确认实验。",'','审核输入完整包含任务合同、公开示例与每个block的公开输入族/规模；旧审核中T10第8包的100/3000是公开信息，不是泄漏。映射正确性、来源充分性、信息等价性分别给证据；名称替换可标weak，不再借distinct_mechanisms混淆三算法差异和来源丰富度。三候选数量、顺序、原始内容不改，B实际采用的v2表述和固定实现不改。','','## 正确性和完整分母','','|阶段|旧版通过/解析候选|补充版通过/解析候选|有效响应/10|新增模型调用|','|---|---:|---:|---:|---:|']
    lines[8:8]=['','每任务10个配对block：冻结初始最多3策略后，A0继续直接规划、A1提供结构化类比、A2提供同一canonical机制的等价直接提示；追加各最多3个不同基础策略，允许合法零候选耗尽，无代码修复。统一OpenAI gpt-6.1-sol、temperature=1、reasoning=low、max_completion_tokens=4096；实际返回模型版本与调用时间见原始响应/attempt记录。保持原输入族、规模、15秒/1024MiB进程限制，测试反馈不交给生成模型。B为同一组固定实现的选择实验，包含来源成本的端到端等美元预算C尚未运行。','']
    for a in ['initial','A0','A1','A2']:
        c=s['counts'][a];o=old['counts'][a];new_calls=sum(x['stage']==a and x['generation_origin']=='supplement_v7_1' for x in rows);new_contexts=sum(not (r.OLD/'runs'/t/f'block_{b:03}'/a/'commit.json').exists() and (w.rdir(t,b)/a/'commit.json').exists() for b in range(1,11));lines.append(f"|{a}|{o['correct']}/{o['submitted']}|{c['correct']}/{c['submitted']}|{s['contexts'][a]['committed']}|{new_contexts}|")
    bad=[x for x in rows if not x['correct']]
    if bad:
        lines += ['','|block|阶段|候选|生成来源|开发状态|held-out状态|','|---|---|---:|---|---|---|']
        for x in bad:lines.append(f"|{x['block']}|{x['stage']}|{x['candidate']}|{x['generation_origin']}|{x['dev_status']}|{x['heldout_status']}|")
        lines+=['','timeout表示资源内未完成验证，不等于已经发现错误返回值。失败不进入性能汇总，计划block仍保留。']
    lines+=['','## 策略、覆盖与机制遵循','','|阶段|策略族计数（可多标签）|新增族且近优/10|pending/10|任意追加近优/10|','|---|---|---:|---:|---:|']
    for a in ['initial','A0','A1','A2']:
        cc=collections.Counter(f for x in rows if x['stage']==a for f in x['families']);c=s['counts'][a];lines.append(f"|{a}|{dict(cc)}|{c['blocks_success'] if a!='initial' else 'N/A'}|{c['blocks_pending']}|{c['added_near_blocks'] if a!='initial' else 'N/A'}|")
    lines+=['',f"初始近优覆盖：旧测量{old['initial_near_blocks']}/10，新测量{s['initial_near_blocks']}/10。初始代码没有重新生成；若边界标签变化，来源是同代码重测/参照归一化，而非类比改进。近优要求同一实现两规模均不超过同期固定参照最佳时间1.10倍。目录外不是新算法证明，仍待人工归类。",'','|阶段|正确且遵循true|false|pending|来源关系true|来源动作true|','|---|---:|---:|---:|---:|---:|']
    for a in ['A1','A2']:
        xx=[x for x in rows if x['stage']==a];lines.append(f"|{a}|{sum(x['reliability_correct_code'] is True for x in xx)}|{sum(x['reliability_correct_code'] is False for x in xx)}|{sum(x['reliability_correct_code'] is None for x in xx)}|{sum((x['mechanism'] or {}).get('relations_preserved') is True for x in xx)}|{sum((x['mechanism'] or {}).get('actions_preserved') is True for x in xx)}|")
    lines+=['','分母为各阶段实际提交的候选代码；完整计划分母另外保留为10个block。true要求正确且实现核心机制，false也包括正确性未过/超时，因此不是纯机制评分错误数；原始mechanism.primary和correct字段可分别筛选。关系/动作列为独立暂定机制标签，不意味着该代码通过正确性。A2是直接机制提示的遵循情况，不称类比reliability。','','旧代码标签按相同stage/candidate和源码原文转移，未重新付费抽取旧评分；新代码独立盲化归类，再单独检查源码与源机制。材料weak不自动意味着实现不遵循；通用输入约束相同也不自动算核心机制出现。保留关系而替换具体动作的歧义继续pending。','','## 图表','']
    for metric in ['outcomes','runtime','memory']:lines += [f'![{metric}]({(root/"figures"/(t.lower()+"_"+metric+".png")).as_posix()})','']
    lines+=['点代表候选实现，不是独立模型试次。运行时间按输入族/规模分开，每输入预热一次、计时五次取中位数，再取五输入中位数；组IQR不是置信区间。性能图包含全部正确候选，不是外部挑最快后宣称部署速度。Windows峰值working set包括解释器、输入、预期与结果；不能直接当纯辅助空间。所有条件同一CPU/Python、相同输入、固定混排，新测量独立保存。','','## 结果分析','',f"共同可用材料子集现为{len(s['accepted_material_blocks'])}/10。A0、A1、A2任意追加近优覆盖分别为"+' / '.join(str(s['counts'][a]['added_near_blocks'])+'/10' for a in ['A0','A1','A2'])+'。该指标衡量候选池覆盖，不表示模型实际选择部署了最快候选。','', '本轮A来源全部或主要是弱类比，不能由此推断丰富、独立来源的强结构化类比效果。初始方法与来源通常重叠，要求追加不同策略会限制保留原核心动作的空间；不能把允许显式改变后的低动作遵循一概称为模型忽视指令。不同策略未必更快；单调/不相交早退需与新算法主体的效率分开解释。', '', 'B选择复用，未重跑。其评价仍针对原固定手写实现/原冻结参照，不混同为本轮生成代码速度。B0/B1相同选择对数：'+str(s['B_same_choice_pairs'])+'/10。', '', '```json',json.dumps(dict(A_effects=s['A_effects'],B_paired_logloss_effect=s.get('B_paired_logloss_effect')),ensure_ascii=False,indent=2),'```','','仍为每任务10个原block，不把复用、晚补、候选或计时重复当新独立样本。审核规则后改、晚补生成时间不同、同模型产生和审核、弱来源占比高、目录外标签待判，均限制因果推断。C端到端等美元预算实验未运行。']
    extra=r.HERE/f'interpretation_{t}.json'
    if extra.exists():
        lines+=['','### 结合代码的具体解读','']
        for v in r.read(extra).values():lines += [v,'']
    lines+=['','## 文件与复现','',f'[候选CSV]({(root/"candidate_results.csv").as_posix()}) · [完整JSON]({(root/"candidate_results.json").as_posix()}) · [人工代码复核]({human.as_posix()}) · [原v7报告]({(r.OLD/"runs"/t/(t+"_V7_REPORT.md")).as_posix()})', '',f'[新审核规则]({(r.HERE/"PROTOCOL.md").as_posix()}) · [逐候选材料复核CSV]({(r.HERE/"material_review.csv").as_posix()})','', '```powershell',f'python experiments/v7_1/run.py generate --task {t}',f'python experiments/v7_1/run.py evaluate --task {t}',f'python experiments/v7_1/score.py --task {t}',f'python experiments/v7_1/report.py --task {t}','```']
    dest=root/(t+'_V7_1_REPORT.md');dest.write_text('\n'.join(lines)+'\n',encoding='utf-8');r.save(root/'completion.json',dict(status='complete_local_pending_human',task=t,report=str(dest),new_candidates=len(new),reused_candidates=len(known),human_reviewed=False));print(dest)

def all_reports():
    rows=csv_materials();fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained');plotdata=[]
    for i,t in enumerate(['T9','T10']):
        old=r.read(r.OLD/'runs'/t/'summary.json');s=r.read(r.HERE/'runs'/t/'summary.json');axes[0].bar([i-.18,i+.18],[len(old['accepted_material_blocks']),len(s['accepted_material_blocks'])],width=.33,color=['#999999','#009E73']);axes[0].text(i-.18,len(old['accepted_material_blocks'])+.2,str(len(old['accepted_material_blocks']))+'/10',ha='center');axes[0].text(i+.18,len(s['accepted_material_blocks'])+.2,str(len(s['accepted_material_blocks']))+'/10',ha='center')
        for j,a in enumerate(['A0','A1','A2']):
            v=s['counts'][a]['added_near_blocks'];axes[1].bar(i+(j-1)*.22,v,width=.2,color=['#0072B2','#D55E00','#009E73'][j],label=a if i==0 else None);axes[1].text(i+(j-1)*.22,v+.2,str(v)+'/10',ha='center',fontsize=9)
        plotdata.append(dict(task=t,old_accepted=len(old['accepted_material_blocks']),new_accepted=len(s['accepted_material_blocks']),new_summary_sha256=r.digest(r.HERE/'runs'/t/'summary.json'),added_near={a:s['counts'][a]['added_near_blocks'] for a in ['A0','A1','A2']}))
    for ax in axes:ax.set_xticks([0,1],['T9','T10']);ax.set_ylim(0,11);ax.set_ylabel('Blocks / 10')
    axes[0].set_title('Same material: old / revised provisional admission');axes[1].set_title('Any added near-optimal code');axes[1].legend(ncol=3,frameon=False);fig.suptitle('v7.1: revised review policy + missing-branch supplements',fontweight='bold');fig.supxlabel('Weak valid analogies admitted. Changed admission is not improved source generation. Old outputs retained; affected code remeasured.',fontsize=9)
    out=r.HERE/'figures';out.mkdir(exist_ok=True)
    for ext in ['png','svg']:fig.savefig(out/f'v7_1_overview.{ext}',dpi=240)
    plt.close(fig);r.save(out/'plot_data.json',dict(rows=plotdata))
    budget=r.read(r.HERE/'actual_budget.json') if (r.HERE/'actual_budget.json').exists() else {};lines=['# v7.1 统一复审与补充实验','','旧v7材料、模型输出、计时和报告全部保留；同一材料按分离标准复审，弱而正确的类比允许进入。属于事后修订和晚补探索，不是独立确认实验。','',f'![总览]({(out/"v7_1_overview.png").as_posix()})','','|任务|材料放行旧→新|初始通过/候选|A0通过/候选|A1通过/候选|A2通过/候选|报告|','|---|---|---|---|---|---|---|']
    for t in ['T9','T10']:
        s=r.read(r.HERE/'runs'/t/'summary.json');old=r.read(r.OLD/'runs'/t/'summary.json');cells=[f"{s['counts'][a]['correct']}/{s['counts'][a]['submitted']}" for a in ['initial','A0','A1','A2']];lines.append('|'+t+'|'+str(len(old['accepted_material_blocks']))+'→'+str(len(s['accepted_material_blocks']))+'/10|'+'|'.join(cells)+f'|[{t}]({(r.HERE/"runs"/t/(t+"_V7_1_REPORT.md")).as_posix()})|')
    tier=collections.Counter(x['class'] for x in rows);lines+=['','材料候选分级（包含A20包和B原稿/修订稿4包）：'+str(dict(tier))+'。没有重新生成材料；若全部A为weak，不能检验强类比效果。映射、来源充分性、信息等价性和公开信息安全分别记录，全部等待人工复核。','','[逐候选材料审核CSV]('+str((r.HERE/'material_review.csv').as_posix())+') · [旧新审核对照]('+str((r.HERE/'review_comparison.json').as_posix())+')', '', 'B选择没有补跑，初始/A0和已存在A1/A2没有重新生成。统一重测减少计时批次差异，但不能消除晚补生成与旧响应间的时间/模型后台漂移风险。C未运行，不能声称本轮已经证明端到端等预算优越性。', '', '预算（按既有配置估算、非账单）：'+json.dumps(budget,ensure_ascii=False,indent=2)]
    secondary=[]
    lines+=['','## 补全后的主要观察','']
    for t in ['T9','T10']:
        s=r.read(r.HERE/'runs'/t/'summary.json');blocks=r.read(r.HERE/'runs'/t/'A_blocks.json');near={a:s['counts'][a]['added_near_blocks'] for a in ['A0','A1','A2']}
        lines += [t+'：任意追加双规模近优代码覆盖（A0/A1/A2）为'+'/'.join(str(near[a])+'/10' for a in ['A0','A1','A2'])+'；初始已近优'+str(s['initial_near_blocks'])+'/10。新基础族且近优的pending数为'+'/'.join(str(s['counts'][a]['blocks_pending']) for a in ['A0','A1','A2'])+'，不将其视为发现成功。','']
        for a in ['A0','A2']:
            left=[int(x['added_near_optimal']) for x in blocks if x['stage']=='A1'];right=[int(x['added_near_optimal']) for x in blocks if x['stage']==a]
            secondary.append(dict(task=t,contrast='A1-'+a,metric='secondary_any_added_near_optimal',**r.old_results.paired_summary(left,right,binary=True)))
    ordered=sorted(range(len(secondary)),key=lambda i:secondary[i]['exact_p']);running=0
    for rank,i in enumerate(ordered):running=max(running,min(1,secondary[i]['exact_p']*(len(ordered)-rank)));secondary[i]['holm_p']=running
    r.save(r.HERE/'secondary_paired_effects.json',dict(exploratory_post_observation=True,paired_block_n=10,contrasts=secondary))
    lines+=['以上是候选池覆盖，不能当作部署选择器速度；应以A1对A2判断类比表述的额外作用，A1对A0同时改变了是否获得机制提示。全部A材料暂定为弱类比，不能据此否定或证明强类比的帮助。次要近优覆盖配对检验见下列记录；这些是晚补后的探索性描述，主发现仍受目录外pending限制。','','```json',json.dumps(secondary,ensure_ascii=False,indent=2),'```']
    dest=r.ROOT/'V7_1_REVIEW_SUPPLEMENT_RESULTS.md';dest.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(dest)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',choices=['T9','T10']);p.add_argument('--all',action='store_true');a=p.parse_args();r.configure();r.verify();csv_materials();all_reports() if a.all else task(a.task)
