# v7.1 统一复审与补充实验

旧v7材料、模型输出、计时和报告全部保留；同一材料按分离标准复审，弱而正确的类比允许进入。属于事后修订和晚补探索，不是独立确认实验。

![总览](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/figures/v7_1_overview.png)

|任务|材料放行旧→新|初始通过/候选|A0通过/候选|A1通过/候选|A2通过/候选|报告|
|---|---|---|---|---|---|---|
|T9|4→10/10|30/30|14/14|13/13|15/15|[T9](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T9/T9_V7_1_REPORT.md)|
|T10|0→10/10|30/30|10/14|11/14|10/16|[T10](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/runs/T10/T10_V7_1_REPORT.md)|

材料候选分级（包含A20包和B原稿/修订稿4包）：{'weak_valid': 68, 'grounded_valid': 4}。没有重新生成材料；若全部A为weak，不能检验强类比效果。映射、来源充分性、信息等价性和公开信息安全分别记录，全部等待人工复核。

[逐候选材料审核CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/material_review.csv) · [旧新审核对照](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7_1/review_comparison.json)

B选择没有补跑，初始/A0和已存在A1/A2没有重新生成。统一重测减少计时批次差异，但不能消除晚补生成与旧响应间的时间/模型后台漂移风险。C未运行，不能声称本轮已经证明端到端等预算优越性。

预算（按既有配置估算、非账单）：{
  "known_total_estimate_usd": 4.893112,
  "conservative_exposure_usd": 4.984342,
  "revision_increment_estimate_usd": 1.110198,
  "original_cap_usd": 10,
  "not_provider_bill": true
}

## 补全后的主要观察

T9：任意追加双规模近优代码覆盖（A0/A1/A2）为5/10/5/10/5/10；初始已近优9/10。新基础族且近优的pending数为5/5/5，不将其视为发现成功。

T10：任意追加双规模近优代码覆盖（A0/A1/A2）为4/10/3/10/2/10；初始已近优10/10。新基础族且近优的pending数为4/3/2，不将其视为发现成功。

以上是候选池覆盖，不能当作部署选择器速度；应以A1对A2判断类比表述的额外作用，A1对A0同时改变了是否获得机制提示。全部A材料暂定为弱类比，不能据此否定或证明强类比的帮助。次要近优覆盖配对检验见下列记录；这些是晚补后的探索性描述，主发现仍受目录外pending限制。

```json
[
  {
    "task": "T9",
    "contrast": "A1-A0",
    "metric": "secondary_any_added_near_optimal",
    "pairs": 10,
    "mean_difference": 0.0,
    "bootstrap_95": [
      0.0,
      0.0
    ],
    "unit": "paired block",
    "interval": "percentile bootstrap; exploratory at n=10",
    "discordant_positive": 0,
    "discordant_negative": 0,
    "exact_p": 1.0,
    "holm_p": 1
  },
  {
    "task": "T9",
    "contrast": "A1-A2",
    "metric": "secondary_any_added_near_optimal",
    "pairs": 10,
    "mean_difference": 0.0,
    "bootstrap_95": [
      0.0,
      0.0
    ],
    "unit": "paired block",
    "interval": "percentile bootstrap; exploratory at n=10",
    "discordant_positive": 0,
    "discordant_negative": 0,
    "exact_p": 1.0,
    "holm_p": 1
  },
  {
    "task": "T10",
    "contrast": "A1-A0",
    "metric": "secondary_any_added_near_optimal",
    "pairs": 10,
    "mean_difference": -0.1,
    "bootstrap_95": [
      -0.3,
      0.0
    ],
    "unit": "paired block",
    "interval": "percentile bootstrap; exploratory at n=10",
    "discordant_positive": 0,
    "discordant_negative": 1,
    "exact_p": 1.0,
    "holm_p": 1
  },
  {
    "task": "T10",
    "contrast": "A1-A2",
    "metric": "secondary_any_added_near_optimal",
    "pairs": 10,
    "mean_difference": 0.1,
    "bootstrap_95": [
      0.0,
      0.3
    ],
    "unit": "paired block",
    "interval": "percentile bootstrap; exploratory at n=10",
    "discordant_positive": 1,
    "discordant_negative": 0,
    "exact_p": 1.0,
    "holm_p": 1
  }
]
```
