# v7.1：分离材料审核、补全缺失分支

这是对既有 v7 的事后修订与探索性补充，不是新的独立确认实验。原始材料和旧结果不改写。材料质量、映射正确性、信息等价性分别审核；weak_valid 可以进入实验，不等于强类比。全部 LLM 审核仍待人工复核。

从项目根目录运行（需要原实验 Python 环境及既有凭据配置；不在命令中传密钥）：

```powershell
python experiments/v7_1/pipeline.py
```

该入口逐个完成 T9、T10：补全缺失 A1/A2、正确性检查、统一新测量、盲化策略评分、机制评分、报告与审计。已有响应和测量按提交文件/哈希恢复，不重复付费、不重复计时。B、initial、A0 及已存在 A1/A2 不重新生成。不要同时启动多个入口。

单独运行一个任务：

```powershell
python experiments/v7_1/run.py generate --task T9
python experiments/v7_1/run.py evaluate --task T9
python experiments/v7_1/score.py --task T9
python experiments/v7_1/report.py --task T9
python experiments/v7_1/audit.py --task T9
```

材料复审已经完成，结果在 `reviews`、逐维证据在 `material_review.csv`；无需重复调用。`input_manifest.json` 冻结生成与审核规则，`review_manifest.json` 冻结补跑前的全部材料判断。`old_v7_hashes.json` 验证旧结果未改动；预算沿用全项目原 $10 上限，所有调用进入同一追加式账本。估算使用既有费率，不是服务商账单。

每任务报告位于 `runs/T9/T9_V7_1_REPORT.md`、`runs/T10/T10_V7_1_REPORT.md`。图表 PNG/SVG、逐候选 CSV/JSON、原始 API 请求/响应、源码、正确性和测量数据一并保留。人工审核字段允许填写，但脚本不会自动标记 human_reviewed=true。
