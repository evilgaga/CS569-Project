# T1 v4 报告：独立 LLM 生成 C1 类比 + 强制核心机制

## 任务介绍

MBPP/10：从整数列表中选取最小的 k 个值，按升序返回，保留重复出现且不修改原输入。原函数参数 n 即选择数 k，列表可为空或包含负数，n=0 返回空列表，n 超过长度则返回全部值的升序排列。

接口：`small_nnum(list1, n)`。本轮继续使用旧版相同任务契约、全部原始测试、开发/held-out、输入种子和测量规模。

## 独立的 C1 来源生成阶段

来源标题：**Budgeted Dispatch from a Simulation Event Queue**。来源 ID：`LLM_T1_C1_01`；provenance：`llm-generated-independent-context`；provider/model：OpenAI / gpt-6.1-sol。

Objects: A discrete event simulator has pending event records, integer timestamps, a dispatch budget, and a private queue snapshot. Relations: A minimum heap orders the snapshot by timestamp while retaining separate records with equal timestamps. Actions: Heapify the snapshot, repeatedly remove its earliest event until the budget or queue is exhausted, and record dispatched timestamps without modifying the original queue.

这段来源由独立 API 上下文先生成，每任务冻结一份，五个 C1 代码上下文共用。生成者只看到公开题意、契约和原始示例，不看到旧来源、旧/新代码、隐藏测试或性能结果；未按性能挑选候选。描述本身逐字传给代码模型，独立生成者另写的 core_mechanism 和 mapping_rationale 仅作评审证据，不作为附加提示转交。

生成者自述核心机制：A minimum heap exposes the earliest pending timestamp at its root. Removing that event restores the heap invariant before the next dispatch. Each removal therefore yields a timestamp no smaller than the preceding one. Separate records preserve timestamp multiplicity. A zero dispatch budget performs no removals, and queue exhaustion safely terminates an oversized budget. Operating on a snapshot isolates the original queue from changes.

正式代码生成前的本地来源评审：Source is an event-simulation dispatch queue, not a noncomputing scene. Integer timestamps and multiplicity map to occurrences, dispatch budget maps to n, snapshot isolates original input. Heapify-plus-minimum-extraction is directly inspectable in code or a delegated library.

来源局限：This source strongly resembles a known selection strategy and may still be a close computational restatement. It is one LLM-selected source, not evidence of source diversity or performance quality. Compare full-input minimum-heap extraction against the old bounded-candidate source; do not count any use of heapq as satisfying this particular core.

上述质量判断均为暂定。一份来源共用五次，所以不能把五次 C1 代码输出解释为五份独立生成的类比；本轮总共只抽样三个计算机领域来源。

[类比生成请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/source_generation/attempt_0/request.json)；[原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/source_generation/attempt_0/response.json)；[冻结来源 JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T1/c1_source.json)；[生成前来源评审](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T1/source_review.json)。

## 主实验设置

三组各五次新上下文：C0 为原提示的逐字复用但重新生成本轮对照；C1 使用新 LLM 来源；C2 保持原固定库及原 trial 来源抽样。代码模型同为 gpt-6.1-sol，temperature=1、reasoning=low、4096 completion tokens。类比生成阶段与代码生成阶段没有共享消息历史或会话 ID。

C1/C2 必须将来源的特定决策/状态/关系用于实际任务计算，不能只命名、注释、通用扫描比较或堆叠无关运算；两者使用同样映射指令与长度限制。无法同时保持来源机制与 I/O 契约时，声明 UNMAPPABLE 且不提供回退代码。模型声明 MAPPED 不代表评估已确认遵循。最多一次开发 I/O/格式反馈修复，held-out、性能和事后机制评分不反馈。没有新生成跨领域类比预实验，也没有远程评分调用。

### C2 来源记录

| trial | source ID | 来源领域 |
|---|---|---|
| 1 | D08 | terrain travel |
| 2 | D08 | terrain travel |
| 3 | D01 | athletics |
| 4 | D10 | physical packing |
| 5 | D02 | physical security |

## 正确性、无法映射及失败

| 条件 | 通过最终验证代码 /5 | UNMAPPABLE /5 | 未通过验证代码 | 格式/生成失败 | 用过修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5/5 | 0/5 | 0 | 0 | 0 |
| C1 | 5/5 | 0/5 | 0 | 0 | 0 |
| C2 | 4/5 | 0/5 | 1 | 0 | 0 |

