# T10 多类比候选与有依据选择实验（v6）

## 任务与设计

最长严格递增子序列长度，MBPP/548，接口 `longest_increasing_subsequence(arr)`。

Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

公开给全部条件的工作负载画像：Lengths 100 and 10000. Random values with duplicates, strictly decreasing inputs, and strictly increasing inputs all matter.

D3：无类比，提出3种策略后选择；S1：同一包中固定随机抽取1个类比并实现；M3：比较包中3份类比并选择1份实现。每任务5个独立候选包，每包3份计算机领域来源；S1/M3配对共享包，输入顺序和单来源索引在生成前抽样固定。代码模型先独立输出选择JSON，提交后才生成一个实现，不能在修复时换来源。

新鲜开发/held-out/benchmark种子，沿用原契约、独立oracle、相同规模、预热/重复与v5.1评估器。每组5次新上下文，gpt-6.1-sol/温度1/reasoning low/4096输出上限相同。选择与代码调用每组各一次，至多一次开发代码修复。来源准备额外成本另记，不能称全流水线成本严格相等。没有开发性能反馈选来源，也没有生成3份代码后外部择优。

## 候选包与选择记录

| 包 | 来源 ID | 标题 | 首份有效描述词数 |
|---|---|---|---:|
| 1 | T10_B1_A1 | Compact Frontier of Extendable Stream Histories | 57 |
| 1 | T10_B1_A2 | Ordered-Key Index with Prefix-Maximum Aggregates | 58 |
| 1 | T10_B1_A3 | Longest Dependency Depth in an Acyclic Instruction Graph | 60 |
| 2 | T10_B2_A1 | Minimal Endpoint Frontier for Ordered Stream Chains | 58 |
| 2 | T10_B2_A2 | Rank-Indexed Prefix Maximum Aggregation | 57 |
| 2 | T10_B2_A3 | Longest Dependency Depth in a Forward Acyclic Graph | 57 |
| 3 | T10_B3_A1 | Minimum-resource frontier for ordered pipeline depths | 58 |
| 3 | T10_B3_A2 | Value-indexed prefix-maximum event aggregation | 58 |
| 3 | T10_B3_A3 | Longest dependency depth in an implicit acyclic graph | 59 |
| 4 | T10_B4_A1 | Minimum-Footprint Pipeline Frontiers | 59 |
| 4 | T10_B4_A2 | Rank-Indexed Prefix Maximum Aggregation | 59 |
| 4 | T10_B4_A3 | Longest Dependency Depth in an Implicit Build Graph | 60 |
| 5 | T10_B5_A1 | Minimum terminal requirement per pipeline depth | 53 |
| 5 | T10_B5_A2 | Coordinate-indexed prefix maximum summaries | 53 |
| 5 | T10_B5_A3 | Longest dependency chain in an implicit acyclic build graph | 53 |

15份候选每包均覆盖最小末尾前沿、按值秩聚合前缀最大值、隐式有向无环依赖图最长深度三类机制。首类用替换/追加压缩前沿；第二类需严格更小值的范围查询与最大更新；第三类按位置检查早期前驱。S1预抽样为图深度、图深度、前沿、范围索引、图深度。

五包三类机制高度重复，候选描述直接指导已知LIS算法，不能据此隔离类比表达作用。五包均经一次格式修复，所有首份有效包保留，未根据结果筛选来源。单来源索引、M3显示顺序及全部输入在来源生成前固定；未把核心/映射元数据传给代码选择者。有效性/成本评估为代码生成前暂定，待人工复核。

