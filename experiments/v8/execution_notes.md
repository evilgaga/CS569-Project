# Execution notes

- 来源由研究助手依据官方文档/作者原文整理，之后用独立上下文LLM做来源审核、目标映射与配对审核。不是已实现的自动检索/Extraction Agent，也不检验LLM自主寻找独立来源的成功率。
- 来源审核只接收来源卡，无目标合同、代码或测试/测量结果；但来源卡的boundary字段含一般迁移警示及少量目标机制词，因此不能称完全目标盲化。事实依据见source_evidence.json，LLM不声称自己浏览过链接。
- 正式评估前修复了缓存prep刷新gate时间戳的幂等性问题。manifest_initial.json、run_before_cache_fix.py和amendments.json留档，当前manifest固定修复后的哈希。没有修改材料内容、生成提示、模型参数、选择、测试或计时规则。
- 观察到T9部分生成策略重合后、正式机制评分前，增加D代码的来源机制重合诊断。D的analogy reliability仍为N/A；baseline_mechanism_overlap仅用于说明机制出现不等于类比引起，不是新增主终点。主性能/正确性指标及预算不变。
- 策略评分代码去除注释和docstring再发送，隐藏条件和来源标签；实际执行代码不改。源码标识符本身仍可能透露算法结构，算法结构是评分对象。
- 初次T9机制评分进程在诊断代码更新前已经加载，原review/mechanism只含A/M。增加mechanism_all新目录，对D/A/M所有候选用同一来源可见包统一复核，原评分原样保留。缺失D诊断先标pending，不把未评分当false；该修正不影响代码、正确性或性能数据。
- T10初稿两个来源均grounded且映射correct，但等价审核拒绝了单侧整数比较成本提示和输出操作。尚无T10目标调用时，保留materials/T10，建立T10_v2做一次研究助手表述补齐，独立重新审核、不降低标准。revision.json、material_versions.json及第二条核心版本记录可追溯；T10求解器分摊同时包括被拒初稿和修订稿的API准备费用。不是根据代码性能重抽材料。
