# T2–T5 实验结果入口

所有任务沿用 T1 的三组设计、gpt-6.1-sol 参数、一次开发反馈修复规则及累计 $10 保守预算上限。每项报告包括任务介绍、正确性、运行时间/speedup/内存图、逐实现代码分析、来源可靠性与预实验评分、完整数值表和复现命令。以下每个 speedup 范围跨该任务的固定输入配置，仅表示最小/最大组内中位数，不能视为池化收益或置信区间。

| 任务 | C0/C1/C2 正确数（各 /5） | C1 speedup 范围 | C2 speedup 范围 | 暂定 reliability C1/C2（各 /5） | 记录与报告 |
|---|---|---|---|---|---|
| T2 | 5/5/5 | 0.979–1.075× | 0.965–1.076× | 5/1 | [T2 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/T2_REPORT.md) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/results.csv) |
| T3 | 5/5/5 | 0.938–1.013× | 0.543–0.782× | 5/1 | [T3 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/T3_REPORT.md) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t3_v2/results.csv) |
| T4 | 5/5/5 | 0.945–1.047× | 0.983–1.057× | 5/0 | [T4 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/T4_REPORT.md) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t4_v2/results.csv) |
| T5 | 5/5/5 | 0.863–1.075× | 0.816–0.996× | 5/0 | [T5 报告](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/T5_REPORT.md) · [CSV](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t5_v2/results.csv) |

全部代码与类比评分均为本地暂定结果，等待人工复核。原始来源库与随机抽样没有按结果更换，失败或无提升的实现不删除。五个类比预实验输出在每项主实验代码生成前完成，单独评分，不回流来源库。

已知用量按保守目录单价估算累计 $0.2747（包含 T1 及其试跑，并非账单）；保守预留 $4.7390 / $10。失败/未知用量不记为零。

## 复现与文件

- [v2 运行说明](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/README.md)
- [核心入口](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/runner.py)
- [任务契约与 oracle](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/tasks.py)
- [完整测量协议](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v2/PROTOCOL.md)

现有结果可以断点恢复，不重复 API 请求；不要修改已冻结输入或核心代码。后续 T6–T10 不在本次运行范围，仍待运行。