| 实现 | 承诺选择 | 选择依据（模型预测） |
|---|---|---|
| D3_1 | P1 | Commit to P1 based on the contract and predicted costs, not measurements. It directly computes strict LIS length, preserves inputs, and uses standard-library binary search. It scales to 10000 elements without quadratic Python loops and handles decreasing inputs with a constant-size working list. P3 has competitive asymptotics but additional preprocessing and interpreted tree operations; P2 is simple but incurs quadratic work. |
| D3_2 | P1 | Commit to P1 before implementation or tests. It directly matches the strict, order-preserving, length-only contract while avoiding quadratic comparisons and coordinate-compression machinery. Standard-library bisection predicts favorable CPython overhead, and decreasing inputs naturally reduce to linear time. These are structural cost predictions, not measured benchmarks. |
| D3_3 | P1 | Commit to P1. It directly matches the length-only, strictly increasing contract with minimal machinery. Its predicted costs suit both public sizes and every workload family: duplicates are handled naturally, decreasing input is linear, and increasing or random input avoids quadratic work. P3 offers comparable asymptotic bounds with greater preprocessing and Python-loop overhead; P2 has unfavorable scaling at 10000. These are structural cost predictions, not benchmark results. |
| D3_4 | P1 | Commit to P1 before implementation or tests. Its minimum-ending invariant exactly supports strict, order-preserving, length-only LIS. It combines O(n log n) worst-case time with O(L) storage and accelerated standard-library searching. P2 has avoidable quadratic Python-level work at length 10000. P3 scales well but adds compression and Python tree traversal without providing a required capability. These cost assessments are predictions, not benchmarks. |
| D3_5 | P1 | Commit to P1 using only the contract and public workload profile. It satisfies strictness, input-order preservation, empty-input handling, and nonmutation while providing scalable worst-case performance. It avoids P2's quadratic predecessor scans and P3's compression and Python-level tree loops. Its decreasing-input behavior is linear, and duplicate handling is intrinsic to lower-bound search. These cost comparisons are predictions, not measurements. |
| S1_1 | T10_B1_A3 | Select T10_B1_A3 because its dependency-depth recurrence exactly models strictly increasing subsequences. A prefix-maximum Fenwick tree evaluates that recurrence efficiently rather than replacing it with an unrelated core. Predicted O(n log n) time and O(n) space suit both public sizes and every listed input family, avoiding quadratic predecessor scans. |
| S1_2 | T10_B2_A3 | The sole supplied source has an exact structural correspondence: increasing subsequences are paths through the forward dependency graph, and longest path depth gives their length. Its predecessor-maximum operation can be aggregated without changing the recurrence. A compressed prefix-maximum Fenwick tree avoids the quadratic edge enumeration that would be costly at length 10000. These are complexity-based predictions, not benchmark results. |
| S1_3 | T10_B3_A1 | The sole supplied candidate directly implements the minimum-tail frontier invariant needed for strict LIS length. Its replacement rule handles duplicates, and its sequential processing respects input order. Predicted costs are appropriate for both public lengths and all three workload families, without reconstructing an unrequested subsequence. |
| S1_4 | T10_B4_A2 | The supplied candidate directly expresses the LIS recurrence through maximum aggregation over earlier, strictly smaller values. Coordinate compression and a prefix-maximum Fenwick tree implement that recurrence efficiently for every public workload family without mutation or external state. Predicted Python overhead is higher than a simpler specialized method might incur, particularly for short or monotone inputs, but the selected core remains coherent and O(n log n). |
| S1_5 | T10_B5_A3 | The sole supplied candidate directly models the required subsequence recurrence and satisfies every semantic constraint. Select its explicit predecessor-scanning dynamic program. Its predicted quadratic cost is modest at length 100 and substantially less attractive at length 10000, but the contract specifies no runtime bound. This selection commits to the supplied computational core rather than substituting a different LIS algorithm. |
| M3_1 | T10_B1_A1 | Commit to T10_B1_A1. Its minimal-terminal frontier directly represents strictly increasing subsequences while discarding dominated endpoints. It avoids quadratic predecessor scans and coordinate-compression machinery. Standard-library binary search offers predicted low CPython overhead across both public lengths and all workload families, particularly decreasing inputs. These are analytical cost predictions, not benchmark results. |
| M3_2 | T10_B2_A1 | Commit to T10_B2_A1. Its ordered minimum-endpoint frontier exactly supports strictly increasing subsequence length without reconstructing a subsequence or modifying input. Predicted CPython costs favor standard-library binary search and simple list operations over coordinate compression and Python-level aggregation loops. It scales to 10000 elements across every public family, while adapting storage and search width to the attained LIS length. These are analytical predictions, not benchmark results. |
| M3_3 | T10_B3_A1 | Select T10_B3_A1 for its exact strict-subsequence semantics, O(n log(L + 1)) time, and O(L) space. It handles all stated workloads without preprocessing and can use standard-library binary search rather than Python-level tree traversals. These are cost predictions, not measured benchmarks. The selected frontier core is committed. |
| M3_4 | T10_B4_A1 | Select T10_B4_A1 for its exact strict-subsequence semantics, adaptive frontier space, and predicted low CPython overhead using bisect_left. It handles every public workload family efficiently without preprocessing. Rank aggregation is valid but adds compression and tree operations; predecessor-depth scanning is valid but quadratic. These are analytical cost predictions, not benchmark results. |
| M3_5 | T10_B5_A1 | Select T10_B5_A1 because its minimal-terminal invariant exactly supports strict LIS length with efficient processing across every public workload family. Standard-library lower-bound search avoids Python-level tree traversal, and decreasing inputs require only constant-size representative storage. These are predicted cost advantages, not measured benchmarks. The other sources fit semantically but add quadratic scanning or unnecessary coordinate-index machinery. |

