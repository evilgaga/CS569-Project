# T3 实验报告：统计出现次数最多的四个单词（MBPP/13）

## 任务介绍

本任务要求对单词列表累计频次，返回最常见的至多四个单词及其次数。

原始题目：

> Write a function to count the most common words in a dictionary.

函数接口：`count_common(words)`。

### 输入输出与边界

Implement count_common(words). words is a Python list of strings, not a mapping or raw sentence. Treat each string as an exact, case-sensitive token, including empty strings. Return a Python list of up to four (word, count) tuples, ordered by decreasing frequency. Break equal-frequency ties by the position of the first occurrence in words. Include every distinct word if fewer than four exist. Return [] for empty input. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

任务语义核对：原文说 dictionary，但原始接口、代码和测试实际输入为单词列表。三个原始测试支持返回最多四个 (word,count) 元组；并列按首次出现顺序，不能改成字母顺序。

示例：`count_common(['one','two','one','three','two']) == [('one',2),('two',2),('three',1)]`。

## 实验设置

C0 Direct Generation、C1 In-domain Analogy、C2 Random Distant Concept，每组五次独立新上下文生成，共 15 个实现。相同任务、示例、统一约束与输出格式；C1/C2 使用相同映射指令和 45–65 词的来源描述，C2 沿用 T1 时已固定的十任务抽样记录，不重抽。

模型与参数沿用 T1：OpenAI / gpt-6.1-sol，temperature=1，reasoning=low，max_completion_tokens=4096。最多一次仅依据开发反馈的修复；最终 held-out 不反馈给模型。API 临时失败最多尝试三次，累计保守预算预留上限 $10。所有试跑与正式结果分离。

配置版本：`t3-v2`；正式冻结时间：2026-11-26T22:04:43.413829+00:00。来源、测试、测量输入、执行顺序及引擎哈希均已冻结。

### C1 与 C2 来源

**C1（人工构建，计算机领域）**：Objects: event messages, event categories, counters, and first arrival positions. Relations: messages in the same category contribute to one shared total; larger totals rank earlier, with earlier category appearance resolving ties. Actions: process messages in order, update their category counters, retain first arrival positions, and report four leading categories together with their totals.

| C2 trial | Source ID | 来源领域 |
|---|---|---|
| 1 | D07 | agriculture |
| 2 | D06 | decorative crafts |
| 3 | D04 | packaging |
| 4 | D09 | cooking |
| 5 | D03 | elections |

## 正确性

| 条件 | 通过 / 5 | 正式实现 | 使用一次修复的实现 |
|---|---:|---:|---:|
| C0 | 5/5 | 5 | 0 |
| C1 | 5/5 | 5 | 0 |
| C2 | 5/5 | 5 | 0 |

开发检查共 79 项（包含全部原始 MBPP 测试），held-out 308 项。独立 oracle 的 1093 个小规模穷举交叉检查通过。输出类型和不修改输入约束均执行检查。失败实现保留在 implementation_results.json 与结果表中，不进行性能比较。

## 性能

每个点代表一个正确实现；实现内运行时间为五次计时的中位数。不同形状代表不同输入配置，粗横线为各组中位数，误差线为五个实现间的第 25–75 百分位范围（IQR），不是置信区间。每个输入先预热一次；输入生成、复制与结果检查不计入运行时间。小任务使用固定批量调用规则，所有条件一致。

### 运行时间

![T3 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/figures/t3_runtime.png)

图 1：每次函数调用的 ms，越低越好；对数纵轴，各规模共享范围，保留全部测量点。

### 相对 C0 的 speedup

![T3 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/figures/t3_speedup.png)

图 2：同一输入下 speedup = 正确 C0 实现的运行时间中位数 / 当前实现时间。1× 虚线之上更快，之下更慢。C0 个别点可以偏离 1，中位数为 1；不同输入不合并。差异跨度极大时使用对数纵轴。

### 峰值内存

![T3 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/figures/t3_memory.png)

图 3：独立子进程的峰值工作集（MiB），包含解释器、模块、输入、预期输出和返回值；不是纯算法额外内存。纵轴按数据范围展示，不应把点到轴底部的高度视为从零起算的比例。

### 结果分析

#### C1 相对 C0 的表现

在本次 4 个输入配置中，C1 的组内中位 speedup 范围为 0.938–1.013×；其中 1 个大于 1，3 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'Counter most_common': 5}；C1 为 {'Counter most_common': 3, 'dictionary count and bounded heap selection': 2}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：few_words = 1.013×；many_words = 0.951×。

