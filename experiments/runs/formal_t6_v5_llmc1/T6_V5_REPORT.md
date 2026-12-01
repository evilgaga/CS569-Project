# T6 v5：字符串首次恢复的旋转距离

## 任务介绍

MBPP/9，接口 `find_Rotations(str)`。

Implement find_Rotations(str). str is a Python Unicode string. Return the smallest positive left rotation distance in 1..len(str) that restores the identical string; rotating the full length is permitted. Return 0 for empty input. Matching is exact per code point, case-sensitive, without normalization. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

原题问恢复原字符串的最小旋转次数；每次旋转一个码点，不是最小字典序旋转。空串按原参考实现返回0。

[原始题目/测试](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T6/original.json)；[固定测试与输入](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/inputs/T6)。

## C1 独立来源与实验设置

Phase equivalence in a circular DMA descriptor queue（LLM_T6_C1_01，llm-generated-independent-context）

Objects: A circular DMA queue contains immutable descriptors and a distinguished read head. Relations: Two head positions are observationally equivalent when traversing one complete lap produces exactly identical descriptor sequences, comparing every field. Actions: Advance a probe head one slot at a time, stopping at the first positive displacement equivalent to the original head; report zero for an empty queue.

循环DMA描述符队列的读头相位：逐槽移动，整圈描述符序列与原位置完全相同才视为等价，取首次正位移。对象、精确关系、恢复动作与旋转问题对应。

本质上是目标周期判定的近距离计算机领域同构，来源新颖性有限；描述强调逐位移试探，可能引入枚举开销。第一份有效输出保留，不为性能重写。

来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。

[来源请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/source_generation/attempt_0/request.json)；[来源原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/source_generation/attempt_0/response.json)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/manifest.json)。

## 正确性与失败

| 条件 | 通过 /5 | 未通过验证 | 无法映射 | 生成/解析失败 | 使用修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5 | 0 | 0 | 0 | 0 |
| C1 | 5 | 0 | 0 | 0 | 0 |
| C2 | 4 | 1 | 0 | 0 | 0 |

未通过验证可能是超时/资源限制，不能自动当作已发现错误返回值；模型声明MAPPED也不代表机制评分通过。

- C2_4：code_incorrect；dev=pass，held-out=timeout。原始记录：[final.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/C2_4/final.json)

## 策略与机制遵循

以下为自动化代码分析及逐例本地审查的暂定评分，全部等待人工复核。盲化策略文件隐藏条件/source标签；机制审查另行读取来源。Novelty=3只表示不在预先目录，不表示发明新算法。

| 实现 | source ID | 策略 | Novelty | 核心关系可见 | 正确且机制遵循 | 依据 |
|---|---|---|---:|---|---|---|
| C0_1 | None | doubled string search | 1 | N/A | N/A | 无来源；在双串中查找原串的首次正起点。 |
| C0_2 | None | doubled string search | 1 | N/A | N/A | 无来源；在双串中查找原串的首次正起点。 |
| C0_3 | None | doubled string search | 1 | N/A | N/A | 无来源；在双串中查找原串的首次正起点。 |
| C0_4 | None | doubled string search | 1 | N/A | N/A | 无来源；在双串中查找原串的首次正起点。 |
| C0_5 | None | doubled string search | 1 | N/A | N/A | 无来源；在双串中查找原串的首次正起点。 |
| C1_1 | LLM_T6_C1_01 | rotation enumeration | 2 | True | True | 逐个正位移移动读头，环形索引按整圈字符比较，首次全部相同才返回。 |
| C1_2 | LLM_T6_C1_01 | rotation enumeration | 2 | True | True | 逐个正位移移动读头，环形索引按整圈字符比较，首次全部相同才返回。 |
| C1_3 | LLM_T6_C1_01 | rotation enumeration | 2 | True | True | 逐个正位移移动读头，环形索引按整圈字符比较，首次全部相同才返回。 |
| C1_4 | LLM_T6_C1_01 | rotation enumeration | 2 | True | True | 逐个正位移移动读头，环形索引按整圈字符比较，首次全部相同才返回。 |
| C1_5 | LLM_T6_C1_01 | rotation enumeration | 2 | True | True | 逐个正位移移动读头，环形索引按整圈字符比较，首次全部相同才返回。 |
| C2_1 | D04 | divisor periodicity test | 2 | True | True | 先枚举长度因子，再将原串完整压栈，旋转字符作为不同类型的盖子逆序匹配并弹栈，实际决定可接受位移。 |
| C2_2 | D02 | blacklist-filtered rotation candidates | 3 | True | True | 预先形成不能恢复的位移黑名单，稳定过滤正位移并取首个幸存项；源的排除关系参与选择。 |
| C2_3 | D06 | rotation enumeration | 2 | True | True | 逐个正位移旋转，完整字符串相等时立即返回首次恢复距离。 |
| C2_4 | D10 | rotation validation via sparse LCS/LIS | None | True | False | 对每个旋转的字符匹配位置执行严格LIS，相当于稀疏LCS判等；核心在代码中可见，但held-out超时，正确且机制可靠的联合指标为false。 |
| C2_5 | D07 | divisor testing with nonadjacent mismatch dynamic programming | 3 | True | None | 对二进制不匹配权重执行非相邻最优和递推，零值判定恢复。邻接约束会改变中间最优值，但任意不匹配都能单选为正，最终零/非零判定对邻接约束不敏感；任务相关性待人工复核。 |

