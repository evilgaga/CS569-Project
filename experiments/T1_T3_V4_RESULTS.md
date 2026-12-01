# T1–T3 v4：独立上下文 LLM 来源 + 强制核心机制

每个任务先由独立 API 上下文生成一份计算机领域 C1 来源，冻结后供五个独立代码上下文使用；不是五份独立来源，也不是直接沿用 assistant-authored 材料。C0 提示保持原文并重新生成，C2 保持原来源抽样。三组使用同模型参数、测试、测量输入和资源上限。所有旧正式结果保留。

| 任务 | C1 独立来源 | C0 / C1 / C2 正确数（各 /5） | C1 speedup 范围 | C2 speedup 范围 | C1 机制 true / false / 待定 | C2 机制 true / false / 待定 | 报告 |
|---|---|---|---|---|---|---|---|
| T1 | Budgeted Dispatch from a Simulation Event Queue | 5 / 5 / 4 | 0.523–2.552× | 0.077–0.624× | 5 / 0 / 0 | 4 / 1 / 0 | [T1 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t1_v4_llmc1/T1_V4_COMPARISON_REPORT.md) |
| T2 | Stateless Firewall Filtering an Ordered Packet Trace | 5 / 5 / 5 | 0.941–0.993× | 0.142–0.556× | 5 / 0 / 0 | 5 / 0 / 0 | [T2 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/T2_V4_COMPARISON_REPORT.md) |
| T3 | Network telemetry flow-accounting leaderboard | 5 / 5 / 4 | 0.361–0.514× | 0.098–0.366× | 5 / 0 / 0 | 3 / 1 / 1 | [T3 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v4_llmc1/T3_V4_COMPARISON_REPORT.md) |

speedup 范围是不同固定输入配置的组内中位数范围，不是池化收益或置信区间。C2 正确性未通过可能来自超时，不等于已经发现错误返回值；无代码/无法映射另计，不填补为 0。所有来源质量、机制、Novelty 均待人工复核，false/待定/N/A 不合并。

T1/T3 相对旧版同时改变了提示约束和 C1 来源，不能把效果完全归于独立 LLM 生成者。T2 可与旧 v3 强约束对比，但单一来源、新上下文和跨会话仍限制因果结论。公开 MBPP 也可能存在训练污染。

累计已知用量按保守目录价估算 $0.5483，预算保守预留 $7.8100/$10；包含旧版本，并非账单，未知用量不记零。

[v4 运行说明](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/README.md) · [冻结协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/PROTOCOL.md) · [代码入口](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/run.py)
