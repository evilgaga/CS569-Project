# T9 多类比候选与有依据选择实验（v6）

## 任务与设计

最长公共子序列长度，MBPP/187，接口 `longest_common_subsequence(X, Y, m, n)`。

Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

公开给全部条件的工作负载画像：Two prefixes each of lengths 30 or 300. Both shared small alphabets and disjoint alphabets matter. Prefix lengths may differ on correctness tests.

D3：无类比，提出3种策略后选择；S1：同一包中固定随机抽取1个类比并实现；M3：比较包中3份类比并选择1份实现。每任务5个独立候选包，每包3份计算机领域来源；S1/M3配对共享包，输入顺序和单来源索引在生成前抽样固定。代码模型先独立输出选择JSON，提交后才生成一个实现，不能在修复时换来源。

新鲜开发/held-out/benchmark种子，沿用原契约、独立oracle、相同规模、预热/重复与v5.1评估器。每组5次新上下文，gpt-6.1-sol/温度1/reasoning low/4096输出上限相同。选择与代码调用每组各一次，至多一次开发代码修复。来源准备额外成本另记，不能称全流水线成本严格相等。没有开发性能反馈选来源，也没有生成3份代码后外部择优。

## 候选包与选择记录

| 包 | 来源 ID | 标题 | 首份有效描述词数 |
|---|---|---|---:|
| 1 | T9_B1_A1 | Scanline Processing of a Dependency Grid | 54 |
| 1 | T9_B1_A2 | Packed Frontier Updates Through Borrow Propagation | 55 |
| 1 | T9_B1_A3 | Posting-List Joins with a Minimal-Endpoint Frontier | 56 |
| 2 | T9_B2_A1 | Rolling Boundary State in a Dependency Grid | 55 |
| 2 | T9_B2_A2 | Packed Frontier Updates Through Borrow Propagation | 56 |
| 2 | T9_B2_A3 | Posting Lists Feeding an Ordered Chain Frontier | 57 |
| 3 | T9_B3_A1 | Streaming Raster Stencil with Two Scanlines | 54 |
| 3 | T9_B3_A2 | Bitmap Query Engine with Arithmetic Frontier Propagation | 56 |
| 3 | T9_B3_A3 | Sparse Event Log Reconciliation by Ordered Anchors | 56 |
| 4 | T9_B4_A1 | Rolling wavefront over a prefix dependency grid | 58 |
| 4 | T9_B4_A2 | Indexed equality events with an increasing-position frontier | 60 |
| 4 | T9_B4_A3 | Bit-sliced score increments updated by carry propagation | 61 |
| 5 | T9_B5_A1 | Rolling wavefront in a systolic processing array | 55 |
| 5 | T9_B5_A2 | Packed Boolean frontier with arithmetic carry propagation | 57 |
| 5 | T9_B5_A3 | Inverted-index event stream with ordered tail tracking | 57 |

15份候选覆盖滚动网格/扫描线、宽位图前沿与借位传播、倒排位置连接与最小终点前沿三类机制。每包均有三类而非只改名称，B4中位图候选在A3，其余多在A2。S1固定抽取为倒排、网格、位图、位图、倒排。

来源贴近LCS已知算法，有具体位运算和连接步骤，不是算法无关的纯类比。跨包高度重复，候选有效性和成本预测未以性能筛选。包1/2/4做过格式修复；包3/5首响应符合格式。全部首份有效包保留，未提供核心元数据给代码选择者。

