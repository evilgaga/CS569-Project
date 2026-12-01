# T5 实验报告：在有序列表中判断值是否存在（MBPP/492）

## 任务介绍

本任务要求判断指定整数是否出现在升序列表中，并返回布尔值。

原始题目：

> Write a function to search an element in the given array by using binary search.

函数接口：`binary_search(item_list, item)`。

### 输入输出与边界

Implement binary_search(item_list, item). item_list is a Python list of integers sorted in nondecreasing order; duplicates and negative values are allowed. item is an integer. Return the Python bool True if item occurs in item_list, otherwise False. Empty input returns False. The original function name is retained for compatibility only: you may choose ANY search strategy; binary search is NOT required. Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.

任务语义核对：按研究方案移除原题“by using binary search”策略要求，保留原函数名、升序有序输入与 bool 返回值。函数名仍可能提供策略暗示，这是残留混淆因素，不能声称完全消除了算法线索。

示例：`binary_search([1,2,3,5,8], 6) is False; binary_search([7,8,9,10,13], 10) is True`。

## 实验设置

C0 Direct Generation、C1 In-domain Analogy、C2 Random Distant Concept，每组五次独立新上下文生成，共 15 个实现。相同任务、示例、统一约束与输出格式；C1/C2 使用相同映射指令和 45–65 词的来源描述，C2 沿用 T1 时已固定的十任务抽样记录，不重抽。

模型与参数沿用 T1：OpenAI / gpt-6.1-sol，temperature=1，reasoning=low，max_completion_tokens=4096。最多一次仅依据开发反馈的修复；最终 held-out 不反馈给模型。API 临时失败最多尝试三次，累计保守预算预留上限 $10。所有试跑与正式结果分离。

配置版本：`t5-v2`；正式冻结时间：2026-11-26T22:11:02.072842+00:00。来源、测试、测量输入、执行顺序及引擎哈希均已冻结。

### C1 与 C2 来源

**C1（人工构建，计算机领域）**：Objects: an ordered table of integer keys, a requested key, and lower and upper position markers. Relations: keys before an inspected entry are no larger and keys after it are no smaller. Actions: inspect a middle entry, retain only positions that could still contain the requested key, and repeat until a match appears or no positions remain.

| C2 trial | Source ID | 来源领域 |
|---|---|---|
| 1 | D06 | decorative crafts |
| 2 | D04 | packaging |
| 3 | D08 | terrain travel |
| 4 | D02 | physical security |
| 5 | D10 | physical packing |

## 正确性

| 条件 | 通过 / 5 | 正式实现 | 使用一次修复的实现 |
|---|---:|---:|---:|
| C0 | 5/5 | 5 | 0 |
| C1 | 5/5 | 5 | 0 |
| C2 | 5/5 | 5 | 0 |

开发检查共 79 项（包含全部原始 MBPP 测试），held-out 310 项。独立 oracle 的 600 个小规模穷举交叉检查通过。输出类型和不修改输入约束均执行检查。失败实现保留在 implementation_results.json 与结果表中，不进行性能比较。

## 性能

每个点代表一个正确实现；实现内运行时间为五次计时的中位数。不同形状代表不同输入配置，粗横线为各组中位数，误差线为五个实现间的第 25–75 百分位范围（IQR），不是置信区间。每个输入先预热一次；输入生成、复制与结果检查不计入运行时间。小任务使用固定批量调用规则，所有条件一致。

### 运行时间

![T5 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/figures/t5_runtime.png)

图 1：每次函数调用的 ms，越低越好；对数纵轴，各规模共享范围，保留全部测量点。

### 相对 C0 的 speedup

![T5 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/figures/t5_speedup.png)

图 2：同一输入下 speedup = 正确 C0 实现的运行时间中位数 / 当前实现时间。1× 虚线之上更快，之下更慢。C0 个别点可以偏离 1，中位数为 1；不同输入不合并。差异跨度极大时使用对数纵轴。

### 峰值内存

![T5 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/figures/t5_memory.png)

图 3：独立子进程的峰值工作集（MiB），包含解释器、模块、输入、预期输出和返回值；不是纯算法额外内存。纵轴按数据范围展示，不应把点到轴底部的高度视为从零起算的比例。

### 结果分析

#### C1 相对 C0 的表现

