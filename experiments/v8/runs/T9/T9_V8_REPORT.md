# T9 v8：有独立来源的强类比规划预实验

## 任务

最长公共子序列长度，MBPP/187，接口 `longest_common_subsequence(X, Y, m, n)`。

Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

## 方法与材料

D直接多策略规划；A有出处来源+显式映射；M等价直接机制。每条件5个独立上下文、同block相同公开输入族和私有测试负载。先规划，再最多3份完整代码并提交最终选择；允许保留、优化既有策略，无强制新族、无修复或测试反馈。新运行不是复用v7响应；旧结果完整留档。模型gpt-6.1-sol，temperature1、reasoning low、输出上限4096。来源是研究助手依原始文献整理，独立LLM做来源审核、映射、配对审核，不是完全自动检索器，也未经人工最终复核。

每组每block API成本上限$0.12，含A/M均摊材料准备API成本。D材料成本0。实际费用不同，下表单列，不把相同上限说成花费完全相等；来源人工整理和网页检索时间未货币化。评分是研究评估成本，另计全项目账本。

### S_LINE

Process a streamed two-dimensional image with a local convolution filter without retaining the entire image.

出处：[AMD Vitis Tutorials XD099, 2024.2, Window2D: Line and Window Buffers](https://docs.amd.com/r/2024.2-English/Vitis-Tutorials-Vitis-Hardware-Acceleration/Window2D-Line-and-Window-Buffers)

映射与目标新增推导：Define D(i,j) as the LCS length of X[:i] and Y[:j]. Boundary entries are zero. Exact code point equality gives D(i,j)=D(i-1,j-1)+1; otherwise D(i,j)=max(D(i-1,j),D(i,j-1)). The matching case follows by appending a common final character and bounding the gain from adding either final character. In the unequal case, a common subsequence must omit at least one of the two final characters. Before updating column j, the stored entry j is the upper predecessor, entry j-1 is the current left predecessor, and a scalar holds the old diagonal. Read the upper value before replacement, then carry it forward. For an explicit maximum selection, replace the upper candidate only when the left candidate is strictly greater; ties have the same length. No lexicographic, case-folded, or normalized character comparison is permitted.

代码可检查机制：Inspect for zero-initialized row storage of width n+1, a zero diagonal at each row start, left-to-right column updates, preservation of the old upper entry before overwrite, exact character equality, and return of the final row entry as an integer. Inputs remain unchanged; all state is local and uses standard Python facilities. No generated code, tests, or measured performance are supplied.

边界：The source supplies storage-lifetime reasoning, not the LCS recurrence or its proof. Convolution arithmetic, fixed filter dimensions, hardware bandwidth claims, and image boundary-padding rules do not transfer. A single row returns the requested length but does not retain enough information for ordinary traceback. Restrict all character access to the specified prefixes; empty prefixes return zero. This is provisional structural research material, not human-reviewed implementation evidence.

### S_POSTINGS

Retrieve database rows containing requested keys without checking every item of every row.

出处：[PostgreSQL 18 GIN Indexes, Introduction](https://www.postgresql.org/docs/18/gin.html)

映射与目标新增推导：Apply Hunt–Szymanski by reducing ordered matching pairs to a strictly increasing subsequence of Y positions. For each X position in increasing order, emit its matching Y positions in descending order. A strictly increasing selection then cannot take two positions from the same X occurrence, while any common subsequence supplies a valid selection across distinct X occurrences. Maintain tails so tails[k-1] is the smallest achievable Y endpoint of a length-k chain after processed matches. For each emitted position p, find the first tails entry greater than or equal to p, replacing it, or append if none exists. The strict extension condition is previous endpoint < p; using greater than or equal to in the lower-bound search prevents equal Y positions from being reused. Replacing an endpoint by a smaller one preserves length and cannot reduce future extension opportunities. The final tails length is the requested integer.

代码可检查机制：Inspect for a local character-to-position-list mapping built only from Y's requested prefix, forward scanning of X's requested prefix, reverse traversal of each matching list without constructing a full match stream, and standard-library bisect_left on a local tails list. Replacement uses the first endpoint greater than or equal to the candidate; append occurs only beyond every existing endpoint. Return the integer length of tails, including zero when no matches exist. No generated code, tests, or measured performance are supplied.

边界：Database membership does not supply the increasing-chain reduction, descending per-occurrence processing, or minimal-endpoint invariant. Database persistence, query planning, page layout, concurrency, and index maintenance operations do not transfer to this local computation. Dense repeated characters can give r=mn, so sparse indexing is not an unconditional improvement over a full dynamic program. Character keys must use exact Python string equality without normalization or case folding. This is provisional structural research material, not human-reviewed implementation evidence.

## 正确性与费用

|组|所选正确/5|候选正确/提交|求解器API费用（含均摊准备）|
|---|---:|---:|---:|
|D|5/5|10/10|$0.0776|
|A|5/5|10/10|$0.1177|
|M|5/5|10/10|$0.1154|

错误/超时不进入性能图，也不填0；完整5个上下文分母不变。所选代码在看到测试/计时前冻结，不能以候选池最快者替换它。

## 性能图表

所选代码双规模均在同期最快手写参照1.10倍内的覆盖（次要诊断，D/A/M）：{'D': 4, 'A': 5, 'M': 4}，分母各5。该指标依赖预选的3份手写实现，不代表理论最优。

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/figures/runtime.png)

![speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/figures/speedup.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/figures/memory.png)

各输入预热1次、计时5次取中位，再取同规模5输入中位；D基线为同输入族正确所选实现的中位数，不跨族汇总绝对时间。Windows峰值working set包含解释器、输入、预期和结果，不是纯辅助空间。有效配对对比按同block两个规模几何汇总，缺失对明确列出。

## 策略与机制

|组|实际候选策略族（多标签）|正确且实现来源机制 true/false/pending|
|---|---|---|
|D|{'bitset LCS': 5, 'rolling row dynamic programming': 5}|N/A|
|A|{'bitset LCS': 3, 'rolling row dynamic programming': 5, 'sparse matching subsequence algorithm': 2}|10/0/0|
|M|{'rolling row dynamic programming': 5, 'bitset LCS': 3, 'sparse matching subsequence algorithm': 2}|10/0/0|

最终所选代码的机制复合指标（true/false/pending，分母各5）：{'A': {'True': 5, 'False': 0, 'None': 0}, 'M': {'True': 5, 'False': 0, 'None': 0}}。候选池评分与最终选择评分分开，不能把多份候选当独立试次。

直接组所选代码与同一来源机制的重合（true/false/pending，诊断负对照，不叫类比reliability）：{'True': 5, 'False': 0, 'None': 0}。若D也有同一机制，A中出现该机制不能证明类比导致了它。该诊断在观察到部分生成策略重合后加入，属于探索性解释。

上述primary允许保留一个明确可迁移的来源机制部件，并不等于完整照搬映射后的全部目标算法。所选代码关系/动作/决策三项同时确认（true/false/pending）另列：{'D': {'True': 2, 'False': 0, 'None': 3}, 'A': {'True': 2, 'False': 0, 'None': 3}, 'M': {'True': 2, 'False': 0, 'None': 3}}；原始证据与歧义保留供人工复核。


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
    "geometric_speedup": 0.9188465519691196,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": -0.08463614339808515,
      "bootstrap_95": [
        -0.22985465566326485,
        0.04095291963982317
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.375,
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
    "geometric_speedup": 0.7943892676913771,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": -0.23018167629790143,
      "bootstrap_95": [
        -0.4365908188732358,
        -0.023772533722567053
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.25,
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
    "geometric_speedup": 1.1566703999406176,
    "paired_log_speedup": {
      "pairs": 5,
      "mean_difference": 0.14554553289981625,
      "bootstrap_95": [
        0.0647254533623902,
        0.24955785540110517
      ],
      "unit": "paired block",
      "interval": "percentile bootstrap; exploratory at n=5",
      "exact_p": 0.0625,
      "test": "paired sign-flip randomization, exchangeability under the null"
    }
  }
]
```

三个条件最终选择均5/5正确，全部候选各10/10通过。允许保留高效策略后，三个密集block都选位并行，两个不相交block都选字母集合检测+滚动DP后备；没有证据表明强类比发现了直接组遗漏的基础策略。旧v7强制追加新族时的表现不能和本轮直接作因果比较，因材料、规划限制和选择终点同时改变。
五个配对block、每block两个规模等权：A/D几何speedup=0.919，M/D=0.794，A/M=1.157。大于1才更快；因此A比M快约16%，但比D慢，不能宣布类比胜过直接多策略规划。A/M未校正精确符号翻转p=0.0625，只有5对且多项对比，不能作稳定或确认性优势声明。
dense n=300所选运行时间中位数D/A/M约0.1003/0.0935/0.0996 ms；disjoint n=300约0.00890/0.01110/0.01675 ms。block_004中D用set(b).isdisjoint(a)，A也用isdisjoint但多做长度/局部变量处理；M则以Python for循环逐个查询成员资格。同一逻辑的C层集合操作与Python循环常数差异，可以解释部分A比M快，而不是发现了新算法。这是结合源码的解释，不是独立常数消融证明。
统一六候选来源可见复核后，三组所选代码均有来源机制部件，primary各5/5；D仅称机制重合，不称类比reliability。关系/动作/决策三项同时确认均仍pending=5/5，说明部分机制出现和完整映射落实不能混为一谈。例如位掩码保持按字符索引位置的关系，却替换了下降遍历位置列表和端点二分。来源充分是真的，代码中的这种索引也可在无类比时自然出现，不能据此证明类比导致了它。全部标签待人工复核。
D/A/M五次求解器API估算合计约$0.0776/$0.1177/$0.1154，A和M包含来源准备均摊。上限相同不等于实际花费相同；本轮A相对D没有性能优势，且花费更多。研究评估评分费用另计累计账本。
来源由研究助手依据真实文献整理，而非证明LLM已自主学会寻找强类比。源码基线已知位并行、公开输入族简单、每族仅2–3次、超短任务计时常数和模型后台变动，都限制外推。源机制部件审核与代码是否最快是两回事，应保留当前非阳性结果。

仅每任务5个block，输入族内仅1–3个点，区间和p值只能探索性描述；每任务共用同一2张来源卡，5次目标生成不等于5份独立材料。来源先由研究助手检索整理，不证明LLM自主发现强来源的能力。对T10修订前材料的拒绝和人工表述补齐保留版本，准备费用计入。模型生成/审核同源、沿用已观察过的任务和负载、预算实际使用差异、强基线天花板，均限制因果结论。不能把来源被暂定审核通过当作人工确认或性能保证。模型ID不是固定权重快照；可重放原始请求响应和评估，不保证重新调用逐字相同。

[逐候选CSV与人工复核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/candidate_results.csv) · [原始JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/candidate_results.json) · [材料审核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/materials/T9/pair_audit/parsed.json) · [冻结协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/PROTOCOL.md)
