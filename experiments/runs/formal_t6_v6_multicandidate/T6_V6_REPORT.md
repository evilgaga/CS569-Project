# T6 多类比候选与有依据选择实验（v6）

## 任务与设计

字符串首次恢复的旋转距离，MBPP/9，接口 `find_Rotations(str)`。

Implement find_Rotations(str). str is a Python Unicode string. Return the smallest positive left rotation distance in 1..len(str) that restores the identical string; rotating the full length is permitted. Return 0 for empty input. Matching is exact per code point, case-sensitive, without normalization. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

公开给全部条件的工作负载画像：Lengths 100 and 10000. Both repeated-block strings and strings with no short restoring period matter. Exact Unicode equality.

D3：无类比，提出3种策略后选择；S1：同一包中固定随机抽取1个类比并实现；M3：比较包中3份类比并选择1份实现。每任务5个独立候选包，每包3份计算机领域来源；S1/M3配对共享包，输入顺序和单来源索引在生成前抽样固定。代码模型先独立输出选择JSON，提交后才生成一个实现，不能在修复时换来源。

新鲜开发/held-out/benchmark种子，沿用原契约、独立oracle、相同规模、预热/重复与v5.1评估器。每组5次新上下文，gpt-6.1-sol/温度1/reasoning low/4096输出上限相同。选择与代码调用每组各一次，至多一次开发代码修复。来源准备额外成本另记，不能称全流水线成本严格相等。没有开发性能反馈选来源，也没有生成3份代码后外部择优。

## 候选包与选择记录

| 包 | 来源 ID | 标题 | 首份有效描述词数 |
|---|---|---|---:|
| 1 | T6_B1_A1 | Failure-Link Framing for Repeated Packet Payloads | 65 |
| 1 | T6_B1_A2 | Recovering the Next Identical Ring Alignment | 59 |
| 1 | T6_B1_A3 | Exact Tiling Validation for Repeated Storage Extents | 60 |
| 2 | T6_B2_A1 | Failure Links for Reusing Partial Matches | 60 |
| 2 | T6_B2_A2 | Exact Verification of Repeated Storage Extents | 60 |
| 2 | T6_B2_A3 | Bit-Parallel Elimination of Circular Alignments | 61 |
| 3 | T6_B3_A1 | Failure Links for Reusable Frame Prefixes | 58 |
| 3 | T6_B3_A2 | Locate the Next Identical Window in a Circular Address Space | 55 |
| 3 | T6_B3_A3 | Validate Divisor-Sized Hyperperiod Tiles | 59 |
| 4 | T6_B4_A1 | Failure-link recovery in a streaming frame recognizer | 58 |
| 4 | T6_B4_A2 | Exact repeated-chunk validation over feasible chunk sizes | 58 |
| 4 | T6_B4_A3 | Intersecting bitmap constraints over cyclic alignments | 59 |
| 5 | T6_B5_A1 | Failure-Link State in a Streaming Frame Recognizer | 58 |
| 5 | T6_B5_A2 | Divisor-Restricted Repeated-Extent Verification | 58 |
| 5 | T6_B5_A3 | Intersecting Bitmap Constraints Over Circular Offsets | 60 |

5包共15个候选均为计算机过程，主要为失败链接、精确窗口重现、因子平铺、位图交集，单包内有不同状态/决策机制。S1的固定随机抽样为包1/2失败链接、包3窗口查找、包4/5因子平铺。所有包已在任何选择/代码之前固定。

跨包重复算法家族，来源包含直接算法指导；不能把后续效果仅归于类比表述。首响应领域标签为computing: 子领域，统一触发一次格式修复为computing；标题与机制保持不变，不是适配性/性能重抽。来源解释可能接近目标算法重述，全部待人工复核。