在本次 8 个输入配置中，C1 的组内中位 speedup 范围为 0.863–1.075×；其中 3 个大于 1，5 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'iterative binary search': 5}；C1 为 {'iterative binary search': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：first = 0.935×；middle = 0.901×；last = 0.918×；absent = 0.958×。

size=100,000：first = 1.075×；middle = 0.863×；last = 1.007×；absent = 1.038×。
#### C2 相对 C0 的表现

在本次 8 个输入配置中，C2 的组内中位 speedup 范围为 0.816–0.996×；其中 0 个大于 1，8 个小于 1。这描述本次观测，不是跨输入池化后的总体 speedup，也不是显著性结论。

本地策略分类：C0 为 {'iterative binary search': 5}；C2 为 {'iterative binary search': 5}。策略分类及关键代码见后文及逐实现评分记录。

size=1,000：first = 0.996×；middle = 0.967×；last = 0.911×；absent = 0.953×。

size=100,000：first = 0.816×；middle = 0.829×；last = 0.893×；absent = 0.880×。

#### 结合生成代码与 LLM 输出解释

实际 15 个实现全部采用闭区间迭代二分查找：计算中点、相等时成功、小于目标时提高左边界，否则降低右边界。未出现线性扫描、set 或 bisect 调用；主要差别只是 left/right/low/high 与 mid/middle 变量名。C1 五个实现核心源码相同，C0/C2 也存在多份完全相同源码。逐文件静态编译的字节码比较另存 review/bytecode_evidence.json；变量名差异不应被解释为另一种算法或类比带来的逻辑优化。既然各组的实际比较与区间更新相同，观测到的小幅快慢变化不足以归因于新的计算机制；仍需交错跨会话复测以区分系统状态、缓存、解释器状态等影响。first/middle/last 是目标在输入列表中的位置；middle 并不保证正好等于第一次 floor 中点探测位置，不能把这一配置写成一次比较即命中的最佳情况。 还应保留并注意 C2_3 在 n1000_absent 上的较慢离散点：五次计时的中位数为 8.446 微秒，speedup=0.104×。它不是解析或正确性失败，也不能在没有剖析证据时直接断言为调度噪声；原因尚未确定，原始五次样本均已保留。静态字节码与常量表的 15 份比较全部一致，进一步限制了把该慢点解释为算法变化的依据。

T5 的主要区别可能是有序范围折半、库 bisect、线性 in 或先构造集合。折半查找用 O(log size) 次比较；线性扫描成本取决于目标位置，first 可很快返回，而 last 和 absent 通常遍历全表。一次函数调用内先建 set 不能视为免费预处理，其 O(size) 成本包含在计时中。bisect 把边界查找委托给库，手写 while 则在 Python 层执行比较与索引更新；同一算法家族也可能有不同常数。现有函数名 binary_search 是所有条件共有的策略线索，即使题目已明确允许任意策略，仍不能把采用二分归因于 C1 来源本身。

下列是实际生成的代表代码片段，完整实现和原始计划分别保存在相应 final.py 与 generation_*/response.json；代码中的库调用也属于需要检查的实际策略。

[C0_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/C0_1/final.py)

```python
def binary_search(item_list, item):
    left, right = 0, len(item_list) - 1

    while left <= right:
        mid = (left + right) // 2
        value = item_list[mid]

        if value == item:
            return True
        if value < item:
            left = mid + 1
        else:
            right = mid - 1

    return False
```

[C1_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/C1_1/final.py)

```python
def binary_search(item_list, item):
    low, high = 0, len(item_list) - 1

    while low <= high:
        mid = (low + high) // 2
        value = item_list[mid]

        if value == item:
            return True
        if value < item:
            low = mid + 1
        else:
            high = mid - 1

    return False
```

[C2_1](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/C2_1/final.py)

```python
def binary_search(item_list, item):
    low, high = 0, len(item_list) - 1

    while low <= high:
        mid = (low + high) // 2
        value = item_list[mid]

        if value == item:
            return True
        if value < item:
            low = mid + 1
        else:
            high = mid - 1

    return False
```

多个新上下文输出收敛到相同代码的情况：C0_1, C0_3, C0_4, C2_3, C2_5; C0_2, C0_5, C2_2, C2_4; C1_1, C1_2, C1_3, C1_4, C1_5, C2_1。这说明五次独立生成不必然提供五种不同算法；代码相同或核心路径相同时，小幅计时差异也不能自动归因于来源提示。

C1/C2 的映射要求给模型增加了要体现来源动作的目标，但任务正确性仍优先。输出计划可以显示模型如何描述自己的选择，不能证明内部推理忠实，更不保证 Python 实现常数最小。正式实验只给开发正确性反馈，较慢但正确的实现没有性能反馈驱动的优化机会。mapping 的文字长度和 API 调用延迟不计入函数运行时间，不能直接解释图 1 的差异。

对 C2 是否“稳定提升”的判断应同时考虑不同输入、逐实现散点、源码差异以及复测限制。本次只有单主机的一轮五次计时，图中 IQR 是实现间离散，不是跨会话置信区间。即使部分乃至全部配置的中位数高于 1，也不足以证明随机来源有稳定因果收益；若不同配置方向相反，则应直接报告依赖输入。后续需对原有源码做平衡交错的跨会话复测，不能挑更快实现或重新生成来替换本轮。该复测未执行。

#### Reliability 的变化与性能的关系

| 实现 | Source | 实际策略 | 暂定 Reliability | 依据 |
|---|---|---|---|---|
| C1_1 | CS05 | iterative binary search | true | 代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。 |
| C1_2 | CS05 | iterative binary search | true | 代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。 |
| C1_3 | CS05 | iterative binary search | true | 代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。 |
| C1_4 | CS05 | iterative binary search | true | 代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。 |
| C1_5 | CS05 | iterative binary search | true | 代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。 |
| C2_1 | D06 | iterative binary search | false | 提供来源要求“寻找最小正转动距离使完整图案恢复”；当前代码策略“iterative binary search”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_2 | D04 | iterative binary search | false | 提供来源要求“最近打开的嵌套容器优先关闭并检查配对类型”；当前代码策略“iterative binary search”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_3 | D08 | iterative binary search | false | 提供来源要求“从可达邻接前驱延伸累计路径成本”；当前代码策略“iterative binary search”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_4 | D02 | iterative binary search | false | 提供来源要求“固定禁止名单排除并保持准入顺序”；当前代码策略“iterative binary search”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |
| C2_5 | D10 | iterative binary search | false | 提供来源要求“保持到达顺序的严格递增序列选择”；当前代码策略“iterative binary search”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。 |

Reliability 是来源—代码配对的属性：同一正确函数配到不同来源可得到不同标签。它要求具体关系/动作进入代码或被调用库，而不是说明中出现来源词汇。C1 选择的来源与目标机制预先匹配；C2 随机来源可能要求另一种顺序、状态或约束，模型可以放弃不适合的关系以保住契约，因此正确代码也可能为 false。反过来，true 只表示该机制在正确代码里存在，不保证它比 C0 更快。分母固定为五；样本来源组成、领域距离和结构匹配程度混在一起，不能把来源配对成功数解释为普遍跨领域能力。

本地策略分类只在盲编号代码上对照预先目录和正确 C0；随后才载入来源标签进行 reliability 评估。当前是可检查规则和本地助手判断，不能替代人工语义复核。尤其需要核对 false 是否真的缺少来源特定关系、委托给库的机制是否被公平计入。每项评分保留函数、关键代码和一条实际执行样例。

### 完整数值表

| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB |
|---|---|---:|---:|---:|
| n1000_first | C0 | 0.000716 | 1.000 | 20.902 |
| n1000_first | C1 | 0.000766 | 0.935 | 20.789 |
| n1000_first | C2 | 0.000719 | 0.996 | 20.961 |
| n1000_middle | C0 | 0.000785 | 1.000 | 20.918 |
| n1000_middle | C1 | 0.000871 | 0.901 | 20.898 |
| n1000_middle | C2 | 0.000812 | 0.967 | 20.898 |
| n1000_last | C0 | 0.000862 | 1.000 | 20.859 |
| n1000_last | C1 | 0.000939 | 0.918 | 20.879 |
| n1000_last | C2 | 0.000946 | 0.911 | 20.867 |
| n1000_absent | C0 | 0.000875 | 1.000 | 20.906 |
| n1000_absent | C1 | 0.000913 | 0.958 | 20.984 |
| n1000_absent | C2 | 0.000918 | 0.953 | 20.918 |
| n100000_first | C0 | 0.004179 | 1.000 | 26.883 |
| n100000_first | C1 | 0.003886 | 1.075 | 26.250 |
| n100000_first | C2 | 0.005122 | 0.816 | 26.234 |
| n100000_middle | C0 | 0.003726 | 1.000 | 26.551 |
| n100000_middle | C1 | 0.004317 | 0.863 | 26.258 |
| n100000_middle | C2 | 0.004494 | 0.829 | 26.242 |
| n100000_last | C0 | 0.003867 | 1.000 | 26.805 |
| n100000_last | C1 | 0.003841 | 1.007 | 26.730 |
| n100000_last | C2 | 0.004329 | 0.893 | 26.418 |
| n100000_absent | C0 | 0.004066 | 1.000 | 26.867 |
| n100000_absent | C1 | 0.003919 | 1.038 | 26.383 |
| n100000_absent | C2 | 0.004622 | 0.880 | 26.441 |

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

本任务特殊限制：按研究方案移除原题“by using binary search”策略要求，保留原函数名、升序有序输入与 bool 返回值。函数名仍可能提供策略暗示，这是残留混淆因素，不能声称完全消除了算法线索。

预算沿用 experiments/budget_ledger.jsonl 的 $10 累计保守预留；失败或未知 usage 不记为零。各调用原始 usage 和请求时间均保留，不把估算当账单。没有额外调用远程评分模型。

## 复现

在项目根目录执行以下命令，已保存的响应和测量会复用，冻结哈希不一致时拒绝继续：

```powershell
python experiments/v2/runner.py run --task T5
python experiments/v2/report.py --task T5
```

首次准备仅在正式冻结前执行 prepare。报告脚本只读取现有记录，不重新生成、测试或测量。运行入口、任务契约与结果文件：

- [runner.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/runner.py)
- [tasks.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/tasks.py)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T5/config.json)
- [task.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/prepared_v2/T5/task.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/results.csv)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/review/scores.json)
