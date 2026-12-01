"""Generate task introductions, plots, code-grounded discussion and completion audit."""
import argparse,ast,collections,hashlib,json,math,statistics,importlib.metadata
from pathlib import Path
from runner import ROOT,HERE,TASKS,paths,read,save,source,freeze,original
from plots import figures

def link(label,path):return f'[{label}]({Path(path).as_posix()})'
def make_report(task):
    prep,run=paths(task);freeze(task);s=read(run/'summary.json');scores=read(run/'review/scores.json');keys={k['blind_id']:k for k in read(run/'review/private_key.json')};t=TASKS[task];figures(run)
    lines=[f"# {task} 实验报告：{t['title']}（MBPP/{t['mbpp_id']}）",'','## 任务介绍','',f"本任务要求{dict(T2='从第一个字符串中删除所有在第二个字符串中出现的字符，保持剩余字符的顺序和出现次数',T3='对单词列表累计频次，返回最常见的至多四个单词及其次数',T4='检查三类括号是否按正确类型和嵌套次序配对',T5='判断指定整数是否出现在升序列表中，并返回布尔值')[task]}。",'', '原始题目：','', '> '+original(task)['text'],'',f"函数接口：`{t['interface']}`。",'','### 输入输出与边界','',t['contract'],'', '任务语义核对：'+t['clarification'],'','示例：`'+t['example']+'`。','','## 实验设置','', 'C0 Direct Generation、C1 In-domain Analogy、C2 Random Distant Concept，每组五次独立新上下文生成，共 15 个实现。相同任务、示例、统一约束与输出格式；C1/C2 使用相同映射指令和 45–65 词的来源描述，C2 沿用 T1 时已固定的十任务抽样记录，不重抽。', '', '模型与参数沿用 T1：OpenAI / gpt-6.1-sol，temperature=1，reasoning=low，max_completion_tokens=4096。最多一次仅依据开发反馈的修复；最终 held-out 不反馈给模型。API 临时失败最多尝试三次，累计保守预算预留上限 $10。所有试跑与正式结果分离。', '', '配置版本：`'+s['finals'][0]['config_version']+'`；正式冻结时间：'+read(run/'manifest.json')['utc']+'。来源、测试、测量输入、执行顺序及引擎哈希均已冻结。','','### C1 与 C2 来源','', '**C1（人工构建，计算机领域）**：'+t['c1']['description'],'','| C2 trial | Source ID | 来源领域 |','|---|---|---|']
    for i in range(1,6):
        src=source(task,'C2',i);lines.append(f"| {i} | {src['id']} | {src['domain']} |")
    lines+=['','## 正确性','', '| 条件 | 通过 / 5 | 正式实现 | 使用一次修复的实现 |','|---|---:|---:|---:|']
    for arm,c in s['counts'].items():lines.append(f"| {arm} | {c['correct']}/5 | {c['generated']} | {c['repairs']} |")
    lines+=['',f"开发检查共 {len(read(prep/'dev.json'))+len(original(task)['test_list'])} 项（包含全部原始 MBPP 测试），held-out {len(read(prep/'heldout.json'))} 项。独立 oracle 的 {read(prep/'validation.json')['oracle']['cases']} 个小规模穷举交叉检查通过。输出类型和不修改输入约束均执行检查。失败实现保留在 implementation_results.json 与结果表中，不进行性能比较。",'','## 性能','', '每个点代表一个正确实现；实现内运行时间为五次计时的中位数。不同形状代表不同输入配置，粗横线为各组中位数，误差线为五个实现间的第 25–75 百分位范围（IQR），不是置信区间。每个输入先预热一次；输入生成、复制与结果检查不计入运行时间。小任务使用固定批量调用规则，所有条件一致。','','### 运行时间','',f"![{task} runtime]({(run/'figures'/(task.lower()+'_runtime.png')).as_posix()})",'', '图 1：每次函数调用的 ms，越低越好；对数纵轴，各规模共享范围，保留全部测量点。','','### 相对 C0 的 speedup','',f"![{task} speedup]({(run/'figures'/(task.lower()+'_speedup.png')).as_posix()})",'', '图 2：同一输入下 speedup = 正确 C0 实现的运行时间中位数 / 当前实现时间。1× 虚线之上更快，之下更慢。C0 个别点可以偏离 1，中位数为 1；不同输入不合并。差异跨度极大时使用对数纵轴。','','### 峰值内存','',f"![{task} memory]({(run/'figures'/(task.lower()+'_memory.png')).as_posix()})",'', '图 3：独立子进程的峰值工作集（MiB），包含解释器、模块、输入、预期输出和返回值；不是纯算法额外内存。纵轴按数据范围展示，不应把点到轴底部的高度视为从零起算的比例。','', '### 结果分析','']
    # Summaries describe the observed workload set; no pooled speedup is invented.
    for arm in ['C1','C2']:
        a=[x for x in s['aggregated'] if x['condition']==arm and x['speedup'] is not None];vals=[x['speedup'] for x in a]
        strategies=collections.Counter(x['strategy'] for x in scores if keys[x['blind_id']]['implementation'].startswith(arm+'_'))
        c0strategies=collections.Counter(x['strategy'] for x in scores if keys[x['blind_id']]['is_c0_reference'])
        lines += [f'#### {arm} 相对 C0 的表现','',f"在本次 {len(vals)} 个输入配置中，{arm} 的组内中位 speedup 范围为 {min(vals):.3f}–{max(vals):.3f}×；其中 {sum(v>1 for v in vals)} 个大于 1，{sum(v<1 for v in vals)} 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。",'',f"本地策略分类：C0 为 {dict(c0strategies)}；{arm} 为 {dict(strategies)}。策略分类及关键代码见后文及逐实现评分记录。"]
        for size in [1000,100000]:
            aa=[x for x in a if x['size']==size];lines+=['',f"size={size:,}："+'；'.join(f"{x['distribution']} = {x['speedup']:.3f}×" for x in aa)+'。']
    notes={
    'T2':'T2 的具体成本来自禁止字符成员判断、字符串构建方式与预处理。若代码先构造 set 再逐字符过滤，主要工作量约为输入长度加禁止串长度，但仍有 Python 层循环、成员判断和 join 的开销；str.translate 的删除表把遍历交给字符串实现，可能减少解释器工作。反复 replace 会对不同禁止字符反复扫描；直接字符串成员判断也与禁止串规模有关。因此应结合 few_blocked 与 many_blocked 分别看图，不能仅凭代码短或用了集合就认定更快。这些是从实际出现的调用解释成本的候选机制，没有逐行 profiling，不能精确分配各操作的耗时。',
    'T3':'T3 不仅要计数，还要处理并列和前四名。Counter.most_common(4) 把计数和前四选择委托给库；手写字典计数加全排序则在不同词数 U 较大时多出排序 O(U log U)，而只维护四个候选的选择可以避免全部排名。另一方面，Counter/堆调用、元组构造与首次出现位置维护都有常数开销，小词汇表时复杂度差异可能不主导。必须沿 most_common 的实际调用路径检查库内选择，不能把“一行代码”误当作一次操作。这里没有做逐项消融，不能仅由数据分布变化证明某一个库内部操作是唯一原因。',
    'T4':'T4 的常见正确实现都用类型匹配的 LIFO 状态，扫描成本通常为 O(size)，但扫描路径不同：字典查找、每字符的 in 判断、append/pop、是否维护预期闭括号、是否提前做长度判断都会改变常数。nested_valid 的最大栈深度约为输入长度的一半，flat_valid 的最大深度只有一；两者内存不应混为一谈。late_mismatch 特意把错误放在最后，避免只测到第一个字符就退出而夸大速度。若代码用反复替换相邻配对，则深嵌套会反复扫描，应与栈扫描区分。总进程内存包含解释器基线，不能从微小 MiB 差异推导精确的栈对象大小。',
    'T5':'T5 的主要区别可能是有序范围折半、库 bisect、线性 in 或先构造集合。折半查找用 O(log size) 次比较；线性扫描成本取决于目标位置，first 可很快返回，而 last 和 absent 通常遍历全表。一次函数调用内先建 set 不能视为免费预处理，其 O(size) 成本包含在计时中。bisect 把边界查找委托给库，手写 while 则在 Python 层执行比较与索引更新；同一算法家族也可能有不同常数。现有函数名 binary_search 是所有条件共有的策略线索，即使题目已明确允许任意策略，仍不能把采用二分归因于 C1 来源本身。'}
    observed=collections.Counter(x['strategy'] for x in scores)
    observation=''
    if task=='T2' and observed.get('set membership and stable filter')==15:observation='实际检查发现，本次 15 个实现全部采用 set(second_string) 加按顺序过滤并 join 的同一策略，主要差别只是变量名。没有任何实现采用 translate、正则或反复 replace。因此下面关于其他策略成本的说明只解释可能的比较方向，并非本次已经出现的代码差异。现有小幅快慢变化没有不同算法的支持，不能据此声称类比优化了代码；重复源码和同一计算路径的会话波动是需要复测排除的解释。'
    if task=='T3':observation='实际代码中，五个 C0 全部是 Counter(words).most_common(4)；C1_1、C1_4 和 C2_1、C2_2、C2_5 使用手写 counts.get 累计，再以 nsmallest(4, enumerate(counts.items()), key=...) 选择。其余 C1/C2 与 C0 的核心源码相同。本机 Counter.update 源码和绑定信息表明，普通迭代输入的计数可调用 _collections 的内置 _count_elements；手写版本则在 Python 循环中逐词调用字典 get、加一并写回。手写版本另外构造 enumerate 元组、执行自定义 lambda 比较键。这些常数差异为减速提供了源码支持的解释，不能粗略写成 Counter 的所有过程均在 C 中，也没有证明某一项是唯一原因。C1 有三个 Counter 版本，C2 则有三个手写版本，组内中位数可能反映实现组成不同；因此要结合逐实现点看，不能把组内所有代码概括为同一速度。两类实现仍属计数加有界前四选择的同一算法家族，Novelty 暂记 1，而不因手写与库调用之别记为新策略。库内证据保存在 review/stdlib_counter_evidence.json。'
    if task=='T4':observation='实际 15 个实现全部使用 Python list 栈、类型字典和 append/pop，未出现递归或反复字符串替换。C0_4 先判断字符是否属于闭括号字典，其他实现主要先判断是否属于开括号字符串；部分代码仅初始化语句顺序、引号风格不同。多份跨条件代码在规范化后完全相同。因而本次没有观察到类比引入另一种算法或更低复杂度；小幅性能差异不能用“栈 vs 非栈”解释。三类输入的开闭序列和深度相同地作用于各组，应先看同一输入内散点，再讨论分支或会话变化。C1 即使可靠体现了 LIFO 来源，也可能只是重述 C0 已使用的结构；C2 的代码虽也正确使用栈，却没有体现实际抽中的菜谱、递增盒子、种植或图案轮盘机制，不能因为“存在栈”就记为使用那些来源。'
    if task=='T5':observation='实际 15 个实现全部采用闭区间迭代二分查找：计算中点、相等时成功、小于目标时提高左边界，否则降低右边界。未出现线性扫描、set 或 bisect 调用；主要差别只是 left/right/low/high 与 mid/middle 变量名。C1 五个实现核心源码相同，C0/C2 也存在多份完全相同源码。逐文件静态编译的字节码比较另存 review/bytecode_evidence.json；变量名差异不应被解释为另一种算法或类比带来的逻辑优化。既然各组的实际比较与区间更新相同，观测到的小幅快慢变化不足以归因于新的计算机制；仍需交错跨会话复测以区分系统状态、缓存、解释器状态等影响。first/middle/last 是目标在输入列表中的位置；middle 并不保证正好等于第一次 floor 中点探测位置，不能把这一配置写成一次比较即命中的最佳情况。'
    if task=='T5':
        slow=min((x for x in s['rows'] if x['condition']=='C2' and x['speedup'] is not None),key=lambda x:x['speedup'])
        observation+=f" 还应保留并注意 C2_{slow['trial']} 在 {slow['workload']} 上的较慢离散点：五次计时的中位数为 {slow['median_ns']/1000:.3f} 微秒，speedup={slow['speedup']:.3f}×。它不是解析或正确性失败，也不能在没有剖析证据时直接断言为调度噪声；原因尚未确定，原始五次样本均已保留。静态字节码与常量表的 15 份比较全部一致，进一步限制了把该慢点解释为算法变化的依据。"
    lines+=['','#### 结合生成代码与 LLM 输出解释', '',observation,'',notes[task],'', '下列是实际生成的代表代码片段，完整实现和原始计划分别保存在相应 final.py 与 generation_*/response.json；代码中的库调用也属于需要检查的实际策略。','']
    for arm in ['C0','C1','C2']:
        f=next((f for f in s['finals'] if f['condition']==arm and (run/f"{arm}_{f['trial']}"/'final.py').exists()),None)
        if f:
            p=run/f"{arm}_{f['trial']}"/'final.py';lines +=[link(p.parent.name,p),'','```python',p.read_text(encoding='utf-8').strip(),'```','']
    clonegroups=collections.defaultdict(list)
    for p in sorted(run.glob('C[012]_*/final.py')):clonegroups[hashlib.sha256(ast.unparse(ast.parse(p.read_text(encoding='utf-8'))).encode()).hexdigest()].append(p.parent.name)
    clones=[v for v in clonegroups.values() if len(v)>1]
    lines+=['多个新上下文输出收敛到相同代码的情况：'+('; '.join(', '.join(v) for v in clones) if clones else '当前源码规范化后未发现完全相同实现')+'。这说明五次独立生成不必然提供五种不同算法；代码相同或核心路径相同时，小幅计时差异也不能自动归因于来源提示。','', 'C1/C2 的映射要求给模型增加了要体现来源动作的目标，但任务正确性仍优先。输出计划可以显示模型如何描述自己的选择，不能证明内部推理忠实，更不保证 Python 实现常数最小。正式实验只给开发正确性反馈，较慢但正确的实现没有性能反馈驱动的优化机会。mapping 的文字长度和 API 调用延迟不计入函数运行时间，不能直接解释图 1 的差异。','', '对 C2 是否“稳定提升”的判断应同时考虑不同输入、逐实现散点、源码差异以及复测限制。本次只有单主机的一轮五次计时，图中 IQR 是实现间离散，不是跨会话置信区间。即使部分乃至全部配置的中位数高于 1，也不足以证明随机来源有稳定因果收益；若不同配置方向相反，则应直接报告依赖输入。后续需对原有源码做平衡交错的跨会话复测，不能挑更快实现或重新生成来替换本轮。该复测未执行。','','#### Reliability 的变化与性能的关系','','| 实现 | Source | 实际策略 | 暂定 Reliability | 依据 |','|---|---|---|---|---|']
    for score in sorted(scores,key=lambda x:keys[x['blind_id']]['implementation']):
        k=keys[score['blind_id']]
        if k['source_id']:lines.append(f"| {k['implementation']} | {k['source_id']} | {score['strategy']} | {str(score['reliability']).lower()} | {score['reliability_reason']} |")
    lines+=['','Reliability 是来源—代码配对的属性：同一正确函数配到不同来源可得到不同标签。它要求具体关系/动作进入代码或被调用库，而不是说明中出现来源词汇。C1 选择的来源与目标机制预先匹配；C2 随机来源可能要求另一种顺序、状态或约束，模型可以放弃不适合的关系以保住契约，因此正确代码也可能为 false。反过来，true 只表示该机制在正确代码里存在，不保证它比 C0 更快。分母固定为五；样本来源组成、领域距离和结构匹配程度混在一起，不能把来源配对成功数解释为普遍跨领域能力。','', '本地策略分类只在盲编号代码上对照预先目录和正确 C0；随后才载入来源标签进行 reliability 评估。当前是可检查规则和本地助手判断，不能替代人工语义复核。尤其需要核对 false 是否真的缺少来源特定关系、委托给库的机制是否被公平计入。每项评分保留函数、关键代码和一条实际执行样例。','','### 完整数值表','','| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB |','|---|---|---:|---:|---:|']
    for a in s['aggregated']:
        fmt=lambda v:'待测' if v is None else f'{v:.3f}'
        runtime='待测' if a['median_ns'] is None else f"{a['median_ns']/1e6:.6f}"
        lines.append(f"| {a['workload']} | {a['condition']} | {runtime} | {fmt(a['speedup'])} | {fmt(a['peak_mib'])} |")
    lines+=['','## 评分：全部待人工复核','','| 条件 | Novelty 1 / 2 / 3 / 待定 | Reliability true / 5 |','|---|---|---|']
    for arm in ['C0','C1','C2']:
        ss=[x for x in scores if keys[x['blind_id']]['implementation'].startswith(arm+'_')];n=[sum(x.get('novelty')==i for x in ss) for i in [1,2,3,None]];reli='N/A' if arm=='C0' else str(sum(x['reliability'] is True for x in ss))+'/5';lines.append(f"| {arm} | {' / '.join(map(str,n))} | {reli} |")
    pre=[read(p) for p in sorted((run/'preliminary').glob('*/review.json'))]
    lines+=['','## 类比预实验','','五次类比生成均在主实验代码生成前完成，各使用新上下文，不用于更换固定来源库。以下评分保持人工复核状态。','','| 条件 | true | false | 尚未判定 |','|---|---:|---:|---:|']
    for field in ['outside_computing','relations_fit','inspectable_action']:lines.append(f"| {field} | {sum(p.get(field) is True for p in pre)} | {sum(p.get(field) is False for p in pre)} | {sum(p.get(field) is None for p in pre)} |")
    lines+=['','原始输出与逐条依据位于 preliminary。若来源只是给任务操作换上物理对象，即使满足三项最小检查，也不能声称带来新的领域知识或性能收益。','','## 失败、限制与预算','','本报告全部性能来自真实正式实现。mock、人工 probe/calibration 和类比预实验不混入正式性能。失败、超时、解析错误与修复历史均保留；没有提升的结果照样保留。公开 MBPP 可能存在训练污染；模型为 API 别名，未提供不可变日期快照。单主机、每组五次且来源相关性不同，限制外推与因果解释。', '', '本任务特殊限制：'+t['clarification'],'','预算沿用 experiments/budget_ledger.jsonl 的 $10 累计保守预留；失败或未知 usage 不记为零。各调用原始 usage 和请求时间均保留，不把估算当账单。没有额外调用远程评分模型。','','## 复现','','在项目根目录执行以下命令，已保存的响应和测量会复用，冻结哈希不一致时拒绝继续：','','```powershell',f'python experiments/v2/runner.py run --task {task}',f'python experiments/v2/report.py --task {task}','```','','首次准备仅在正式冻结前执行 prepare。报告脚本只读取现有记录，不重新生成、测试或测量。运行入口、任务契约与结果文件：','']
    for p in [HERE/'runner.py',HERE/'tasks.py',prep/'config.json',prep/'task.json',run/'manifest.json',run/'results.csv',run/'review/scores.json'] :lines.append('- '+link(p.name,p))
    (run/(task+'_REPORT.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    save(run/'report_provenance.json',{'source_summary_sha256':digest(run/'summary.json'),'reporting_dependencies':{name:importlib.metadata.version(name) for name in ['matplotlib','numpy','psutil']},'reporting_hashes':{p.name:digest(p) for p in [HERE/'report.py',HERE/'plots.py',HERE/'review.py']}})
    audit(task)
    return run/(task+'_REPORT.md')

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def audit(task):
    prep,run=paths(task);freeze(task);s=read(run/'summary.json');errors=[];finals=s['finals'];ws=read(prep/'workloads.json');measurements=list(run.glob('C*/measurements/*.json'))
    if len(finals)!=15:errors.append('formal implementation count')
    expected=sum(f['correct'] for f in finals)*len(ws)
    if len(measurements)!=expected:errors.append('measurement count')
    for p in measurements:
        x=read(p)
        if x['timing']['status']!='pass' or x['memory']['status']!='pass':errors.append('measurement failure '+str(p))
        if len(x['timing'].get('samples',[]))!=5:errors.append('repeat count '+str(p))
        if x['source_sha256']!=digest(p.parent.parent/'final.py'):errors.append('source mismatch '+str(p))
    for r in s['rows']:
        if r['speedup'] and not math.isclose(r['speedup'],r['c0_baseline_ns']/r['median_ns']):errors.append('speedup')
    plotted=read(run/'figures/plot_data.json')
    for g in plotted['rows']:
        factor=1e-6 if g['figure']=='runtime' else 1;field={'runtime':'median_ns','speedup':'speedup','memory':'peak_mib'}[g['figure']]
        a=next(x for x in s['aggregated'] if x['condition']==g['condition'] and x['size']==g['size'] and x['distribution']==g['distribution'])
        if not math.isclose(g['median'],a[field]*factor,rel_tol=1e-12):errors.append('plot/source discrepancy')
    for name in ['runtime','speedup','memory']:
        for ext in ['png','svg']:
            if not (run/'figures'/(task.lower()+'_'+name+'.'+ext)).exists():errors.append('missing plot')
    for f in finals:
        folder=run/f"{f['condition']}_{f['trial']}";req=read(folder/'generation_0/request.json')
        if req['messages']!=read(prep/f"prompts/{f['condition']}_{f['trial']}.json"):errors.append('prompt mismatch')
        if len(req['messages'])!=2:errors.append('initial context not fresh')
        c=read(prep/'config.json')
        for request_field,config_field in [('model','model'),('temperature','temperature'),('reasoning_effort','reasoning_effort'),('max_completion_tokens','max_tokens')]:
            if req[request_field]!=c[config_field]:errors.append('model parameter mismatch')
        expected_source=source(task,f['condition'],f['trial'])
        if f['source_id']!=(expected_source['id'] if expected_source else None):errors.append('source sample mismatch')
        if f['selected_generation']>1:errors.append('repair budget')
        if f['correct'] and (f['heldout']['total']!=len(read(prep/'heldout.json')) or f['final_dev']['total']!=len(read(prep/'dev.json'))+3):errors.append('test totals')
        raw=read(folder/f"generation_{f['selected_generation']}/response.json")
        if raw.get('model')!=c['model']:errors.append('returned model mismatch')
        if (folder/'final.py').exists():
            import re
            blocks=re.findall(r'```(?:python|py)\s*\n(.*?)```',raw['choices'][0]['message']['content'],re.S|re.I)
            if len(blocks)!=1 or (folder/'final.py').read_text(encoding='utf-8')!=blocks[0].strip()+'\n':errors.append('saved source differs from raw response')
    if len(list((run/'preliminary').glob('*/response.json')))!=5:errors.append('preliminary count')
    if any(any(read(p).get(k) is None for k in ['outside_computing','relations_fit','inspectable_action']) for p in (run/'preliminary').glob('*/review.json')):errors.append('preliminary local scores incomplete')
    scores=read(run/'review/scores.json')
    if len(scores)!=15:errors.append('score count')
    if any(x['human_reviewed'] for x in scores):errors.append('unexpected human flag in initial completion')
    save(run/'audit.json',{'status':'pass' if not errors else 'fail','errors':errors,'formal_implementations':len(finals),'correct':sum(f['correct'] for f in finals),'measurement_records':len(measurements),'raw_timing_samples':5*len(measurements),'preliminary_outputs':5,'human_review_pending':True})
    if errors:raise RuntimeError('Audit failed '+str(errors))
    save(run/'completion.json',{'status':'complete_local_pending_human','task':task,'report':str(run/(task+'_REPORT.md')),'formal_implementations':15,'correctness_counts':s['counts'],'preliminary_ratings_pending':any(read(p).get('outside_computing') is None for p in (run/'preliminary').glob('*/review.json')),'audit':'pass'})
    print(task,'report and audit complete; pending human review')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=list(TASKS));a=p.parse_args();print(make_report(a.task))
