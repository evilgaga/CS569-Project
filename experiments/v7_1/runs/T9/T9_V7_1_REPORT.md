# T9 v7.1：修正审核后的缺失分支补充

## 任务

最长公共子序列长度，MBPP/187，接口 `longest_common_subsequence(X, Y, m, n)`。

Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0. Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.


每任务10个配对block：冻结初始最多3策略后，A0继续直接规划、A1提供结构化类比、A2提供同一canonical机制的等价直接提示；追加各最多3个不同基础策略，允许合法零候选耗尽，无代码修复。统一OpenAI gpt-6.1-sol、temperature=1、reasoning=low、max_completion_tokens=4096；实际返回模型版本与调用时间见原始响应/attempt记录。保持原输入族、规模、15秒/1024MiB进程限制，测试反馈不交给生成模型。B为同一组固定实现的选择实验，包含来源成本的端到端等美元预算C尚未运行。

## 审核修正与数据来源

同一10包A材料，旧审核接受4/10，新审核接受10/10；候选分维分类：{'weak_valid': 30}。这反映审核政策改变，不是重新生成了更好的材料。弱而正确、信息等价的类比允许进入实验；无证据把来源叙述薄弱当作映射错误。全部标签仍为独立上下文LLM暂定，human_reviewed=false。

复用旧代码56份，补充新代码16份；原初始、A0、已存在A1/A2和B选择未重新调用。所有正确旧/新代码与固定参照在v7.1目录统一新测量，原v7测试和计时仍保留。新生成较晚，因此是补全性探索，不是独立同期确认实验。

审核输入完整包含任务合同、公开示例与每个block的公开输入族/规模；旧审核中T10第8包的100/3000是公开信息，不是泄漏。映射正确性、来源充分性、信息等价性分别给证据；名称替换可标weak，不再借distinct_mechanisms混淆三算法差异和来源丰富度。三候选数量、顺序、原始内容不改，B实际采用的v2表述和固定实现不改。

## 正确性和完整分母

|阶段|旧版通过/解析候选|补充版通过/解析候选|有效响应/10|新增模型调用|
|---|---:|---:|---:|---:|
|initial|30/30|30/30|10|0|
|A0|14/14|14/14|10|0|
|A1|6/6|13/13|10|6|
|A2|6/6|15/15|10|6|

## 策略、覆盖与机制遵循

|阶段|策略族计数（可多标签）|新增族且近优/10|pending/10|任意追加近优/10|
|---|---|---:|---:|---:|
|initial|{'rolling row dynamic programming': 10, 'sparse matching subsequence algorithm': 10, 'bitset LCS': 10}|N/A|0|N/A|
|A0|{'other_pending': 14}|0|5|5|
|A1|{'other_pending': 13}|0|5|5|
|A2|{'other_pending': 15}|0|5|5|

初始近优覆盖：旧测量9/10，新测量9/10。初始代码没有重新生成；若边界标签变化，来源是同代码重测/参照归一化，而非类比改进。近优要求同一实现两规模均不超过同期固定参照最佳时间1.10倍。目录外不是新算法证明，仍待人工归类。

|阶段|正确且遵循true|false|pending|来源关系true|来源动作true|
|---|---:|---:|---:|---:|---:|
|A1|0|6|7|1|0|
|A2|0|6|9|1|0|

分母为各阶段实际提交的候选代码；完整计划分母另外保留为10个block。true要求正确且实现核心机制，false也包括正确性未过/超时，因此不是纯机制评分错误数；原始mechanism.primary和correct字段可分别筛选。关系/动作列为独立暂定机制标签，不意味着该代码通过正确性。A2是直接机制提示的遵循情况，不称类比reliability。

旧代码标签按相同stage/candidate和源码原文转移，未重新付费抽取旧评分；新代码独立盲化归类，再单独检查源码与源机制。材料weak不自动意味着实现不遵循；通用输入约束相同也不自动算核心机制出现。保留关系而替换具体动作的歧义继续pending。

## 图表

![outcomes](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/figures/t9_outcomes.png)

![runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/figures/t9_runtime.png)

![memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/figures/t9_memory.png)

点代表候选实现，不是独立模型试次。运行时间按输入族/规模分开，每输入预热一次、计时五次取中位数，再取五输入中位数；组IQR不是置信区间。性能图包含全部正确候选，不是外部挑最快后宣称部署速度。Windows峰值working set包括解释器、输入、预期与结果；不能直接当纯辅助空间。所有条件同一CPU/Python、相同输入、固定混排，新测量独立保存。

## 结果分析

共同可用材料子集现为10/10。A0、A1、A2任意追加近优覆盖分别为5/10 / 5/10 / 5/10。该指标衡量候选池覆盖，不表示模型实际选择部署了最快候选。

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

补全后A0/A1/A2各有5/10个block追加双规模近优代码，初始本身已覆盖9/10。A1相对A0或等价直接提示A2没有出现描述性的覆盖优势。初始全部已有网格/位并行/稀疏匹配等来源策略，要求追加不同基础策略后，三个分支都转向目录外方法；主发现各有5个pending，不能把pending当作发现成功或算法创新。

例如block_001的A1、A2都转向Myers编辑图前沿：维护diagonal→furthest x，沿相等字符延伸，以(m+n-D)//2返回LCS长度。A1并没有因为类比而选出A2遗漏的策略。该方法在编辑距离小时可能有效；本次密集共享字母输入上编辑距离并不小，Python字典与逐对角循环开销明显。block_010/A2在n=300约4.019 ms，是同block最快固定参照的43.12倍。策略不同不等于适合公开负载。

按全部正确追加候选作描述性汇总：dense n=300运行时间中位数A0/A1/A2分别4.2862/4.6769/4.6686 ms；disjoint n=300分别0.01130/0.01160/0.01235 ms。这不是配对效应估计，也不是实际部署选择器速度。disjoint近优主要与不相交检测/早退有关，不能归功于Myers主体；这些输入结构直接规划也能识别。

A1共13份正确代码，主机制评分true=0、false=6、pending=7；A2共15份为0/6/9。具体代码保留字符相等、前缀边界等任务关系，但常显式替换来源的位掩码、网格递推或匹配位置前沿。通用任务语义保留不足以证明来源核心机制出现；关系保留而动作替换的边界维持待人工复核。此版追加指令允许说明机制改变，不能将低动作遵循直接解读为模型违抗必须照做。

新审核让原4/10包可用变成10/10，新增12个上下文、16份代码，全部通过；它修复了来源薄弱与映射错误混淆造成的缺失，不证明生成器现在能提供更强类比。30个A来源候选仍全部weak_valid，同模型生成和暂定审核、晚补批次、强基线天花板共同限制因果结论。


## 文件与复现

[候选CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/candidate_results.csv) · [完整JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/candidate_results.json) · [人工代码复核](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/human_review.csv) · [原v7报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/T9_V7_REPORT.md)

[新审核规则](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/PROTOCOL.md) · [逐候选材料复核CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/material_review.csv)

```powershell
python experiments/v7_1/run.py generate --task T9
python experiments/v7_1/run.py evaluate --task T9
python experiments/v7_1/score.py --task T9
python experiments/v7_1/report.py --task T9
```
