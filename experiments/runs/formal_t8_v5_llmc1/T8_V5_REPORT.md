# T8 v5：网格最小成本路径

## 任务介绍

MBPP/1，接口 `min_cost(cost, m, n)`。

Implement min_cost(cost, m, n). cost is a nonempty rectangular list of lists of integers (negative entries allowed). m,n are valid zero-based destination indices. Start at (0,0), reach (m,n), moving one cell right, down, or diagonally down-right. Return the minimum sum of all visited cell costs, including both endpoints. Cells outside the destination rectangle cannot be visited on a valid path. Return an int, not the path. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

保留原测试和参考实现的右、下、右下对角三种移动；非方阵和非末尾目的地有效。原参考固定3×3数组是实现限制，不是输入契约。负成本下依赖仍无环。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T8/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T8)。

## C1 独立来源与实验设置

Minimum-weight acceptance in an acyclic weighted automaton（LLM_T8_C1_01，llm-generated-independent-context）

Objects: An acyclic weighted automaton contains states, directed transitions, an initial state, and an accepting state; each state carries a signed charge. Relations: A run follows transitions and accumulates charges for every entered state, including initialization. Actions: Trim states irrelevant to acceptance, process remaining states topologically, and retain each state's cheapest incoming accumulated charge plus its own charge.

加权无环自动机的最小权接受路径：状态带signed费用、包括起点费用，按拓扑顺序合并最便宜前驱并加本状态费用。与网格三种有向移动的依赖关系对应，允许负费用而无需Dijkstra假设。

属于熟悉的DAG动态规划同构，自动机结构未必需显式构建。来源的裁剪动作应对应目的地矩形限制；不假设它能改善已有滚动数组DP。首份有效来源保留。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/manifest.json)。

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
| C0_1 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；滚动行最短路径DP，部分实现转置以沿较短维度存储。 |
| C0_2 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；滚动行最短路径DP，部分实现转置以沿较短维度存储。 |
| C0_3 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；滚动行最短路径DP，部分实现转置以沿较短维度存储。 |
| C0_4 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；滚动行最短路径DP，部分实现转置以沿较短维度存储。 |
| C0_5 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；滚动行最短路径DP，部分实现转置以沿较短维度存储。 |
| C1_1 | LLM_T8_C1_01 | rolling row dynamic programming | 1 | True | True | 只遍历目的地矩形，行序是合法拓扑序；每状态取三个有效前驱最小累计费用再加当前signed费用。 |
| C1_2 | LLM_T8_C1_01 | rolling row dynamic programming | 1 | True | True | 只遍历目的地矩形，行序是合法拓扑序；每状态取三个有效前驱最小累计费用再加当前signed费用。 |
| C1_3 | LLM_T8_C1_01 | rolling row dynamic programming | 1 | True | True | 只遍历目的地矩形，行序是合法拓扑序；每状态取三个有效前驱最小累计费用再加当前signed费用。 |
| C1_4 | LLM_T8_C1_01 | rolling row dynamic programming | 1 | True | True | 只遍历目的地矩形，行序是合法拓扑序；每状态取三个有效前驱最小累计费用再加当前signed费用。 |
| C1_5 | LLM_T8_C1_01 | rolling row dynamic programming | 1 | True | True | 只遍历目的地矩形，行序是合法拓扑序；每状态取三个有效前驱最小累计费用再加当前signed费用。 |
| C2_1 | D07 | exhaustive path recursion | 2 | True | True | 枚举右/下骨架路径，把可被对角线替代的转弯顶点作为有收益地块；非相邻删除DP实际限制可合并的边，决定路径费用。 |
| C2_2 | D05 | parametric binary search with grid dynamic programming | 3 | True | True | 在有序预算区间取中点，最大剩余预算网格DP判定最终可达费用是否在限额内，并缩小半区；负费用不会错误提前剪枝。 |
| C2_3 | D01 | rolling row dynamic programming | 1 | True | True | 每格把可达前驱到达费用作为参赛时间，k=1资格边界逐次替换较慢者；保留费用作为该格最优。 |
| C2_4 | D03 | rolling row dynamic programming | 1 | True | None | 成本被人为转换成baseline-cost+1的票数，每类别仅一个合成批次，tally累计和max决定胜者；是否保留了实质单位投票累积，而非单调重编码比较，待人工复核。 |
| C2_5 | D08 | rolling row dynamic programming | 1 | True | True | 沿前驱最低费用扩展并支付本格费用，滚动数组直接实现地形旅行源。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=4/5，false=0/5，待定=1/5，N/A=0/5。

