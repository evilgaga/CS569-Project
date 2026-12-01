# T2 实验报告：删除被禁止的字符（MBPP/18）

## 任务介绍

本任务要求从第一个字符串中删除所有在第二个字符串中出现的字符，保持剩余字符的顺序和出现次数。

原始题目：

> Write a function to remove characters from the first string which are present in the second string.

函数接口：`remove_dirty_chars(string, second_string)`。

### 输入输出与边界

Implement remove_dirty_chars(string, second_string). Both arguments are Python Unicode strings. Return a string containing exactly those characters from string which do not occur anywhere in second_string. Preserve their original order and every surviving repeated occurrence. Matching is case-sensitive and per Unicode code point; do not normalize. Empty string returns empty; empty second_string leaves string unchanged. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

任务语义核对：原题未限制字符集。本次明确使用 Python Unicode 码点语义；原参考实现只有 256 个计数槽，会对部分 Unicode 字符越界，因此不作为扩展输入的正确性标准。

示例：`remove_dirty_chars('probasscurve', 'pros') == 'bacuve'`。

## 实验设置

C0 Direct Generation、C1 In-domain Analogy、C2 Random Distant Concept，每组五次独立新上下文生成，共 15 个实现。相同任务、示例、统一约束与输出格式；C1/C2 使用相同映射指令和 45–65 词的来源描述，C2 沿用 T1 时已固定的十任务抽样记录，不重抽。

模型与参数沿用 T1：OpenAI / gpt-6.1-sol，temperature=1，reasoning=low，max_completion_tokens=4096。最多一次仅依据开发反馈的修复；最终 held-out 不反馈给模型。API 临时失败最多尝试三次，累计保守预算预留上限 $10。所有试跑与正式结果分离。

配置版本：`t2-v2`；正式冻结时间：2026-11-26T22:00:42.967007+00:00。来源、测试、测量输入、执行顺序及引擎哈希均已冻结。

### C1 与 C2 来源

**C1（人工构建，计算机领域）**：Objects: incoming data records, record tags, a denied tag registry, and an output stream. Relations: records whose tags occur in the registry must be excluded; allowed records keep their relative stream order. Actions: prepare the registry, inspect each arriving tag, discard denied records, and append every other record to the output without merging repeated arrivals.

| C2 trial | Source ID | 来源领域 |
|---|---|---|
| 1 | D05 | paper reference books |
| 2 | D06 | decorative crafts |
| 3 | D04 | packaging |
| 4 | D05 | paper reference books |
| 5 | D02 | physical security |

## 正确性

| 条件 | 通过 / 5 | 正式实现 | 使用一次修复的实现 |
|---|---:|---:|---:|
| C0 | 5/5 | 5 | 0 |
| C1 | 5/5 | 5 | 0 |
| C2 | 5/5 | 5 | 0 |

开发检查共 81 项（包含全部原始 MBPP 测试），held-out 308 项。独立 oracle 的 484 个小规模穷举交叉检查通过。输出类型和不修改输入约束均执行检查。失败实现保留在 implementation_results.json 与结果表中，不进行性能比较。

## 性能

每个点代表一个正确实现；实现内运行时间为五次计时的中位数。不同形状代表不同输入配置，粗横线为各组中位数，误差线为五个实现间的第 25–75 百分位范围（IQR），不是置信区间。每个输入先预热一次；输入生成、复制与结果检查不计入运行时间。小任务使用固定批量调用规则，所有条件一致。

### 运行时间

![T2 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/figures/t2_runtime.png)

图 1：每次函数调用的 ms，越低越好；对数纵轴，各规模共享范围，保留全部测量点。

### 相对 C0 的 speedup

![T2 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/figures/t2_speedup.png)

图 2：同一输入下 speedup = 正确 C0 实现的运行时间中位数 / 当前实现时间。1× 虚线之上更快，之下更慢。C0 个别点可以偏离 1，中位数为 1；不同输入不合并。差异跨度极大时使用对数纵轴。

### 峰值内存

![T2 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/figures/t2_memory.png)

