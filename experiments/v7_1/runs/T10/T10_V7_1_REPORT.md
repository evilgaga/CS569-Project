# T10 v7.1：修正审核后的缺失分支补充

## 任务

最长严格递增子序列长度，MBPP/548，接口 `longest_increasing_subsequence(arr)`。

Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.


每任务10个配对block：冻结初始最多3策略后，A0继续直接规划、A1提供结构化类比、A2提供同一canonical机制的等价直接提示；追加各最多3个不同基础策略，允许合法零候选耗尽，无代码修复。统一OpenAI gpt-6.1-sol、temperature=1、reasoning=low、max_completion_tokens=4096；实际返回模型版本与调用时间见原始响应/attempt记录。保持原输入族、规模、15秒/1024MiB进程限制，测试反馈不交给生成模型。B为同一组固定实现的选择实验，包含来源成本的端到端等美元预算C尚未运行。

## 审核修正与数据来源

同一10包A材料，旧审核接受0/10，新审核接受10/10；候选分维分类：{'weak_valid': 30}。这反映审核政策改变，不是重新生成了更好的材料。弱而正确、信息等价的类比允许进入实验；无证据把来源叙述薄弱当作映射错误。全部标签仍为独立上下文LLM暂定，human_reviewed=false。

复用旧代码44份，补充新代码30份；原初始、A0、已存在A1/A2和B选择未重新调用。所有正确旧/新代码与固定参照在v7.1目录统一新测量，原v7测试和计时仍保留。新生成较晚，因此是补全性探索，不是独立同期确认实验。

审核输入完整包含任务合同、公开示例与每个block的公开输入族/规模；旧审核中T10第8包的100/3000是公开信息，不是泄漏。映射正确性、来源充分性、信息等价性分别给证据；名称替换可标weak，不再借distinct_mechanisms混淆三算法差异和来源丰富度。三候选数量、顺序、原始内容不改，B实际采用的v2表述和固定实现不改。

## 正确性和完整分母

|阶段|旧版通过/解析候选|补充版通过/解析候选|有效响应/10|新增模型调用|
|---|---:|---:|---:|---:|
|initial|30/30|30/30|10|0|
|A0|10/14|10/14|10|0|
|A1|0/0|11/14|10|10|
|A2|0/0|10/16|10|10|

|block|阶段|候选|生成来源|开发状态|held-out状态|
|---|---|---:|---|---|---|
|1|A1|2|supplement_v7_1|pass|timeout|
|2|A1|2|supplement_v7_1|pass|timeout|
|2|A0|2|reused_v7|pass|timeout|
|2|A2|2|supplement_v7_1|timeout|timeout|
|3|A2|2|supplement_v7_1|pass|timeout|
|4|A2|2|supplement_v7_1|pass|timeout|
|5|A2|2|supplement_v7_1|pass|timeout|
|5|A1|2|supplement_v7_1|pass|timeout|
|7|A0|2|reused_v7|pass|timeout|
|8|A2|2|supplement_v7_1|pass|timeout|
|8|A0|2|reused_v7|pass|timeout|
|9|A0|2|reused_v7|pass|timeout|
|9|A2|2|supplement_v7_1|timeout|timeout|

timeout表示资源内未完成验证，不等于已经发现错误返回值。失败不进入性能汇总，计划block仍保留。

## 策略、覆盖与机制遵循

|阶段|策略族计数（可多标签）|新增族且近优/10|pending/10|任意追加近优/10|
|---|---|---:|---:|---:|
|initial|{'coordinate compressed tree': 10, 'patience tails and binary search': 10, 'quadratic endpoint dynamic programming': 10}|N/A|0|N/A|
|A0|{'other_pending': 10, 'exhaustive subsequences': 4}|0|4|4|
|A1|{'other_pending': 11, 'exhaustive subsequences': 3}|0|3|3|
|A2|{'other_pending': 10, 'exhaustive subsequences': 6}|0|2|2|

初始近优覆盖：旧测量10/10，新测量10/10。初始代码没有重新生成；若边界标签变化，来源是同代码重测/参照归一化，而非类比改进。近优要求同一实现两规模均不超过同期固定参照最佳时间1.10倍。目录外不是新算法证明，仍待人工归类。

|阶段|正确且遵循true|false|pending|来源关系true|来源动作true|
|---|---:|---:|---:|---:|---:|
|A1|0|8|6|1|0|
|A2|0|10|6|1|0|

分母为各阶段实际提交的候选代码；完整计划分母另外保留为10个block。true要求正确且实现核心机制，false也包括正确性未过/超时，因此不是纯机制评分错误数；原始mechanism.primary和correct字段可分别筛选。关系/动作列为独立暂定机制标签，不意味着该代码通过正确性。A2是直接机制提示的遵循情况，不称类比reliability。

旧代码标签按相同stage/candidate和源码原文转移，未重新付费抽取旧评分；新代码独立盲化归类，再单独检查源码与源机制。材料weak不自动意味着实现不遵循；通用输入约束相同也不自动算核心机制出现。保留关系而替换具体动作的歧义继续pending。

## 图表