| 实现 | 承诺选择 | 选择依据（模型预测） |
|---|---|---|
| D3_1 | P1 | Commit to P1. It expresses the requested rotation directly, preserves Unicode equality without normalization, and is predicted to minimize CPython overhead across both public lengths and both workload families. P2 offers a portable algorithmic linear bound but adds Python-level processing and a prefix table. P3 benefits some short-period inputs but performs avoidable candidate construction. These are structural cost predictions, not benchmark results. |
| D3_2 | P1 | Select P1 before implementation. It directly represents restoring rotations as bounded substring occurrences and delegates scanning to optimized native Unicode operations. For lengths 100 and 10000, its linear allocation is modest, and predicted interpreter overhead is lower than KMP. Unlike divisor testing, it avoids repeated candidate construction. These are structural cost predictions, not measured benchmarks; portable search complexity remains implementation-dependent. |
| D3_3 | P1 | Commit to P1. It maps the requested rotation directly to a standard-library string search, preserves exact Unicode semantics, and is predicted to minimize CPython interpreter overhead at both public lengths. Its single doubled-string allocation is reasonable at length 10000. P2 offers stronger implementation-independent linear guarantees but more Python-level work; P3 introduces divisor-sensitive repeated reconstruction. These are cost predictions, not measurements. |
| D3_4 | P2 | Commit to P2. Its first-positive-match interpretation directly implements the rotation contract, including empty input and the full-length fallback. For the stated lengths and both workload families, native Unicode concatenation and search are predicted to have lower interpreter overhead than KMP and less repeated work than divisor testing. These are cost predictions, not measurements; search complexity is implementation-dependent outside modern CPython. |
| D3_5 | P1 | Commit to P1. It directly represents restoring rotations as substring offsets, covers both public lengths and workload families, and delegates matching to native Unicode string operations. Its doubled-string allocation is modest at the stated sizes. P2 offers a stronger implementation-independent time guarantee but adds Python-level work and table storage. P3 can benefit from short periods but performs avoidable candidate construction. These are structural cost predictions, not benchmark claims. |
| S1_1 | T6_B1_A1 | The sole supplied source directly matches the required minimum restoring rotation through the equivalence between restoring shifts and exact repeating periods. Its failure-link core provides linear worst-case time for both repeated-block and nonperiodic inputs at both public lengths. The auxiliary prefix table and Python-loop overhead are acceptable predicted costs; no benchmark claims are needed. |
| S1_2 | T6_B2_A1 | The sole supplied source coherently maps to the contract: its failure-link overlap computation identifies a potential tiling width, and divisibility distinguishes genuine repetition from an incidental border. Predicted linear time serves both public workload families at both stated lengths, with linear auxiliary storage and no materialized rotations. Selection is committed to this core. |
| S1_3 | T6_B3_A2 | The sole supplied candidate exactly models the contract: restoring left rotations are identical full-length windows in the doubled string, and searching strictly after zero selects the smallest positive distance. It handles both workload families using native Unicode operations with predicted linear-scale work and linear auxiliary storage, without normalization or mutation. |
| S1_4 | T6_B4_A2 | The supplied core directly finds the smallest repeated block, which equals the minimum positive restoring rotation. It supports exact Unicode semantics without transformations and naturally permits the full-length answer. Its predicted costs are suitable for the stated lengths, with native string comparisons offsetting some Python overhead. No benchmarks are claimed. |
| S1_5 | T6_B5_A2 | Select the supplied divisor-restricted verification core because it directly characterizes the required minimum positive restoring distance and supports exact Unicode matching with constant auxiliary storage. Predicted performance is suitable for the stated lengths, particularly when short repeated blocks succeed early or incorrect widths mismatch quickly. Its explicit drawback is repeated Python-level verification for adversarial near-periodic strings. |
| M3_1 | T6_B1_A2 | Select doubled-string native search because its windows exactly encode the required rotations and its first positive match directly supplies the answer. For both public lengths and both periodicity families, it avoids Python-level scanning while using linear auxiliary storage. These are anticipated costs, not measured benchmarks. Failure links offer explicit worst-case linearity but more interpreter work; divisor validation adds candidate handling and potentially repeated scans. |
| M3_2 | T6_B2_A1 | Select failure links because they provide exact code-point matching and a uniform O(n) time bound for both public lengths and workload families. Divisor verification may benefit from native comparisons but can revisit substantial portions of the string. Bit masks exploit native integer operations but introduce large intermediates and alphabet-dependent storage. These are cost predictions, not measured performance claims. |
| M3_3 | T6_B3_A2 | Select doubled-string search because it exactly models the requested rotations and moves matching into CPython's native string implementation. At the stated lengths, its linear-size temporary buffer is modest, and it avoids Python-level validation or failure-link loops for both repeated and nonperiodic inputs. These are cost predictions, not measurements; substring-search complexity is implementation-dependent. |
| M3_4 | T6_B4_A1 | Commit to T6_B4_A1. Its failure-link core directly identifies the minimum repeating unit in linear worst-case time, with modest linear storage at both public lengths. Chunk validation may benefit from CPython's C-level comparisons but can revisit substantial input across candidate divisors. Bitmap constraints introduce larger storage and alignment-processing costs without a contract-specific benefit. These are complexity and overhead predictions, not benchmark results. |
| M3_5 | T6_B5_A1 | Commit to T6_B5_A1. Its failure-link state directly yields the minimum restoring period with deterministic linear time and manageable linear space at both specified lengths. Divisor verification may win on easy tiny-period inputs but can repeat substantial comparison work. Bitmap filtering adds allocation and alphabet-sensitive storage without a needed contract benefit. These are analytical cost predictions, not measured results. |

