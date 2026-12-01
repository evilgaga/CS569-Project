# T9 v7：类比发现与选择预实验

## 任务与实验设计

最长公共子序列长度，MBPP/187，接口 `longest_common_subsequence(X, Y, m, n)`。

Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

10个配对block。每块冻结无类比初始最多3个策略/代码，再分出A0继续思考、A1结构化类比、A2等价直接提示；最多各3个追加候选。B0/B1独立比较同一组固定手写实现的直接/类比表述。模型gpt-6.1-sol，temperature=1，reasoning=low，上限4096；本轮A代码不修复。初始与分支共享信息及追加上限，不代表包含来源成本的全流程等预算。C未运行。

用户于2026-11-27确认采用独立LLM+schema暂定材料审核，全部human_reviewed=false。10包来源中4包暂定接受、6包失败/拒绝；不按效果重抽。语义等价和来源质量尚未经人工确认。B为人工构建的最小框架干预，不是LLM来源，不能代表所有丰富类比。

## 正确性与策略

|阶段|提交候选|正确|正确率|新增族且近优的block/10|任意追加近优block/10|
|---|---:|---:|---:|---:|---:|
|initial|30|30|100.0%|N/A|N/A|
|A0|14|14|100.0%|0 (+5 pending)|5|
|A1|6|6|100.0%|0 (+2 pending)|2|
|A2|6|6|100.0%|0 (+2 pending)|2|

上表候选分母只包含成功解析的提交；不能替代全部计划block分母。

|阶段|计划block|有效响应|合法零候选耗尽|失败/不可用|
|---|---:|---:|---:|---:|
|initial|10|10|0|0|
|A0|10|10|0|0|
|A1|10|4|0|6|
|A2|10|4|0|6|

仅在暂定材料合格的共同block上作描述（不能删除完整分母、不能视为独立确认样本）：

|阶段|合格材料block数|新族且近优|pending|任意追加近优|
|---|---:|---:|---:|---:|
|A0|4|0|2|2|
|A1|4|0|2|2|
|A2|4|0|2|2|

全部候选、零候选耗尽、解析失败和材料失败均保留；候选不是独立统计试次。以下代码族由隐藏来源/条件的独立LLM暂定归类，所有评分待人工复核。

|阶段|实际代码策略族计数（混合可多标签）|
|---|---|
|initial|sparse matching subsequence algorithm: 10; rolling row dynamic programming: 10; bitset LCS: 10|
|A0|other_pending: 14|
|A1|other_pending: 6|
|A2|other_pending: 6|

### 机制遵循（暂定）

|阶段|正确且遵循true|false|pending|关系保留true|动作保留true|
|---|---:|---:|---:|---:|---:|
|A1|0|3|3|1|0|
|A2|0|3|3|1|0|

分母为实际提交候选；材料不可用/零候选另计block失败，不能被候选分母隐藏。A2是直接机制提示的实现遵循，不是类比reliability。仅注释提及不算；代码关系保留但具体动作替换时维持pending。

初始代码双规模近优覆盖：9/10。主发现指标要求实际基础族初始未出现，且正确、双规模时间均不超过同期固定参照最小值1.10倍；同族实现变快另计，不能称发现新族。

## 图表与分析

![outcomes](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/figures/t9_outcomes.png)

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/figures/t9_runtime.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/figures/t9_memory.png)

图表保留所有正确候选，而非外部从三份代码择优的运行流水线。每代码每规模5输入、每输入预热1次计时5次取中位数，再汇总5输入；运行时间与内存按公开输入族/规模分开。样本散点不是独立模型重复，IQR不是置信区间。峰值working set含解释器、输入、预期及结果。错误/超时不填0，具体缺失见原始记录。

### 从代码解释结果

初始族分布：{'sparse matching subsequence algorithm': 10, 'rolling row dynamic programming': 10, 'bitset LCS': 10}。A1族分布：{'other_pending': 6}；A2：{'other_pending': 6}。如果追加与初始使用同一基础族，运行时间变化只能支持实现或特殊分支差异，不能当作策略发现。当前代码目录中的位并行、稀疏匹配、二分前沿、坐标树都是已知策略，不是算法创新证据。

A1比A0更好至多支持外部机制材料有帮助；必须同时比较A2，才能讨论类比表述的额外作用。canonical条款相同也不能自动保证整体信息完全等价；暂定材料审核限制因果结论。初始已覆盖高效族时，新增族指标会有天花板；近优代码覆盖又受实现常数和10%阈值影响，二者必须分开解释。


### 实测与代码的具体解读

T9初始10个试次均覆盖滚动DP、位并行和稀疏匹配三类基础机制，9/10已有双规模近优代码。这一任务在当前模型与三候选设置下存在强天花板。A0追加近优覆盖5/10；A1/A2各2/10，但六个材料拒绝试次不可当作模型在合格类比上失败。限定共同4个暂定合格材料block，A0、A1、A2追加近优均为2/4。没有观察到类比超过同信息直接提示的覆盖优势。

