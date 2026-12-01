# T3 v4 报告：独立 LLM 生成 C1 类比 + 强制核心机制

## 任务介绍

MBPP/13：对字符串 token 列表计数，返回至多四个 (word,count) 元组，频次降序，并列按首次出现的输入位置排序；空串 token 和大小写不同的 token 分别计数。

接口：`count_common(words)`。本轮继续使用旧版相同任务契约、全部原始测试、开发/held-out、输入种子和测量规模。

## 独立的 C1 来源生成阶段

来源标题：**Network telemetry flow-accounting leaderboard**。来源 ID：`LLM_T3_C1_01`；provenance：`llm-generated-independent-context`；provider/model：OpenAI / gpt-6.1-sol。

Objects: An immutable packet trace contains opaque flow labels; an accounting table holds counters and first arrival ordinals. Relations: Labels match exactly, including case and empty labels; each arrival belongs to one flow. Actions: Scan the trace, incrementing counters and recording ordinals only upon discovery. Report at most four flows by descending traffic count, resolving ties by earliest discovery; an empty trace yields no entries.

这段来源由独立 API 上下文先生成，每任务冻结一份，五个 C1 代码上下文共用。生成者只看到公开题意、契约和原始示例，不看到旧来源、旧/新代码、隐藏测试或性能结果；未按性能挑选候选。描述本身逐字传给代码模型，独立生成者另写的 core_mechanism 和 mapping_rationale 仅作评审证据，不作为附加提示转交。

生成者自述核心机制：A telemetry collector aggregates repeated flow identifiers into per-flow accounting records. Each record retains both accumulated traffic and its discovery ordinal. A reporting stage orders records using traffic as the primary priority and discovery order as the secondary priority, then limits the report to four records. Collection reads but does not alter the trace.

正式代码生成前的本地来源评审：Network telemetry flow accounting is a computing source. Each packet belongs to one exact flow label, counters update per arrival, first ordinal is fixed on discovery, and reporting uses the stated count/arrival priority. The immutable trace maps coherently to token input.

来源局限：The source is close to the target word-counting operation and to the old fixed event-category counter source. It may be a renamed computational restatement rather than a deep analogy. First valid response remains included, not resampled for novelty or performance; one source is shared by five C1 code contexts.

上述质量判断均为暂定。一份来源共用五次，所以不能把五次 C1 代码输出解释为五份独立生成的类比；本轮总共只抽样三个计算机领域来源。

[类比生成请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/source_generation/attempt_0/request.json)；[原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/source_generation/attempt_0/response.json)；[冻结来源 JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T3/c1_source.json)；[生成前来源评审](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T3/source_review.json)。

## 主实验设置

三组各五次新上下文：C0 为原提示的逐字复用但重新生成本轮对照；C1 使用新 LLM 来源；C2 保持原固定库及原 trial 来源抽样。代码模型同为 gpt-6.1-sol，temperature=1、reasoning=low、4096 completion tokens。类比生成阶段与代码生成阶段没有共享消息历史或会话 ID。

C1/C2 必须将来源的特定决策/状态/关系用于实际任务计算，不能只命名、注释、通用扫描比较或堆叠无关运算；两者使用同样映射指令与长度限制。无法同时保持来源机制与 I/O 契约时，声明 UNMAPPABLE 且不提供回退代码。模型声明 MAPPED 不代表评估已确认遵循。最多一次开发 I/O/格式反馈修复，held-out、性能和事后机制评分不反馈。没有新生成跨领域类比预实验，也没有远程评分调用。

### C2 来源记录

| trial | source ID | 来源领域 |
|---|---|---|
| 1 | D07 | agriculture |
| 2 | D06 | decorative crafts |
| 3 | D04 | packaging |
| 4 | D09 | cooking |
| 5 | D03 | elections |

## 正确性、无法映射及失败

| 条件 | 通过最终验证代码 /5 | UNMAPPABLE /5 | 未通过验证代码 | 格式/生成失败 | 用过修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5/5 | 0/5 | 0 | 0 | 0 |
| C1 | 5/5 | 0/5 | 0 | 0 | 0 |
| C2 | 4/5 | 0/5 | 1 | 0 | 0 |

