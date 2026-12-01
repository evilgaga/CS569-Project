# T10 v7：类比发现与选择预实验

## 任务与实验设计

最长严格递增子序列长度，MBPP/548，接口 `longest_increasing_subsequence(arr)`。

Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.

10个配对block。每块冻结无类比初始最多3个策略/代码，再分出A0继续思考、A1结构化类比、A2等价直接提示；最多各3个追加候选。B0/B1独立比较同一组固定手写实现的直接/类比表述。模型gpt-6.1-sol，temperature=1，reasoning=low，上限4096；本轮A代码不修复。初始与分支共享信息及追加上限，不代表包含来源成本的全流程等预算。C未运行。

用户于2026-11-27确认采用独立LLM+schema暂定材料审核，全部human_reviewed=false。10包来源中0包暂定接受、10包失败/拒绝；不按效果重抽。语义等价和来源质量尚未经人工确认。B为人工构建的最小框架干预，不是LLM来源，不能代表所有丰富类比。

## 正确性与策略

|阶段|提交候选|正确|正确率|新增族且近优的block/10|任意追加近优block/10|
|---|---:|---:|---:|---:|---:|
|initial|30|30|100.0%|N/A|N/A|
|A0|14|10|71.4%|0 (+3 pending)|3|
|A1|0|0|N/A|0 (+0 pending)|0|
|A2|0|0|N/A|0 (+0 pending)|0|

上表候选分母只包含成功解析的提交；不能替代全部计划block分母。

|阶段|计划block|有效响应|合法零候选耗尽|失败/不可用|
|---|---:|---:|---:|---:|
|initial|10|10|0|0|
|A0|10|10|0|0|
|A1|10|0|0|10|
|A2|10|0|0|10|

**A1/A2没有实际有效目标响应：不能作类比对直接提示的目标模型效应比较；材料失败的计划分母描述不是类比效能检验。**

仅在暂定材料合格的共同block上作描述（不能删除完整分母、不能视为独立确认样本）：

|阶段|合格材料block数|新族且近优|pending|任意追加近优|
|---|---:|---:|---:|---:|
|A0|0|0|0|0|
|A1|0|0|0|0|
|A2|0|0|0|0|

全部候选、零候选耗尽、解析失败和材料失败均保留；候选不是独立统计试次。以下代码族由隐藏来源/条件的独立LLM暂定归类，所有评分待人工复核。

|阶段|实际代码策略族计数（混合可多标签）|
|---|---|
|initial|quadratic endpoint dynamic programming: 10; coordinate compressed tree: 10; patience tails and binary search: 10|
|A0|other_pending: 10; exhaustive subsequences: 4|
|A1||
|A2||

### 未通过实现明细

|block|阶段|候选|开发状态|held-out状态|
|---|---|---|---|---|
|2|A0|2|pass|timeout|
|7|A0|2|pass|timeout|
|8|A0|2|pass|timeout|
|9|A0|2|pass|timeout|

timeout表示资源预算内未完成验证，不等同已经发现错误返回值；这些实现不进入性能汇总。

### 机制遵循（暂定）

|阶段|正确且遵循true|false|pending|关系保留true|动作保留true|
|---|---:|---:|---:|---:|---:|
|A1|0|0|0|0|0|
|A2|0|0|0|0|0|

分母为实际提交候选；材料不可用/零候选另计block失败，不能被候选分母隐藏。A2是直接机制提示的实现遵循，不是类比reliability。仅注释提及不算；代码关系保留但具体动作替换时维持pending。

初始代码双规模近优覆盖：10/10。主发现指标要求实际基础族初始未出现，且正确、双规模时间均不超过同期固定参照最小值1.10倍；同族实现变快另计，不能称发现新族。

## 图表与分析

![outcomes](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/figures/t10_outcomes.png)

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/figures/t10_runtime.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/figures/t10_memory.png)

图表保留所有正确候选，而非外部从三份代码择优的运行流水线。每代码每规模5输入、每输入预热1次计时5次取中位数，再汇总5输入；运行时间与内存按公开输入族/规模分开。样本散点不是独立模型重复，IQR不是置信区间。峰值working set含解释器、输入、预期及结果。错误/超时不填0，具体缺失见原始记录。

### 从代码解释结果

初始族分布：{'quadratic endpoint dynamic programming': 10, 'coordinate compressed tree': 10, 'patience tails and binary search': 10}。A1族分布：{}；A2：{}。如果追加与初始使用同一基础族，运行时间变化只能支持实现或特殊分支差异，不能当作策略发现。当前代码目录中的位并行、稀疏匹配、二分前沿、坐标树都是已知策略，不是算法创新证据。