C0五份均使用较短维度滚动数组，并通过transposed条件选择cost[i][j]或cost[j][i]；C1五份也为滚动行DP，但沿原列方向直接索引，未构造显式自动机。拓扑最小费用合并已实质实现来源，不要求把变量命名为state。C2分别为右/下骨架枚举加非相邻转弯删除、预算阈值二分加剩余预算DP、单资格位前驱筛选、成本编码为票数的前驱选择、普通地形最短路DP。后两类前驱比较的包装没有自动改变全局DP策略家族。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n10_positive | C0 | 5 | 5 | 0.0106 | 1 | 20.9 |
| n10_positive | C1 | 5 | 5 | 0.00884 | 1.2 | 20.7 |
| n10_positive | C2 | 5 | 5 | 0.0737 | 0.144 | 20.8 |
| n10_mixed | C0 | 5 | 5 | 0.0112 | 1 | 20.7 |
| n10_mixed | C1 | 5 | 5 | 0.00942 | 1.19 | 20.8 |
| n10_mixed | C2 | 5 | 5 | 0.074 | 0.151 | 20.8 |
| n100_positive | C0 | 5 | 5 | 0.875 | 1 | 21 |
| n100_positive | C1 | 5 | 5 | 0.789 | 1.11 | 20.9 |
| n100_positive | C2 | 4 | 4 | 8.23 | 0.107 | 20.9 |
| n100_mixed | C0 | 5 | 5 | 0.873 | 1 | 21 |
| n100_mixed | C1 | 5 | 5 | 0.783 | 1.12 | 21 |
| n100_mixed | C2 | 4 | 4 | 6.47 | 0.148 | 21 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/figures/t8_memory.svg)

### 性能结果分析

C1四种固定输入的中位speedup为1.11–1.20×，本轮均高于1。C0为压缩任意矩形的存储，逐格多一次转置条件索引；C1使用固定列方向且部分实现把边界循环分开，代码常数成本更低的解释与观测一致，但没有消融或profiling，不能证明由自动机机制本身造成加速。两组同为O(mn)时间，在本轮方阵输入上的滚动长度也相同，峰值进程内存约20.7–21.0MiB，解释器/输入占比大，微小差异不宜作强结论。C2组中位speedup为0.107–0.151×；大方阵只有四份有有效计时，枚举骨架版计时/内存均超时。枚举路径数按组合数增长，内部非相邻DP不能消除外层指数枚举；预算二分重复计算网格，资格函数/生成器和人工票数字典也增加操作。

## 旧结果比较

本任务之前没有正式结果，不能报告旧新版差异。T1–T5的历史结果均未改写。

资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 15 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

性能阶段失败（完整原始记录仍保留）：

- {'implementation': 'C2_1', 'workload': 'n100_mixed', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_1', 'workload': 'n100_positive', 'timing': 'timeout', 'memory': 'timeout'}

## 结论与待复核事项

本轮C1出现一致但有限的常数层面加速，并没有改变动态规划家族；C2展示了真实的结构迁移也可能产生指数开销。应保留这个有利结果与其他任务的减速结果，同时区分机制执行、实现简化、输入形状和普遍性能结论。

性能只测10×10及100×100方阵，不覆盖C0转置优化可能节省内存的宽矩形；正确性测试包含矩形与非末尾目的地，但正确不代表该形状已测性能。不得将本轮约10–20%的描述性收益解释为统计显著或普遍算法改进。票数版只有每候选一个人为合成批次：它保留了显式tally与最大票数选择，但是否实质迁移单位投票累计而非重标成本比较待定，reliability不计成功。非相邻转弯版约束是真实的：同时删除相邻转弯会形成不允许的跨格移动，与T4天然不重叠候选不同，故暂定遵循；虽正确性通过，性能规模上仍失败。全部评分待人工复核。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/run.py run --task T8
python experiments/v5/review.py --task T8
python experiments/v5/report.py --task T8
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T8/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
