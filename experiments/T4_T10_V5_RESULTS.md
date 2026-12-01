# T4–T10：独立C1来源与强制机制实验

每任务一份独立上下文LLM计算机领域来源，五个C1上下文共享；C2沿用固定随机来源。旧结果保留。评分均待人工复核。

| 任务 | C0/C1/C2通过（各/5） | C1 speedup范围 | C2 speedup范围 | C1机制true/5 | C2机制true/5（待定） | 报告 |
|---|---|---|---|---|---|---|
| T4 | 5 / 5 / 5 | 0.835–0.914× | 0.000815–0.179× | 5 | 3（2） | [T4](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v5_llmc1/T4_V5_REPORT.md) |
| T5 | 5 / 5 / 5 | 0.0031–3.56× | 0.000392–0.0182× | 5 | 5（0） | [T5](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v5_llmc1/T5_V5_REPORT.md) |
| T6 | 5 / 5 / 4 | 0.0015–0.0552× | 0.012–0.0449× | 5 | 3（1） | [T6](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t6_v5_llmc1/T6_V5_REPORT.md) |
| T7 | 5 / 5 / 5 | 0.523–0.822× | 0.0639–5.84× | 5 | 5（0） | [T7](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t7_v5_llmc1/T7_V5_REPORT.md) |
| T8 | 5 / 5 / 5 | 1.11–1.2× | 0.107–0.151× | 5 | 4（1） | [T8](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t8_v5_llmc1/T8_V5_REPORT.md) |
| T9 | 5 / 5 / 5 | 0.697–0.718× | 0.0755–0.0855× | 5 | 3（2） | [T9](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t9_v5_1_llmc1/T9_V5_REPORT.md) |
| T10 | 5 / 5 / 3 | 0.922–1.09× | 0.0442–0.156× | 5 | 3（0） | [T10](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t10_v5_llmc1/T10_V5_REPORT.md) |

范围为各固定输入配置的组中位speedup，不是置信区间。仅对正确且测量成功实现汇总；超时/无法映射不填0，样本数见任务报告。C0机制N/A。跨任务不能直接平均这些范围。

本轮105个trial：102份代码通过；2个C2 held-out超时，1个C2明确UNMAPPABLE。原始/修复请求全部保留。C1机制暂定true 35/35；C2 true 26/35、false 2、待定 6、N/A 1。所有评分均未人工确认。

保存524条性能输入记录和2525个成功计时样本；性能阶段失败另行保存，不当作0时间。

T8的C1仅见本轮方阵上的约1.11–1.20×收益；T5首项、T7全负和T4/T9个别C2的特定结构收益均有适用条件，不能推广为稳定普遍加速。T7全负快捷分支没有执行其主要类比核心。T9 C0为4份滚动DP和1份bitset，中位基线不代表最快C0。

T9曾误拒绝安全Counter.__getitem__：v5.1保留原始生成，对全部三组重评并重测，主结果采用最早通过开发测试的已有输出，原评估与不必要修复保留。T10从准备起统一使用v5.1。修正没有新增模型调用。

[统一CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/all_task_results.csv) · [统一JSONL](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/all_task_results.jsonl) · [机制人工复核表](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/human_mechanism_review.csv) · [盲化策略/Novelty复核表](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/blind_novelty_review.csv)

累计已知用量估算 $1.1681；含未结算尝试保守预留的有效预算敞口 $1.2594/$10，非账单。

[工作流与复现](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v5/README.md) · [T1–T3新版结果](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/T1_T3_V4_RESULTS.md)
