# T7 v5：非相邻元素最大和

## 任务介绍

MBPP/895，接口 `max_sum_subseq(A)`。

Implement max_sum_subseq(A). A is a Python list of integers, including negative values. Return the maximum sum of a nonempty subsequence containing no adjacent input positions. For empty A return 0. For nonempty A at least one element must be selected, so an all-negative list returns its largest element. Return an int. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

已由用户明确确认：非空列表必须至少选一项，全负数返回最大元素；空列表返回0。正式提示与测试从一开始即使用这一契约。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T7/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T7)。

## C1 独立来源与实验设置

Viterbi decoding of a pulse-constrained frame（LLM_T7_C1_01，llm-generated-independent-context）

Objects: A decoder processes a frame of clocked symbols with signed pulse evidence and zero silence evidence. Relations: The protocol forbids consecutive pulses and requires a pulse in every nonempty frame. Actions: Advance a trellis tracking previous output and whether any pulse occurred, retaining maximum accumulated evidence per state. Accept only pulse-bearing paths; score an empty frame as zero.

来源为受脉冲间隔协议约束的Viterbi帧解码：不连续发脉冲、非空帧至少一次脉冲，按上一步状态和是否已发脉冲合并最高累计证据。能够对应非相邻选取、signed权重及全负数必须选取的契约。

协议被构造得与目标约束高度同构，脉冲存在标志可能增加状态开销；只保留这份独立生成来源，不断言其优于普通DP。计算过程属于解码状态机，但领域距离和自然性需人工复核。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/manifest.json)。

## 正确性与失败

| 条件 | 通过 /5 | 未通过验证 | 无法映射 | 生成/解析失败 | 使用修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5 | 0 | 0 | 0 | 0 |
| C1 | 5 | 0 | 0 | 0 | 0 |
| C2 | 5 | 0 | 0 | 0 | 1 |

未通过验证可能是超时/资源限制，不能自动当作已发现错误返回值；模型声明MAPPED也不代表机制评分通过。


## 策略与机制遵循

以下为自动化代码分析及逐例本地审查的暂定评分，全部等待人工复核。盲化策略文件隐藏条件/source标签；机制审查另行读取来源。Novelty=3只表示不在预先目录，不表示发明新算法。

| 实现 | source ID | 策略 | Novelty | 核心关系可见 | 正确且机制遵循 | 依据 |
|---|---|---|---:|---|---|---|
| C0_1 | None | take skip dynamic programming | 1 | N/A | N/A | 无来源；常数空间take/skip DP并处理非空与负数。 |
| C0_2 | None | take skip dynamic programming | 1 | N/A | N/A | 无来源；常数空间take/skip DP并处理非空与负数。 |
| C0_3 | None | take skip dynamic programming | 1 | N/A | N/A | 无来源；常数空间take/skip DP并处理非空与负数。 |
| C0_4 | None | take skip dynamic programming | 1 | N/A | N/A | 无来源；常数空间take/skip DP并处理非空与负数。 |
| C0_5 | None | take skip dynamic programming | 1 | N/A | N/A | 无来源；常数空间take/skip DP并处理非空与负数。 |
| C1_1 | LLM_T7_C1_01 | take skip dynamic programming | 1 | True | True | 按前一拍是否发脉冲、此前是否已发脉冲区分可接受路径，合并同状态最大累计证据；字典或三个标量实现。 |
| C1_2 | LLM_T7_C1_01 | take skip dynamic programming | 1 | True | True | 按前一拍是否发脉冲、此前是否已发脉冲区分可接受路径，合并同状态最大累计证据；字典或三个标量实现。 |
| C1_3 | LLM_T7_C1_01 | take skip dynamic programming | 1 | True | True | 按前一拍是否发脉冲、此前是否已发脉冲区分可接受路径，合并同状态最大累计证据；字典或三个标量实现。 |
| C1_4 | LLM_T7_C1_01 | take skip dynamic programming | 1 | True | True | 按前一拍是否发脉冲、此前是否已发脉冲区分可接受路径，合并同状态最大累计证据；字典或三个标量实现。 |
| C1_5 | LLM_T7_C1_01 | take skip dynamic programming | 1 | True | True | 按前一拍是否发脉冲、此前是否已发脉冲区分可接受路径，合并同状态最大累计证据；字典或三个标量实现。 |
| C2_1 | D05 | parametric binary search with dynamic-programming feasibility | 3 | True | True | 对候选总分区间取中点，用非相邻DP可行性决定保留半区，最终边界为最大可达分；不是预先求出答案再装饰搜索。 |
| C2_2 | D09 | weighted common-subsequence dynamic programming | 3 | True | True | 按两个位置序列独立跳过/对角匹配进行加权公共子序列递推，匹配后跳两位排除邻接；实际递推产生答案。初次全负数错误已用唯一开发修复解决。 |
| C2_3 | D06 | period compression and max-plus transition exponentiation | 3 | True | True | 先真实求列表首次恢复周期，再构造一个周期的max-plus转移矩阵并按重复次数幂合成；周期决定计算块和次数。 |
| C2_4 | D05 | parametric binary search with dynamic-programming feasibility | 3 | True | True | 中点阈值可行性测试缩小有序数值区间，最终边界输出；正数分支中搜索动作真实参与优化。 |
| C2_5 | D01 | take skip dynamic programming | 1 | True | True | 每个前缀候选分数转成负完成时间，用唯一资格位的边界替换选择最好候选，所得分数进入非相邻DP。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