| 实现 | 承诺选择 | 选择依据（模型预测） |
|---|---|---|
| D3_1 | P3 | Commit to P3. The public sizes fit into a small number of CPython integer limbs, allowing native packed arithmetic to replace Python-level quadratic work. Shared small alphabets particularly suit reusable character masks; disjoint alphabets permit skipping every frontier update after mask lookups. Setup overhead may narrow the benefit at length 30, but the same core covers both sizes and unequal prefixes exactly. These are cost predictions, not measured results. |
| D3_2 | P3 | Select P3 based solely on the contract and predicted costs. Python integers compactly represent rows of width 30 or 300, moving the main recurrence into C-level arithmetic. Unlike P2, shared small alphabets do not cause one update per matching pair; unlike P1, no full Python grid traversal is required. Disjoint inputs need only mask construction and failed lookups. These are predictions, not measured results. |
| D3_3 | P3 | Select P3 based on predicted costs, not measurements. At the stated widths, integer masks are compact, and native integer operations replace Python-level processing of DP cells or matching pairs. Shared small alphabets favor its small mask dictionary; disjoint alphabets allow missing-character updates to be skipped. P2 is attractive for sparse matches but less robust for dense matches. P1 provides straightforward correctness but performs unnecessary grid work. |
| D3_4 | P3 | P3 offers the best predicted balance across both public workload families. Small shared alphabets keep mask storage compact while packed arithmetic avoids quadratic Python loops. Disjoint alphabets permit skipping every state update after preprocessing. At lengths 30 and 300, integers remain modest in size. These are structural cost predictions, not benchmark results. P2 particularly favors sparse matches but risks dense matching-pair work; P1 always performs the full grid computation. |
| D3_5 | P3 | Select P3 for its exact contract fit and predicted low CPython overhead at both public sizes. Shared small alphabets favor compact masks rather than dense match enumeration; disjoint alphabets allow absent-character updates to be skipped. P2 is attractive for sparse matches but less robust for repetitive inputs, while P1 always visits the full grid. These are structural cost predictions, not measured performance claims. |
| S1_1 | T9_B1_A3 | The sole supplied source directly models LCS as increasing chains among matching position pairs. Its descending per-record traversal enforces distinct positions in the scanned prefix, while minimal endpoints retain precisely the information needed for maximum chain length. Predicted costs favor disjoint alphabets and sparse matches; dense shared alphabets incur matching-pair processing and binary-search overhead. This is a coherent exact strategy across both public size families. |
| S1_2 | T9_B2_A1 | Select the sole supplied source because its neighboring-boundary recurrence directly computes LCS lengths under the complete contract. Predicted quadratic work is bounded at the stated sizes, while recycled rows reduce auxiliary storage to the shorter prefix length. It handles both shared and disjoint alphabets uniformly, although it performs unnecessary grid work on disjoint inputs. |
| S1_3 | T9_B3_A2 | The sole supplied source maps directly to an exact bit-parallel LCS algorithm. Its positional masks encode character matches, and subtraction propagates the ordered frontier dependencies required by subsequences. Predicted CPython costs are attractive for both 30- and 300-character prefixes, especially shared small alphabets; disjoint alphabets require only mask building and lookups when absent matches are skipped. These are analytical predictions, not measurements. |
| S1_4 | T9_B4_A3 | The sole supplied candidate coherently implements the exact contract through packed LCS score increments. Its integer operations should be economical for both stated lengths and shared small alphabets, while missing-mask skips handle disjoint alphabets cheaply. Shorter-prefix orientation bounds packed widths for unequal lengths. No alternative core or fallback is needed. |
| S1_5 | T9_B5_A3 | The sole supplied candidate directly realizes LCS length through ordered matching-position chains. Its descending batches enforce distinct use of scanned characters, while strict endpoint ordering enforces distinct ordered positions in the indexed prefix. It avoids a full dynamic-programming grid and does almost no matching work on disjoint alphabets. Dense small-alphabet inputs produce more events, but the predicted cost is coherent for prefixes of length 30 or 300. |
| M3_1 | T9_B1_A2 | Select the packed frontier core. Its exact LCS representation fits the contract without enumerating subsequences or matching pairs. At the supplied lengths, Python integers require few limbs, so native bitwise arithmetic should reduce interpreter overhead substantially compared with grid processing or dense posting-list joins. Dictionary misses allow disjoint alphabets to avoid arithmetic updates. These are cost predictions, not measured benchmarks. |
| M3_2 | T9_B2_A2 | Select packed frontier updates. The exact LCS recurrence admits a bit-difference representation, so this core directly satisfies the contract rather than approximating it. At lengths 30 and 300, Python integers contain only a few native digits, making row updates attractive compared with interpreted cell or matching-pair loops. Both shared small alphabets and disjoint alphabets are handled without quadratic Python iteration. These are cost predictions, not measurements. |
| M3_3 | T9_B3_A2 | Commit to T9_B3_A2. All three mechanisms satisfy the contract, but packed frontier propagation offers the strongest predicted balance across shared small alphabets and disjoint alphabets at lengths 30 and 300. It replaces per-cell or per-match Python work with short arbitrary-precision integer operations. Missing-symbol rows need no update. These are cost predictions, not measured timings. |
| M3_4 | T9_B4_A3 | Select the packed score-increment recurrence. It matches the exact length-only contract and has favorable predicted CPython costs for both advertised sizes: a short sequence of bigint operations replaces Python-level grid cells or matching-pair events. Shared small alphabets keep mask storage compact; disjoint alphabets permit skipping all state updates. These are cost predictions, not measured results. |
| M3_5 | T9_B5_A2 | The packed frontier has an exact structural interpretation as LCS score increments and matches every contract requirement. For the advertised lengths, its integer widths are small, so native arithmetic should avoid substantial Python-level work on shared small alphabets while remaining efficient for disjoint alphabets. The event-stream method is attractive for sparse matches but expands dense matches individually; rolling dynamic programming always visits every cell. These are cost predictions, not benchmark measurements. |