![outcomes](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/figures/t10_outcomes.png)

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/figures/t10_runtime.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/figures/t10_memory.png)

点代表候选实现，不是独立模型试次。运行时间按输入族/规模分开，每输入预热一次、计时五次取中位数，再取五输入中位数；组IQR不是置信区间。性能图包含全部正确候选，不是外部挑最快后宣称部署速度。Windows峰值working set包括解释器、输入、预期与结果；不能直接当纯辅助空间。所有条件同一CPU/Python、相同输入、固定混排，新测量独立保存。

## 结果分析

共同可用材料子集现为10/10。A0、A1、A2任意追加近优覆盖分别为4/10 / 3/10 / 2/10。该指标衡量候选池覆盖，不表示模型实际选择部署了最快候选。

本轮A来源全部或主要是弱类比，不能由此推断丰富、独立来源的强结构化类比效果。初始方法与来源通常重叠，要求追加不同策略会限制保留原核心动作的空间；不能把允许显式改变后的低动作遵循一概称为模型忽视指令。不同策略未必更快；单调/不相交早退需与新算法主体的效率分开解释。

B选择复用，未重跑。其评价仍针对原固定手写实现/原冻结参照，不混同为本轮生成代码速度。B0/B1相同选择对数：10/10。

```json
{
  "A_effects": [],
  "B_paired_logloss_effect": {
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
}
```

仍为每任务10个原block，不把复用、晚补、候选或计时重复当新独立样本。审核规则后改、晚补生成时间不同、同模型产生和审核、弱来源占比高、目录外标签待判，均限制因果推断。C端到端等美元预算实验未运行。

### 结合代码的具体解读

完整10个配对block下，任意追加双规模近优覆盖A0/A1/A2分别4/10、3/10、2/10；初始已达10/10。A1对A2多一个block，但未超过A0，不能称为稳定类比优势。主发现尚有4/3/2个pending，均不直接计作发现成功。A0代码未重新生成，旧测量3/10到新测量4/10的变化应归入重测和10%阈值敏感性，而非审核改善或类比收益。

初始每个block均已包含tails+binary search、坐标树、逐位置动态规划三类，也就是来源给出的主要方法。追加必须与初始不同，A0/A1/A2于是都常把LIS归约为与sorted(set(arr))求LCS，或尝试穷举。随机输入block_003的A1/A2位并行LCS在n=3000分别约1.0481/1.0695 ms，相对同期最快固定参照慢3.53/3.60倍。新的归约增加排序、掩码构建和大整数运算；它是可行的已知策略，并不自然优于针对LIS的短tails数组和C实现bisect。

A1的近优覆盖全部发生于descending的block_002/005/008，A2在005/008。block_002/A2在n=3000比参照快，但n=100为参照1.145倍，因此不满足两个规模都<=1.10的预定规则。近优不能只挑较大规模。A1 block_008第二候选以非递增链的二分图最大匹配求n-matching，但首先执行all(arr[i] <= arr[i-1])返回1；其n=3000约0.1507 ms，仅相当于参照1.054倍。此负载根本没有执行匹配主体，不能将速度归给匹配算法。该目录外方法的族标签与动作归属仍待人工复核。

A1共14份代码，11份通过、3份held-out超时；A2共16份，10份通过，4份仅held-out超时、2份开发和held-out均超时。旧A0仍10/14通过、4份held-out超时。失败主要涉及显式搜索或枚举，不能把开发测试通过当作规模可行性证明。所有正确实现与参照的计时和内存均成功记录，没有用0替代失败。

正确且遵循核心机制的复合指标，A1 true/false/pending=0/8/6，A2=0/10/6；false含正确性未过/超时，纯机制判断须另看mechanism.primary。输入顺序、严格比较等一般关系被保留，而来源特有的tail替换、前驱逐项检查或Fenwick查询常被LCS/搜索替换。追加指令允许说明替换，并且原来源策略已在初始池中，所以不能将这些标签简单当作模型拒绝使用类比。

正确追加实现的峰值working set中位数约20.7–22.1 MiB，解释器和输入对象占据很大部分；数值相近不足以证明辅助空间相同。递减输入上的匹配代码因早退没有建立图，不能拿这组峰值估计其一般图存储开销。

新审核将原0/10包可用修正为10/10，补充20个上下文、30份代码；其中21份通过。30个A材料候选仍全部为暂定weak_valid，并未改造成独立来源充分的强类比。晚补批次与旧A0不同时、同模型生成和审核、初始策略覆盖天花板、阈值与目录外标签待复核，都限制因果推断。应保留此次非阳性/不稳定结果，不据此删任务或重抽来源。


## 文件与复现

[候选CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/candidate_results.csv) · [完整JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/candidate_results.json) · [人工代码复核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/human_review.csv) · [原v7报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/T10_V7_REPORT.md)

[新审核规则](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/PROTOCOL.md) · [逐候选材料复核CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/material_review.csv)

```powershell
python experiments/v7_1/run.py generate --task T10
python experiments/v7_1/run.py evaluate --task T10
python experiments/v7_1/score.py --task T10
python experiments/v7_1/report.py --task T10
```