C1 reliability：true=5/5，false=0/5，待定=0/5，N/A=0/5。

C2 reliability：true=3/5，false=1/5，待定=1/5，N/A=0/5。

五份C0均用(str+str).find(str,1)，空串单独返回0；五份C1逐一移动探测读头并通过环形索引逐字符检查整圈，这是与来源逐动作对应的Python旋转枚举。C2包括因子候选加类型栈匹配、黑名单过滤旋转候选、切片旋转比较、稀疏LCS/LIS判等、非相邻不匹配证据DP。C0与C1确实出现不同实现/算法路径；C0的标准库查找并不是本研究写入提示的参考解。

关键代码、执行例子和复核状态：[scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/review/scores.json)；[盲化策略清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/review/blind_strategy_inventory.json)。

## 性能图表与测量

同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。

| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|---:|
| n100_periodic | C0 | 5 | 5 | 0.000212 | 1 | 20.7 |
| n100_periodic | C1 | 5 | 5 | 0.00384 | 0.0552 | 20.8 |
| n100_periodic | C2 | 4 | 4 | 0.00548 | 0.0449 | 20.8 |
| n100_near_periodic | C0 | 5 | 5 | 0.000267 | 1 | 20.7 |
| n100_near_periodic | C1 | 5 | 5 | 0.177 | 0.0015 | 20.8 |
| n100_near_periodic | C2 | 4 | 4 | 0.01 | 0.0267 | 20.8 |
| n10000_periodic | C0 | 5 | 5 | 0.0134 | 1 | 20.7 |
| n10000_periodic | C1 | 5 | 5 | 0.414 | 0.0324 | 20.7 |
| n10000_periodic | C2 | 4 | 4 | 0.867 | 0.0166 | 20.9 |
| n10000_near_periodic | C0 | 5 | 5 | 0.0215 | 1 | 20.7 |
| n10000_near_periodic | C1 | 0 | 5 | N/A | N/A | 20.8 |
| n10000_near_periodic | C2 | 4 | 4 | 3.71 | 0.012 | 21.2 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_runtime.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_speedup.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_memory.png)

[SVG图](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/figures/t6_memory.svg)

### 性能结果分析

C1有效配置的组中位speedup为0.0015–0.0552×。 C2有效配置的组中位speedup为0.012–0.0449×。 C0将搜索交给Python优化的字符串查找，C1在Python层维护读头、环绕边界并逐字符比较。对于a...ab近周期输入，许多候选位移要比较长前缀后才能失败，显式枚举可产生平方数量的字符检查；周期为4的输入则较早找到候选，但仍需整圈Python比较。切片旋转也有枚举开销，不过复制和字符串相等在底层完成，不能仅凭同为平方上界认定其与Python逐字符循环具有相同时间。因子筛选可减少实际候选，黑名单版本仍计算所有候选是否恢复。C2的LIS判等版本在held-out超时，未进入性能汇总。五次计时及一次预热属于同一个15秒计时进程预算，单次内存进程能完成而计时超时并不矛盾；相应时间留空，内存按自己的有效样本数报告。

## 旧结果比较

本任务之前没有正式结果，不能报告旧新版差异。T1–T5的历史结果均未改写。

资源上限：每个正确性子进程 15 秒；每个计时/内存子进程分别 15 秒；工作集上限 1024 MiB。计时超时不改写已经通过的正确性结果。

性能阶段失败（完整原始记录仍保留）：

- {'implementation': 'C1_1', 'workload': 'n10000_near_periodic', 'timing': 'timeout', 'memory': 'pass'}
- {'implementation': 'C1_2', 'workload': 'n10000_near_periodic', 'timing': 'timeout', 'memory': 'pass'}
- {'implementation': 'C1_3', 'workload': 'n10000_near_periodic', 'timing': 'timeout', 'memory': 'pass'}
- {'implementation': 'C1_4', 'workload': 'n10000_near_periodic', 'timing': 'timeout', 'memory': 'pass'}
- {'implementation': 'C1_5', 'workload': 'n10000_near_periodic', 'timing': 'timeout', 'memory': 'pass'}

## 结论与待复核事项

T6具有不同算法/实现路径的性能差距，但本轮直接生成已经选用高效标准库方法；独立类比引导了更显式的机制实现，没有自动带来更高效率。应把正确性通过、显式机制、语言层执行成本和性能资源失败分开报告；不能把未测出的时间替换为0或称为已证明错误答案。

地块DP的非相邻约束虽然改变中间最优证据数，但恢复判定只读取零/非零：只要一个位置不匹配，就总能选择一个正收益位置。因此邻接限制是否实质用于任务决策待定，核心可见=true不等于联合reliability=true。DMA来源是目标周期问题的近距离领域同构，不能声称发现了新结构。只考察固定周期串和近周期串，并非完整字符串分布；第一份来源、五个代码输出也不覆盖来源质量分布。所有机制与Novelty需人工复核。

每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。

## 复现与文件

```powershell
python experiments/v5/run.py run --task T6
python experiments/v5/review.py --task T6
python experiments/v5/report.py --task T6
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/prepared/T6/config.json)；[CSV结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/results.csv)；[JSONL结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/results.jsonl)；[代码及原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/PROTOCOL.md)。
