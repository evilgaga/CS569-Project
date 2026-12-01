# T9 v5.1：最长公共子序列长度

## 任务介绍

MBPP/187，接口 `longest_common_subsequence(X, Y, m, n)`。

Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

原函数虽名为subsequence，实际返回长度。保留m,n作为前缀长度，不默认为整个字符串；非连续匹配有效。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T9/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T9)。

## C1 独立来源与实验设置

Dual-FIFO Command Coalescing（LLM_T9_C1_01，llm-generated-independent-context）

Objects: Two bounded FIFO command traces carry exact command tags; a scheduler tracks consumed positions and accumulated coalescing credits. Relations: Commands retain their original order, and only identical tags can share an issue slot. Actions: Consume either head alone without credit, or consume identical heads together for one credit. Maximize total credits using a position grid; exhausted traces contribute no further credits.

双FIFO命令合并：只允许相同标签共同发射得1积分，否则单独消费无积分；以已消费位置网格最大化累计积分。FIFO顺序、标签精确相等、跳过与匹配动作对应前缀LCS。

是LCS动态规划的近距离调度同构，描述明确位置网格，可能引导显式DP而非其他高效方法；未进行来源筛选。只有description传入代码模型，不把额外frontier优化元数据作为提示。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/manifest.json)。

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
| C0_1 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；短维度滚动行LCS，匹配直接取对角+1，否则比较跳过值。 |
| C0_2 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；短维度滚动行LCS，匹配直接取对角+1，否则比较跳过值。 |
| C0_3 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；短维度滚动行LCS，匹配直接取对角+1，否则比较跳过值。 |
| C0_4 | None | rolling row dynamic programming | 1 | N/A | N/A | 无来源；短维度滚动行LCS，匹配直接取对角+1，否则比较跳过值。 |
| C0_5 | None | bitset LCS | 1 | N/A | N/A | 无来源；整数bitset同时更新多列LCS状态，不是滚动整数列表。 |
| C1_1 | LLM_T9_C1_01 | rolling row dynamic programming | 1 | True | True | 位置网格保存后缀可获得最大共同消费积分，单头消费比较跳过值，相同头增加对角积分；实际实现FIFO来源的顺序依赖。 |
| C1_2 | LLM_T9_C1_01 | rolling row dynamic programming | 1 | True | True | 位置网格保存后缀可获得最大共同消费积分，单头消费比较跳过值，相同头增加对角积分；实际实现FIFO来源的顺序依赖。 |
| C1_3 | LLM_T9_C1_01 | rolling row dynamic programming | 1 | True | True | 位置网格保存后缀可获得最大共同消费积分，单头消费比较跳过值，相同头增加对角积分；实际实现FIFO来源的顺序依赖。 |
| C1_4 | LLM_T9_C1_01 | rolling row dynamic programming | 1 | True | True | 位置网格保存后缀可获得最大共同消费积分，单头消费比较跳过值，相同头增加对角积分；实际实现FIFO来源的顺序依赖。 |
| C1_5 | LLM_T9_C1_01 | rolling row dynamic programming | 1 | True | True | 位置网格保存后缀可获得最大共同消费积分，单头消费比较跳过值，相同头增加对角积分；实际实现FIFO来源的顺序依赖。 |
| C2_1 | D06 | sparse matching subsequence algorithm | 2 | True | True | 真实求Y前缀首次旋转恢复周期，仅存一个周期的字符位置，再用周期块偏移查询下次匹配位置，更新最小消费位置前沿。 |
| C2_2 | D03 | rolling row dynamic programming | 1 | True | None | 先算候选DP长度，再人为生成length+1张选票逐次计数并选领先者；形式计票可见，但是否超出已知分数的扩张编码待定。 |
| C2_3 | D03 | rolling row dynamic programming | 1 | True | None | 三个前驱的单调长度被编码成增量选票，行内持续维护tallies/first_arrival再排名；票数由既有DP值生成，实质计票迁移待复核。 |
| C2_4 | D03 | rolling row dynamic programming | 1 | True | True | 保存实际候选公共子序列，以其字符为选票由Counter按候选ID累计，最高票候选进入下一状态；修正版允许安全__getitem__方法引用，采用原始代码。 |
| C2_5 | D04 | memoized recursion | 2 | True | True | 每个LCS子问题开一个依赖容器，按最近未完成依赖接收带键结果，子容器关闭后父容器才能计算并返回；memo避免重复计算。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=3/5，false=0/5，待定=2/5，N/A=0/5。

