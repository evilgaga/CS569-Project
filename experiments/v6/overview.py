import collections,csv,json
import run
from run import ROOT,HERE,read,save,paths
import transport
def main():
 lines=['# 多类比候选选择：T6 / T9 / T10','','D3无类比三策略规划；S1候选池固定随机单选；M3比较三份类比后承诺选择。每组每任务5个trial；每trial只生成所选方案的一份代码。旧结果不变。所有机制/Novelty判断待人工复核。','','| 任务 | D3/S1/M3通过（各/5） | S1 speedup vs D3 | M3 speedup vs D3 | S1/M3机制true（各/5） | 报告 |','|---|---|---|---|---|---|'];allrows=[];allfinal=[]
 for t in run.TASKS:
  prep,r=paths(t)
  if not (r/'completion.json').exists():lines.append(f'| {t} | 待完成 | — | — | — | 待完成 |');continue
  s=read(r/'summary.json');sc=read(r/'review/scores.json');speed={}
  for a in ['S1','M3']:
   v=[x['speedup'] for x in s['aggregated'] if x['condition']==a and x['speedup'] is not None];speed[a]=f'{min(v):.3g}–{max(v):.3g}×' if v else 'N/A'
  cor=' / '.join(str(s['counts'][a]['correct']) for a in run.ARMS)
  mech=' / '.join(str(sum(x['condition']==a and x['mechanism_adherence'] is True for x in sc))+' (pending '+str(sum(x['condition']==a and x['mechanism_adherence'] is None for x in sc))+')' for a in ['S1','M3'])
  lines.append(f"| {t} | {cor} | {speed['S1']} | {speed['M3']} | {mech} | [{t}]({(r/(t+'_V6_REPORT.md')).as_posix()}) |");allrows+=s['rows'];allfinal+=s['finals']
 records=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];ex,settled=transport.exposure(records);known=sum(x['cost_upper_estimate_usd'] for x in settled);save(HERE/'budget_summary.json',dict(known_usage_list_estimate_usd=known,effective_upper_exposure_usd=ex,budget_usd=10,not_a_bill=True,includes_all_versions=True))
 if allrows:
  (HERE/'results.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in allrows),encoding='utf-8')
  with (HERE/'results.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
  save(HERE/'implementation_results.json',allfinal)
 lines+=['','speedup范围为不同固定输入配置的组中位数范围，不是置信区间或跨规模平均。只对正确且测量成功的实现汇总；具体样本数、超时/无代码另见报告。S1随机单来源与历史单来源生成不等价，历史版本只作背景。']
 if (HERE/'comparison/plot_data.json').exists():
  lines+=['','## 多候选选择相对两个对照','',f'![逐配置比较]({(HERE/"comparison/multicandidate_comparison.png").as_posix()})','','图中为每个固定配置的组中位运行时间之比，大于1表示M3更快。左侧比较随机单类比，右侧比较无类比三策略规划；两者回答不同问题。未跨任务或规模平均，未展示置信区间。','','|任务|配置|M3 vs S1|M3 vs D3|计时有效数 D3/S1/M3|','|---|---|---:|---:|---|']
  for x in read(HERE/'comparison/plot_data.json')['rows']:
   ratio=lambda v:f'{v:.4g}×' if v is not None else 'N/A'
   lines.append(f"|{x['task']}|{x['workload']}|{ratio(x['m3_vs_s1'])}|{ratio(x['m3_vs_d3'])}|"+'/'.join(str(x['valid_n'][a]) for a in run.ARMS)+'|')
 lines+=['','## 逐任务结论','']
 for t in run.TASKS:
  if (paths(t)[1]/'completion.json').exists():lines += [f"**{t}**："+read(HERE/f'analysis_{t}.json')['conclusion'],'']
 lines+=['## 如何解释本轮实验','','多候选选择优于随机分配一个来源，不等于优于无类比规划，更不等于发现新算法。候选已包含具体算法指导，而且模型获得公开工作负载画像；本轮不隔离类比措辞与算法信息的作用。五包、单模型、固定输入族和一次测量会限制外推。只生成被选代码，无法评判每次排名是否实测最优。所有策略/Novelty/机制遵循判断为暂定，人工复核表保留可填写字段。', '',f'累计已知用量估算 ${known:.4f}，保守有效预算敞口 ${ex:.4f}/$10，非账单。', '',f'[复现说明]({(HERE/"README.md").as_posix()}) · [统一CSV]({(HERE/"results.csv").as_posix()}) · [选择记录]({(HERE/"comparison/selection_records.jsonl").as_posix()}) · [人工复核表]({(HERE/"comparison/human_review.csv").as_posix()}) · [分阶段成本]({(HERE/"COSTS.md").as_posix()})'];p=ROOT/'MULTI_ANALOGY_SELECTION_RESULTS.md';p.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(p)
if __name__=='__main__':main()
