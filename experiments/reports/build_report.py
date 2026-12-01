"""Read saved evidence only; no generation, measurement or scoring."""
import csv,json,statistics,sys
from pathlib import Path
from plot_performance import build_figures
from result_analysis import discussion
root=Path(__file__).resolve().parents[1]
run=root/'runs/formal_t1_v1'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
summary=read(run/'summary.json')
build_figures(run)
scores=read(run/'review/scores.json');key=read(run/'review/private_key.json')
lookup={x['blind_id']:x for x in key}
counts={}
for arm in ['C0','C1','C2']:
    ss=[s for s in scores if lookup[s['blind_id']]['implementation'].startswith(arm+'_')]
    counts[arm]={'novelty':{str(v):sum(s.get('novelty')==v for s in ss) for v in [1,2,3]},'reliability_true':sum(s.get('reliability') is True for s in ss),'reliability_false':sum(s.get('reliability') is False for s in ss),'pending_human':5,'denominator':5}
responses=list(root.glob('runs/**/response.json'))
usage=[];unknown=[]
for p in responses:
    x=read(p)
    if x.get('kind')=='mock':continue
    u=x.get('usage')
    if u is None:unknown.append(str(p.relative_to(root)));continue
    # Conservative Standard list cost estimate, no prompt cache discount.
    usage.append({'path':str(p.relative_to(root)),'prompt_tokens':u.get('prompt_tokens'),'completion_tokens':u.get('completion_tokens'),'estimated_usd':(u['prompt_tokens']*2+u['completion_tokens']*10)/1e6})