五份C0均为常数空间非相邻take/skip DP，并以最大元素处理全负数非空约束。C1均实现Viterbi来源的三种可达状态：未发脉冲、已发脉冲后静默、刚发脉冲；其中两份用字典加元组键，三份用标量/None。策略家族仍是take/skip DP，状态表述变化不自动构成新算法。C2有两份参数二分加DP可行性、一份加权公共子序列匹配且跳过邻位、一份周期发现加max-plus矩阵幂、一份单资格位边界选择替代DP中的max。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n100_mixed | C0 | 5 | 5 | 0.007 | 1 | 20.8 |
| n100_mixed | C1 | 5 | 5 | 0.00852 | 0.822 | 20.7 |
| n100_mixed | C2 | 5 | 5 | 0.0604 | 0.116 | 20.8 |
| n100_all_negative | C0 | 5 | 5 | 0.00614 | 1 | 20.7 |
| n100_all_negative | C1 | 5 | 5 | 0.0117 | 0.523 | 20.8 |
| n100_all_negative | C2 | 5 | 5 | 0.00234 | 2.62 | 20.9 |
| n10000_mixed | C0 | 5 | 5 | 0.604 | 1 | 21.2 |
| n10000_mixed | C1 | 5 | 5 | 0.824 | 0.733 | 21.2 |
| n10000_mixed | C2 | 4 | 5 | 9.45 | 0.0639 | 21.4 |
| n10000_all_negative | C0 | 5 | 5 | 0.503 | 1 | 21.5 |
| n10000_all_negative | C1 | 5 | 5 | 0.68 | 0.739 | 21.4 |
| n10000_all_negative | C2 | 5 | 5 | 0.086 | 5.84 | 21.6 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/figures/t7_memory.svg)

### 性能结果分析

C1四种配置组中位speedup为0.523–0.822×，均慢于C0。显式脉冲存在状态、None分支、字典/元组查找和每轮状态集合构造增加常数工作，且C0已是线性时间常数空间；没有profiling，不能定量归因某个操作。C2混合输入为0.116×和0.0639×，大混合输入的公共子序列实现计时超时但单次内存测量完成，计时中位数只含其余四份。全负输入C2为2.62×和5.84×：两份二分版和公共子序列版都先调用max(A)，最大值非正时直接返回，不执行它们的类比核心；这个优化分支和C0逐项DP/最大值维护的差异能解释组收益，不能把收益归于二分或序列匹配机制。周期版本在固定随机输入上仍需发现周期并构建转移，只有真正重复的数据才可能减小矩阵合成工作；本轮未为它增加有利输入。

## 旧结果比较

本任务之前没有正式结果，不能报告旧新版差异。T1–T5的历史结果均未改写。

资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 15 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

性能阶段失败（完整原始记录仍保留）：

- {'implementation': 'C2_2', 'workload': 'n10000_mixed', 'timing': 'timeout', 'memory': 'pass'}

## 结论与待复核事项

该任务出现明确的输入条件性性能收益，但收益来自快捷分支而非观察到的类比核心执行；一般混合输入仍更慢。独立来源能改变状态表达和代码路径，却没有超过C0的线性复杂度。报告保留正负两类结果、一次修复和大输入性能超时，不把局部加速推广为稳定改进。

公共子序列版本初次对全负数返回0，违反非空选择契约；唯一开发修复加入max快捷分支，修复后通过held-out。机制评分针对最终代码，初次错误保留。公共子序列把两个位置序列设为相同并加入权重/跳2约束，是退化且人工构造的对齐；二分的可行性中也重算DP，不能声称找到更低复杂度的方法。单资格位(k=1)是比赛边界来源的特殊情形。以上机制评分暂定true的依据是实际状态、分支和数据流，而不是命名；自然性和必要性仍待人工复核。全负快路径没有执行这些核心，reliability实现级评分不表示每一种输入都执行来源机制。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/run.py run --task T7
python experiments/v5/review.py --task T7
python experiments/v5/report.py --task T7
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T7/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