开发共 79 项，held-out 共 308 项。UNMAPPABLE 单独统计，不能作为错误输出或零耗时实现；声明只说明模型没有给出映射，不是不可映射的数学证明。失败、超时和解析异常保留，不重抽来源或替换 trial。

## 策略与旧版对比

### original soft fixed source

| 条件 | 旧策略清单 | v4 策略清单 |
|---|---|---|
| C0 | {'Counter most_common': 5} | {'counting and bounded top-four selection': 5} |
| C1 | {'Counter most_common': 3, 'dictionary count and bounded heap selection': 2} | {'counting and bounded top-four selection': 5} |
| C2 | {'dictionary count and bounded heap selection': 3, 'Counter most_common': 2} | {'nonadjacent-plot dynamic programming ranking': 1, 'period discovery and scaled frequency counting': 1, 'counting and divide-and-conquer top-four merge': 1, 'LCS-derived frequency counting': 1, 'counting and bounded top-four selection': 1} |

[保留的旧汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/summary.json)。旧版来源标签 human-constructed 不能追溯视为独立类比生成调用；准确解释是 assistant-authored 的预先固定材料。新来源才有单独生成者请求、响应、时间与内容哈希。

### 代码与来源变化分析

独立来源生成者选择网络遥测流量账本：逐项累计流标签计数，记录首次到达位置，再选前四名。五份 C1 均显式维护 [计数, 首次位置]，以 heapq.nsmallest 按负计数和首次位置选择；五份 C0 均为 Counter.most_common(4)。两者仍属于计数加有限选择的已知策略家族，具体实现不同。C2 出现非相邻地块 DP、周期发现后缩放计数、嵌套子问题关闭时合并前四名、用 LCS 求频数和投票计数。LCS 版本开发测试通过但 held-out 超时；不能据此断言它返回了错误结果。

C1 四种固定输入的中位 speedup 为 0.361–0.514×，均慢于本轮 C0。C1 在 Python 层显式遍历、更新可变计数记录并保存首次序号，C0 使用 Counter 的优化计数路径；这些代码差异与减速一致，但没有 profiling 或逐项消融，不能认定唯一原因。来源要求的首次出现关系也可以通过插入顺序表达，不能说来源必然要求显式序号；这是本轮模型选择的实现。通过验证的四份 C2 中位 speedup 为 0.098–0.366×，均无性能收益。周期实现的独立事后检查显示四个原定输入的最短恢复周期均等于全长，重复倍数均为 1，因而这些输入没有提供压缩计数的机会，却承担周期发现开销。检查还对 3279 个短序列以独立周期 oracle 核对了频数缩放关系。未因此修改输入；该观察不能推广为周期数据上也没有收益。

所有机制评分仍待人工复核。地块 DP 显式使用相邻不能同时取的递推，却用零收益间隔把所有真实词项隔开，使邻接约束不再限制真实候选；其核心是否被实质保留记为待定，不计成功。嵌套版本的关闭动作实际触发子结果合并，周期版本实际影响计数路径，投票版本实际累计计数，暂定为体现机制。LCS 版本代码中存在核心递推，但因最终验证超时，正确代码机制 reliability 为 false。旧新版同时改变了强制机制提示和 C1 来源，不能归因于来源作者；五次代码生成共享同一份来源，也不能估计来源生成质量的分布。跨会话计时只以各自本轮 C0 归一化，四份通过的 C2 性能是条件性结果，排除超时者可能使其显得更有利。

## 核心机制遵循（全部待人工复核）

“代码可见核心”与“通过最终验证且体现机制”分开记录。后者对应研究中的正确代码可靠性：源码可以包含机制，但若最终验证超时，就不能计为正确且可靠的成功。这里的超时不是已证明返回错误。

