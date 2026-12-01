# T10 v5.1：最长严格递增子序列长度

## 任务介绍

MBPP/548，接口 `longest_increasing_subsequence(arr)`。

Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

保留严格大于语义，重复值不能延长。空输入返回0，与原参考一致。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T10/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T10)。

## C1 独立来源与实验设置

Patience-sorting pile construction（LLM_T10_C1_01，llm-generated-independent-context）

Objects: A sorting engine consumes a stream of numeric keys and maintains piles represented by their top keys. Relations: Pile tops remain ordered from smallest to largest; each pile is nonincreasing from bottom to top. Actions: For each arriving key, binary-search the leftmost top greater than or equal to it and replace that top, or append a new pile if none qualifies.

排序引擎的patience sorting分堆过程：有序堆顶、每堆自底向顶非递增，左侧首个>=当前键的堆顶被替换，否则增堆。堆数与严格递增子序列长度有已知结构对应，等值复用堆不延长。

这是非常直接的已知算法指导，描述含binary search与完整堆顶更新规则；计算机领域适配成立，但不是没有算法提示的纯比喻。可能与C0已知tails策略相同，不能将任何收益孤立归因于类比形式。第一份有效LLM来源未被替换。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/manifest.json)。

## 正确性与失败

| 条件 | 通过 /5 | 未通过验证 | 无法映射 | 生成/解析失败 | 使用修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5 | 0 | 0 | 0 | 0 |
| C1 | 5 | 0 | 0 | 0 | 0 |
| C2 | 3 | 1 | 1 | 0 | 0 |

未通过验证可能是超时/资源限制，不能自动当作已发现错误返回值；模型声明MAPPED也不代表机制评分通过。

- C2_2：code_incorrect；dev=pass，held-out=timeout。原始记录：[final.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/C2_2/final.json)
- C2_5：unmappable；dev=unmappable，held-out=not_run。原始记录：[final.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/C2_5/final.json)

## 策略与机制遵循

以下为自动化代码分析及逐例本地审查的暂定评分，全部等待人工复核。盲化策略文件隐藏条件/source标签；机制审查另行读取来源。Novelty=3只表示不在预先目录，不表示发明新算法。

| 实现 | source ID | 策略 | Novelty | 核心关系可见 | 正确且机制遵循 | 依据 |
|---|---|---|---:|---|---|---|
| C0_1 | None | patience tails and binary search | 1 | N/A | N/A | 无来源；二分维护每个可达长度的最小尾值。 |
| C0_2 | None | patience tails and binary search | 1 | N/A | N/A | 无来源；二分维护每个可达长度的最小尾值。 |
| C0_3 | None | patience tails and binary search | 1 | N/A | N/A | 无来源；二分维护每个可达长度的最小尾值。 |
| C0_4 | None | patience tails and binary search | 1 | N/A | N/A | 无来源；二分维护每个可达长度的最小尾值。 |
| C0_5 | None | patience tails and binary search | 1 | N/A | N/A | 无来源；二分维护每个可达长度的最小尾值。 |
| C1_1 | LLM_T10_C1_01 | patience tails and binary search | 1 | True | True | 有序堆顶上bisect_left寻找首个>=当前值的位置，替换或增堆，等值不增加堆数；返回堆数。 |
| C1_2 | LLM_T10_C1_01 | patience tails and binary search | 1 | True | True | 有序堆顶上bisect_left寻找首个>=当前值的位置，替换或增堆，等值不增加堆数；返回堆数。 |
| C1_3 | LLM_T10_C1_01 | patience tails and binary search | 1 | True | True | 有序堆顶上bisect_left寻找首个>=当前值的位置，替换或增堆，等值不增加堆数；返回堆数。 |
| C1_4 | LLM_T10_C1_01 | patience tails and binary search | 1 | True | True | 有序堆顶上bisect_left寻找首个>=当前值的位置，替换或增堆，等值不增加堆数；返回堆数。 |
| C1_5 | LLM_T10_C1_01 | patience tails and binary search | 1 | True | True | 有序堆顶上bisect_left寻找首个>=当前值的位置，替换或增堆，等值不增加堆数；返回堆数。 |
| C2_1 | D10 | coordinate compressed tree | 2 | True | True | 按值排名查询严格较小键的最大可达长度再加1，并写入Fenwick树；输入到达顺序和严格递增关系实际约束状态。 |
| C2_2 | D06 | encoded subsequence-length channels and rotation search | None | True | False | 先枚举可达子序列长度对应的2次幂通道，再逐距离测试所有通道恢复，返回周期的log2；机制形式可见，但held-out超时，联合reliability=false。 |
| C2_3 | D08 | coordinate compressed tree | 2 | True | True | 将每个可达前驱看作路段，排名前缀树保留最低累计成本，再付-1单位费用；负的最短费用给出最大递增长度。 |
| C2_4 | D10 | coordinate compressed tree | 2 | True | True | 每个到达值只查询更小排名上的已有展示最大长度，延长并保留最大值；Fenwick查询实际实现来源的最优展示关系。 |
| C2_5 | D06 | None | None | N/A | N/A | 模型明确声明旋转恢复只测试循环平移相等，不能直接给出严格递增子序列；拒绝先求LIS再包装周期，未输出备用代码。声明不等于数学上证明所有映射不可能。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=3/5，false=1/5，待定=0/5，N/A=1/5。