逐项fit、时间/空间预测、CPython成本、完整ranking、所选/未选来源及原始请求：[正式运行目录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate)。这些是模型的事前理由，不是已经测得的证据。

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
| D3_1 | patience tails and binary search | 1 | N/A | N/A | 无类比；逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| D3_2 | patience tails and binary search | 1 | N/A | N/A | 无类比；逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| D3_3 | patience tails and binary search | 1 | N/A | N/A | 无类比；逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| D3_4 | patience tails and binary search | 1 | N/A | N/A | 无类比；逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| D3_5 | patience tails and binary search | 1 | N/A | N/A | 无类比；逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| S1_1 | coordinate compressed tree | 2 | True | None | 压缩值秩，查询rank-1的前缀最大深度并+1，之后最大更新Fenwick节点；此前位置且严格更小值的关系在执行中保留。来源要求检查图前驱，实际改成聚合查询；选择阶段已明确提交这项优化，代码实现承诺，但具体来源动作改变，主评分按用户决定待人工复核。 |
| S1_2 | coordinate compressed tree | 2 | True | None | 压缩值秩，查询rank-1的前缀最大深度并+1，之后最大更新Fenwick节点；此前位置且严格更小值的关系在执行中保留。来源要求检查图前驱，实际改成聚合查询；选择阶段已明确提交这项优化，代码实现承诺，但具体来源动作改变，主评分按用户决定待人工复核。 |
| S1_3 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| S1_4 | coordinate compressed tree | 2 | True | True | 压缩值秩，查询rank-1的前缀最大深度并+1，之后最大更新Fenwick节点；此前位置且严格更小值的关系在执行中保留。 |
| S1_5 | quadratic endpoint dynamic programming | 2 | True | True | 按位置遍历i，内层逐个检查j<i且arr[j]<arr[i]，取depths[j]最大值+1，落实隐式依赖图前驱检查与缓存深度。 |
| M3_1 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| M3_2 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| M3_3 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| M3_4 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |
| M3_5 | patience tails and binary search | 1 | True | True | 逐个到达值用bisect_left定位首个>=该值的末尾，替换或追加；严格递增、重复值不增长度，保留最小末尾前沿动作。 |

D3和M3各五份均为最小末尾前沿+bisect_left；S1为一份前沿、三份坐标压缩Fenwick树、一份二次逐前驱深度DP。三种实际策略都是预先目录中的已知策略，没有等级3。S1_1/2抽到图深度来源，但选择阶段把逐前驱检查改成Fenwick聚合，代码仍保存此前且严格更小值的最大深度递推。不能按来源标题把它们当作二次DP，也不能不加说明地记为完全遵循。按用户确认双项记录：这两份关系保留=true、具体动作保留=false、承诺核心实现=true；主机制评分待判。S1主评分true=3/5、pending=2/5；M3为true=5/5，所有评分仍待人工复核。

[逐字代码、执行例子、评分依据](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/review/scores.json)

S1 主机制评分（总分母5）：true=3，false=0，歧义待判=2。所有评分均待人工复核。

M3 主机制评分（总分母5）：true=5，false=0，歧义待判=0。所有评分均待人工复核。

关系保留、来源动作保留与承诺实现单独记录；None为待判定，不填成false或true。

|实现|来源关系保留|具体来源动作保留|事前承诺核心实现|评分边界|
|---|---|---|---|---|
|S1_1|True|False|True|图最长深度递推保留，但逐前驱检查替换为Fenwick范围聚合；按用户确认双项记录，主评分待判。|
|S1_2|True|False|True|图最长深度递推保留，但逐前驱检查替换为Fenwick范围聚合；按用户确认双项记录，主评分待判。|

[用户确认的评分处理记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/grading_resolution_T10.json)

## 性能图表

