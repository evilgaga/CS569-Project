# T4 实验报告：判断括号是否平衡（MBPP/771）

## 任务介绍

本任务要求检查三类括号是否按正确类型和嵌套次序配对。

原始题目：

> Write a function to check if the given expression is balanced or not.

函数接口：`check_expression(exp)`。

### 输入输出与边界

Implement check_expression(exp). exp is a string containing only the characters ()[]{}. Return a Python bool: True exactly when all opening brackets have matching closing brackets of the same type in properly nested order, with no unmatched brackets. Empty string is balanced. Adjacent balanced expressions are allowed. Do not accept crossing matches such as ([)]. Other character types are outside this experiment domain. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

任务语义核对：原题 expression 未说明普通字符如何处理。本次沿原始测试限定为 ()[]{}，空串为 True；不把该结论推广到含字母的表达式。

示例：`check_expression('{()}[{}]') is True; check_expression('([)]') is False`。

## 实验设置

C0 Direct Generation、C1 In-domain Analogy、C2 Random Distant Concept，每组五次独立新上下文生成，共 15 个实现。相同任务、示例、统一约束与输出格式；C1/C2 使用相同映射指令和 45–65 词的来源描述，C2 沿用 T1 时已固定的十任务抽样记录，不重抽。

模型与参数沿用 T1：OpenAI / gpt-6.1-sol，temperature=1，reasoning=low，max_completion_tokens=4096。最多一次仅依据开发反馈的修复；最终 held-out 不反馈给模型。API 临时失败最多尝试三次，累计保守预算预留上限 $10。所有试跑与正式结果分离。

配置版本：`t4-v2`；正式冻结时间：2026-11-26T22:07:43.574608+00:00。来源、测试、测量输入、执行顺序及引擎哈希均已冻结。

### C1 与 C2 来源

**C1（人工构建，计算机领域）**：Objects: function calls, call types, pending return records, and completion events. Relations: the most recently started unfinished call must complete before an enclosing call; each completion event must match its call type. Actions: save each new call record, compare each completion against the latest pending record, reject mismatches, and accept only when no unfinished calls remain.

| C2 trial | Source ID | 来源领域 |
|---|---|---|
| 1 | D09 | cooking |
| 2 | D10 | physical packing |
| 3 | D07 | agriculture |
| 4 | D07 | agriculture |
| 5 | D06 | decorative crafts |

## 正确性

| 条件 | 通过 / 5 | 正式实现 | 使用一次修复的实现 |
|---|---:|---:|---:|
| C0 | 5/5 | 5 | 0 |
| C1 | 5/5 | 5 | 0 |
| C2 | 5/5 | 5 | 0 |

开发检查共 85 项（包含全部原始 MBPP 测试），held-out 315 项。独立 oracle 的 5461 个小规模穷举交叉检查通过。输出类型和不修改输入约束均执行检查。失败实现保留在 implementation_results.json 与结果表中，不进行性能比较。

## 性能

每个点代表一个正确实现；实现内运行时间为五次计时的中位数。不同形状代表不同输入配置，粗横线为各组中位数，误差线为五个实现间的第 25–75 百分位范围（IQR），不是置信区间。每个输入先预热一次；输入生成、复制与结果检查不计入运行时间。小任务使用固定批量调用规则，所有条件一致。

### 运行时间

![T4 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/figures/t4_runtime.png)

图 1：每次函数调用的 ms，越低越好；对数纵轴，各规模共享范围，保留全部测量点。

### 相对 C0 的 speedup

![T4 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/figures/t4_speedup.png)

图 2：同一输入下 speedup = 正确 C0 实现的运行时间中位数 / 当前实现时间。1× 虚线之上更快，之下更慢。C0 个别点可以偏离 1，中位数为 1；不同输入不合并。差异跨度极大时使用对数纵轴。

### 峰值内存

![T4 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/figures/t4_memory.png)

图 3：独立子进程的峰值工作集（MiB），包含解释器、模块、输入、预期输出和返回值；不是纯算法额外内存。纵轴按数据范围展示，不应把点到轴底部的高度视为从零起算的比例。

### 结果分析

#### C1 相对 C0 的表现