逐项fit、时间/空间预测、CPython成本、完整ranking、所选/未选来源及原始请求：[正式运行目录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate)。这些是模型的事前理由，不是已经测得的证据。

## 正确性与失败

| 条件 | 通过/5 | 无法映射 | 失败/未验证 | 选用修复数 |
|---|---:|---:|---:|---:|
| D3 | 5 | 0 | 0 | 0 |
| S1 | 5 | 0 | 0 | 0 |
| M3 | 5 | 0 | 0 | 0 |

## 策略与所选核心机制

全部评分为本地暂定，待人工复核。Novelty参照本轮D3；等级3只是预先目录之外，不代表发明算法。

| 实现 | 策略 | Novelty | 核心可见 | 正确且遵循 | 依据 |
|---|---|---:|---|---|---|
| D3_1 | doubled string search | 1 | N/A | N/A | 承诺的直接策略为双串原生查找，代码按首次正偏移搜索或无早期匹配时返回全长。无来源，机制N/A。 |
| D3_2 | doubled string search | 1 | N/A | N/A | 承诺的直接策略为双串原生查找，代码按首次正偏移搜索或无早期匹配时返回全长。无来源，机制N/A。 |
| D3_3 | doubled string search | 1 | N/A | N/A | 承诺的直接策略为双串原生查找，代码按首次正偏移搜索或无早期匹配时返回全长。无来源，机制N/A。 |
| D3_4 | doubled string search | 1 | N/A | N/A | 承诺的直接策略为双串原生查找，代码按首次正偏移搜索或无早期匹配时返回全长。无来源，机制N/A。 |
| D3_5 | doubled string search | 1 | N/A | N/A | 承诺的直接策略为双串原生查找，代码按首次正偏移搜索或无早期匹配时返回全长。无来源，机制N/A。 |
| S1_1 | prefix function periodicity | 2 | True | True | 实际建立并沿失败链接回退的prefix表，使用末尾最长border求跨度并检查整除，所选失败链接核心已实现。 |
| S1_2 | prefix function periodicity | 2 | True | True | 实际建立并沿失败链接回退的prefix表，使用末尾最长border求跨度并检查整除，所选失败链接核心已实现。 |
| S1_3 | doubled string search | 1 | True | True | 双串的长度窗口表示循环位移，原生find从偏移1搜索首个等同窗口，实际实现所选窗口源。 |
| S1_4 | divisor periodicity test | 2 | True | True | 升序枚举整除长度的块宽，以块比较或模索引检查平铺，首次成功决定返回；所选存储平铺核心参与计算。 |
| S1_5 | divisor periodicity test | 2 | True | True | 升序枚举整除长度的块宽，以块比较或模索引检查平铺，首次成功决定返回；所选存储平铺核心参与计算。 |
| M3_1 | doubled string search | 1 | True | True | 双串的长度窗口表示循环位移，原生find从偏移1搜索首个等同窗口，实际实现所选窗口源。 |
| M3_2 | prefix function periodicity | 2 | True | True | 实际建立并沿失败链接回退的prefix表，使用末尾最长border求跨度并检查整除，所选失败链接核心已实现。 |
| M3_3 | doubled string search | 1 | True | True | 双串的长度窗口表示循环位移，原生find从偏移1搜索首个等同窗口，实际实现所选窗口源。 |
| M3_4 | prefix function periodicity | 2 | True | True | 实际建立并沿失败链接回退的prefix表，使用末尾最长border求跨度并检查整除，所选失败链接核心已实现。 |
| M3_5 | prefix function periodicity | 2 | True | True | 实际建立并沿失败链接回退的prefix表，使用末尾最长border求跨度并检查整除，所选失败链接核心已实现。 |

D3五份均自行选择双串原生查找；S1为两份失败链接、一份双串查找、两份因子平铺；M3为两份双串查找和三份失败链接。M3在含窗口源的包1/3选择窗口，另三包选择失败链接，未选择位图。所选核心均暂定实际实现，S1/M3各5/5。候选数量没有保证覆盖D3的策略：三个包里并没有双串查找源，所以模型无法在严格来源约束下选它。模型理由重视失败链接的线性最坏界，但运行成本还取决于Python循环、表更新、原生字符串操作和实际因子数。

