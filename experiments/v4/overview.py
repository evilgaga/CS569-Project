"""Read-only index and cumulative budget estimate for v4."""
import collections,json
from pathlib import Path
from run import ROOT,HERE,TASKS,paths,read,save

lines=['# T1–T3 v4：独立上下文 LLM 来源 + 强制核心机制','','每个任务先由独立 API 上下文生成一份计算机领域 C1 来源，冻结后供五个独立代码上下文使用；不是五份独立来源，也不是直接沿用 assistant-authored 材料。C0 提示保持原文并重新生成，C2 保持原来源抽样。三组使用同模型参数、测试、测量输入和资源上限。所有旧正式结果保留。','','| 任务 | C1 独立来源 | C0 / C1 / C2 正确数（各 /5） | C1 speedup 范围 | C2 speedup 范围 | C1 机制 true / false / 待定 | C2 机制 true / false / 待定 | 报告 |','|---|---|---|---|---|---|---|---|']
for task in TASKS:
    prep,run=paths(task)
    if not (run/'completion.json').exists():lines.append('| '+task+' | 待完成 | — | — | — | — | — | 待完成 |');continue
    s=read(run/'summary.json');src=read(prep/'c1_source.json');scores=read(run/'review/scores.json');stats={}
    for a in ['C1','C2']:
        vs=[g['speedup'] for g in s['aggregated'] if g['condition']==a and g['speedup'] is not None];ss=[x for x in scores if x['condition']==a];stats[a]={'speed':f'{min(vs):.3f}–{max(vs):.3f}×' if vs else 'N/A','mech':' / '.join(str(sum(x['mechanism_adherence'] is v for x in ss)) for v in [True,False,None])}
    correct=' / '.join(str(s['counts'][a]['correct_code']) for a in ['C0','C1','C2']);report=run/(task+'_V4_COMPARISON_REPORT.md');lines.append(f"| {task} | {src['title']} | {correct} | {stats['C1']['speed']} | {stats['C2']['speed']} | {stats['C1']['mech']} | {stats['C2']['mech']} | [{task} 报告]({report.as_posix()}) |")
usage=[]
for p in ROOT.glob('runs/**/response.json'):
    r=read(p)
    if r.get('kind')=='mock' or not r.get('usage'):continue
    usage.append(r['usage'])
ledger=[json.loads(l) for l in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()];cost=sum(x['prompt_tokens']*2+x['completion_tokens']*10 for x in usage)/1e6;reserved=sum(x['reserved_usd'] for x in ledger)
save(HERE/'budget_summary.json',{'known_response_count':len(usage),'known_list_cost_estimate_usd':cost,'conservative_reserved_usd':reserved,'budget_usd':10,'includes_all_previous_versions':True,'not_a_bill':True,'unknown_usage_not_zero':True})
lines+=['','speedup 范围是不同固定输入配置的组内中位数范围，不是池化收益或置信区间。C2 正确性未通过可能来自超时，不等于已经发现错误返回值；无代码/无法映射另计，不填补为 0。所有来源质量、机制、Novelty 均待人工复核，false/待定/N/A 不合并。', '', 'T1/T3 相对旧版同时改变了提示约束和 C1 来源，不能把效果完全归于独立 LLM 生成者。T2 可与旧 v3 强约束对比，但单一来源、新上下文和跨会话仍限制因果结论。公开 MBPP 也可能存在训练污染。', '',f'累计已知用量按保守目录价估算 ${cost:.4f}，预算保守预留 ${reserved:.4f}/$10；包含旧版本，并非账单，未知用量不记零。','',f'[v4 运行说明]({(HERE/"README.md").as_posix()}) · [冻结协议]({(HERE/"PROTOCOL.md").as_posix()}) · [代码入口]({(HERE/"run.py").as_posix()})']
path=ROOT/'T1_T3_V4_RESULTS.md';path.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(path);print('known cost estimate',cost,'reserved',reserved)
