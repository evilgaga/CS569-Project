# T10 v8：有独立来源的强类比规划预实验

## 任务

最长严格递增子序列长度，MBPP/548，接口 `longest_increasing_subsequence(arr)`。

Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

## 方法与材料

D直接多策略规划；A有出处来源+显式映射；M等价直接机制。每条件5个独立上下文、同block相同公开输入族和私有测试负载。先规划，再最多3份完整代码并提交最终选择；允许保留、优化既有策略，无强制新族、无修复或测试反馈。新运行不是复用v7响应；旧结果完整留档。模型gpt-6.1-sol，temperature1、reasoning low、输出上限4096。来源是研究助手依原始文献整理，独立LLM做来源审核、映射、配对审核，不是完全自动检索器，也未经人工最终复核。

每组每block API成本上限$0.12，含A/M均摊材料准备API成本。D材料成本0。实际费用不同，下表单列，不把相同上限说成花费完全相等；来源人工整理和网页检索时间未货币化。评分是研究评估成本，另计全项目账本。

### S_PATHS

Keep useful execution-plan alternatives during database query optimization without retaining every generated plan.

出处：[PostgreSQL pathnode.c add_path, retrieved 2026-11-27](https://doxygen.postgresql.org/pathnode_8c_source.html)

映射与目标新增推导：Induct on processed prefixes. For an incoming x, let i be the first index with tails[i] >= x, or the frontier length if none exists. Every preceding entry is strictly less than x, so x can extend a witness of length i, or start a length-one witness when i is zero. No longer new subsequence can end at x: its predecessor would imply an earlier-prefix tail below x at index i, contradicting the search result. Replacing entry i preserves its minimum-tail meaning and strict ordering; appending increases the largest attainable length by one. Equal values replace rather than extend. The empty frontier has length zero, and its final length is the required integer.

代码可检查机制：Inspect for a separate initially empty frontier, left-to-right input traversal, a lower-bound search for the first entry greater than or equal to the current integer, replacement or append, and return of the frontier length. Python's standard-library bisect_left can perform the search. No generated target code or tests are supplied.

边界：The source supplies a dominance-pruning principle, not a subsequence algorithm or a tails invariant. PostgreSQL's fuzzy cost comparisons, parameterization rules, ordering properties and parallel-safety comparisons do not transfer. A tails frontier need not itself be an input subsequence; returning or reconstructing a witness would require additional information. Use a separate frontier and read the input without mutation. No external state or nonstandard library is needed.

### S_FREQ

Maintain changing symbol frequencies and cumulative totals efficiently for adaptive arithmetic compression.

出处：[Peter Fenwick, Technical Report 88, 28 May 1993, A New Data Structure for Cumulative Probability Tables](https://www.cs.auckland.ac.nz/~peter-f/FTPfiles/TechRep88.pdf)

映射与目标新增推导：Make a sorted copy of distinct input values and assign increasing one-based ranks, preserving both strict order and equality. Process the original list in order. For a value of rank r, query the maximum stored score over ranks strictly below r and add one. These scores describe only earlier positions, so each candidate predecessor respects input order; the rank restriction enforces strict value increase. Apply a maximum update at r and retain the largest score seen. Induction over positions establishes that each computed score is the longest increasing subsequence ending at that position, while every stored block summarizes its designated rank interval. Zero initializes all blocks and represents no predecessor; no positions yields answer zero.

代码可检查机制：Inspect for sorted distinct coordinates, one-based equal-value ranks, a zero-initialized block array, and left-to-right processing. Prefix queries combine maxima while moving an index downward by its lowest set bit; updates combine maxima while moving upward by that bit. Each query stops at rank minus one, precedes its update, and contributes to an integer answer initialized to zero. No generated target code or tests are supplied.

边界：The source's frequency sums are not subsequence scores; the dynamic-programming recurrence and coordinate compression are target-only derivations. Sum subtraction, inverse cumulative-frequency search, arbitrary decreases and deletion do not transfer to this maximum-only structure. Coordinate ranks must preserve integer ordering exactly. Equal integers share a rank, and querying through the current rank would violate strictness. Sorting must use separate storage rather than mutate the input. The construction uses only local state and standard-library facilities.

## 正确性与费用

|组|所选正确/5|候选正确/提交|求解器API费用（含均摊准备）|
|---|---:|---:|---:|
|D|5/5|8/8|$0.0661|
|A|5/5|6/6|$0.1037|
|M|5/5|6/6|$0.1000|

错误/超时不进入性能图，也不填0；完整5个上下文分母不变。所选代码在看到测试/计时前冻结，不能以候选池最快者替换它。

## 性能图表

所选代码双规模均在同期最快手写参照1.10倍内的覆盖（次要诊断，D/A/M）：{'D': 4, 'A': 4, 'M': 5}，分母各5。该指标依赖预选的3份手写实现，不代表理论最优。

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/figures/runtime.png)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/figures/speedup.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/figures/memory.png)

