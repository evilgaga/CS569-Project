# T5 v5：在有序列表中判断值是否存在

## 任务介绍

MBPP/492，接口 `binary_search(item_list, item)`。

Implement binary_search(item_list, item). item_list is a Python list of integers sorted in nondecreasing order; duplicates and negative values are allowed. item is an integer. Return the Python bool True if item occurs in item_list, otherwise False. Empty input returns False. The original function name is retained for compatibility only: you may choose ANY search strategy; binary search is NOT required. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

按研究方案移除原题“by using binary search”策略要求，保留原函数名、升序有序输入与 bool 返回值。函数名仍可能提供策略暗示，这是残留混淆因素，不能声称完全消除了算法线索。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T5/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T5)。

## C1 独立来源与实验设置

Exact-key lookup in an ordered storage-engine index（LLM_T5_C1_01，llm-generated-independent-context）

Objects: A storage engine holds immutable index entries ordered by integer key, a requested key, and a cursor. Relations: Equal keys identify matches; every entry after the cursor has a key at least as large. Actions: Advance the cursor while keys are smaller than requested; report success on equality, otherwise report failure at a larger key or index exhaustion.

来源为有序存储索引前向游标：丢弃小于目标的条目、相等成功、遇更大键或耗尽失败。排序关系与早停可逐项映射，独立API真实生成。

描述选用顺序游标而非二分，性能不保证优于直接生成。接近查找任务的领域重述，来源丰富性有限；不据此替换或重写。T5来源提示也已移除原题显式binary search要求，函数名暗示仍保留。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/manifest.json)。

## 正确性与失败

| 条件 | 通过 /5 | 未通过验证 | 无法映射 | 生成/解析失败 | 使用修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5 | 0 | 0 | 0 | 0 |
| C1 | 5 | 0 | 0 | 0 | 0 |
| C2 | 5 | 0 | 0 | 0 | 0 |

未通过验证可能是超时/资源限制，不能自动当作已发现错误返回值；模型声明MAPPED也不代表机制评分通过。


## 策略与机制遵循

以下为自动化代码分析及逐例本地审查的暂定评分，全部等待人工复核。盲化策略文件隐藏条件/source标签；机制审查另行读取来源。Novelty=3只表示不在预先目录，不表示发明新算法。

| 实现 | source ID | 策略 | Novelty | 核心关系可见 | 正确且机制遵循 | 依据 |
|---|---|---|---:|---|---|---|
| C0_1 | None | iterative binary search | 1 | N/A | N/A | 无来源；标准迭代二分。 |
| C0_2 | None | iterative binary search | 1 | N/A | N/A | 无来源；标准迭代二分。 |
| C0_3 | None | iterative binary search | 1 | N/A | N/A | 无来源；标准迭代二分。 |
| C0_4 | None | iterative binary search | 1 | N/A | N/A | 无来源；标准迭代二分。 |
| C0_5 | None | iterative binary search | 1 | N/A | N/A | 无来源；标准迭代二分。 |
| C1_1 | LLM_T5_C1_01 | linear explicit loop | 2 | True | True | 游标按输入顺序前进，遇到第一个不小于目标的键即返回相等判定，否则耗尽失败。 |
| C1_2 | LLM_T5_C1_01 | linear explicit loop | 2 | True | True | 游标按输入顺序前进，遇到第一个不小于目标的键即返回相等判定，否则耗尽失败。 |
| C1_3 | LLM_T5_C1_01 | linear explicit loop | 2 | True | True | 游标按输入顺序前进，遇到第一个不小于目标的键即返回相等判定，否则耗尽失败。 |
| C1_4 | LLM_T5_C1_01 | linear explicit loop | 2 | True | True | 游标按输入顺序前进，遇到第一个不小于目标的键即返回相等判定，否则耗尽失败。 |
| C1_5 | LLM_T5_C1_01 | linear explicit loop | 2 | True | True | 游标按输入顺序前进，遇到第一个不小于目标的键即返回相等判定，否则耗尽失败。 |
| C2_1 | D06 | rotation-restoration membership encoding | 3 | True | True | 目标相等位形成0/1环带并追加0；首次恢复周期大于1当且仅当有1，真实旋转测试决定输出。 |
| C2_2 | D04 | iterative binary search | 1 | True | True | 区间调用通过enter/return事件嵌套，返回时核对最新帧身份并合并子调用结果，闭合次序参与计算。 |
| C2_3 | D08 | minimum-cost membership dynamic programming | 3 | True | True | 未选择/已选择两条路线保留累计最小成本，当前abs差作为入场成本；最小路线成本为0决定命中。属于人工构造的双状态路径。 |
| C2_4 | D02 | stable exclusion and count comparison | 3 | True | True | 按目标黑名单稳定过滤后计数，存活数下降决定是否存在目标。 |
| C2_5 | D10 | increasing-subsequence length difference membership | 3 | True | True | 在有序输入上分别计算原序列和删除目标后序列的严格递增长度，比较长度决定存在性；排序使最优长度可由逐个扩展得到。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C0五份均采用迭代二分，C1五份均逐键前进、在第一个不小于目标的键处判等；这是独立来源明确选择的前向游标机制，代码遵循来源同时从对数级查找变为最坏线性扫描。C2分别为旋转恢复编码、显式嵌套二分调用、双状态最低成本路线、稳定排除后的计数比较、原/删目标序列的递增长度比较。旧软提示T5三组都采用二分家族，本轮C1与多数C2发生已知策略或构造计算路径变化。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n1000_first | C0 | 5 | 5 | 0.000712 | 1 | 20.9 |
| n1000_first | C1 | 5 | 5 | 0.0002 | 3.56 | 20.8 |
| n1000_first | C2 | 5 | 5 | 0.0441 | 0.0162 | 20.8 |
| n1000_middle | C0 | 5 | 5 | 0.000807 | 1 | 20.9 |
| n1000_middle | C1 | 5 | 5 | 0.0064 | 0.126 | 20.8 |
| n1000_middle | C2 | 5 | 5 | 0.0443 | 0.0182 | 20.9 |
| n1000_last | C0 | 5 | 5 | 0.000979 | 1 | 20.8 |
| n1000_last | C1 | 5 | 5 | 0.0122 | 0.08 | 21 |
| n1000_last | C2 | 5 | 5 | 0.0578 | 0.0169 | 20.7 |
| n1000_absent | C0 | 5 | 5 | 0.00101 | 1 | 20.9 |
| n1000_absent | C1 | 5 | 5 | 0.0118 | 0.0862 | 20.9 |
| n1000_absent | C2 | 5 | 5 | 0.0579 | 0.0175 | 20.8 |
| n100000_first | C0 | 5 | 5 | 0.00515 | 1 | 26.1 |
| n100000_first | C1 | 5 | 5 | 0.00214 | 2.4 | 26.7 |
| n100000_first | C2 | 5 | 5 | 6.97 | 0.000739 | 26.8 |
| n100000_middle | C0 | 5 | 5 | 0.004 | 1 | 26.8 |
| n100000_middle | C1 | 5 | 5 | 0.6 | 0.00666 | 26.2 |
| n100000_middle | C2 | 4 | 4 | 5.81 | 0.000721 | 27.1 |
| n100000_last | C0 | 5 | 5 | 0.0048 | 1 | 26.2 |
| n100000_last | C1 | 5 | 5 | 1.19 | 0.00404 | 26.2 |
| n100000_last | C2 | 4 | 4 | 8.91 | 0.000571 | 26.5 |
| n100000_absent | C0 | 5 | 5 | 0.00423 | 1 | 26.2 |
| n100000_absent | C1 | 5 | 5 | 1.36 | 0.0031 | 26.2 |
| n100000_absent | C2 | 5 | 5 | 10.8 | 0.000392 | 26.3 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/figures/t5_memory.svg)

