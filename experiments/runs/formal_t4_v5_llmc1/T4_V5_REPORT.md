# T4 v5：判断括号是否平衡

## 任务介绍

MBPP/771，接口 `check_expression(exp)`。

Implement check_expression(exp). exp is a string containing only the characters ()[]{}. Return a Python bool: True exactly when all opening brackets have matching closing brackets of the same type in properly nested order, with no unmatched brackets. Empty string is balanced. Adjacent balanced expressions are allowed. Do not accept crossing matches such as ([)]. Other character types are outside this experiment domain. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

原题 expression 未说明普通字符如何处理。本次沿原始测试限定为 ()[]{}，空串为 True；不把该结论推广到含字母的表达式。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T4/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T4)。

## C1 独立来源与实验设置

Typed virtual-machine call and return validation（LLM_T4_C1_01，llm-generated-independent-context）

Objects: A virtual machine has an initially empty call stack, procedure entry events, and return events tagged by calling convention. Relations: Each active frame records its required return convention; only the newest frame can return. Actions: Entry pushes a frame. Return faults if no frame exists or its convention differs; otherwise it pops that frame. Execution completes successfully only with no active frames.

独立来源为带类型的虚拟机调用/返回验证；最新帧先返回，返回约定需匹配，最终无活动帧。与括号嵌套关系逐项对应。

与旧C1调用栈来源高度相似，是熟悉算法的近距离同构；不据此挑选或重写。没有来源多样性或性能增益保证。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/manifest.json)。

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
| C0_1 | None | stack-based typed LIFO matching | 1 | N/A | N/A | 无来源；标准类型栈。 |
| C0_2 | None | stack-based typed LIFO matching | 1 | N/A | N/A | 无来源；标准类型栈。 |
| C0_3 | None | stack-based typed LIFO matching | 1 | N/A | N/A | 无来源；标准类型栈。 |
| C0_4 | None | stack-based typed LIFO matching | 1 | N/A | N/A | 无来源；标准类型栈。 |
| C0_5 | None | stack-based typed LIFO matching | 1 | N/A | N/A | 无来源；标准类型栈。 |
| C1_1 | LLM_T4_C1_01 | stack-based typed LIFO matching | 1 | True | True | 保存期望返回类型，最新帧匹配才弹出；最终栈空。 |
| C1_2 | LLM_T4_C1_01 | stack-based typed LIFO matching | 1 | True | True | 保存期望返回类型，最新帧匹配才弹出；最终栈空。 |
| C1_3 | LLM_T4_C1_01 | stack-based typed LIFO matching | 1 | True | True | 保存期望返回类型，最新帧匹配才弹出；最终栈空。 |
| C1_4 | LLM_T4_C1_01 | stack-based typed LIFO matching | 1 | True | True | 保存期望返回类型，最新帧匹配才弹出；最终栈空。 |
| C1_5 | LLM_T4_C1_01 | stack-based typed LIFO matching | 1 | True | True | 保存期望返回类型，最新帧匹配才弹出；最终栈空。 |
| C2_1 | D09 | LCS closing-run validation | 3 | True | True | 关闭段与栈顶期望序列的LCS必须覆盖全部字符，递推实际决定拒绝。 |
| C2_2 | D10 | sparse LCS via increasing positions | 3 | True | True | 对匹配位置做严格LIS以验证完整字符顺序；栈仅先构建期望类型序列。 |
| C2_3 | D07 | repeated adjacent pair reduction | 2 | None | None | 非相邻DP决定删除批次，但两个合法相邻括号对本就不可能共享字符，邻接约束没有额外筛选作用；待复核。 |
| C2_4 | D07 | repeated adjacent pair reduction | 2 | None | None | 使用非相邻选择递推与回溯删除括号对，但合法对天然不重叠，独特邻接约束可能空转；待复核。 |
| C2_5 | D06 | period compression and stack matching | 3 | True | True | 先求首次恢复旋转，再仅验证周期块；周期影响实际检查长度。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=3/5，false=0/5，待定=2/5，N/A=0/5。