各输入预热1次、计时5次取中位，再取同规模5输入中位；D基线为同输入族正确所选实现的中位数，不跨族汇总绝对时间。Windows峰值working set包含解释器、输入、预期和结果，不是纯辅助空间。有效配对对比按同block两个规模几何汇总，缺失对明确列出。

## 策略与机制

|组|实际候选策略族（多标签）|正确且实现来源机制 true/false/pending|
|---|---|---|
|D|{'patience tails and binary search': 8}|N/A|
|A|{'patience tails and binary search': 6}|6/0/0|
|M|{'patience tails and binary search': 6}|6/0/0|

最终所选代码的机制复合指标（true/false/pending，分母各5）：{'A': {'True': 5, 'False': 0, 'None': 0}, 'M': {'True': 5, 'False': 0, 'None': 0}}。候选池评分与最终选择评分分开，不能把多份候选当独立试次。

直接组所选代码与同一来源机制的重合（true/false/pending，诊断负对照，不叫类比reliability）：{'True': 5, 'False': 0, 'None': 0}。若D也有同一机制，A中出现该机制不能证明类比导致了它。该诊断在观察到部分生成策略重合后加入，属于探索性解释。

上述primary允许保留一个明确可迁移的来源机制部件，并不等于完整照搬映射后的全部目标算法。所选代码关系/动作/决策三项同时确认（true/false/pending）另列：{'D': {'True': 5, 'False': 0, 'None': 0}, 'A': {'True': 5, 'False': 0, 'None': 0}, 'M': {'True': 5, 'False': 0, 'None': 0}}；原始证据与歧义保留供人工复核。


机制分母为实际候选；false包括正确性未过，原始mechanism.primary与correct可分别筛选。M是直接机制提示的遵循情况。目录外策略维持pending，不宣称发明算法；关系/动作替换歧义由人工复核。

## 配对结果与分析

```json
[
  {
    "contrast": "A vs D",
    "valid_pairs": [
      1,
      2,
      3,
      4,
      5
    ],
    "missing_pairs": [],
    "geometric_speedup": 0.9532947852267205,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": -0.04783109973073481,
      "bootstrap_95": [
        -0.2953943534083579,
        0.25620824253693214
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.75,
      "test": "paired sign-flip randomization, exchangeability under the null"
    }
  },
  {
    "contrast": "M vs D",
    "valid_pairs": [
      1,
      2,
      3,
      4,
      5
    ],
    "missing_pairs": [],
    "geometric_speedup": 0.9324853239998834,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": -0.0699018659259421,
      "bootstrap_95": [
        -0.2908502301730042,
        0.14107944190073599
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.75,
      "test": "paired sign-flip randomization, exchangeability under the null"
    }
  },
  {
    "contrast": "A vs M",
    "valid_pairs": [
      1,
      2,
      3,
      4,
      5
    ],
    "missing_pairs": [],
    "geometric_speedup": 1.0223161273333239,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": 0.022070766195207276,
      "bootstrap_95": [
        -0.06048333282525252,
        0.12498468578748992
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.75,
      "test": "paired sign-flip randomization, exchangeability under the null"
    }
  }
]
```