Myers插入/删除前沿与指数级子序列枚举确实不同于初始三类算法，而且无类比A0也独立提出了它们；目录外身份仍按预设维持人工待判。所有56份代码通过当前开发/held-out资源内测试，不代表最坏输入都快。稠密block1在n=300时，初始位并行约0.102ms，追加Myers约4.42ms，约慢43.5倍。相反，不相交输入上的Myers和枚举代码会先执行set(...).isdisjoint(...)并直接返回0，根本未运行编辑前沿或指数枚举主体；初始滚动DP中也已有这种早退。因此近优表现主要支持工作负载门控，而不能证明新算法主体更高效或来源机制带来收益。

B0与B1的10对实际选择完全一致：稠密5次选位并行，不相交5次选稀疏匹配。按被冻结的手写参照，两组都只有5/10在两个规模均落入5%近最快带；其余不相交试次两规模几何损失约1.073。这里体现理论稀疏性直觉与CPython具体常数之间的差距，但两种表述没有改变选择。只是同一固定参考集上的结果，不是对所有实现的全局最优判断。

A1和A2各6份正确追加代码中，主机制暂定评分均为true=0、false=3、pending=3。输出常明确宣称替换全部所供DP/位图/匹配位置动作，只保留前缀语义和不相交门控。保留通用输入输出约束不足以证明实现了类比核心；各包核心条款有的还规定状态或复杂度关系，故相似代码在不同来源下可出现false/pending差异。这里没有已确认的实质核心遵循收益，歧义保持双项记录等待人工复核。 另外，材料大多重复了初始集合已覆盖的方法，而A又要求追加不同策略；这种设置本身压缩了“新增且保留原动作”的空间。不能把动作替换一概解释为模型无视指令，因为v7提示允许显式声明改变。

主发现已确认成功为0，但A0有5个、A1/A2各2个目录外近优待判block，不能把pending当成已证伪或已确认发现。初始仅1个block缺乏近优代码，遗漏子集低于预设5个门槛，不做支持性检验。本轮同模型独立上下文既生成又审核，存在共同偏差；材料仅4/10暂定合格、无正式人工标签、参考/规模有限，结论只能是可行性诊断。未启动包含来源成本的端到端等预算C，不能声称已回答C。

一种与观察相容的解释是：在熟悉的短算法任务上，多策略提示已能调出成熟解法，额外故事主要改变表述而没有补充新的有效候选。A0自行提出Myers式编辑前沿，说明相关迁移也可能来自模型已有知识。内部检索/训练机制没有被直接测量，所以这只是解释，不是已验证的模型内部因果机制。

## B：固定实现选择

|条件|有效选择/10|双规模近最快/10|几何损失中位数|
|---|---:|---:|---:|
|B0|10|5|1.0366267365983997|
|B1|10|5|1.0366267365983997|

B损失针对准备阶段冻结的3份手写实现及同一输入集，逐规模所选/最快，两规模几何汇总；不代表模型生成对应策略必有同一速度。<=5%作为实用并列而非显著性。当前固定参照存在持续领先策略，B更像避免慢候选的诊断，不能外推复杂最优策略切换。


B0/B1实际选择相同：10/10对。配对log损失差（B1-B0，负值有利于类比）：

```json
{
  "pairs": 10,
  "mean_difference": 0.0,
  "bootstrap_95": [
    0.0,
    0.0
  ],
  "unit": "paired block",
  "interval": "percentile bootstrap; exploratory at n=10",
  "exact_p": 1.0,
  "test": "paired sign-flip randomization, exchangeability under the null"
}
```

这里的区间仅表示固定参照与输入集下的选择波动；相同选择不证明所有任务都无效。跨任务两项B检验的Holm校正见总表。

## 配对效应与人工复核

[]

N=10为可行性pilot；每个任务分开，主发现以block计。若初始遗漏子集不足5，只作描述；不事后降低K或换任务直到阳性。跨任务四个A对比的Holm校正在两个任务均完成后汇总，不能把这里的未校正p当确认性显著。所有策略族、关系/动作/决策和主机制评分均暂定；歧义维持null/pending。

[逐候选结果与源码路径](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/candidate_results.json) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/candidate_results.csv) · [配对block](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/A_blocks.json) · [B选择依据](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/B_choices.json)

[冻结协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/PROTOCOL.md) · [执行修订](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/execution_amendment.json) · [复现说明](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/README.md)

[可填写人工复核CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/human_review.csv)。先看每block review/blind目录做策略归类，再看来源字段；CSV保留人工填写列，重导出不覆盖已有人工意见。

[B材料目标调用前质量修订记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/B_revision_record.json)：原稿、拒绝记录、修订稿和复审均保留；canonical条款与固定实现不变。