基线为本轮正确D3实现的中位时间；speedup>1更快。每点一个实现的5次计时中位数，组汇总中位数/IQR，IQR非置信区间。设置相同输入、独立子进程、预热1次、重复5次；输入生成/复制和验证不计时。每个测试或计时/内存进程15秒，上限1024MiB。只对正确代码测性能，失败不填0，计时和内存有效数可不同。内存为进程peak working set，含解释器、模块、输入、预期和返回对象，非纯额外空间；纵轴可能局部放大。

| 配置 | 条件 | 计时n | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|
| n100_random | D3 | 5 | 0.00776 | 1 | 20.8 |
| n100_random | S1 | 5 | 0.0379 | 0.205 | 20.8 |
| n100_random | M3 | 5 | 0.00806 | 0.963 | 20.7 |
| n100_descending | D3 | 5 | 0.00646 | 1 | 20.7 |
| n100_descending | S1 | 5 | 0.0441 | 0.147 | 20.8 |
| n100_descending | M3 | 5 | 0.00614 | 1.05 | 20.7 |
| n100_increasing | D3 | 5 | 0.00848 | 1 | 20.8 |
| n100_increasing | S1 | 5 | 0.0451 | 0.188 | 20.8 |
| n100_increasing | M3 | 5 | 0.00872 | 0.972 | 20.8 |
| n10000_random | D3 | 5 | 0.995 | 1 | 21.6 |
| n10000_random | S1 | 5 | 7.77 | 0.128 | 21.7 |
| n10000_random | M3 | 5 | 0.969 | 1.03 | 21.6 |
| n10000_descending | D3 | 5 | 0.478 | 1 | 21.5 |
| n10000_descending | S1 | 5 | 8.33 | 0.0575 | 22.1 |
| n10000_descending | M3 | 5 | 0.479 | 0.998 | 21.6 |
| n10000_increasing | D3 | 5 | 1.04 | 1 | 21.7 |
| n10000_increasing | S1 | 5 | 8.88 | 0.118 | 22.7 |
| n10000_increasing | M3 | 5 | 1.04 | 1.01 | 21.6 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_runtime.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_speedup.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_memory.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/figures/t10_memory.svg)

## 性能与选择分析

15份均通过测试，无修复或性能失败；90份计时/内存记录齐全。六配置中M3相对随机单来源S1的组中位时间比为4.70–17.37×，方向一致。但相对D3仅0.963–1.052×，没有稳定额外优势，两组代码几乎相同，部分份仅变量名不同。这支持多候选比较能避开本轮S1中Python树循环/二次扫描等开销，而非类比优于无类比多策略规划。Fenwick和前沿方案同为O(n log n)，前者还需排序去重、秩字典及两次Python树遍历；前沿的bisect_left在原生实现内搜索。下降输入的前沿长度为1，因此大规模下降族的相对差异更大。S1_5还会逐项扫描前驱，是较慢离群点，完整散点图保留它，不能只看组中位数。未作剖析消融，这些为源码支持的解释。n=10000时M3组中位峰值约21.59–21.61MiB，S1约21.68–22.71MiB，含解释器/输入/预期/输出，不能将进程峰值差直接视为纯算法辅助空间。

## 结论与限制

T10中多候选选择相对随机单类比在全部六个既定配置上更快，但没有稳定超过无类比三策略对照。M3选中了与D3相同的成熟策略，尚无新算法证据。单来源也能通过结构保持的优化改变实际策略，因此机制遵循必须区分关系与具体动作，不能用来源ID推断策略或性能。

五包候选家族重复、直接包含LIS已知算法指导；来源动作到选择承诺之间存在可优化的解释空间。两份图来源优化为Fenwick的主评分按用户决定暂不二分，不能据此报告S1全部遵循或完全不遵循。组中位数的方向一致不等于统计显著或跨分布普遍成立；单模型/固定种子、规模、输入族，未独立重复测量。只测被选代码，未测每包三个方案，因此不能断言每次排名最优。

只实现了被选方案，未选来源没有反事实代码时间，不能声称模型选中了实测最优来源。S1与M3共享候选包，但选中材料不同；D3已有3策略规划，因此是比历史C0更强的新对照。新实验公开工作负载画像，使用新种子；旧单来源结果仅作历史背景，不作因果基线。三个任务、每任务五包、单模型，不构成跨任务普遍效果证明。

## 复现与文件

```powershell
python experiments/v6/run.py run --task T10
python experiments/v6/review.py --task T10
python experiments/v6/report.py --task T10
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T10/config.json)；[抽样记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T10/sampling.json)；[CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/results.csv)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/manifest.json)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/PROTOCOL.md)