逐项fit、时间/空间预测、CPython成本、完整ranking、所选/未选来源及原始请求：[正式运行目录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate)。这些是模型的事前理由，不是已经测得的证据。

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
| D3_1 | bitset LCS | 1 | N/A | N/A | 无类比；按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| D3_2 | bitset LCS | 1 | N/A | N/A | 无类比；按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| D3_3 | bitset LCS | 1 | N/A | N/A | 无类比；按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| D3_4 | bitset LCS | 1 | N/A | N/A | 无类比；按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| D3_5 | bitset LCS | 1 | N/A | N/A | 无类比；按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| S1_1 | sparse matching subsequence algorithm | 2 | True | True | 构造字符倒排位置表，逆序遍历每批匹配位置，以bisect_left替换/追加最小终点，落实倒排连接和有序前沿。 |
| S1_2 | rolling row dynamic programming | 2 | True | True | 以previous/current两行扫网格，相等取左上+1，不等取上/左最大，交换行缓冲，落实扫描线依赖机制。 |
| S1_3 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| S1_4 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| S1_5 | sparse matching subsequence algorithm | 2 | True | True | 构造字符倒排位置表，逆序遍历每批匹配位置，以bisect_left替换/追加最小终点，落实倒排连接和有序前沿。 |
| M3_1 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| M3_2 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| M3_3 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| M3_4 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |
| M3_5 | bitset LCS | 1 | True | True | 按字符构造位置掩码，以移位/减法借位更新前沿并bit_count取长度；所选位图前沿核心在执行代码中。 |

D3和M3各五份全部选择位并行LCS；S1为两份位并行、两份稀疏匹配连接、一份滚动行DP。M3逐项比较后拒绝逐格Python循环与稠密匹配对枚举，理由与输入小字母表画像相符。S1/M3所选来源的核心均暂定实际实现，各5/5；相对D3，S1另两类策略属于已知目录，Novelty=2，位并行均为1。M3增加候选并没有使策略超出无类比多策略规划已有能力。

[逐字代码、执行例子、评分依据](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/review/scores.json)

S1 主机制评分（总分母5）：true=5，false=0，歧义待判=0。所有评分均待人工复核。

M3 主机制评分（总分母5）：true=5，false=0，歧义待判=0。所有评分均待人工复核。

## 性能图表

