# v7真实探索性执行（2026-11-27）

用户明确确认：采用暂定材料审核，完整运行并标注限制。原冻结准备代码不改；execute.py使用显式探索执行适配，允许独立LLM+schema审核，始终human_reviewed=false，不伪造人工通过。execution_amendment.json保留确认与范围，原preparation_manifest.json继续验证。

每次只启动一个API runner进程。独立block并发2个，block内按schedule条件顺序，live_api.py对预算预留/结算/账本写入加线程锁；同一进程的全部API阶段计入原10美元累计上限。不要同时启动旧model.py或其他收费runner。性能评价单进程串行，不与生成或其他测量并发。

```powershell
python experiments/v7/execute.py --task T9 --phase sources
python experiments/v7/execute.py --task T9 --phase generate
python experiments/v7/execute.py --task T9 --phase evaluate
python experiments/v7/results.py --task T9 --phase review
python experiments/v7/results.py --task T9 --phase summarize
python experiments/v7/report_live.py --task T9
python experiments/v7/audit_live.py --task T9
```

T9报告和审计完成后换T10。旧准备入口的人工作业门槛不被悄悄删除；上述显式探索入口执行用户同意的修订。原请求、响应、API时间/模型/usage、审核判断/证据、生成源码、代码测试和原始计时均保存。已提交响应与已完成测量复用，不重抽、不按结果替换弱来源。材料拒绝使该block的A1/A2不可用，A0继续；初始失败使三分支均不可用，分母仍为10。B材料拒绝则不强行调用选择模型，记录材料失败，不能记为“模型没选对”。

盲化代码策略归类和来源可见机制审核使用两个独立上下文；均为LLM暂定评分。首次审核失败没有额外修复预算，记录pending。评价过的候选才能进入性能结果；不同候选/计时重复不是独立模型样本。

新报告中的A性能散点是全部正确候选，不是实际部署选择出的单个组件；不能借用外部best-of-K分析声称流水线加速。B只评价固定手写实现之间的选择。来源成本不等，C未启动。若材料拒绝率高，只能得出本轮材料准备存在瓶颈，不能据此断言合格类比无效。
