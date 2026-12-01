# v7 preparation: discovery, selection, and budget accounting

工作目录：`C:\Users\nalon\OneDrive\Desktop\ME517_design`。

v7是新实验准备包，不覆盖v1–v6。真实模型结果目前全部待运行；mock和手写参照单独存放。完整设计见[PROTOCOL.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/PROTOCOL.md)，可读配置见[config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/config.json)。

## 已可直接运行的本地复现

```powershell
python experiments/v7/workflow.py verify
python experiments/v7/offline.py
python experiments/v7/workflow.py calibrate
python experiments/v7/analyze.py
python experiments/v7/report_preparation.py
python experiments/v7/audit_preparation.py
```

首次构建才用 `python experiments/v7/workflow.py prepare`；已有冻结清单时只验证，不重抽调度或输入。校准会复用已保存的测量，重跑不会重新计时。参考实现来自手工已知算法，不能作为LLM实验样本。依赖复用现有Python、psutil；不新增包。结果均在v7内，旧正式记录由hash快照核验。

## 真实执行入口（这次准备没有调用）

`model.py`默认dry-run；只有显式添加 `--execute-paid` 才能访问密钥和API。使用原项目API配置、有限网络重试、append-only预算账本与累计10美元保护；没有新增10美元额度。价格估算复用既有配置，不代表实时价格或实际账单。根模型配置若与v7固定参数不同则拒绝调用。

```powershell
# 默认只预览；无网络、无密钥读取
python experiments/v7/model.py --task T9 --block 1 --stage source

# 后续真实执行时才使用这个开关，按schedule固定的block/condition顺序执行
python experiments/v7/model.py --task T9 --block 1 --stage source --execute-paid
```

先完成T9全部10个source调用及语义审核，再开始initial。每个source响应自动保留原始API返回、usage、格式错误及最多一次格式修复。材料不合格不能按性能重抽。复制 `material_review_template.json` 填写逐项信息等价/来源质量检查、reviewer、human_reviewed=true、approved/rejected，并填准确的source原始response SHA256。审核文件是实验材料质控记录，不是运行权限请求。

```powershell
python experiments/v7/workflow.py material-review --task T9 --block 1 --stage source --file C:/path/to/review.json
python experiments/v7/model.py --task T9 --block 1 --stage initial --execute-paid
python experiments/v7/workflow.py branches --task T9 --block 1 --file C:/path/to/review.json
python experiments/v7/model.py --task T9 --block 1 --stage A0 --execute-paid
python experiments/v7/model.py --task T9 --block 1 --stage A1 --execute-paid
python experiments/v7/model.py --task T9 --block 1 --stage A2 --execute-paid
python experiments/v7/evaluate.py --task T9 --block 1
```

上面A0/A1/A2只是命令示例；实际调用顺序必须读`schedule.json`的`a_order`，候选顺序已固定。每block初始与三条分支都提交或记录失败后才能评价代码。评价不反馈给模型。解析失败不额外调用修复，重复执行已提交调用只读缓存并验证hash。开发和held-out结果存于evaluation目录，不进入request构造器。候选只能在独立受限进程中执行。

也可以通过 `workflow.py ingest --task ... --block ... --stage ... --file ...` 导入外部API原始响应；没有usage/API元数据的导入标为unverified，不能当作A的独立LLM来源。mock禁止进入生产记录。

B用固定手写反事实策略与人工配对材料，**不是LLM来源实验**。固定源码隐藏于选择模型，只给同一canonical条款及两种表述。当前B材料是保守的最小干预：主要改变计算机来源对象的框架，核心算法信息完全相同，不能代表所有丰富类比的效果。语义审核还须判断来源是否只是换名、是否足够体现跨计算子系统结构；不合格时应在目标调用前升级新材料版本并重冻，不可看结果后改。完成一次task级B材料审核后：

```powershell
python experiments/v7/workflow.py material-review --task T9 --stage B0 --file C:/path/to/B_review.json
python experiments/v7/model.py --task T9 --block 1 --stage B0 --execute-paid
python experiments/v7/model.py --task T9 --block 1 --stage B1 --execute-paid
python experiments/v7/analyze.py
```

B审核的raw_response_sha256字段填写`prepared/T9/B_materials.json`的SHA256；实际执行按`b_order`。B分析可自动把匿名选择映射到已冻结手写参照并计算损失；无真实输出时明确not_run。

## 人工评分与后续尚需工作

`evaluate.py`导出每block的`review/blind/*.py`、初始参照匿名ID和独立保存的private_key；先只看代码归类，再揭示来源做关系/动作/决策/承诺评分。`human_review_template.csv`是填写接口，所有主机制歧义保留pending。A的族级主结局仍需合并人工审定的实际策略族与源码测量，不能靠模型自报标签自动下结论；本包提供配对估计/检验函数，未虚构任何A效应。每task报告和最终完成标记只能在真实生成、测量、人工标签或明确pending清单齐全后创建，不能用准备验收替代任务完成。

T10真实调用要求T9的`runs/T9/completion.json`已存在。这个标记留给任务结果审计阶段；准备阶段不会创建。端到端总美元匹配实验C只有协议，待pilot成本/波动/预算审查后另建冻结运行配置，不能把A的下游匹配宣称为全流程预算匹配。

`analysis_stats.py`提供block bootstrap区间、精确配对二元检验、log损失配对符号翻转检验、Holm校正与几何损失汇总。N=10仅pilot，不保证检验功效。API适配器和真实响应长度是否足够尚未经v7付费调用验证；格式截断将按失败记录。

启动与天花板风险见 [READINESS.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/READINESS.md)；盲化评分细则见 [SCORING.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v7/SCORING.md)。额外集成验收：`python experiments/v7/check_integration.py`。