图 3：独立子进程的峰值工作集（MiB），包含解释器、模块、输入、预期输出和返回值；不是纯算法额外内存。纵轴按数据范围展示，不应把点到轴底部的高度视为从零起算的比例。

### 结果分析

#### C1 相对 C0 的表现

在本次 4 个输入配置中，C1 的组内中位 speedup 范围为 0.979–1.075×；其中 2 个大于 1，2 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'set membership and stable filter': 5}；C1 为 {'set membership and stable filter': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：few_blocked = 1.029×；many_blocked = 0.979×。

size=100,000：few_blocked = 0.983×；many_blocked = 1.075×。
#### C2 相对 C0 的表现

在本次 4 个输入配置中，C2 的组内中位 speedup 范围为 0.965–1.076×；其中 3 个大于 1，1 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'set membership and stable filter': 5}；C2 为 {'set membership and stable filter': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：few_blocked = 1.051×；many_blocked = 1.022×。

size=100,000：few_blocked = 0.965×；many_blocked = 1.076×。

#### 结合生成代码与 LLM 输出解释

实际检查发现，本次 15 个实现全部采用 set(second_string) 加按顺序过滤并 join 的同一策略，主要差别只是变量名。没有任何实现采用 translate、正则或反复 replace。因此下面关于其他策略成本的说明只解释可能的比较方向，并非本次已经出现的代码差异。现有小幅快慢变化没有不同算法的支持，不能据此声称类比优化了代码；重复源码和同一计算路径的会话波动是需要复测排除的解释。

T2 的具体成本来自禁止字符成员判断、字符串构建方式与预处理。若代码先构造 set 再逐字符过滤，主要工作量约为输入长度加禁止串长度，但仍有 Python 层循环、成员判断和 join 的开销；str.translate 的删除表把遍历交给字符串实现，可能减少解释器工作。反复 replace 会对不同禁止字符反复扫描；直接字符串成员判断也与禁止串规模有关。因此应结合 few_blocked 与 many_blocked 分别看图，不能仅凭代码短或用了集合就认定更快。这些是从实际出现的调用解释成本的候选机制，没有逐行 profiling，不能精确分配各操作的耗时。

下列是实际生成的代表代码片段，完整实现和原始计划分别保存在相应 final.py 与 generation_*/response.json；代码中的库调用也属于需要检查的实际策略。

[C0_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/C0_1/final.py)

```python
def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    excluded = set(second_string)
    return ''.join(char for char in string if char not in excluded)
```

[C1_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/C1_1/final.py)

```python
def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    denied = set(second_string)
    return "".join(char for char in string if char not in denied)
```

[C2_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/C2_1/final.py)

```python
def remove_dirty_chars(string, second_string):
    if not string or not second_string:
        return string

    excluded = set(second_string)
    return "".join(char for char in string if char not in excluded)
```

多个新上下文输出收敛到相同代码的情况：C0_1, C0_2, C0_3, C0_4, C0_5, C2_1, C2_2, C2_4; C1_1, C1_2, C1_3, C1_4, C1_5。这说明五次独立生成不必然提供五种不同算法；代码相同或核心路径相同时，小幅计时差异也不能自动归因于来源提示。

C1/C2 的映射要求给模型增加了要体现来源动作的目标，但任务正确性仍优先。输出计划可以显示模型如何描述自己的选择，不能证明内部推理忠实，更不保证 Python 实现常数最小。正式实验只给开发正确性反馈，较慢但正确的实现没有性能反馈驱动的优化机会。mapping 的文字长度和 API 调用延迟不计入函数运行时间，不能直接解释图 1 的差异。

对 C2 是否“稳定提升”的判断应同时考虑不同输入、逐实现散点、源码差异以及复测限制。本次只有单主机的一轮五次计时，图中 IQR 是实现间离散，不是跨会话置信区间。即使部分乃至全部配置的中位数高于 1，也不足以证明随机来源有稳定因果收益；若不同配置方向相反，则应直接报告依赖输入。后续需对原有源码做平衡交错的跨会话复测，不能挑更快实现或重新生成来替换本轮。该复测未执行。

#### Reliability 的变化与性能的关系

| 实现 | Source | 实际策略 | 暂定 Reliability | 依据 |
|---|---|---|---|---|
| C1_1 | CS02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |
| C1_2 | CS02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |
| C1_3 | CS02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |
| C1_4 | CS02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |
| C1_5 | CS02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |
| C2_1 | D05 | set membership and stable filter | false | 提供来源要求“检查有序范围中间项并排除不可能的一侧”；当前代码策略“set membership and stable filter”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_2 | D06 | set membership and stable filter | false | 提供来源要求“寻找最小正转动距离使完整图案恢复”；当前代码策略“set membership and stable filter”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_3 | D04 | set membership and stable filter | false | 提供来源要求“最近打开的嵌套容器优先关闭并检查配对类型”；当前代码策略“set membership and stable filter”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_4 | D05 | set membership and stable filter | false | 提供来源要求“检查有序范围中间项并排除不可能的一侧”；当前代码策略“set membership and stable filter”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_5 | D02 | set membership and stable filter | true | 删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。 |

Reliability 是来源—代码配对的属性：同一正确函数配到不同来源可得到不同标签。它要求具体关系/动作进入代码或被调用库，而不是说明中出现来源词汇。C1 选择的来源与目标机制预先匹配；C2 随机来源可能要求另一种顺序、状态或约束，模型可以放弃不适合的关系以保住契约，因此正确代码也可能为 false。反过来，true 只表示该机制在正确代码里存在，不保证它比 C0 更快。分母固定为五；样本来源组成、领域距离和结构匹配程度混在一起，不能把来源配对成功数解释为普遍跨领域能力。

本地策略分类只在盲编号代码上对照预先目录和正确 C0；随后才载入来源标签进行 reliability 评估。当前是可检查规则和本地助手判断，不能替代人工语义复核。尤其需要核对 false 是否真的缺少来源特定关系、委托给库的机制是否被公平计入。每项评分保留函数、关键代码和一条实际执行样例。

### 完整数值表

| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB |
|---|---|---:|---:|---:|
| n1000_few_blocked | C0 | 0.054280 | 1.000 | 20.859 |
| n1000_few_blocked | C1 | 0.052750 | 1.029 | 20.777 |
| n1000_few_blocked | C2 | 0.051630 | 1.051 | 20.812 |
| n1000_many_blocked | C0 | 0.034210 | 1.000 | 20.641 |
| n1000_many_blocked | C1 | 0.034930 | 0.979 | 20.684 |
| n1000_many_blocked | C2 | 0.033480 | 1.022 | 20.719 |
| n100000_few_blocked | C0 | 5.450100 | 1.000 | 24.457 |
| n100000_few_blocked | C1 | 5.543900 | 0.983 | 24.266 |
| n100000_few_blocked | C2 | 5.646100 | 0.965 | 23.438 |
| n100000_many_blocked | C0 | 3.377500 | 1.000 | 22.297 |
| n100000_many_blocked | C1 | 3.143100 | 1.075 | 22.145 |
| n100000_many_blocked | C2 | 3.137600 | 1.076 | 22.234 |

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

本任务特殊限制：原题未限制字符集。本次明确使用 Python Unicode 码点语义；原参考实现只有 256 个计数槽，会对部分 Unicode 字符越界，因此不作为扩展输入的正确性标准。

预算沿用 experiments/budget_ledger.jsonl 的 $10 累计保守预留；失败或未知 usage 不记为零。各调用原始 usage 和请求时间均保留，不把估算当账单。没有额外调用远程评分模型。

## 复现

在项目根目录执行以下命令，已保存的响应和测量会复用，冻结哈希不一致时拒绝继续：

```powershell
python experiments/v2/runner.py run --task T2
python experiments/v2/report.py --task T2
```

首次准备仅在正式冻结前执行 prepare。报告脚本只读取现有记录，不重新生成、测试或测量。运行入口、任务契约与结果文件：

- [runner.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/runner.py)
- [tasks.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/tasks.py)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T2/config.json)
- [task.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T2/task.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/results.csv)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/review/scores.json)