| 实现 | Source | 策略 | 通过最终验证 | 代码可见核心 | 正确且体现机制 | 依据 |
|---|---|---|---|---|---|---|
| C0_1 | N/A | counting and bounded top-four selection | True | N/A | N/A | No source supplied; Counter plus bounded top-four reporting. |
| C0_2 | N/A | counting and bounded top-four selection | True | N/A | N/A | No source supplied; Counter plus bounded top-four reporting. |
| C0_3 | N/A | counting and bounded top-four selection | True | N/A | N/A | No source supplied; Counter plus bounded top-four reporting. |
| C0_4 | N/A | counting and bounded top-four selection | True | N/A | N/A | No source supplied; Counter plus bounded top-four reporting. |
| C0_5 | N/A | counting and bounded top-four selection | True | N/A | N/A | No source supplied; Counter plus bounded top-four reporting. |
| C1_1 | LLM_T3_C1_01 | counting and bounded top-four selection | True | True | true | Each exact flow label owns [count, first ordinal]; only discovery stores an ordinal, later arrivals increment count. The report uses count descending then ordinal ascending and takes four. This explicitly realizes generated telemetry-source state and ordering. |
| C1_2 | LLM_T3_C1_01 | counting and bounded top-four selection | True | True | true | Per-label counters and discovery ordinals remain distinct stored state, and bounded reporting respects both priorities. |
| C1_3 | LLM_T3_C1_01 | counting and bounded top-four selection | True | True | true | The immutable trace is scanned and labels update their count without replacing first discovery; reporting uses the source's two-level order. |
| C1_4 | LLM_T3_C1_01 | counting and bounded top-four selection | True | True | true | Count/discovery accounting records and nsmallest ranking implement the telemetry leaderboard, even though the algorithm family remains counting plus bounded selection. |
| C1_5 | LLM_T3_C1_01 | counting and bounded top-four selection | True | True | true | The source's explicit first-arrival state is recorded only on new labels and directly participates in final priority comparisons. |
| C2_1 | D07 | nonadjacent-plot dynamic programming ranking | True | 待定 | 待定 | Borderline: the code really evaluates skip-versus-plant using one_back/two_back and a planting budget, but zero-valued separators make all positive word plots mutually nonadjacent. The distinctive adjacency constraint is therefore nonbinding at the optimum; it is unclear whether this is meaningful source transfer or an artificial removal of the core restriction. Preserve as pending, not automatic true from DP syntax. |
| C2_2 | D06 | period discovery and scaled frequency counting | True | True | true | Z matches on doubled tokens identify the first positive rotation restoring the complete sequence; its period defines the block that is actually counted and the repetition multiplier. This is task-relevant periodic compression, not a decorative loop. On aperiodic data period=N, so correctness remains but no compression benefit arises. |
| C2_3 | D04 | counting and divide-and-conquer top-four merge | True | True | true | Ranking subproblems are nested containers. Explicit open/identity-matched close events enforce child completion before parent closure; each closure computes a merge of child top-four results. The nesting schedule participates in real result dataflow, unlike an unused validation stack. It is a constructed evaluation tree and remains a provisional semantic judgment. |
| C2_4 | D09 | LCS-derived frequency counting | False | True | false | The LCS recurrence against a repeated-target sequence really computes a frequency, but the implementation timed out in the fixed 15-second held-out suite. This is failure to finish final validation, not an observed wrong value; correct-and-mechanism reliability is false under the resource gate while core relation presence is recorded separately. |
| C2_5 | D03 | counting and bounded top-four selection | True | True | true | Each occurrence increments one category tally, discovery order breaks equal-tally ties, and top four candidates are reported, matching D03's ballot mechanism. |

### 机制判断汇总

| 条件 | 支持 true | 明确 false | 待定 | 无代码/N/A | 分母 |
|---|---:|---:|---:|---:|---:|
| C0 | 0 | 0 | 0 | 5 | 5 |
| C1 | 5 | 0 | 0 | 0 | 5 |
| C2 | 3 | 1 | 1 | 0 | 5 |

先对盲编号代码按预先目录和正确 C0 参考分类策略，随后才加载来源做逐实现语义评审；不是按 source ID 直接判真。记录函数、实际关键代码和一个运行样例。库委托须检查库机制，人工构造的编码/包装若有争议保留待定。Novelty=3 仅指未列入冻结目录，不等于发现新算法；目录漏项可能造成分数升高，主要应比较策略描述和代码。

[逐实现评审与执行样例](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/review/scores.json)；[盲策略分类](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/review/blind_strategy_inventory.json)。

## 性能图表