C0五份和C1五份均为bisect_left堆顶/tails策略：查找首个不小于当前值的位置并替换，必要时追加，返回长度。C1的来源机制在代码中清晰存在，但C0也自然采用同一机制，因此高reliability不建立来源造成代码的因果关系。三份正确C2均用坐标压缩Fenwick树：两份维护严格较小值的最长展示长度，一份维护-1费用的最短到达路径。另一份将可达长度编码为2次幂旋转通道并在held-out超时；最后一份明确UNMAPPABLE且无代码。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n100_random | C0 | 5 | 5 | 0.00822 | 1 | 20.7 |
| n100_random | C1 | 5 | 5 | 0.00892 | 0.922 | 20.7 |
| n100_random | C2 | 3 | 3 | 0.0528 | 0.156 | 20.8 |
| n100_descending | C0 | 5 | 5 | 0.00634 | 1 | 20.7 |
| n100_descending | C1 | 5 | 5 | 0.0058 | 1.09 | 20.8 |
| n100_descending | C2 | 3 | 3 | 0.0623 | 0.102 | 20.9 |
| n100_increasing | C0 | 5 | 5 | 0.00882 | 1 | 20.7 |
| n100_increasing | C1 | 5 | 5 | 0.00938 | 0.94 | 20.7 |
| n100_increasing | C2 | 3 | 3 | 0.0678 | 0.13 | 20.8 |
| n10000_random | C0 | 5 | 5 | 0.987 | 1 | 21.6 |
| n10000_random | C1 | 5 | 5 | 0.973 | 1.01 | 21.4 |
| n10000_random | C2 | 3 | 3 | 9.95 | 0.0992 | 21.7 |
| n10000_descending | C0 | 5 | 5 | 0.483 | 1 | 21.6 |
| n10000_descending | C1 | 5 | 5 | 0.47 | 1.03 | 21.6 |
| n10000_descending | C2 | 3 | 3 | 10.9 | 0.0442 | 22.4 |
| n10000_increasing | C0 | 5 | 5 | 1.02 | 1 | 21.6 |
| n10000_increasing | C1 | 5 | 5 | 1.01 | 1.01 | 21.7 |
| n10000_increasing | C2 | 3 | 3 | 11.3 | 0.0897 | 22.8 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/figures/t10_memory.svg)

### 性能结果分析

C1六种配置中位speedup为0.922–1.09×，同算法下有正有负，不能据此声称稳定性能改善。C2通过验证的三份为0.0442–0.156×，全部更慢；它们虽也有对数查询，但额外排序去重、排名映射和Python层Fenwick循环，相比底层bisect查找和较小tails数组有更多工作。降序输入时tails长度一直为1，而Fenwick仍需按不同值排名查询/更新，这与其大降序配置减速更大一致。大输入C2进程峰值约21.7–22.8MiB，额外排名字典/树存储与差异一致，但该指标含解释器和输入，不能当作纯算法分配。失败与无代码两份不纳入时间/内存中位数，三份幸存样本不能代表五次试验均成功。

## 旧结果比较

本任务之前没有正式结果，不能报告旧新版差异。T1–T5的历史结果均未改写。

本任务从准备、生成到评估均统一使用v5.1安全__getitem__修正版，全部条件一致；未在看到本任务代码后改变策略。

资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 15 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

## 结论与待复核事项

最后任务中，C1与C0选择同一已知高效策略，未观察到稳定加速；C2给出不同的已知树结构策略、一个资源失败和一个不强行映射的声明。结果支持把正确生成率、机制体现、策略差异和性能收益分别报告，而不是将任一项替代其余项目。

旋转通道版既扩张保存可达长度集合，又逐个整数尝试恢复距离；长度L对应最高通道2**L，搜索具有指数距离上界。held-out只记录超时，不能断言它实际停在哪一行，也没有错误返回值证据。UNMAPPABLE声明指出先求LIS再包装周期不算实质映射，原因保留且不强迫备用代码；这不是所有可能映射不存在的证明。C1来源明确给出已知分堆算法和二分动作，不能把它当作无算法指导的纯类比。全部机制/Novelty及声明合理性均待人工复核，代码级机制出现不代表模型内部确实依靠类比推理。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/evaluator_v5_1.py run --task T10
python experiments/v5/review.py --task T10
python experiments/v5/report.py --task T10
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T10/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
