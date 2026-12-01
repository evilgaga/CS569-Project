"""Evidence-grounded discussion for the T1 report; reads existing results only."""
import json
from pathlib import Path

def discussion(run):
    run=Path(run)
    summary=json.loads((run/'summary.json').read_text(encoding='utf-8'))
    aggregated={(x['workload'],x['condition']):x for x in summary['aggregated']}
    def speed(w,arm):return aggregated[w,arm]['speedup']
    def link(label,p):return f'[{label}]({(run/p).as_posix()})'
    c1_ratios=[x['speedup'] for x in summary['aggregated'] if x['condition']=='C1']
    c2_ratios=[x['speedup'] for x in summary['aggregated'] if x['condition']=='C2']
    c1_source=(run/'C1_1/final.py').read_text(encoding='utf-8')
    # Quotes remain verbatim extracts of the saved implementation.
    start=c1_source.index('    for i in range(n, len(list1)):')
    end=c1_source.index('\n\n',start)
    loop=c1_source[start:end]
    stdlib=json.loads((run/'review/stdlib_nsmallest_evidence.json').read_text(encoding='utf-8'))['code']
    assert 'top = result[0][0]' in stdlib and 'for elem in it:' in stdlib and 'if elem < top:' in stdlib
    lines=[
        '### 结果分析：代码策略、性能差异与类比体现',
        '',
        '#### C1 为什么在多数配置中比 C0 慢？',
        '',
        f"图 1–2 显示，C1 在 8 个输入配置中的 {sum(v<1 for v in c1_ratios)} 个配置上组内中位 speedup 小于 1。对于 size=100,000 的四种输入，其 speedup 为 0.432–0.554，即 C1 的运行时间约为 C0 的 1.80–2.32 倍。不过，在 size=1,000、k=100 时，随机和重复值输入分别达到 {speed('n1000_k100_wide_random','C1'):.3f}× 和 {speed('n1000_k100_duplicates','C1'):.3f}×。因此，观察结果是“大输入下 C1 明显较慢，部分小输入下更快”，而不是 C1 在任何情况下都更慢。",
        '',
        '生成代码表明，差异主要发生在同一算法家族的具体实现，而不是 C0 使用全排序、C1 使用更优复杂度的堆。五个 C0 实现全部调用 `heapq.nsmallest`；五个 C1 实现全部显式维护容量为 k 的堆，通过负值把最小堆转换为最大值边界，再将保留值排序。对本次 1<k<size 的输入，两组均使用有界选择，最坏时间量级为 O(size·log k + k·log k)，辅助存储量级为 O(k)。原始接口中的 n 在这些代码里就是 k。',
        '',
        '例如，'+link('C0_1','C0_1/final.py')+' 的核心语句是 `return nsmallest(n, list1)`。'+link('C1_1','C1_1/final.py')+' 则执行以下循环：',
        '',
        '```python',loop,'```',
        '',
        '本机 Python 标准库的 '+link('nsmallest 源码快照','review/stdlib_nsmallest_evidence.json')+' 显示，它直接迭代剩余元素，把当前边界缓存在局部变量 `top`，循环中只做 `if elem < top`；仅在替换发生后更新边界，并把替换函数绑定到局部变量。相比之下，所有 C1 版本在每个候选上都重新读取堆顶并取负；C1_1、C1_2、C1_5 还使用索引遍历并读取 `list1[i]`。C1_3、C1_4 已使用迭代器，因而索引遍历不是全部 C1 实现的共同原因。每次扫描多出的解释器层操作，是大输入上 C1 较慢的一个与源码一致的解释。',
        '',
        '这里不能简单解释为“C0 用 C，C1 用 Python”：`nsmallest` 本身也有 Python 层循环，C1 调用的 `heapq.heapify` 和 `heapq.heapreplace` 也使用堆原语。另一方面，标准库会构造带顺序编号的元组，C1 直接保存取负的整数；初始化、比较、替换及最终排序各有不同常数开销。在较小输入、较大 k 时，这些开销的相对比重改变，与 C1 在两种小规模 k=100 输入上更快的结果并不矛盾。本次没有做逐行 profiling 或逐项消融，不能把减速精确归因于某一个操作；上述是源码支持的机制解释，而不是已经验证的性能分解。',
        '',
        '从模型输出看，C1 的 source-to-target mapping 反复将“固定容量缓冲区、准入边界、较小值替换边界”对应到显式堆操作，并据此生成手写实现；C0 的计划则直接选择标准库调用。这个模式与“额外的映射要求使模型倾向于把来源机制显式展开”一致，但尚不能证明模型内部发生了怎样的推理。当前提示要求优化性能，却没有向模型提供计时反馈；最多一次修复也只依据开发测试。由于全部实现第一次就正确，没有任何实现因运行较慢而进入优化迭代。因而，能正确叙述和实现类比，并不意味着模型同时优化了 Python 的常数开销。较长的 mapping 文本和 API 生成耗时不计入代码运行时间，不能直接用它们解释图 1 的减速。',
        '',
        '#### C2 是否有稳定的性能提升？',
        '',
        f"C2 的组内中位 speedup 在 8 个输入配置间为 {min(c2_ratios):.3f}–{max(c2_ratios):.3f}×，其中 {sum(v>1 for v in c2_ratios)} 个略高于 1，{sum(v<1 for v in c2_ratios)} 个低于 1。size=100,000、k=10、宽范围随机输入上达到 {speed('n100000_k10_wide_random','C2'):.3f}×，该配置五个 C2 实现均快于该配置的 C0 中位基线；这是应当保留的局部观察。但在 size=1,000 的重复值输入上，中位 speedup 分别为 {speed('n1000_k10_duplicates','C2'):.3f}× 和 {speed('n1000_k100_duplicates','C2'):.3f}×，没有提升。对于 size=100,000、k=100，个别 C2 实现也慢于 C0 中位基线，不能把某一配置的改善推广到全部输入或全部生成。",
        '',
        '更重要的是，C2 没有生成一个可解释这种改善的新算法。五个 C2 实现与五个 C0 实现都调用同一个 `heapq.nsmallest`；C2_1–C2_4 的源码完全相同，仅增加 n=0 的提前返回。C2_5 的源码又与 C0_1、C0_2、C0_5 完全相同。在正式性能输入中，n=0 和 n>=len(list1) 的提前返回均不会触发，核心计算路径因而相同或非常接近。几行外层分支的差别不构成已证实的类比算法收益。',
        '',
        '这也意味着五次“独立生成”不等于五种独立策略：新上下文仍可能收敛到相同的标准库惯用解。图中相同源码的不同运行记录也会有差异，说明现有结果包含测量会话与系统状态的变化。固定输入和五次重复能减少一部分波动，但本次没有对同一源码进行跨会话、交错顺序的重复比较，也没有给出置信区间或显著性检验。因此，当前证据支持“C2 与 C0 大体接近，存在局部测量改善”，不足以支持“随机远领域概念带来稳定、可归因的性能提升”。若后续复测，应保留本次全部结果，对原有源码按平衡交错顺序重新测量并单独记录会话，而不是重新生成或挑选更快实现。该复测尚未执行。',
        '',
        '#### 为什么 Reliability 会变化？',
        '',
        'Reliability 评价的是“正确代码是否实现了本次提供来源的具体关系或动作”，不是正确性分数，也不是运行速度。T1 三组全部正确，而暂定 reliability 为 C1 5/5、C2 1/5；C0 没有提供来源，记为 N/A。以下解释基于已保存的逐实现 '+link('评分记录','review/scores.json')+'，这些标签仍需人工复核。',
        '',
        '| 实现 | 来源及其关键关系 | 代码中的实际行为 | 暂定 Reliability |',
        '|---|---|---|---|',
        '| C1_1–C1_5 | CS01：固定容量优先缓冲区；较小值到来时替换当前最差值 | 显式堆顶边界比较和有条件替换，最后排序 | true（5 个） |',
        '| C2_1、C2_2 | D08：从邻接前驱延伸累计旅行成本 | nsmallest 只选择现成数值，没有邻接前驱或累计成本转移 | false（2 个） |',
        '| C2_3 | D01：保留当前最快的 k 个资格名额，较快到来者替换最慢者 | nsmallest 的有界最大堆路径实现边界替换 | true（1 个） |',
        '| C2_4 | D10：保持到达顺序，选择严格递增的盒子序列 | 返回数值排序结果，不保持原始到达顺序，也不求最长递增序列 | false（1 个） |',
        '| C2_5 | D02：按禁止名单排除，并保留准入者到达顺序 | 依据数值大小选择，无禁止名单判断，输出重新排序 | false（1 个） |',
        '',
        '变化首先来自来源与任务的结构匹配程度。C1 固定使用与 top-k 选择直接吻合的缓冲区机制，所以五次输出都实现了该关系。C2 按固定种子有放回抽样，恰好抽到一个直接匹配的比赛资格来源，以及四个不包含同一完整选择机制的来源实例。两次 D08 虽来自同一个来源，仍保留为两个抽样记录；没有按结果重抽。这个 1/5 同时反映当前来源组成和模型输出，不能单独解释为模型跨领域类比能力的成功概率，更不能据此把“领域距离”与“结构匹配程度”的影响分开。',
        '',
        '原始 '+link('C2_1 映射输出','C2_1/generation_0/response.json')+' 明确写出 “Terrain adjacency and toll accumulation are not applicable”；'+link('C2_4 输出','C2_4/generation_0/response.json')+' 则指出目标不要求保留到达顺序，并允许重复值。这些输出表明，模型会保留“比较候选、决定是否选入”这类宽泛相似性，同时放弃与目标契约不符的来源约束。如此处理能保持代码正确，但按照本研究对具体关系或决策的要求，仅有通用比较或循环不足以记为 true。提示词本来也要求在来源不适合时优先满足任务契约，因此低 reliability 在这些例子中不等同于任务执行失败。',
        '',
        '另外，判定必须沿库调用检查实际实现。不能因为 C2_3 只有一行 nsmallest 就判为未使用类比，也不能因为它的说明提到资格边界就直接判为使用：本机标准库快照显示，在本次 1<k<size 的测量输入上确实存在有界堆和边界替换。例如输入 `[5, 1, 4, 0]`、k=2 时，先保留 5 和 1，再用 4 替换边界 5，用 0 替换边界 4，最终返回 `[0, 1]`。同一源码若配给 D08、D10 或 D02，缺少那些来源的特定关系，标签就可以是 false；因此 reliability 是“来源—代码”配对的属性。n=0、n=1、n>=size 等边界可能走不同快捷路径，本报告的 true 指该机制在相关一般输入路径中得到实现，而不是每条边界路径都必须执行堆替换。',
        '',
        '评分尺度本身也会影响标签。如果只把“逐个检查候选”视为充分对应，D10 或 D02 的输出可能被宽松地记为 true；当前暂定评估要求更有区分度的来源关系。人工复核应重点检查这一尺度是否对各来源一致，以及库内实现是否计入，而不是仅依据 source ID 或文字相似程度接受评分。当前本地辅助脚本针对这次有限来源使用了手工指定的对应规则，并不是可推广到任意任务的语义评估器。最终应由复核者根据来源原文、函数和执行例子确认这些判断。',
        '',
        '性能与 reliability 因此应分开解读：C1 能在代码中稳定体现来源机制，却在大输入上更慢；C2 中部分代码没有体现随机来源的特定关系，但依然正确且接近 C0 的速度。这说明在 T1 上，“来源结构出现在正确代码中”和“生成代码更快”是两个不同的研究结果。',
        '',
        '### 分析依据',
        '',
        '上文数值来自 '+link('正式 summary.json','summary.json')+' 和 '+link('逐实现结果表','results.csv')+'；机制解释来自各实现 final.py、原始生成响应和标准库快照。分析只读取现有记录，没有新生成代码、修改评分或补跑性能实验。',
        ''
    ]
    return lines