D/A/M最终选择均5/5正确，全部候选分别8/8、6/6、6/6通过；本轮没有错误、超时或解析失败。来源被暂定评为grounded、映射correct、信息equivalent；T10_v2是目标调用前补齐单侧信息的修订，不是看性能重抽来源，旧拒稿保留。
同block两个规模等权的几何speedup：A/D=0.953，M/D=0.932，A/M=1.022，未校正精确符号翻转p均0.75。A比D略慢，A对M约2%的差异不能构成稳定优势。五个block包含两个随机、两个递增、一个递减场景，该权重不是任意真实应用的总体分布。
最终选择全部属于已知tails+二分策略，没有强类比发现直接组遗漏策略的证据。查询优化器来源的支配原则在此有正确且明确的映射，但直接组也自行生成相同前沿不变量；累积频率/Fenwick来源没有被当作必须实现的指令。没有为了凑三个候选而强迫生成慢算法，这正是本版允许保留与优化的设计。
递增n=3000，D/A/M所选时间中位数约0.10130/0.12595/0.12260 ms；n=100约0.00380/0.00630/0.00637 ms。D的block_001/004先扫描相邻项，确认严格递增后直接返回n，不分配tails。A/M在x超过最后尾值时直接追加，避免二分，但仍维护frontier。两者都是线性快路径，差异来自额外数组维护和分支，而不是新基础算法。D在该基准热路径不执行尾值替换，不能把速度归功于支配剪枝。
递减n=3000，D/A/M约0.14580/0.09290/0.10450 ms。block_005的D每项都调用bisect_left；A/M先判断x<=tails[0]并直接替换，跳过二分调用。该输入下tails始终仅一项，复杂度都是O(n)，收益来自调用与循环常数。这里只有一个递减block，不能把该局部收益外推成稳定的类比组优势；等价直接提示也产生同类优化。
来源可见统一复核中，三组所选代码primary均5/5，且关系/动作/决策三项均暂定true。D只称来源机制重合而非类比可靠性。这说明模型本就会的tails可与真实来源原则相符，机制出现不能证明它是类比造成的。所有评分待人工复核，例子中的理论执行说明另标示为未单独执行，并提供实际已通过的dev case作核查入口。
五次求解器API估算D/A/M约$0.0661/$0.1037/$0.1000；A/M已包含被拒初稿及通过稿的准备成本均摊。实际支出不相等，本轮不能声称同等实际开销下类比胜出。峰值working set约20.7–21.2 MiB，含解释器和输入；不能据小差异判定辅助空间相同。
本轮解决了来源薄弱和强制新策略两个流程问题，但在熟悉的MBPP任务、强模型和固定少量来源上，尚未显示A稳定超过D或M。真实来源+明确映射使干预更可解释，不自动保证更好的选型或更快代码。应保留这一结果，不按效果增加试次、改输入族或更换来源。

仅每任务5个block，输入族内仅1–3个点，区间和p值只能探索性描述；每任务共用同一2张来源卡，5次目标生成不等于5份独立材料。来源先由研究助手检索整理，不证明LLM自主发现强来源的能力。对T10修订前材料的拒绝和人工表述补齐保留版本，准备费用计入。模型生成/审核同源、沿用已观察过的任务和负载、预算实际使用差异、强基线天花板，均限制因果结论。不能把来源被暂定审核通过当作人工确认或性能保证。模型ID不是固定权重快照；可重放原始请求响应和评估，不保证重新调用逐字相同。

[逐候选CSV与人工复核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/candidate_results.csv) · [原始JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/candidate_results.json) · [材料审核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/materials/T10_v2/pair_audit/parsed.json) · [冻结协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/PROTOCOL.md)