A1比A0更好至多支持外部机制材料有帮助；必须同时比较A2，才能讨论类比表述的额外作用。canonical条款相同也不能自动保证整体信息完全等价；暂定材料审核限制因果结论。初始已覆盖高效族时，新增族指标会有天花板；近优代码覆盖又受实现常数和10%阈值影响，二者必须分开解释。


### 实测与代码的具体解读

T10的10包来源均未通过同模型独立上下文的暂定语义审核，因此A1/A2没有目标模型响应，不能估计类比相对直接提示的目标效应。原始包、拒绝理由和全部计划block保留，未重抽。审核采取整包门槛，拒绝一包不等于包内每个类比都错误；更不证明LLM不能产生有效类比。需要人工复核这些质量标签，不能以0个有效A1响应写出“类比没有提升”的结论。

初始30/30代码通过测试，10/10试次已经有双规模近优实现；三类基础策略是最小末尾二分、二次终点DP和坐标压缩树。初始遗漏子集为空，当前任务不能检验是否恢复原本遗漏的高效策略。A0提供额外思考后提交14份代码，10份通过，4份穷举搜索在held-out阶段超时；超时不等于找到了错误返回值。

A0自行提出LIS转为与排序去重序列的LCS、再用位并行求解的表示迁移，说明显式外部类比不是这类迁移的必要条件。但随机输入上该实现通常比二分前沿慢约3倍：例如block3在n=3000约0.888ms，固定最快参照约0.300ms；在n=100约23.7微秒而参照约8.24微秒。整数掩码、排序去重和位状态更新的开销并未自动优于原生bisect的短前沿。这里是源码支持的解释，未做剖析消融。

A0有3个试次包含双规模近优代码，但这些实现加入了单调输入检测。以递增block4为例，n=3000约0.149ms，比同期纯二分参照约0.300ms快约2倍；该路径通过扫描确认单调后直接返回长度，并未执行LCS位运算主体。递减族的早退同理返回1。因此不能把局部加速归因于位并行LCS本体，且初始集合本来已近优，额外近优不等于弥补策略遗漏。目录外身份仍待人工分类，未直接计为已确认新策略。

B0与B1的10对选择完全一致，均选最小末尾二分，固定参照选择损失均为1，双规模近最快均10/10。这是明显的选择天花板，没有观察到类比表述的增量收益。配对差为0所产生的退化bootstrap区间不能证明总体等价，也不能外推其他任务。

本任务主要给出可行性诊断：强无类比三候选规划已覆盖高效机制；额外规划能提出不同表示却不一定更快；当前来源生成+暂定审核组合没有提供可用的A材料。优先修订来源构造和任务选择，而不是从这些结果宣称类比普遍有效或无效。端到端等美元预算C未运行，不能据此作C结论。

## B：固定实现选择

|条件|有效选择/10|双规模近最快/10|几何损失中位数|
|---|---:|---:|---:|
|B0|10|10|1.0|
|B1|10|10|1.0|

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

[
  {
    "contrast": "A1-A2",
    "pairs": 10,
    "unit": "paired block",
    "interval": "percentile bootstrap; exploratory at n=10",
    "discordant_positive": 0,
    "discordant_negative": 0,
    "target_comparison_observed": false,
    "material_eligible_blocks": 0,
    "inference_scope": "planned-block protocol availability/discovery; includes material failure, not a pure target-model analogy effect",
    "planned_pipeline_difference": 0.0,
    "status": "not_estimable_no_target_observations"
  }
]

N=10为可行性pilot；每个任务分开，主发现以block计。若初始遗漏子集不足5，只作描述；不事后降低K或换任务直到阳性。跨任务四个A对比的Holm校正在两个任务均完成后汇总，不能把这里的未校正p当确认性显著。所有策略族、关系/动作/决策和主机制评分均暂定；歧义维持null/pending。

[逐候选结果与源码路径](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/candidate_results.json) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/candidate_results.csv) · [配对block](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/A_blocks.json) · [B选择依据](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/B_choices.json)

[冻结协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/PROTOCOL.md) · [执行修订](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/execution_amendment.json) · [复现说明](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/README.md)

[可填写人工复核CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/human_review.csv)。先看每block review/blind目录做策略归类，再看来源字段；CSV保留人工填写列，重导出不覆盖已有人工意见。

[B材料目标调用前质量修订记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/B_revision_record.json)：原稿、拒绝记录、修订稿和复审均保留；canonical条款与固定实现不变。
