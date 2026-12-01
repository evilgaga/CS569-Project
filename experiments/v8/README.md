# v8 grounded-source pilot

保留v7/v7.1，独立输出到本目录。模型/API配置与全项目账本复用，不在命令中提供或显示密钥。材料审核使用此前用户授权的暂定LLM审核，human_reviewed=false；来源真实与映射正确、信息等价分开审核，拒绝时不调用目标模型。

从项目根目录依次运行（勿同时启动多个入口）：

```powershell
python experiments/v8/run.py setup
python experiments/v8/pipeline.py
```

入口按T9完整生成/评价/评分/报告/审计，再T10，最后汇总。`setup`已完成时只验证冻结哈希；已有请求响应、提交、正确性、测量均从缓存恢复，不重新付费/计时。每任务15个独立求解上下文，每个两次调用：规划、候选代码与最终选择。没有必须提出新族的限制，没有基于测试的代码修复。每组每block同$0.12 API上限，含均摊材料成本，实际费用另列；累计原项目上限仍$10。

单任务：

```powershell
python experiments/v8/run.py prep --task T9
python experiments/v8/run.py generate --task T9
python experiments/v8/run.py evaluate --task T9
python experiments/v8/analyze.py score --task T9
python experiments/v8/analyze.py report --task T9
python experiments/v8/audit.py --task T9
```

`sources.json`含出处、原始问题、机制和边界。`materials/T*/source_id/source_audit`为源域独立审核；`mapping`为独立LLM映射与等价提示生成；`pair_audit`为三项分离审核；`gate.json`固定放行、映射哈希和材料成本。`manifest.json`冻结生成核心，`old_hashes.json`留存旧结果哈希。`runs/T*/block_*/D|A|M`保存规划/生成原始请求响应、预评估选择提交、源码、测试和测量；`candidate_results.csv`保留可填写人工复核字段。

T10初稿因两侧信息不齐被拒，保留在`materials/T10`。`material_versions.json`将有效版本指向`materials/T10_v2`；研究助手仅补齐已有成本提示和输出操作，然后由独立LLM按原标准重新审核。来源和目标算法未换，旧准备费用仍计入。版本与范围见`amendments.json`、`execution_notes.md`，旧核心亦已留档。`material_human_review.csv`提供来源/映射/信息等价人工复核字段。`review/mechanism_all`含三组一致的机制复核，旧T9仅A/M的`review/mechanism`保留。D只记录来源机制重合，类比reliability保持N/A。

实际缓存恢复验收：

```powershell
python experiments/v8/check_resume.py
```

报告包含任务介绍、来源/映射、所选正确率、实际成本、运行时间/speedup/内存PNG与SVG、盲化策略及机制标签、配对结果和限制。参考实现不是唯一正确性依据，原oracle/dev/heldout使用隔离子进程。峰值包含解释器与输入；模型选择在测试前冻结。只有正确所选实现进入主要性能指标，全部候选另存，不能拿最快候选冒充所选代码。
