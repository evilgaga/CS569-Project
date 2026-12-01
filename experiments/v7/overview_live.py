"""Cross-task pilot overview; preserve task-specific outcomes and limitations."""
import json
import workflow as w
import audit_live
from analysis_stats import holm

def main():
    tasks=[];all_effects=[];rows=[]
    for t in ['T9','T10']:
        p=w.HERE/'runs'/t
        if not (p/'completion.json').exists():continue
        s=w.read(p/'summary.json');tasks.append(s);all_effects += [dict(task=t,**x) for x in s['A_effects']];rows+=w.read(p/'candidate_results.json')
    if len(all_effects)==4 and all('exact_p' in x for x in all_effects):
        for e,p in zip(all_effects,holm([x['exact_p'] for x in all_effects])):e['holm_p']=p
    w.save(w.HERE/'combined_effects.json',dict(status='exploratory_pending_human',A_effects=all_effects,correction_family='four task-by-contrast A tests; correction only when all four complete'))
    b_effects=[dict(task=s['task'],**s['B_paired_logloss_effect']) for s in tasks if s.get('B_paired_logloss_effect')]
    if len(b_effects)==2:
        for x,p in zip(b_effects,holm([x['exact_p'] for x in b_effects])):x['holm_p']=p
    w.save(w.HERE/'B_combined_effects.json',dict(status='exploratory_fixed_reference_choice',contrast='B1-B0 paired log loss',effects=b_effects))
    budget=audit_live.budget();lines=['# v7真实探索性预实验：T9 / T10','','旧正式结果保留。本轮材料及代码评分均为独立LLM暂定，human_reviewed=false。A对比继续思考、类比、等价直接提示；B对比固定实现的表述；C未运行。','','|任务|初始正确/提交|A0正确/提交|A1正确/提交|A2正确/提交|初始近优block/10|报告|','|---|---|---|---|---|---:|---|']
    for s in tasks:
        t=s['task'];c=s['counts'];cells=[f"{c[a]['correct']}/{c[a]['submitted']}" if c[a]['submitted'] else '未运行（材料不可用）' for a in ['initial','A0','A1','A2']];lines.append('|'+t+'|'+'|'.join(cells)+f"|{s['initial_near_blocks']}|[{t}]({(w.HERE/'runs'/t/(t+'_V7_REPORT.md')).as_posix()})|")
    lines+=['','## 本轮实际观察','']
    for s in tasks:
        t=s['task'];eligible=len(s['accepted_material_blocks']);same=s.get('B_same_choice_pairs','pending');lines.append(f"- {t}：来源包暂定合格{eligible}/10，初始近优覆盖{s['initial_near_blocks']}/10；B两种表述的选择相同{same}/10对。")
        if eligible:
            sub=s['accepted_subset_descriptive'];lines.append('- 在共同合格材料子集中，A0/A1/A2追加近优覆盖分别为'+ ' / '.join(f"{sub[a]['added_near']}/{eligible}" for a in ['A0','A1','A2'])+'；目录外策略的发现身份仍待人工复核。')
        else:lines.append('- A1/A2没有实际目标响应，无法作有效类比效能比较。此项是材料与审核环节的失败记录，不能当作类比无效的证据。')
    lines+=['','当前最明确的发现是强初始规划的天花板和材料可用性瓶颈；在可比较的T9子集中未观察到类比超过继续思考或等价直接提示的覆盖收益。两任务B选择相同，也不构成普遍等价证明。源自同模型的生成与审核可能有共同偏差，所有质量/策略/机制标签待人工。']
    lines+=['','正确率分母是实际提交候选；材料失败、零候选和解析失败还需看每报告的10个完整block分母。主发现要求初始没有的实际族、正确且两规模近优；同族代码提速不是新策略发现。A的候选集合散点不能解释为单个最终组件速度。','','## 主要限制','','来源生成与等价表述质量是本轮被实际检验的工程环节。材料拒绝使A1/A2不可用，不说明模型在合格类比上失败。完整分母与合格材料子集应同时查看；只有后者具备表述效应的解释空间，但样本小且筛选来自暂定审核。无类比初始若已覆盖高效族则出现天花板，零发现不等于类比普遍无效。B固定实现只有少数持续领先策略，更多是避免慢候选的诊断。所有统计是探索性、固定输入集条件下，不应作普遍性能声明。','','## 配对发现效应','', '```json',json.dumps(all_effects,ensure_ascii=False,indent=2),'```','',f"本轮已知用量估算 ${budget['v7_known_estimate_usd']:.4f}；项目累计已知 ${budget['cumulative_known_estimate_usd']:.4f}，含未知请求保守敞口 ${budget['conservative_total_exposure_usd']:.4f}/$10，非账单。",'',f'[真实执行复现]({(w.HERE/"LIVE_README.md").as_posix()}) · [预算明细]({(w.HERE/"actual_budget.json").as_posix()}) · [配对效应]({(w.HERE/"combined_effects.json").as_posix()})']
    if len(tasks)==2:
        import plot_overview_live,human_export
        fig=plot_overview_live.build();lines[4:4]=['',f'![预实验总览]({fig.as_posix()})',''];human=human_export.export_materials();lines+=['',f'[来源质量人工复核表]({human.as_posix()}) · [B配对统计与Holm校正]({(w.HERE/"B_combined_effects.json").as_posix()})']
    dest=w.ROOT/'V7_PILOT_RESULTS.md';dest.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(dest)

if __name__=='__main__':main()