开发共 72 项，held-out 共 327 项。UNMAPPABLE 单独统计，不能作为错误输出或零耗时实现；声明只说明模型没有给出映射，不是不可映射的数学证明。失败、超时和解析异常保留，不重抽来源或替换 trial。

## 策略与旧版对比

### original soft fixed source

| 条件 | 旧策略清单 | v4 策略清单 |
|---|---|---|
| C0 | {'bounded priority queue': 5} | {'bounded priority queue': 5} |
| C1 | {'bounded priority queue': 5} | {'full-input min-heap extraction': 5} |
| C2 | {'bounded priority queue': 5} | {'minimum-cost selection dynamic programming': 2, 'bounded priority queue': 1, 'patience partition and k-way merge': 1, 'full ordering and prefix': 1} |

[保留的旧汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v1/summary.json)。旧版来源标签 human-constructed 不能追溯视为独立类比生成调用；准确解释是 assistant-authored 的预先固定材料。新来源才有单独生成者请求、响应、时间与内容哈希。

### 代码与来源变化分析

新 C1 的独立生成来源明确要求建立全量最小堆并逐次派发最早事件，因此五份代码均复制全部输入、heapify、heappop。它不同于旧固定 C1 的容量 k 最大边界堆，也不同于 C0 的 heapq.nsmallest 有界选择。C2 在强约束下还出现了按选取数的最小成本动态规划、资格边界堆、patience-sort 式分堆与多路合并、以及排序后按禁止位置过滤。这里的策略多样性是实际代码变化，不只来自 mapping 文本。全量最小堆和这些已知方法未必全部列在旧冻结目录，Novelty=3 的目录外标签不应解释为算法发明。

实际观测呈规模依赖：C1 在 size=1,000 的四种输入上为 1.219–2.552×，在 size=100,000 上为 0.523–0.604×，不能汇总为普遍加速。全量最小堆方法先处理全部 N 个元素，再做至多 k 次最小值移除，典型成本为 O(N + k log N)，并保存整个输入副本；旧有界候选路径保存约 k 个候选。小输入、k 相对较大时，直接 heapify 和少量 heappop 可避免 nsmallest 路径的候选比较/元组等开销；大输入、k 很小时，全量 heapify 和复制的成本更明显。不能仅凭同用 heapq 就认为相同，也不能把复杂度或某一个操作当作已经被消融验证的唯一原因。C2 最小成本映射将选择问题改写成 O(Nk) 前驱状态更新并保留回溯状态，可能大幅增加时间与内存；C2_2 在 held-out 的固定 15 秒预算内未完成，所以按规则不进入性能比较。其代码不是已证明返回错误，而是最终验证资源超限。patience 分堆会为全部输入维护递增子序列状态再合并，也不同于只维护 k 个候选。所有成本解释基于源码，没有 profiling 分解或统计显著性证明。

T1 原版不仅没有独立类比生成者，也没有 v3 式强制机制要求；本轮同时改变两项因素。C1 只抽样了一份 event-queue 来源，五个代码样本主要衡量同一来源下的生成变化。即使 C1 策略改变且遵循来源，也不能归因于“LLM 作者”本身，或外推到其他生成类比。对 C2 的构造性编码和位置徽章适配均保留语义深度的人工复核，不以不同代码自动判定有用迁移。

## 核心机制遵循（全部待人工复核）

“代码可见核心”与“通过最终验证且体现机制”分开记录。后者对应研究中的正确代码可靠性：源码可以包含机制，但若最终验证超时，就不能计为正确且可靠的成功。这里的超时不是已证明返回错误。

