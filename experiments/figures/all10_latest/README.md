# T1–T10 最新主实验总图

PNG用于预览，SVG可放大或用于报告。plot_data.json/CSV保存所有图点、计数及原始结果哈希。

```powershell
python experiments/analysis/plot_all10_latest.py
```

C1每任务一份独立LLM来源，五份代码共用；C2固定随机来源。C0基线为正确实现的中位时间，不是最佳C0实现。T9 C0包含4份滚动DP和1份bitset。性能仅在各任务内部、同输入配置比较。总图不替代逐输入报告和失败记录。