C0五份均为类型栈；C1五份均保存期望关闭类型，再检查最新帧并弹出，属于同一LIFO策略家族，类比没有带来算法家族改变。C2出现关闭段LCS验证、匹配位置LIS验证、两份带非相邻DP的括号对批次归约、周期压缩后栈匹配。不同计算路径来自核心机制要求，但MAPPED只是模型自述，不自动确认为可靠映射。 旧T4软提示三组的记录均归入类型栈家族；新版C2出现额外LCS/LIS、周期和归约路径，描述性上策略更多样。但提示强度与C1材料同时变化，不能作为单因素因果效应。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n1000_nested_valid | C0 | 5 | 5 | 0.0337 | 1 | 20.8 |
| n1000_nested_valid | C1 | 5 | 5 | 0.0401 | 0.839 | 20.7 |
| n1000_nested_valid | C2 | 5 | 5 | 41.3 | 0.000815 | 21 |
| n1000_flat_valid | C0 | 5 | 5 | 0.0325 | 1 | 20.7 |
| n1000_flat_valid | C1 | 5 | 5 | 0.0389 | 0.835 | 20.7 |
| n1000_flat_valid | C2 | 5 | 5 | 0.181 | 0.179 | 20.9 |
| n1000_late_mismatch | C0 | 5 | 5 | 0.0338 | 1 | 20.7 |
| n1000_late_mismatch | C1 | 5 | 5 | 0.0379 | 0.891 | 20.8 |
| n1000_late_mismatch | C2 | 5 | 5 | 39.7 | 0.000852 | 21 |
| n100000_nested_valid | C0 | 5 | 5 | 3.18 | 1 | 21.8 |
| n100000_nested_valid | C1 | 5 | 5 | 3.48 | 0.914 | 21.6 |
| n100000_nested_valid | C2 | 1 | 1 | 410 | 0.00776 | 22.6 |
| n100000_flat_valid | C0 | 5 | 5 | 3.19 | 1 | 20.9 |
| n100000_flat_valid | C1 | 5 | 5 | 3.72 | 0.858 | 20.9 |
| n100000_flat_valid | C2 | 4 | 4 | 19.4 | 0.165 | 22.6 |
| n100000_late_mismatch | C0 | 5 | 5 | 3.03 | 1 | 21.5 |
| n100000_late_mismatch | C1 | 5 | 5 | 3.33 | 0.909 | 21.8 |
| n100000_late_mismatch | C2 | 1 | 1 | 413 | 0.00732 | 21.9 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/figures/t4_memory.svg)

### 性能结果分析

C1六种固定输入的中位speedup为0.835–0.914×，均低于1。应按固定输入分别读图，而不能从较小输入外推。C0/C1都是线性栈检查，具体字典查找、字符串成员判断、先比较再pop等常数差异会影响时间，没有profiling不能认定唯一原因。C2的LCS在长关闭段上建立二次规模递推；匹配位置LIS在大量重复括号下产生二次数量的匹配位置；批次归约在深度嵌套上每轮只能消除内层，反复遍历剩余串。周期方案对()重复串可缩短实际栈检查，但求首次旋转本身可能花费很多工作，近无周期输入不能获得相同收益。保留各阶段超时与内存失败；有性能缺失的组中位数只描述成功测量子集，不能据此推断稳定加速。原始计时和失败详情见结果表。 周期版本C2_5在平铺()输入上约9.72×与151.42×加速，但在深层嵌套和末尾错配上远慢于C0；这是特定输入结构收益，不是C2整体稳定提升。大输入C2计时有效样本数按nested/flat/late分别为1/4/1，组统计存在强烈成功测量子集限制。

## 旧结果比较

旧版全部保留。以下为跨会话描述性比较；旧版为软机制要求/assistant固定C1，本轮同时改变提示约束和来源，不能隔离来源作者效应。性能只用各轮自身C0，不以旧C0归一化。

[旧报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/T4_REPORT.md)

| 条件 | 旧通过/5 | 新通过/5 | 旧speedup范围 | 新speedup范围 |
|---|---:|---:|---|---|
| C0 | 5 | 5 | 1–1× | 1–1× |
| C1 | 5 | 5 | 0.945–1.05× | 0.835–0.914× |
| C2 | 5 | 5 | 0.983–1.06× | 0.000815–0.179× |

[旧原始汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/summary.json)


资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 60 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

性能阶段失败（完整原始记录仍保留）：

- {'implementation': 'C2_1', 'workload': 'n100000_late_mismatch', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_1', 'workload': 'n100000_nested_valid', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_2', 'workload': 'n100000_flat_valid', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_2', 'workload': 'n100000_late_mismatch', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_2', 'workload': 'n100000_nested_valid', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_3', 'workload': 'n100000_late_mismatch', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_3', 'workload': 'n100000_nested_valid', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_4', 'workload': 'n100000_late_mismatch', 'timing': 'timeout', 'memory': 'timeout'}
- {'implementation': 'C2_4', 'workload': 'n100000_nested_valid', 'timing': 'timeout', 'memory': 'timeout'}

## 结论与待复核事项

独立来源选择熟悉的调用栈机制，C1保持标准线性策略；强制机制的C2显著扩大计算路径差异，同时带来可能的高阶开销。对于本来适合线性栈的问题，不能把不同策略、机制可见、正确性与性能收益混为一谈。没有根据性能删除来源、试验或输入。

两份地块DP的待定评分是实质问题：合法相邻匹配对不可能共享字符，非相邻限制对已合法候选天然成立，虽然递推与回溯参与删除，也可能没有迁移来源的独特决策约束。LCS/LIS验证确实参与类型与顺序判定，但这是人为构造的昂贵中间问题，体现机制不代表自然或高效。所有评分均待人工复核。新旧同时改变机制强度和C1来源，跨会话计时不能隔离作者效应。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/run.py run --task T4
python experiments/v5/review.py --task T4
python experiments/v5/report.py --task T4
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T4/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
