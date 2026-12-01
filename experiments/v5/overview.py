import collections,json
from pathlib import Path
import evaluator_v5_1 as correction
correction.install()
from run import ROOT,HERE,TASKS,paths,read,save
import api
def main():
 lines=['# T4–T10：独立C1来源与强制机制实验','','每任务一份独立上下文LLM计算机领域来源，五个C1上下文共享；C2沿用固定随机来源。旧结果保留。评分均待人工复核。','','| 任务 | C0/C1/C2通过（各/5） | C1 speedup范围 | C2 speedup范围 | C1机制true/5 | C2机制true/5（待定） | 报告 |','|---|---|---|---|---|---|---|']
 for t in TASKS:
  prep,r=paths(t)
  if not (r/'completion.json').exists():lines.append(f'| {t} | 待完成 | — | — | — | — | 待完成 |');continue
  s=read(r/'summary.json');sc=read(r/'review/scores.json');speed={}
  for a in ['C1','C2']:
   vs=[x['speedup'] for x in s['aggregated'] if x['condition']==a and x['speedup'] is not None];speed[a]=f'{min(vs):.3g}–{max(vs):.3g}×' if vs else 'N/A'
  c=' / '.join(str(s['counts'][a]['correct_code']) for a in ['C0','C1','C2']);mech={a:sum(x['condition']==a and x['mechanism_adherence'] is True for x in sc) for a in ['C1','C2']};unc=sum(x['condition']=='C2' and x['mechanism_adherence'] is None for x in sc)
  lines.append(f"| {t} | {c} | {speed['C1']} | {speed['C2']} | {mech['C1']} | {mech['C2']}（{unc}） | [{t}]({(r/(t+'_V5_REPORT.md')).as_posix()}) |")
 records=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];exposure,settled=api.exposure(records);cost=sum(x['cost_upper_estimate_usd'] for x in settled);save(HERE/'budget_summary.json',dict(known_attempts=len(settled),known_usage_list_estimate_usd=cost,effective_upper_exposure_usd=exposure,unsettled_attempts=len(records)-len(settled),budget_usd=10,not_a_bill=True))
 lines+=['','范围为各固定输入配置的组中位speedup，不是置信区间。仅对正确且测量成功实现汇总；超时/无法映射不填0，样本数见任务报告。C0机制N/A。跨任务不能直接平均这些范围。']
 if (HERE/'primary_result_counts.json').exists():
  ct=read(HERE/'primary_result_counts.json');lines+=['',f"本轮105个trial：{ct['correct_code']}份代码通过；2个C2 held-out超时，1个C2明确UNMAPPABLE。原始/修复请求全部保留。C1机制暂定true {ct['C1_true']}/35；C2 true {ct['C2_true']}/35、false {ct['C2_false']}、待定 {ct['C2_uncertain']}、N/A {ct['C2_NA']}。所有评分均未人工确认。",'',f"保存{ct['measurement_records']}条性能输入记录和{ct['raw_timing_samples']}个成功计时样本；性能阶段失败另行保存，不当作0时间。",'', 'T8的C1仅见本轮方阵上的约1.11–1.20×收益；T5首项、T7全负和T4/T9个别C2的特定结构收益均有适用条件，不能推广为稳定普遍加速。T7全负快捷分支没有执行其主要类比核心。T9 C0为4份滚动DP和1份bitset，中位基线不代表最快C0。', '', 'T9曾误拒绝安全Counter.__getitem__：v5.1保留原始生成，对全部三组重评并重测，主结果采用最早通过开发测试的已有输出，原评估与不必要修复保留。T10从准备起统一使用v5.1。修正没有新增模型调用。', '',f'[统一CSV]({(HERE/"all_task_results.csv").as_posix()}) · [统一JSONL]({(HERE/"all_task_results.jsonl").as_posix()}) · [机制人工复核表]({(HERE/"human_mechanism_review.csv").as_posix()}) · [盲化策略/Novelty复核表]({(HERE/"blind_novelty_review.csv").as_posix()})']
 lines+=['',f'累计已知用量估算 ${cost:.4f}；含未结算尝试保守预留的有效预算敞口 ${exposure:.4f}/$10，非账单。', '',f'[工作流与复现]({(HERE/"README.md").as_posix()}) · [T1–T3新版结果]({(ROOT/"T1_T3_V4_RESULTS.md").as_posix()})']
 out=ROOT/'T4_T10_V5_RESULTS.md';out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(out)
if __name__=='__main__':main()