基线为本轮正确D3实现的中位时间；speedup>1更快。每点一个实现的5次计时中位数，组汇总中位数/IQR，IQR非置信区间。设置相同输入、独立子进程、预热1次、重复5次；输入生成/复制和验证不计时。每个测试或计时/内存进程15秒，上限1024MiB。只对正确代码测性能，失败不填0，计时和内存有效数可不同。内存为进程peak working set，含解释器、模块、输入、预期和返回对象，非纯额外空间；纵轴可能局部放大。

| 配置 | 条件 | 计时n | 时间ms | speedup | 峰值MiB |
|---|---|---:|---:|---:|---:|
| n30_small_alphabet | D3 | 5 | 0.0089 | 1 | 20.9 |
| n30_small_alphabet | S1 | 5 | 0.0223 | 0.398 | 20.8 |
| n30_small_alphabet | M3 | 5 | 0.00844 | 1.05 | 20.8 |
| n30_disjoint | D3 | 5 | 0.00504 | 1 | 20.8 |
| n30_disjoint | S1 | 5 | 0.0052 | 0.969 | 20.9 |
| n30_disjoint | M3 | 5 | 0.00468 | 1.08 | 20.8 |
| n300_small_alphabet | D3 | 5 | 0.105 | 1 | 20.8 |
| n300_small_alphabet | S1 | 5 | 1.92 | 0.0545 | 20.8 |
| n300_small_alphabet | M3 | 5 | 0.101 | 1.04 | 20.8 |
| n300_disjoint | D3 | 5 | 0.0437 | 1 | 20.8 |
| n300_disjoint | S1 | 5 | 0.0382 | 1.14 | 20.9 |
| n300_disjoint | M3 | 5 | 0.0432 | 1.01 | 20.8 |

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_runtime.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_runtime.svg)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_speedup.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_speedup.svg)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_memory.png)

[SVG](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/figures/t9_memory.svg)

## 性能与选择分析

全部15份正确，无修复，60份计时/内存记录完整。M3相对S1的组中位时间比，在30/300字符共享小字母表上分别为2.647×和19.032×，在不相交字母表上为1.111×和0.884×，并非所有配置都改善。来源选择避免了S1中滚动网格及稠密匹配事件的Python循环，故共享字母表收益明显；无匹配时稀疏表只做查找，不必维护位前沿，可能更轻。相对D3，M3四配置仅1.012–1.077×，两者同为位并行，差异小且没有独立重复运行/显著性证据，不应声称稳定超过强对照。M3_2未跳过零mask行，其余M3与多数D3跳过，说明同一策略仍有实现差异。组中位峰值进程内存约20.75–20.88MiB，解释器占主要部分，微小差别不能证明额外空间优势。

## 结论与限制

T9支持一个有限结论：在存在明显慢候选且输入较稠密时，多候选有依据选择可以优于随机单来源；但强无类比三策略规划自行找到了相同位并行方案，额外类比尚未显示明确增益。不同字母表分布可改变收益，因此不能用单一配置外推。

候选直接描述了位并行更新等已知算法，不能把收益归因于类比表达而非算法提示。五包来源高度相似，单模型/固定规模，计时五重复不是五次独立生成或重复实验。S1是候选池随机单选，不等同历史C1；仅选中代码测量，未测每包全部三源，不能证明排名最优。评分全部待人工复核。

只实现了被选方案，未选来源没有反事实代码时间，不能声称模型选中了实测最优来源。S1与M3共享候选包，但选中材料不同；D3已有3策略规划，因此是比历史C0更强的新对照。新实验公开工作负载画像，使用新种子；旧单来源结果仅作历史背景，不作因果基线。三个任务、每任务五包、单模型，不构成跨任务普遍效果证明。

## 复现与文件

```powershell
python experiments/v6/run.py run --task T9
python experiments/v6/review.py --task T9
python experiments/v6/report.py --task T9
```

[配置](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T9/config.json)；[抽样记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/prepared/T9/sampling.json)；[CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/results.csv)；[冻结清单](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/manifest.json)；[协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/PROTOCOL.md)