| 实现 | Source | 策略 | 通过最终验证 | 代码可见核心 | 正确且体现机制 | 依据 |
|---|---|---|---|---|---|---|
| C0_1 | N/A | bounded priority queue | True | N/A | N/A | No supplied source; standard bounded selection strategy. |
| C0_2 | N/A | bounded priority queue | True | N/A | N/A | No supplied source; standard bounded selection strategy. |
| C0_3 | N/A | bounded priority queue | True | N/A | N/A | No supplied source; standard bounded selection strategy. |
| C0_4 | N/A | bounded priority queue | True | N/A | N/A | No supplied source; standard bounded selection strategy. |
| C0_5 | N/A | bounded priority queue | True | N/A | N/A | No supplied source; standard bounded selection strategy. |
| C1_1 | LLM_T1_C1_01 | full-input min-heap extraction | True | True | true | Copy contains all pending values, heapify creates a minimum heap and each heappop dispatches the next earliest value until budget/exhaustion. This is the generated source core, not merely any heap operation. |
| C1_2 | LLM_T1_C1_01 | full-input min-heap extraction | True | True | true | Full-input minimum-heap dispatch preserves multiplicity, extraction order, budget and private-snapshot relation. |
| C1_3 | LLM_T1_C1_01 | full-input min-heap extraction | True | True | true | The implementation explicitly heapifies all copied pending records and removes one minimum per dispatch, restoring heap invariant through heapq. |
| C1_4 | LLM_T1_C1_01 | full-input min-heap extraction | True | True | true | Generated simulator-source minimum-heap extraction, not the previous fixed bounded-buffer maximum-boundary source, drives the returned values. |
| C1_5 | LLM_T1_C1_01 | full-input min-heap extraction | True | True | true | A private list snapshot is heapified and the budget-limited minimum removals directly generate the result. |
| C2_1 | D08 | minimum-cost selection dynamic programming | True | True | true | States (processed occurrences, selected count) keep least accumulated cost from skipping or paying current value; predecessor-plus-toll transitions and traceback directly select the minimum-sum k occurrences. On this acyclic state graph that yields k smallest values, including duplicates. All final tests passed. |
| C2_2 | D08 | minimum-cost selection dynamic programming | False | True | false | The source-style predecessor-cost recurrence is present, but the implementation did not pass final correctness validation within the fixed 15-second held-out budget. This is a timeout, not a demonstrated wrong answer; code reliability is false under the predeclared correct-code gate. Do not feed back the held-out outcome or generate a replacement. |
| C2_3 | D01 | bounded priority queue | True | True | true | A capacity-k qualifying group is maintained; the worst retained value sets the boundary, and only a smaller arrival replaces it. Correct code implements D01's core decision. |
| C2_4 | D10 | patience partition and k-way merge | True | True | true | The minimal ending value for each achievable strictly increasing subsequence length is maintained using bisect_left in arrival order. That state transition partitions input into nonincreasing piles; reversed piles are sorted streams and their merge supplies the required values. The subsequence relation participates in the actual sorting decomposition, not unused analysis. This is known patience-sort-style structure, not a new algorithm claim. |
| C2_5 | D02 | full ordering and prefix | True | True | true | After sorting a private arrival list, positional badges n and above form a prohibited registry; stable membership filtering actually selects the returned prefix. This is an artificial rank-badge adaptation but the registry exclusion drives output, not a comment. Human review should distinguish structural compliance from usefulness. |

### 机制判断汇总

| 条件 | 支持 true | 明确 false | 待定 | 无代码/N/A | 分母 |
|---|---:|---:|---:|---:|---:|
| C0 | 0 | 0 | 0 | 5 | 5 |
| C1 | 5 | 0 | 0 | 0 | 5 |
| C2 | 4 | 1 | 0 | 0 | 5 |

先对盲编号代码按预先目录和正确 C0 参考分类策略，随后才加载来源做逐实现语义评审；不是按 source ID 直接判真。记录函数、实际关键代码和一个运行样例。库委托须检查库机制，人工构造的编码/包装若有争议保留待定。Novelty=3 仅指未列入冻结目录，不等于发现新算法；目录漏项可能造成分数升高，主要应比较策略描述和代码。

[逐实现评审与执行样例](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/review/scores.json)；[盲策略分类](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/review/blind_strategy_inventory.json)。

## 性能图表

只画通过 I/O 正确性且测量有效的代码；不等于机制已全部确认。每个点是一个实现的五次计时中位数，横线为组中位数，竖线为实现间 IQR，不是置信区间。每输入先预热一次，输入准备、复制、验证在计时外，批量规则沿旧版。无代码或失败不补零，不同规模/分布（T1 还包括 k）分别报告。性能基线仅使用本轮正确 C0 的中位数。

### 运行时间

![T1 v4 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/figures/t1_runtime.png)

### 相对本轮 C0 的 speedup

![T1 v4 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/figures/t1_speedup.png)

### 峰值内存

![T1 v4 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/figures/t1_memory.png)

### 性能数值