attempt_errors=[{'path':str(p.relative_to(root)),**read(p)} for p in root.glob('runs/**/attempt_*.json') if read(p).get('status')!='ok']
ledger=root/'budget_ledger.jsonl'
reserved=sum(json.loads(x)['reserved_usd'] for x in ledger.read_text().splitlines())
budget={'known_response_count':len(usage),'known_prompt_tokens':sum(x['prompt_tokens'] for x in usage),'known_completion_tokens':sum(x['completion_tokens'] for x in usage),'known_list_cost_estimate_usd':sum(x['estimated_usd'] for x in usage),'conservative_reserved_usd':reserved,'budget_usd':10,'unknown_usage_responses':unknown,'failed_attempts_usage_unknown':len(attempt_errors),'records':usage,'note':'Estimate only, not provider bill. Failed/unknown attempts are not treated as zero token usage. Reservations include every attempt.'}
(run/'budget_summary.json').write_text(json.dumps(budget,indent=2),encoding='utf-8')
(run/'review/score_summary.json').write_text(json.dumps({'status':'provisional_local_pending_human','counts':counts},indent=2),encoding='utf-8')
task=next(x for x in read(root/'evidence/selected_tasks.json') if x['task_id']==10)
lines=[
    '# T1 实验报告：选择最小的 k 个值（MBPP/10）',
    '',
    '## 任务介绍',
    '',
    'T1 要求从一个整数列表中选出最小的 k 个值，并按从小到大的顺序返回。任务来自 Google Research 官方 MBPP 数据集，task ID 为 10。原始题目为：',
    '',
    '> '+task['text'],
    '',
    '原始函数接口为 `small_nnum(list1, n)`。其中 `list1` 是输入列表，参数 `n` 表示要选出的数量，也就是本报告所说的 k；下文性能配置中的 size 表示输入列表长度，以免与函数参数 n 混淆。',
    '',
    '| 项目 | 本实验采用的任务契约 |',
    '|---|---|',
    '| 输入 | 整数列表 list1 和非负整数 n；列表可以为空，并可包含负数和重复值。 |',
    '| 输出 | 一个升序排列的新列表，包含最小的 min(n, len(list1)) 个值。 |',
    '| 重复值 | 按出现次数保留，不能先去重再选择。 |',
    '| 边界情况 | n=0 时返回 []；n 超过列表长度时返回全部值的升序排列。 |',
    '| 统一约束 | 不修改原始输入列表；仅使用 Python 标准库；策略由模型自行选择。 |',
    '',
    '例如，`small_nnum([10, 20, 50, 70, 90, 20, 50, 40, 60, 80, 100], 5)` 应返回 `[10, 20, 20, 40, 50]`。其中两个 20 都必须保留，输出也必须有序。这是 MBPP 原始测试中的一个例子。',
    '',
    '本实验保留原题测试所体现的升序和重复值语义，并在正式生成前明确了空列表、n=0、n 超过输入长度等边界，以及不修改输入的统一约束。负数 n、浮点数和自定义比较对象不在本次任务范围内。',
    '',
    '这个任务可以用不同策略完成，例如先对全部输入排序再取前 k 个，或在遍历过程中只保留当前最小的 k 个值。两种策略都可能正确，但在输入长度、k 和重复值分布不同时，运行时间与内存开销可能不同。因此，本实验检验类比提示是否改变模型的策略选择，以及这种变化是否带来可测的性能收益。这里的策略示例用于解释研究动机，并不代表实验已经观察到收益。',
    '',
    '## 实验设置',
    '',
    '比较 C0 Direct Generation、C1 In-domain Analogy 和 C2 Random Distant Concept，每组独立生成 5 次，共 15 个实现。三组使用相同任务契约、模型参数、测试和最多一次开发反馈修复预算；C1 和 C2 额外接收来源机制及相同的映射指令。',
    '',
    f"模型：OpenAI / gpt-6.1-sol；配置：t1-v1；正式冻结时间：{read(run/'manifest.json')['utc']}。所有正式实现、计时及内存均为真实运行；mock、人工校准、API 试跑不计入结果。",
    '', '## 正确性','', '| 条件 | 通过 / 5 | 正式实现 | 使用修复 |','|---|---:|---:|---:|'
]
for arm,c in summary['counts'].items():lines.append(f"| {arm} | {c['correct']}/5 | {c['generated']} | {c['repairs']} |")
lines+=['','每个通过实现均通过原始 MBPP 测试、独立开发测试与 held-out；开发检查 72 项，held-out 327 项。允许最多一次开发反馈修复，最终 held-out 从不反馈给模型。原始接口 `small_nnum(list1,n)`，返回升序列表并保留重复值。','', '## 性能（各组通过实现的中位数）','',
    '下面三张图使用已保存的正式测量数据，按输入长度 size 与选择数量 k 分成四个子图。每个条件的圆点为宽范围随机输入，菱形为重复值较多的输入；每个点代表一个通过正确性测试的实现，每组每种输入有 5 个点。粗横线为五个实现的中位数，竖线及端帽表示第 25–75 百分位范围（IQR），不是置信区间；重叠点用固定横向偏移展开，不改变数值。C0、C1、C2 分别对应直接生成、计算机领域类比和随机远领域概念。','',
    '### 运行时间','',
    f'![T1 运行时间：五个实现的数据点、中位数及 IQR]({(run/"figures/t1_runtime.png").as_posix()})','',
    '图 1：单次函数调用的运行时间（ms），越低越好。每个实现的点值先取五次计时的中位数；小输入按既定规则批量调用后折算。纵轴使用对数刻度，并在四个子图中保持一致，便于同时查看不同输入规模。','',
    '### 相对 C0 的 speedup','',
    f'![T1 相对 C0 的 speedup：虚线为 1 倍基线]({(run/"figures/t1_speedup.png").as_posix()})','',
    '图 2：同一输入配置下，speedup = 通过的 C0 实现运行时间中位数 / 当前实现时间。虚线为 1×：高于虚线表示更快，低于虚线表示更慢。所有实现使用相同的该输入 C0 基线，因此单个 C0 点不一定等于 1，但其中位数为 1。IQR 描述实现之间的变化，不表示统计显著性。','',
    '### 峰值内存','',
    f'![T1 峰值内存：独立子进程 peak working set]({(run/"figures/t1_memory.png").as_posix()})','',
    '图 3：独立子进程测得的峰值工作集（MiB），越低越好。该值包含 Python 解释器、模块、输入、预期输出和返回对象，不是算法的纯额外内存。四个子图采用相同纵轴范围；纵轴从 19 MiB 开始以便查看差异，不应将图中高度解释为从零开始的比例。','',
    '图形导出为 PNG 和 SVG，位于本次运行的 figures 目录；plot_data.json 保存绘图值、分位数定义和输入汇总文件的 SHA-256。','',
]
lines+=discussion(run)
lines+=['### 完整数值表','', '| 输入 | 条件 | 时间 ms | 相对 C0 speedup | 峰值内存 MiB |','|---|---|---:|---:|---:|']
for a in summary['aggregated']:
    def fmt(v):return f'{v:.3f}' if v is not None else '待测'
    lines.append(f"| {a['workload']} | {a['condition']} | {fmt(a['median_ns']/1e6 if a['median_ns'] is not None else None)} | {fmt(a['speedup'])} | {fmt(a['peak_mib'])} |")
