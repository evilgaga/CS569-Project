"""Build a read-only navigation and budget summary for completed T2-T5 runs."""
import json,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
lines=['# T2–T5 实验结果入口','','所有任务沿用 T1 的三组设计、gpt-6.1-sol 参数、一次开发反馈修复规则及累计 $10 保守预算上限。每项报告包括任务介绍、正确性、运行时间/speedup/内存图、逐实现代码分析、来源可靠性与预实验评分、完整数值表和复现命令。以下每个 speedup 范围跨该任务的固定输入配置，仅表示最小/最大组内中位数，不能视为池化收益或置信区间。','','| 任务 | C0/C1/C2 正确数（各 /5） | C1 speedup 范围 | C2 speedup 范围 | 暂定 reliability C1/C2（各 /5） | 记录与报告 |','|---|---|---|---|---|---|']
completed=[]
for task in ['T2','T3','T4','T5']:
    run=ROOT/'runs'/('formal_'+task.lower()+'_v2')
    if not (run/'completion.json').exists():lines.append('| '+task+' | 待完成 | — | — | — | 待完成 |');continue
    s=read(run/'summary.json');scores=read(run/'review/scores.json');key={x['blind_id']:x for x in read(run/'review/private_key.json')};counts='/'.join(str(s['counts'][a]['correct']) for a in ['C0','C1','C2']);ranges={}
    for a in ['C1','C2']:
        v=[x['speedup'] for x in s['aggregated'] if x['condition']==a and x['speedup'] is not None];ranges[a]=f'{min(v):.3f}–{max(v):.3f}×' if v else 'N/A'
    reliability='/'.join(str(sum(x['reliability'] is True for x in scores if key[x['blind_id']]['implementation'].startswith(a+'_'))) for a in ['C1','C2'])
    report=run/(task+'_REPORT.md');lines.append(f"| {task} | {counts} | {ranges['C1']} | {ranges['C2']} | {reliability} | [{task} 报告]({report.as_posix()}) · [CSV]({(run/'results.csv').as_posix()}) |")
    completed.append({'task':task,'counts':s['counts'],'audit':read(run/'audit.json')})
responses=[]
for p in ROOT.glob('runs/**/response.json'):
    r=read(p)
    if r.get('kind')=='mock' or r.get('model')=='handwritten_fixture':continue
    if r.get('usage'):responses.append({'path':str(p.relative_to(ROOT)),**r['usage']})
known=(sum(x['prompt_tokens'] for x in responses)*2+sum(x['completion_tokens'] for x in responses)*10)/1e6
ledger=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];reserved=sum(x['reserved_usd'] for x in ledger)
budget={'known_response_count':len(responses),'known_prompt_tokens':sum(x['prompt_tokens'] for x in responses),'known_completion_tokens':sum(x['completion_tokens'] for x in responses),'known_conservative_list_cost_estimate_usd':known,'reserved_usd':reserved,'limit_usd':10,'includes_T1_pilots':True,'not_a_bill':True,'unknown_usage_not_treated_as_zero':True}
(ROOT/'v2/budget_summary.json').write_text(json.dumps(budget,indent=2),encoding='utf-8')
lines+=['','全部代码与类比评分均为本地暂定结果，等待人工复核。原始来源库与随机抽样没有按结果更换，失败或无提升的实现不删除。五个类比预实验输出在每项主实验代码生成前完成，单独评分，不回流来源库。', '',f'已知用量按保守目录单价估算累计 ${known:.4f}（包含 T1 及其试跑，并非账单）；保守预留 ${reserved:.4f} / $10。失败/未知用量不记为零。', '', '## 复现与文件','',f'- [v2 运行说明]({(ROOT/"v2/README.md").as_posix()})',f'- [核心入口]({(ROOT/"v2/runner.py").as_posix()})',f'- [任务契约与 oracle]({(ROOT/"v2/tasks.py").as_posix()})',f'- [完整测量协议]({(ROOT/"v2/PROTOCOL.md").as_posix()})','', '现有结果可以断点恢复，不重复 API 请求；不要修改已冻结输入或核心代码。后续 T6–T10 不在本次运行范围，仍待运行。']
out=ROOT/'T2_T5_RESULTS.md';out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(out);print(json.dumps(budget,indent=2))