### 性能结果分析

C1八种配置组中位speedup范围0.003102–3.560×。 C2八种配置组中位speedup范围0.000392–0.018×。 需按查询位置分开解读：前向游标在首项命中时只检查一次，二分可能需要多次缩小范围，因此某些输入可以更快；中后部命中和大于最大值的缺失查询使游标检查许多元素，而二分仍只查看对数数量的位置。不得把首项收益概括为整体加速。C2的旋转编码会在不同标记位置发生不同数量的恢复尝试，重复的零前缀可能引入高阶比较量；过滤计数和递增长度差扫描整个列表；最低成本路径增加abs与状态比较；嵌套二分保留对数搜索，但显式事件、身份帧和返回传播增加Python对象操作。这些代码差异与可能的性能差异一致，未做profiling或消融，不声称唯一原因。性能超时原样记录，不用成功测量子集掩盖缺失。 旋转版本在100000项middle/last配置计时和内存均超时，其他测量完成；相应C2计时样本数4，其余5。

## 旧结果比较

旧版全部保留。以下为跨会话描述性比较；旧版为软机制要求/assistant固定C1，本轮同时改变提示约束和来源，不能隔离来源作者效应。性能只用各轮自身C0，不以旧C0归一化。

[旧报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/T5_REPORT.md)

| 条件 | 旧通过/5 | 新通过/5 | 旧speedup范围 | 新speedup范围 |
|---|---:|---:|---|---|
| C0 | 5 | 5 | 1–1× | 1–1× |
| C1 | 5 | 5 | 0.863–1.08× | 0.0031–3.56× |
| C2 | 5 | 5 | 0.816–0.996× | 0.000392–0.0182× |

[旧原始汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/summary.json)


资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 60 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

性能阶段失败（完整原始记录仍保留）：

- {'implementation': 'C2_1', 'workload': 'n100000_last', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_1', 'workload': 'n100000_middle', 'timing': 'timeout', 'memory': 'timeout'}

## 结论与待复核事项

本任务显示，来源由独立LLM生成、关系可映射、代码正确和性能优良是不同性质：来源可以引导出正确但最坏更慢的顺序查找，机制遵循也可以与首项特例收益和后部查询退化同时存在。应保留全部查询类型、时间与内存失败，并以本轮C0为基线评价，而不替换不利来源。

C1来源是第一份有效LLM输出，选择顺序游标不代表其经效率筛选，也不能从一份来源推断来源生成者普遍选择低效策略。T5虽然移除了题干显式binary search要求，兼容接口名仍有二分暗示；来源生成者的题干也做了相同移除。C2的双状态路径、旋转标记和递增长度差属于人工构造映射，机制确实参与判定的评分仍待人工复核；在有序输入上递增最优解退化为不同值计数，不应描述为一般无序LIS算法。嵌套版帧核对本身由程序保证，评分依据还包括实际子结果返回传播，不能仅凭push/pop关键词判真。旧新提示强度与C1内容同时改变，跨会话对比不是单因素消融。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/run.py run --task T5
python experiments/v5/review.py --task T5
python experiments/v5/report.py --task T5
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T5/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