lines+=['','时间来自同一主机、Python 版本与相同输入；每个输入预热一次、计时五次，小规模每次批量调用十次，大规模每次一次。输入准备、输入复制和验证在计时外。每个实现先取五次中位数，C0 基线再取通过 C0 实现的中位数。不同规模和分布分别报告。峰值内存来自单独子进程的 Windows peak working set，包含解释器、模块、输入、oracle 预期输出和返回对象；不能解释为纯算法额外空间。','', '## 评分：全部待人工复核','', '| 条件 | Novelty 1/2/3 | Reliability true / 5 |','|---|---|---:|']
for arm,s in counts.items():lines.append(f"| {arm} | {s['novelty']['1']}/{s['novelty']['2']}/{s['novelty']['3']} | {'N/A' if arm=='C0' else str(s['reliability_true'])+'/5'} |")
lines+=['','上述评分均为本地暂定评分。Novelty 使用独立的本地 AST 分类步骤，仅读取去注释的盲编号代码、盲编号 C0 参考代码和预先策略目录；分类后才加载条件/source 对照。Reliability 在单独本地评估中显示来源，逐项保存函数、关键代码、执行例子和依据。`review/scores.json` 为人工复核入口；`review/local_blind_novelty.json` 和 `stdlib_nsmallest_evidence.json` 保留策略分类及被调用标准库的证据。全部待人工复核。','', '## 类比预实验','']
pre=[]
for i in range(1,6):
    p=run/f'preliminary/T1_{i}/review.json'
    if p.exists():pre.append(read(p))
for field,label in [('outside_computing','非计算机来源'),('relations_fit','关系对应'),('inspectable_action','可检查动作')]:
    lines.append(f"- {label}：{sum(x.get(field) is True for x in pre)}/5（暂定，待人工复核）。")
lines+=['','T1 五个预实验输出与主实验来源库分开保存，不用于替换固定来源库。这五次类比收集实际发生于正式 T1 代码生成和测量之后；各自为新上下文，不回流主实验，也未用于修改来源。其余 45 个输出随 T2–T10 推进，目前待运行。三个检查均满足主要说明任务结构可映射；这些输出大多是给排序取前缀套上物理物件，不能据此声称跨领域机制质量高或有性能收益。','', '## 预算、失败与限制','',f"已返回 usage 的 {budget['known_response_count']} 次付费请求，按保守公开单价估算 ${budget['known_list_cost_estimate_usd']:.4f}；所有尝试的保守预算预留 ${reserved:.4f} / $10。这不是账单。失败或未知用量不记为零。",'','API 参数兼容性试探有两次 HTTP 400（reasoning none、temperature .7），均在正式冻结前，原始错误保留。初版校准发现隔离 Python 无法导入用户目录 psutil；已在正式实验前修正，并保留无效校准记录及重跑结果。正式数据不受这两类试跑错误影响。','', '辅助评分 API 被自动审批拒绝，理由为尚未明确授权上传生成代码与评审材料；没有发送评分请求。已改用本地静态分类和本地证据评估，全部等待人工复核。审批事件记录在 review/scoring_status.json。','', '本研究只有每组五次、单 CPU 主机，模型为未提供不可变日期快照的 API 别名，公开 MBPP 任务可能存在训练污染；不能把本任务结果推广为类比的普遍因果收益。C2 有放回随机抽样出现重复来源，按预先规则保留。计算机来源和随机来源的相关性、额外提示长度也限制归因。没有提升的实现与数据完整保留。','', 'T2–T10 尚未正式生成或测量；原始题目已归档，最终契约需逐任务核实，不能使用 T1 或 mock 数据填充。','', '## 复现','', '在项目根目录执行：','', '```powershell','python experiments/engine.py run --task T1 --run-id formal_t1_v1','python experiments/engine.py summarize --task T1 --run-id formal_t1_v1','```','', '第一条对现有结果执行断点恢复，不重复付费生成；第二条仅重建汇总。不要在正式冻结后重跑 prepare，或修改冻结引擎/配置/测试。详细步骤见 experiments/README.md。','', '关键文件绝对路径：','']
for p in [root/'README.md',root/'config.json',root/'PROTOCOL.md',run/'manifest.json',run/'results.csv',run/'implementation_results.json',run/'review/scores.json',run/'budget_summary.json']:
    lines.append(f'- `{p}`')
out=run/'T1_REPORT.md';out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(out)
print(json.dumps({'scores':counts,'budget':{k:v for k,v in budget.items() if k!='records'}},indent=2))