size=100,000：few_words = 0.946×；many_words = 0.938×。
#### C2 相对 C0 的表现

在本次 4 个输入配置中，C2 的组内中位 speedup 范围为 0.543–0.782×；其中 0 个大于 1，4 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'Counter most_common': 5}；C2 为 {'dictionary count and bounded heap selection': 3, 'Counter most_common': 2}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：few_words = 0.724×；many_words = 0.543×。

size=100,000：few_words = 0.782×；many_words = 0.775×。

#### 结合生成代码与 LLM 输出解释

实际代码中，五个 C0 全部是 Counter(words).most_common(4)；C1_1、C1_4 和 C2_1、C2_2、C2_5 使用手写 counts.get 累计，再以 nsmallest(4, enumerate(counts.items()), key=...) 选择。其余 C1/C2 与 C0 的核心源码相同。本机 Counter.update 源码和绑定信息表明，普通迭代输入的计数可调用 _collections 的内置 _count_elements；手写版本则在 Python 循环中逐词调用字典 get、加一并写回。手写版本另外构造 enumerate 元组、执行自定义 lambda 比较键。这些常数差异为减速提供了源码支持的解释，不能粗略写成 Counter 的所有过程均在 C 中，也没有证明某一项是唯一原因。C1 有三个 Counter 版本，C2 则有三个手写版本，组内中位数可能反映实现组成不同；因此要结合逐实现点看，不能把组内所有代码概括为同一速度。两类实现仍属计数加有界前四选择的同一算法家族，Novelty 暂记 1，而不因手写与库调用之别记为新策略。库内证据保存在 review/stdlib_counter_evidence.json。

T3 不仅要计数，还要处理并列和前四名。Counter.most_common(4) 把计数和前四选择委托给库；手写字典计数加全排序则在不同词数 U 较大时多出排序 O(U log U)，而只维护四个候选的选择可以避免全部排名。另一方面，Counter/堆调用、元组构造与首次出现位置维护都有常数开销，小词汇表时复杂度差异可能不主导。必须沿 most_common 的实际调用路径检查库内选择，不能把“一行代码”误当作一次操作。这里没有做逐项消融，不能仅由数据分布变化证明某一个库内部操作是唯一原因。

下列是实际生成的代表代码片段，完整实现和原始计划分别保存在相应 final.py 与 generation_*/response.json；代码中的库调用也属于需要检查的实际策略。

[C0_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/C0_1/final.py)

```python
from collections import Counter


def count_common(words):
    return Counter(words).most_common(4)
```

[C1_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/C1_1/final.py)

```python
from heapq import nsmallest


def count_common(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    ranked = nsmallest(
        4,
        enumerate(counts.items()),
        key=lambda entry: (-entry[1][1], entry[0]),
    )
    return [item for _, item in ranked]
```

[C2_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/C2_1/final.py)

```python
from heapq import nsmallest


def count_common(words):
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1

    ranked = nsmallest(
        4,
        enumerate(counts.items()),
        key=lambda entry: (-entry[1][1], entry[0]),
    )
    return [item for _, item in ranked]
```

多个新上下文输出收敛到相同代码的情况：C0_1, C0_2, C0_3, C0_4, C0_5, C1_2, C1_3, C1_5, C2_3, C2_4; C1_1, C2_1, C2_2; C1_4, C2_5。这说明五次独立生成不必然提供五种不同算法；代码相同或核心路径相同时，小幅计时差异也不能自动归因于来源提示。

C1/C2 的映射要求给模型增加了要体现来源动作的目标，但任务正确性仍优先。输出计划可以显示模型如何描述自己的选择，不能证明内部推理忠实，更不保证 Python 实现常数最小。正式实验只给开发正确性反馈，较慢但正确的实现没有性能反馈驱动的优化机会。mapping 的文字长度和 API 调用延迟不计入函数运行时间，不能直接解释图 1 的差异。

对 C2 是否“稳定提升”的判断应同时考虑不同输入、逐实现散点、源码差异以及复测限制。本次只有单主机的一轮五次计时，图中 IQR 是实现间离散，不是跨会话置信区间。即使部分乃至全部配置的中位数高于 1，也不足以证明随机来源有稳定因果收益；若不同配置方向相反，则应直接报告依赖输入。后续需对原有源码做平衡交错的跨会话复测，不能挑更快实现或重新生成来替换本轮。该复测未执行。

#### Reliability 的变化与性能的关系