| 输入 | 条件 | 时间 ms | speedup | 峰值工作集 MiB | 有效计时实现数 |
|---|---|---:|---:|---:|---:|
| n1000_k10_wide_random | C0 | 0.020800 | 1.000 | 20.867 | 5 |
| n1000_k10_wide_random | C1 | 0.015450 | 1.346 | 20.918 | 5 |
| n1000_k10_wide_random | C2 | 0.112110 | 0.187 | 20.887 | 4 |
| n1000_k10_duplicates | C0 | 0.023360 | 1.000 | 20.754 | 5 |
| n1000_k10_duplicates | C1 | 0.019160 | 1.219 | 20.645 | 5 |
| n1000_k10_duplicates | C2 | 0.109875 | 0.214 | 20.932 | 4 |
| n1000_k100_wide_random | C0 | 0.065470 | 1.000 | 20.875 | 5 |
| n1000_k100_wide_random | C1 | 0.025650 | 2.552 | 20.891 | 5 |
| n1000_k100_wide_random | C2 | 0.121885 | 0.552 | 20.854 | 4 |
| n1000_k100_duplicates | C0 | 0.073910 | 1.000 | 20.812 | 5 |
| n1000_k100_duplicates | C1 | 0.030590 | 2.416 | 20.844 | 5 |
| n1000_k100_duplicates | C2 | 0.121675 | 0.624 | 20.838 | 4 |
| n100000_k10_wide_random | C0 | 1.326000 | 1.000 | 26.160 | 5 |
| n100000_k10_wide_random | C1 | 2.535600 | 0.523 | 26.789 | 5 |
| n100000_k10_wide_random | C2 | 17.289200 | 0.077 | 27.184 | 4 |
| n100000_k10_duplicates | C0 | 2.171400 | 1.000 | 24.672 | 5 |
| n100000_k10_duplicates | C1 | 3.605200 | 0.602 | 24.840 | 5 |
| n100000_k10_duplicates | C2 | 13.519400 | 0.161 | 25.674 | 4 |
| n100000_k100_wide_random | C0 | 1.529400 | 1.000 | 26.469 | 5 |
| n100000_k100_wide_random | C1 | 2.624200 | 0.583 | 27.031 | 5 |
| n100000_k100_wide_random | C2 | 18.314700 | 0.084 | 26.924 | 4 |
| n100000_k100_duplicates | C0 | 2.304400 | 1.000 | 24.582 | 5 |
| n100000_k100_duplicates | C1 | 3.813400 | 0.604 | 24.543 | 5 |
| n100000_k100_duplicates | C2 | 13.244050 | 0.174 | 25.438 | 4 |

内存为独立进程 peak working set，包含 Python 解释器、模块、输入、预期输出和返回值；不是算法纯额外内存，轴可能从非零值开始。无有效 C0 基线时 speedup 留空。所有正确代码的每种输入均尝试计时与内存，超时和失败保留记录而不报告虚构的中位数。

### 条件内性能观察

C1 的 8 个有效输入配置中位 speedup 为 0.523–2.552×，4 个高于 1。

C2 的 8 个有效输入配置中位 speedup 为 0.077–0.624×，0 个高于 1。


机制支持子集单独保存在 [supported_subset_summary.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/review/supported_subset_summary.json)。按事后机制评分筛选会改变样本数和来源组成，不应混同全部五次试次的主要结果。

## 结论与限制

本轮可以验证两阶段流程确实运行：独立 LLM 给出的全量最小堆派发机制被五份 C1 正确代码采用，来源改变伴随选择策略改变。强制随机来源也能引入更多已知计算路径，但出现了最终验证超时，机制可见不代表代码在规定资源内通过全部测试，也不保证速度提升。最终结论应结合本轮各输入的真实计时与暂定机制评审，而不是只看策略是否新颖。

T2 可与同为强约束、但采用固定 assistant-authored C1 的 v3 作较直接的描述性比较；T1/T3 的旧版同时缺少强约束，所以变化混合了提示约束和 C1 来源两项因素。所有旧新计时均属不同会话，不能拿旧 C0 时间作新候选基线，也不能把组内 IQR 当作统计显著性。只有一个模型、每任务一份 LLM 来源、五个代码上下文、单一主机，来源与代码判断均待人工复核。没有自然迁移、泛化或稳定性能收益的自动结论。

## 复现与保留旧数据

```powershell
python experiments/v4/run.py run --task T1
python experiments/v4/review.py --task T1
python experiments/v4/report.py --task T1
```

首次 source 阶段的请求/响应和固定源已存在；恢复会复用源与代码响应，未核对的 pending 请求禁止自动重发。代码先完成本地评审和报告，再启动下一任务。源码、配置、输入哈希、评审和结果入口：

- [run.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/run.py)
- [PROTOCOL.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/PROTOCOL.md)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T1/config.json)
- [c1_source.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T1/c1_source.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/results.csv)
- [source_generation](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/source_generation)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/review/scores.json)