[逐字代码、执行例子、评分依据](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/review/scores.json)

S1 主机制评分（总分母5）：true=5，false=0，歧义待判=0。所有评分均待人工复核。

M3 主机制评分（总分母5）：true=5，false=0，歧义待判=0。所有评分均待人工复核。

## 性能图表

基线为本轮正确D3实现的中位时间；speedup>1更快。每点一个实现的5次计时中位数，组汇总中位数/IQR，IQR非置信区间。设置相同输入、独立子进程、预热1次、重复5次；输入生成/复制和验证不计时。每个测试或计时/内存进程15秒，上限1024MiB。只对正确代码测性能，失败不填0，计时和内存有效数可不同。内存为进程peak working set，含解释器、模块、输入、预期和返回对象，非纯额外空间；纵轴可能局部放大。

| 配置 | 条件 | 计时n | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|
| n100_periodic | D3 | 5 | 0.000251 | 1 | 20.7 |
| n100_periodic | S1 | 5 | 0.00322 | 0.0779 | 20.8 |
| n100_periodic | M3 | 5 | 0.0056 | 0.0448 | 20.7 |
| n100_near_periodic | D3 | 5 | 0.00027 | 1 | 20.7 |
| n100_near_periodic | S1 | 5 | 0.00964 | 0.028 | 20.8 |
| n100_near_periodic | M3 | 5 | 0.00932 | 0.029 | 20.8 |
| n10000_periodic | D3 | 5 | 0.013 | 1 | 20.7 |
| n10000_periodic | S1 | 5 | 0.287 | 0.0453 | 20.8 |
| n10000_periodic | M3 | 5 | 0.671 | 0.0194 | 21.1 |
| n10000_near_periodic | D3 | 5 | 0.0162 | 1 | 20.7 |
| n10000_near_periodic | S1 | 5 | 1.16 | 0.0139 | 20.8 |
| n10000_near_periodic | M3 | 5 | 1.03 | 0.0158 | 21.1 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_runtime.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_speedup.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_memory.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/figures/t6_memory.svg)

## 性能与选择分析

三组均通过5/5，无代码修复，全部性能测量完成。相对新鲜D3，S1四配置中位speedup为0.0139–0.0779×，M3为0.0158–0.0448×，都未超过直接三策略规划。按S1组中位时间/M3组中位时间计算，多来源选择在100/10000字符周期串上为0.575×/0.428×，反而较慢；在近周期串上为1.034×/1.131×，有约3%/13%的描述性收益。不能称为跨配置稳定提升。因子平铺在短周期较早成功且无需完整prefix表，故其常数成本可能低于模型偏好的失败链接；在近周期上要试多个因子，失败链接较有利。D3在所有上下文都提出并选用原生find，避开逐字符Python计算，仍明显更快。未做剖析/消融，不将每项操作认定为唯一原因。

## 结论与限制

T6没有支持‘提供更多类比并要求模型说明选择就必然更快’。选择依据确实被预先提交、所选核心也实现了，但来源池覆盖与理论成本/CPython实际成本之间存在差距。多来源在近周期输入有局部改进，在周期输入退化，而且没有超越强无类比多策略规划。旧版逐位旋转与本轮失败链接/窗口源不同，历史结果不能当作同条件性能提升证据。

本轮S1是同一三候选池内的随机单选，并非重新让单来源生成者独立提出其唯一最好来源；多样性请求改变来源分布。M3只有所选代码及对应S1随机代码有计时，没有全部三源的反事实性能，不能证明选择最优。所有来源都含具体算法指导，不隔离类比表达效应。每任务五包、单模型、既定规模，成本预测正确性与源码机制判断仍待人工复核；约3%的差异尤其不能当作显著效果。

只实现了被选方案，未选来源没有反事实代码时间，不能声称模型选中了实测最优来源。S1与M3共享候选包，但选中材料不同；D3已有3策略规划，因此是比历史C0更强的新对照。新实验公开工作负载画像，使用新种子；旧单来源结果仅作历史背景，不作因果基线。三个任务、每任务五包、单模型，不构成跨任务普遍效果证明。

## 复现与文件

```powershell
python experiments/v6/run.py run --task T6
python experiments/v6/review.py --task T6
python experiments/v6/report.py --task T6
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T6/config.json)；[抽样记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T6/sampling.json)；[CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/results.csv)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/manifest.json)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/PROTOCOL.md)