修正版主结果中，C0有四份较短维度滚动行LCS和一份整数bitset LCS（C0_5）；滚动行版本匹配时直接取对角+1，否则比较跳过值，bitset版本用整数位运算批量更新状态；C1五份也为滚动行DP，但从后缀倒序求值，每格显式比较两个单头消费，再在匹配时比较共同消费。策略家族相同。C2有周期位置索引加最小消费位置前沿、两份对既有DP候选长度生成人工选票、一份实际候选见证序列的Counter计票、一份显式依赖容器与memo的递归求值。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n30_small_alphabet | C0 | 5 | 5 | 0.0502 | 1 | 20.7 |
| n30_small_alphabet | C1 | 5 | 5 | 0.0721 | 0.697 | 20.8 |
| n30_small_alphabet | C2 | 5 | 5 | 0.587 | 0.0855 | 21 |
| n30_disjoint | C0 | 5 | 5 | 0.0441 | 1 | 20.8 |
| n30_disjoint | C1 | 5 | 5 | 0.063 | 0.701 | 20.8 |
| n30_disjoint | C2 | 5 | 5 | 0.522 | 0.0845 | 21.1 |
| n300_small_alphabet | C0 | 5 | 5 | 4.85 | 1 | 20.9 |
| n300_small_alphabet | C1 | 5 | 5 | 6.75 | 0.718 | 20.9 |
| n300_small_alphabet | C2 | 5 | 5 | 64.2 | 0.0755 | 21 |
| n300_disjoint | C0 | 5 | 5 | 4.18 | 1 | 20.9 |
| n300_disjoint | C1 | 5 | 5 | 5.95 | 0.703 | 20.8 |
| n300_disjoint | C2 | 5 | 5 | 52.1 | 0.0803 | 21 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/figures/t9_memory.svg)

### 性能结果分析

C1四种配置组中位speedup为0.697–0.718×，低于C0。C1逐格调用max、匹配时再比较对角，并重复索引X[i]；四份C0滚动行版本缓存当前字符且使用已知LCS匹配支配性质减少比较。这些代码差异与减速一致，但没有消融，不能认定FIFO类比必然要求这些额外操作。C2组中位为0.0755–0.0855×，整体较慢；制造选票、累计票数、保存候选序列、显式依赖帧增加循环/对象工作。周期版本在small_alphabet约0.88–0.89×，在disjoint配置约10.3×和297×：Y是单字符重复，索引能压缩，但X字符不在Y中时直接跳过整个匹配前沿也是关键；没有非周期但同样字符不相交的消融，不能把全部收益归因周期机制。依赖容器版大规模进程峰值约27.6/34.4MiB，高于滚动DP约20.9MiB，memo保留网格子问题与帧能解释额外存储。所有主结果性能测量完成。 C0_5的bitset实现明显快于其余四份，但约定的C0中位基线主要反映滚动DP；所有speedup仍使用这一预定基线，不能将其误认为相对最快C0的收益。

## 旧结果比较

本任务此前没有历史生成对照；本轮未修正版评估与修正版使用相同已保存输出，属于评估器修正，不是新的独立生成。详情见下。

## 评估器 v5.1 修正与影响范围

旧策略规则误拒绝了标准映射方法引用 `Counter.__getitem__`。v5.1只允许该属性名，继续拒绝其他私有/反射属性。已对T9全部三组15个实现重新执行开发与held-out测试，并重新测量全部正确实现；源描述、测试输入和模型输出未变，无新增模型调用。每个trial按修正版开发测试选择最早通过的已有输出，不根据held-out选代码。

C2_4原始输出在修正版中通过，因此采用原始Counter版本；旧规则触发的一次付费修复仍保留，但未作为主结果代码。表中的修复数指本轮实际选用修复；历史API修复调用数为1。旧评估全部保留，禁止与修正版计时混用。

[修正与选择记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/evaluator_correction.json)；[旧评估结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_llmc1/summary.json)；[旧文件哈希快照](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/t9_original_evaluation_hashes.json)。

资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 15 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

## 结论与待复核事项

T9保留了个别来源实现的明显输入条件性加速，但C2组整体没有稳定性能收益，C1也没有超越原有DP家族。真实周期压缩、字符缺失快捷路径、候选数值重新编码与字面动作展开必须分开分析。评估器修正影响范围与原始输出选择已单独记录，以免把工具误拒绝当作模型能力差异。

两份长度编码选票方案记待定：代码确实计数/排名，但选票从已计算的前驱长度机械生成，可能只是将max扩张成投票，不应和实际见证字符计票混同。Counter见证版以真实候选公共序列字符作为单位票，暂定遵循，仍需复核自然性。评估器v5.0错误拒绝安全Counter.__getitem__，触发一次不必要修复；v5.1只放行这个与下标等价的方法名，全部15个trial重评、全部正确实现重测，主结果按开发测试最早通过的原始输出选取，旧代码/反馈/修复/计时均原样保留，未新增模型调用。不能把修正版与未修正版计时混用。 C0策略并不完全相同：4/5为滚动DP、1/5为bitset，C1五份则均为滚动DP。这是五次生成中的描述性多样性差异，不足以估计稳定的策略生成概率。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/evaluator_v5_1.py correct-t9
python experiments/v5/review.py --task T9
python experiments/v5/report.py --task T9
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T9/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