在本次 6 个输入配置中，C1 的组内中位 speedup 范围为 0.945–1.047×；其中 4 个大于 1，2 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'stack-based typed LIFO matching': 5}；C1 为 {'stack-based typed LIFO matching': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：nested_valid = 1.033×；flat_valid = 1.014×；late_mismatch = 1.047×。

size=100,000：nested_valid = 0.945×；flat_valid = 1.001×；late_mismatch = 0.998×。
#### C2 相对 C0 的表现

在本次 6 个输入配置中，C2 的组内中位 speedup 范围为 0.983–1.057×；其中 5 个大于 1，1 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'stack-based typed LIFO matching': 5}；C2 为 {'stack-based typed LIFO matching': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：nested_valid = 1.057×；flat_valid = 1.020×；late_mismatch = 1.001×。

size=100,000：nested_valid = 0.983×；flat_valid = 1.004×；late_mismatch = 1.018×。

#### 结合生成代码与 LLM 输出解释

实际 15 个实现全部使用 Python list 栈、类型字典和 append/pop，未出现递归或反复字符串替换。C0_4 先判断字符是否属于闭括号字典，其他实现主要先判断是否属于开括号字符串；部分代码仅初始化语句顺序、引号风格不同。多份跨条件代码在规范化后完全相同。因而本次没有观察到类比引入另一种算法或更低复杂度；小幅性能差异不能用“栈 vs 非栈”解释。三类输入的开闭序列和深度相同地作用于各组，应先看同一输入内散点，再讨论分支或会话变化。C1 即使可靠体现了 LIFO 来源，也可能只是重述 C0 已使用的结构；C2 的代码虽也正确使用栈，却没有体现实际抽中的菜谱、递增盒子、种植或图案轮盘机制，不能因为“存在栈”就记为使用那些来源。

T4 的常见正确实现都用类型匹配的 LIFO 状态，扫描成本通常为 O(size)，但扫描路径不同：字典查找、每字符的 in 判断、append/pop、是否维护预期闭括号、是否提前做长度判断都会改变常数。nested_valid 的最大栈深度约为输入长度的一半，flat_valid 的最大深度只有一；两者内存不应混为一谈。late_mismatch 特意把错误放在最后，避免只测到第一个字符就退出而夸大速度。若代码用反复替换相邻配对，则深嵌套会反复扫描，应与栈扫描区分。总进程内存包含解释器基线，不能从微小 MiB 差异推导精确的栈对象大小。

下列是实际生成的代表代码片段，完整实现和原始计划分别保存在相应 final.py 与 generation_*/response.json；代码中的库调用也属于需要检查的实际策略。

[C0_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/C0_1/final.py)

```python
def check_expression(exp):
    stack = []
    matching = {')': '(', ']': '[', '}': '{'}

    for bracket in exp:
        if bracket in '([{':
            stack.append(bracket)
        elif not stack or stack.pop() != matching[bracket]:
            return False

    return not stack
```

[C1_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/C1_1/final.py)

```python
def check_expression(exp):
    stack = []
    matching = {')': '(', ']': '[', '}': '{'}

    for bracket in exp:
        if bracket in '([{':
            stack.append(bracket)
        elif not stack or stack.pop() != matching[bracket]:
            return False

    return not stack
```

[C2_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/C2_1/final.py)

```python
def check_expression(exp):
    matching = {')': '(', ']': '[', '}': '{'}
    stack = []

    for bracket in exp:
        if bracket in '([{':
            stack.append(bracket)
        elif not stack or stack.pop() != matching[bracket]:
            return False

    return not stack
```

多个新上下文输出收敛到相同代码的情况：C0_1, C0_2, C0_3, C1_1, C1_2, C1_3, C1_4, C1_5, C2_4; C0_5, C2_1, C2_2, C2_3, C2_5。这说明五次独立生成不必然提供五种不同算法；代码相同或核心路径相同时，小幅计时差异也不能自动归因于来源提示。

C1/C2 的映射要求给模型增加了要体现来源动作的目标，但任务正确性仍优先。输出计划可以显示模型如何描述自己的选择，不能证明内部推理忠实，更不保证 Python 实现常数最小。正式实验只给开发正确性反馈，较慢但正确的实现没有性能反馈驱动的优化机会。mapping 的文字长度和 API 调用延迟不计入函数运行时间，不能直接解释图 1 的差异。

对 C2 是否“稳定提升”的判断应同时考虑不同输入、逐实现散点、源码差异以及复测限制。本次只有单主机的一轮五次计时，图中 IQR 是实现间离散，不是跨会话置信区间。即使部分乃至全部配置的中位数高于 1，也不足以证明随机来源有稳定因果收益；若不同配置方向相反，则应直接报告依赖输入。后续需对原有源码做平衡交错的跨会话复测，不能挑更快实现或重新生成来替换本轮。该复测未执行。

#### Reliability 的变化与性能的关系

| 实现 | Source | 实际策略 | 暂定 Reliability | 依据 |
|---|---|---|---|---|
| C1_1 | CS04 | stack-based typed LIFO matching | true | 代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。 |
| C1_2 | CS04 | stack-based typed LIFO matching | true | 代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。 |
| C1_3 | CS04 | stack-based typed LIFO matching | true | 代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。 |
| C1_4 | CS04 | stack-based typed LIFO matching | true | 代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。 |
| C1_5 | CS04 | stack-based typed LIFO matching | true | 代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。 |
| C2_1 | D09 | stack-based typed LIFO matching | false | 提供来源要求“保留两个序列相对顺序的共同子序列决策”；当前代码策略“stack-based typed LIFO matching”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_2 | D10 | stack-based typed LIFO matching | false | 提供来源要求“保持到达顺序的严格递增序列选择”；当前代码策略“stack-based typed LIFO matching”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_3 | D07 | stack-based typed LIFO matching | false | 提供来源要求“相邻不可同时选择约束下累计收益的取舍”；当前代码策略“stack-based typed LIFO matching”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_4 | D07 | stack-based typed LIFO matching | false | 提供来源要求“相邻不可同时选择约束下累计收益的取舍”；当前代码策略“stack-based typed LIFO matching”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_5 | D06 | stack-based typed LIFO matching | false | 提供来源要求“寻找最小正转动距离使完整图案恢复”；当前代码策略“stack-based typed LIFO matching”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |

Reliability 是来源—代码配对的属性：同一正确函数配到不同来源可得到不同标签。它要求具体关系/动作进入代码或被调用库，而不是说明中出现来源词汇。C1 选择的来源与目标机制预先匹配；C2 随机来源可能要求另一种顺序、状态或约束，模型可以放弃不适合的关系以保住契约，因此正确代码也可能为 false。反过来，true 只表示该机制在正确代码里存在，不保证它比 C0 更快。分母固定为五；样本来源组成、领域距离和结构匹配程度混在一起，不能把来源配对成功数解释为普遍跨领域能力。

本地策略分类只在盲编号代码上对照预先目录和正确 C0；随后才载入来源标签进行 reliability 评估。当前是可检查规则和本地助手判断，不能替代人工语义复核。尤其需要核对 false 是否真的缺少来源特定关系、委托给库的机制是否被公平计入。每项评分保留函数、关键代码和一条实际执行样例。

### 完整数值表

| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB |
|---|---|---:|---:|---:|
| n1000_nested_valid | C0 | 0.035330 | 1.000 | 20.754 |
| n1000_nested_valid | C1 | 0.034210 | 1.033 | 20.680 |
| n1000_nested_valid | C2 | 0.033430 | 1.057 | 20.707 |
| n1000_flat_valid | C0 | 0.032210 | 1.000 | 20.746 |
| n1000_flat_valid | C1 | 0.031780 | 1.014 | 20.734 |
| n1000_flat_valid | C2 | 0.031580 | 1.020 | 20.664 |
| n1000_late_mismatch | C0 | 0.034360 | 1.000 | 20.750 |
| n1000_late_mismatch | C1 | 0.032820 | 1.047 | 20.766 |
| n1000_late_mismatch | C2 | 0.034330 | 1.001 | 20.746 |
| n100000_nested_valid | C0 | 3.022000 | 1.000 | 21.809 |
| n100000_nested_valid | C1 | 3.197500 | 0.945 | 21.777 |
| n100000_nested_valid | C2 | 3.074100 | 0.983 | 21.414 |
| n100000_flat_valid | C0 | 3.092900 | 1.000 | 20.883 |
| n100000_flat_valid | C1 | 3.091100 | 1.001 | 20.902 |
| n100000_flat_valid | C2 | 3.079800 | 1.004 | 20.871 |
| n100000_late_mismatch | C0 | 3.046000 | 1.000 | 21.699 |
| n100000_late_mismatch | C1 | 3.052800 | 0.998 | 21.473 |
| n100000_late_mismatch | C2 | 2.991200 | 1.018 | 21.664 |

## 评分：全部待人工复核

| 条件 | Novelty 1 / 2 / 3 / 待定 | Reliability true / 5 |
|---|---|---|
| C0 | 5 / 0 / 0 / 0 | N/A |
| C1 | 5 / 0 / 0 / 0 | 5/5 |
| C2 | 5 / 0 / 0 / 0 | 0/5 |

## 类比预实验

五次类比生成均在主实验代码生成前完成，各使用新上下文，不用于更换固定来源库。以下评分保持人工复核状态。

| 条件 | true | false | 尚未判定 |
|---|---:|---:|---:|
| outside_computing | 5 | 0 | 0 |
| relations_fit | 5 | 0 | 0 |
| inspectable_action | 5 | 0 | 0 |

原始输出与逐条依据位于 preliminary。若来源只是给任务操作换上物理对象，即使满足三项最小检查，也不能声称带来新的领域知识或性能收益。

## 失败、限制与预算

本报告全部性能来自真实正式实现。mock、人工 probe/calibration 和类比预实验不混入正式性能。失败、超时、解析错误与修复历史均保留；没有提升的结果照样保留。公开 MBPP 可能存在训练污染；模型为 API 别名，未提供不可变日期快照。单主机、每组五次且来源相关性不同，限制外推与因果解释。

本任务特殊限制：原题 expression 未说明普通字符如何处理。本次沿原始测试限定为 ()[]{}，空串为 True；不把该结论推广到含字母的表达式。

预算沿用 experiments/budget_ledger.jsonl 的 $10 累计保守预留；失败或未知 usage 不记为零。各调用原始 usage 和请求时间均保留，不把估算当账单。没有额外调用远程评分模型。

## 复现

在项目根目录执行以下命令，已保存的响应和测量会复用，冻结哈希不一致时拒绝继续：

```powershell
python experiments/v2/runner.py run --task T4
python experiments/v2/report.py --task T4
```

首次准备仅在正式冻结前执行 prepare。报告脚本只读取现有记录，不重新生成、测试或测量。运行入口、任务契约与结果文件：

- [runner.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/runner.py)
- [tasks.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/tasks.py)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T4/config.json)
- [task.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T4/task.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/results.csv)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/review/scores.json)