只画通过 I/O 正确性且测量有效的代码；不等于机制已全部确认。每个点是一个实现的五次计时中位数，横线为组中位数，竖线为实现间 IQR，不是置信区间。每输入先预热一次，输入准备、复制、验证在计时外，批量规则沿旧版。无代码或失败不补零，不同规模/分布（T1 还包括 k）分别报告。性能基线仅使用本轮正确 C0 的中位数。

### 运行时间

![T3 v4 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/figures/t3_runtime.png)

### 相对本轮 C0 的 speedup

![T3 v4 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/figures/t3_speedup.png)

### 峰值内存

![T3 v4 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/figures/t3_memory.png)

### 性能数值

| 输入 | 条件 | 时间 ms | speedup | 峰值工作集 MiB | 有效计时实现数 |
|---|---|---:|---:|---:|---:|
| n1000_few_words | C0 | 0.040380 | 1.000 | 20.965 | 5 |
| n1000_few_words | C1 | 0.083630 | 0.483 | 20.934 | 5 |
| n1000_few_words | C2 | 0.117510 | 0.346 | 21.148 | 4 |
| n1000_many_words | C0 | 0.054630 | 1.000 | 20.949 | 5 |
| n1000_many_words | C1 | 0.124150 | 0.440 | 20.930 | 5 |
| n1000_many_words | C2 | 0.558905 | 0.098 | 21.129 | 4 |
| n100000_few_words | C0 | 4.268400 | 1.000 | 28.559 | 5 |
| n100000_few_words | C1 | 8.296300 | 0.514 | 28.012 | 5 |
| n100000_few_words | C2 | 12.152600 | 0.366 | 28.115 | 4 |
| n100000_many_words | C0 | 5.170500 | 1.000 | 29.906 | 5 |
| n100000_many_words | C1 | 14.339900 | 0.361 | 30.543 | 5 |
| n100000_many_words | C2 | 21.092300 | 0.245 | 30.572 | 4 |

内存为独立进程 peak working set，包含 Python 解释器、模块、输入、预期输出和返回值；不是算法纯额外内存，轴可能从非零值开始。无有效 C0 基线时 speedup 留空。所有正确代码的每种输入均尝试计时与内存，超时和失败保留记录而不报告虚构的中位数。

### 条件内性能观察

C1 的 4 个有效输入配置中位 speedup 为 0.361–0.514×，0 个高于 1。

C2 的 4 个有效输入配置中位 speedup 为 0.098–0.366×，0 个高于 1。


机制支持子集单独保存在 [supported_subset_summary.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/review/supported_subset_summary.json)。按事后机制评分筛选会改变样本数和来源组成，不应混同全部五次试次的主要结果。

## 结论与限制

本轮独立 LLM 来源使 C1 出现统一的显式账本实现，但没有跨越原有策略家族，也没有带来性能改善。强制机制要求扩大了 C2 的计算路径差异，同时引入额外开销和一个最终验证超时；没有证据支持 C2 稳定加速。是否包含来源动作、动作是否实质约束计算、是否正确且在预算内完成、是否高效应分别报告。

T2 可与同为强约束、但采用固定 assistant-authored C1 的 v3 作较直接的描述性比较；T1/T3 的旧版同时缺少强约束，所以变化混合了提示约束和 C1 来源两项因素。所有旧新计时均属不同会话，不能拿旧 C0 时间作新候选基线，也不能把组内 IQR 当作统计显著性。只有一个模型、每任务一份 LLM 来源、五个代码上下文、单一主机，来源与代码判断均待人工复核。没有自然迁移、泛化或稳定性能收益的自动结论。

## 复现与保留旧数据

```powershell
python experiments/v4/run.py run --task T3
python experiments/v4/review.py --task T3
python experiments/v4/report.py --task T3
```

首次 source 阶段的请求/响应和固定源已存在；恢复会复用源与代码响应，未核对的 pending 请求禁止自动重发。代码先完成本地评审和报告，再启动下一任务。源码、配置、输入哈希、评审和结果入口：

- [run.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/run.py)
- [PROTOCOL.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/PROTOCOL.md)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T3/config.json)
- [c1_source.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T3/c1_source.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/results.csv)
- [source_generation](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/source_generation)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/review/scores.json)
