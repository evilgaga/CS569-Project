# 多类比候选选择：T6 / T9 / T10

D3无类比三策略规划；S1候选池固定随机单选；M3比较三份类比后承诺选择。每组每任务5个trial；每trial只生成所选方案的一份代码。旧结果不变。所有机制/Novelty判断待人工复核。

| 任务 | D3/S1/M3通过（各/5） | S1 speedup vs D3 | M3 speedup vs D3 | S1/M3机制true（各/5） | 报告 |
|---|---|---|---|---|---|
| T6 | 5 / 5 / 5 | 0.0139–0.0779× | 0.0158–0.0448× | 5 (pending 0) / 5 (pending 0) | [T6](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v6_multicandidate/T6_V6_REPORT.md) |
| T9 | 5 / 5 / 5 | 0.0545–1.14× | 1.01–1.08× | 5 (pending 0) / 5 (pending 0) | [T9](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v6_multicandidate/T9_V6_REPORT.md) |
| T10 | 5 / 5 / 5 | 0.0575–0.205× | 0.963–1.05× | 3 (pending 2) / 5 (pending 0) | [T10](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v6_multicandidate/T10_V6_REPORT.md) |

speedup范围为不同固定输入配置的组中位数范围，不是置信区间或跨规模平均。只对正确且测量成功的实现汇总；具体样本数、超时/无代码另见报告。S1随机单来源与历史单来源生成不等价，历史版本只作背景。

## 多候选选择相对两个对照

![逐配置比较](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/comparison/multicandidate_comparison.png)

图中为每个固定配置的组中位运行时间之比，大于1表示M3更快。左侧比较随机单类比，右侧比较无类比三策略规划；两者回答不同问题。未跨任务或规模平均，未展示置信区间。

|任务|配置|M3 vs S1|M3 vs D3|计时有效数 D3/S1/M3|
|---|---|---:|---:|---|
|T6|n100_periodic|0.5754×|0.04481×|5/5/5|
|T6|n100_near_periodic|1.034×|0.02895×|5/5/5|
|T6|n10000_periodic|0.4276×|0.01938×|5/5/5|
|T6|n10000_near_periodic|1.131×|0.01577×|5/5/5|
|T9|n30_small_alphabet|2.647×|1.055×|5/5/5|
|T9|n30_disjoint|1.111×|1.077×|5/5/5|
|T9|n300_small_alphabet|19.03×|1.037×|5/5/5|
|T9|n300_disjoint|0.8843×|1.012×|5/5/5|
|T10|n100_random|4.705×|0.9628×|5/5/5|
|T10|n100_descending|7.179×|1.052×|5/5/5|
|T10|n100_increasing|5.174×|0.9725×|5/5/5|
|T10|n10000_random|8.02×|1.027×|5/5/5|
|T10|n10000_descending|17.37×|0.9979×|5/5/5|
|T10|n10000_increasing|8.559×|1.007×|5/5/5|

## 逐任务结论

**T6**：T6没有支持‘提供更多类比并要求模型说明选择就必然更快’。选择依据确实被预先提交、所选核心也实现了，但来源池覆盖与理论成本/CPython实际成本之间存在差距。多来源在近周期输入有局部改进，在周期输入退化，而且没有超越强无类比多策略规划。旧版逐位旋转与本轮失败链接/窗口源不同，历史结果不能当作同条件性能提升证据。

**T9**：T9支持一个有限结论：在存在明显慢候选且输入较稠密时，多候选有依据选择可以优于随机单来源；但强无类比三策略规划自行找到了相同位并行方案，额外类比尚未显示明确增益。不同字母表分布可改变收益，因此不能用单一配置外推。

**T10**：T10中多候选选择相对随机单类比在全部六个既定配置上更快，但没有稳定超过无类比三策略对照。M3选中了与D3相同的成熟策略，尚无新算法证据。单来源也能通过结构保持的优化改变实际策略，因此机制遵循必须区分关系与具体动作，不能用来源ID推断策略或性能。

## 如何解释本轮实验

多候选选择优于随机分配一个来源，不等于优于无类比规划，更不等于发现新算法。候选已包含具体算法指导，而且模型获得公开工作负载画像；本轮不隔离类比措辞与算法信息的作用。五包、单模型、固定输入族和一次测量会限制外推。只生成被选代码，无法评判每次排名是否实测最优。所有策略/Novelty/机制遵循判断为暂定，人工复核表保留可填写字段。

累计已知用量估算 $2.1454，保守有效预算敞口 $2.2366/$10，非账单。

[复现说明](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/README.md) · [统一CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/results.csv) · [选择记录](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/comparison/selection_records.jsonl) · [人工复核表](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/comparison/human_review.csv) · [分阶段成本](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v6/COSTS.md)