| 实现 | Source | 实际策略 | 暂定 Reliability | 依据 |
|---|---|---|---|---|
| C1_1 | CS03 | dictionary count and bounded heap selection | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |
| C1_2 | CS03 | Counter most_common | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |
| C1_3 | CS03 | Counter most_common | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |
| C1_4 | CS03 | dictionary count and bounded heap selection | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |
| C1_5 | CS03 | Counter most_common | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |
| C2_1 | D07 | dictionary count and bounded heap selection | false | 提供来源要求“相邻不可同时选择约束下累计收益的取舍”；当前代码策略“dictionary count and bounded heap selection”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_2 | D06 | dictionary count and bounded heap selection | false | 提供来源要求“寻找最小正转动距离使完整图案恢复”；当前代码策略“dictionary count and bounded heap selection”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_3 | D04 | Counter most_common | false | 提供来源要求“最近打开的嵌套容器优先关闭并检查配对类型”；当前代码策略“Counter most_common”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_4 | D09 | Counter most_common | false | 提供来源要求“保留两个序列相对顺序的共同子序列决策”；当前代码策略“Counter most_common”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_5 | D03 | dictionary count and bounded heap selection | true | 按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。 |

Reliability 是来源—代码配对的属性：同一正确函数配到不同来源可得到不同标签。它要求具体关系/动作进入代码或被调用库，而不是说明中出现来源词汇。C1 选择的来源与目标机制预先匹配；C2 随机来源可能要求另一种顺序、状态或约束，模型可以放弃不适合的关系以保住契约，因此正确代码也可能为 false。反过来，true 只表示该机制在正确代码里存在，不保证它比 C0 更快。分母固定为五；样本来源组成、领域距离和结构匹配程度混在一起，不能把来源配对成功数解释为普遍跨领域能力。

本地策略分类只在盲编号代码上对照预先目录和正确 C0；随后才载入来源标签进行 reliability 评估。当前是可检查规则和本地助手判断，不能替代人工语义复核。尤其需要核对 false 是否真的缺少来源特定关系、委托给库的机制是否被公平计入。每项评分保留函数、关键代码和一条实际执行样例。

### 完整数值表

| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB |
|---|---|---:|---:|---:|
| n1000_few_words | C0 | 0.041560 | 1.000 | 20.969 |
| n1000_few_words | C1 | 0.041020 | 1.013 | 20.977 |
| n1000_few_words | C2 | 0.057400 | 0.724 | 21.008 |
| n1000_many_words | C0 | 0.054190 | 1.000 | 20.965 |
| n1000_many_words | C1 | 0.057000 | 0.951 | 20.988 |
| n1000_many_words | C2 | 0.099710 | 0.543 | 21.012 |
| n100000_few_words | C0 | 4.315900 | 1.000 | 28.355 |
| n100000_few_words | C1 | 4.561300 | 0.946 | 28.141 |
| n100000_few_words | C2 | 5.517500 | 0.782 | 28.531 |
| n100000_many_words | C0 | 4.983400 | 1.000 | 29.848 |
| n100000_many_words | C1 | 5.314400 | 0.938 | 29.973 |
| n100000_many_words | C2 | 6.428900 | 0.775 | 30.020 |

## 评分：全部待人工复核

| 条件 | Novelty 1 / 2 / 3 / 待定 | Reliability true / 5 |
|---|---|---|
| C0 | 5 / 0 / 0 / 0 | N/A |
| C1 | 5 / 0 / 0 / 0 | 5/5 |
| C2 | 5 / 0 / 0 / 0 | 1/5 |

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

本任务特殊限制：原文说 dictionary，但原始接口、代码和测试实际输入为单词列表。三个原始测试支持返回最多四个 (word,count) 元组；并列按首次出现顺序，不能改成字母顺序。

预算沿用 experiments/budget_ledger.jsonl 的 $10 累计保守预留；失败或未知 usage 不记为零。各调用原始 usage 和请求时间均保留，不把估算当账单。没有额外调用远程评分模型。

## 复现

在项目根目录执行以下命令，已保存的响应和测量会复用，冻结哈希不一致时拒绝继续：

```powershell
python experiments/v2/runner.py run --task T3
python experiments/v2/report.py --task T3
```

首次准备仅在正式冻结前执行 prepare。报告脚本只读取现有记录，不重新生成、测试或测量。运行入口、任务契约与结果文件：

- [runner.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/runner.py)
- [tasks.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/tasks.py)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T3/config.json)
- [task.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T3/task.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/results.csv)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/review/scores.json)
