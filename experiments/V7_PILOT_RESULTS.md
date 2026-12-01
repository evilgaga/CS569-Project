# v7真实探索性预实验：T9 / T10

旧正式结果保留。本轮材料及代码评分均为独立LLM暂定，human_reviewed=false。A对比继续思考、类比、等价直接提示；B对比固定实现的表述；C未运行。


![预实验总览](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/figures/v7_overview.png)

|任务|初始正确/提交|A0正确/提交|A1正确/提交|A2正确/提交|初始近优block/10|报告|
|---|---|---|---|---|---:|---|
|T9|30/30|14/14|6/6|6/6|9|[T9](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T9/T9_V7_REPORT.md)|
|T10|30/30|10/14|未运行（材料不可用）|未运行（材料不可用）|10|[T10](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/runs/T10/T10_V7_REPORT.md)|

## 本轮实际观察

- T9：来源包暂定合格4/10，初始近优覆盖9/10；B两种表述的选择相同10/10对。
- 在共同合格材料子集中，A0/A1/A2追加近优覆盖分别为2/4 / 2/4 / 2/4；目录外策略的发现身份仍待人工复核。
- T10：来源包暂定合格0/10，初始近优覆盖10/10；B两种表述的选择相同10/10对。
- A1/A2没有实际目标响应，无法作有效类比效能比较。此项是材料与审核环节的失败记录，不能当作类比无效的证据。

当前最明确的发现是强初始规划的天花板和材料可用性瓶颈；在可比较的T9子集中未观察到类比超过继续思考或等价直接提示的覆盖收益。两任务B选择相同，也不构成普遍等价证明。源自同模型的生成与审核可能有共同偏差，所有质量/策略/机制标签待人工。

正确率分母是实际提交候选；材料失败、零候选和解析失败还需看每报告的10个完整block分母。主发现要求初始没有的实际族、正确且两规模近优；同族代码提速不是新策略发现。A的候选集合散点不能解释为单个最终组件速度。

## 主要限制

来源生成与等价表述质量是本轮被实际检验的工程环节。材料拒绝使A1/A2不可用，不说明模型在合格类比上失败。完整分母与合格材料子集应同时查看；只有后者具备表述效应的解释空间，但样本小且筛选来自暂定审核。无类比初始若已覆盖高效族则出现天花板，零发现不等于类比普遍无效。B固定实现只有少数持续领先策略，更多是避免慢候选的诊断。所有统计是探索性、固定输入集条件下，不应作普遍性能声明。

## 配对发现效应

```json
[
  {
    "task": "T10",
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
```

本轮已知用量估算 $1.6375；项目累计已知 $3.7829，含未知请求保守敞口 $3.8741/$10，非账单。

[真实执行复现](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/LIVE_README.md) · [预算明细](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/actual_budget.json) · [配对效应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/combined_effects.json)

[来源质量人工复核表](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/material_human_review.csv) · [B配对统计与Holm校正](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/B_combined_effects.json)
