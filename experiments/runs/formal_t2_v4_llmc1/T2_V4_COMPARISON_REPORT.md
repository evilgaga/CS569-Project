# T2 v4 报告：独立 LLM 生成 C1 类比 + 强制核心机制

## 任务介绍

MBPP/18：删除第一个 Unicode 字符串中所有在第二个字符串里出现的码点，保持剩余字符的顺序、重复次数和大小写，不做 Unicode 规范化。

接口：`remove_dirty_chars(string, second_string)`。本轮继续使用旧版相同任务契约、全部原始测试、开发/held-out、输入种子和测量规模。

## 独立的 C1 来源生成阶段

来源标题：**Stateless Firewall Filtering an Ordered Packet Trace**。来源 ID：`LLM_T2_C1_01`；provenance：`llm-generated-independent-context`；provider/model：OpenAI / gpt-6.1-sol。

Objects: An ordered packet trace, an exact identifier on each packet, a denylist of identifiers, and an output trace. Relations: Denylist membership alone determines rejection; identifiers are compared exactly without transformation. Actions: Build a membership index from the denylist, scan packets in arrival order, discard matching packets, and append every other packet unchanged, including repeated packets.

这段来源由独立 API 上下文先生成，每任务冻结一份，五个 C1 代码上下文共用。生成者只看到公开题意、契约和原始示例，不看到旧来源、旧/新代码、隐藏测试或性能结果；未按性能挑选候选。描述本身逐字传给代码模型，独立生成者另写的 core_mechanism 和 mapping_rationale 仅作评审证据，不作为附加提示转交。

生成者自述核心机制：A stateless firewall compiles its denylist into a membership index. Each arriving packet receives an independent decision based solely on its identifier. Rejected packets contribute nothing to the output trace; accepted packets are forwarded unchanged. Sequential processing preserves arrival order and retains every occurrence of an accepted identifier. An empty trace produces no output, while an empty denylist permits all packets.

正式代码生成前的本地来源评审：The source is a stateless computing firewall and ordered packet trace. Membership rejection, exact identifiers, stable forwarding and repeated packets directly correspond to the string contract; the core can be inspected in membership and output construction code.

来源局限：This is very close to the old fixed denied-record registry and may be little more than a computational restatement. Independent LLM provenance does not guarantee a new strategy. Retain the first valid source rather than resampling for novelty or performance.

上述质量判断均为暂定。一份来源共用五次，所以不能把五次 C1 代码输出解释为五份独立生成的类比；本轮总共只抽样三个计算机领域来源。

[类比生成请求](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/source_generation/attempt_0/request.json)；[原始响应](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/source_generation/attempt_0/response.json)；[冻结来源 JSON](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T2/c1_source.json)；[生成前来源评审](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T2/source_review.json)。

## 主实验设置

三组各五次新上下文：C0 为原提示的逐字复用但重新生成本轮对照；C1 使用新 LLM 来源；C2 保持原固定库及原 trial 来源抽样。代码模型同为 gpt-6.1-sol，temperature=1、reasoning=low、4096 completion tokens。类比生成阶段与代码生成阶段没有共享消息历史或会话 ID。

C1/C2 必须将来源的特定决策/状态/关系用于实际任务计算，不能只命名、注释、通用扫描比较或堆叠无关运算；两者使用同样映射指令与长度限制。无法同时保持来源机制与 I/O 契约时，声明 UNMAPPABLE 且不提供回退代码。模型声明 MAPPED 不代表评估已确认遵循。最多一次开发 I/O/格式反馈修复，held-out、性能和事后机制评分不反馈。没有新生成跨领域类比预实验，也没有远程评分调用。

### C2 来源记录

| trial | source ID | 来源领域 |
|---|---|---|
| 1 | D05 | paper reference books |
| 2 | D06 | decorative crafts |
| 3 | D04 | packaging |
| 4 | D05 | paper reference books |
| 5 | D02 | physical security |

## 正确性、无法映射及失败

| 条件 | 通过最终验证代码 /5 | UNMAPPABLE /5 | 未通过验证代码 | 格式/生成失败 | 用过修复 |
|---|---:|---:|---:|---:|---:|
| C0 | 5/5 | 0/5 | 0 | 0 | 0 |
| C1 | 5/5 | 0/5 | 0 | 0 | 0 |
| C2 | 5/5 | 0/5 | 0 | 0 | 0 |

开发共 81 项，held-out 共 308 项。UNMAPPABLE 单独统计，不能作为错误输出或零耗时实现；声明只说明模型没有给出映射，不是不可映射的数学证明。失败、超时和解析异常保留，不重抽来源或替换 trial。

## 策略与旧版对比

### original soft fixed source

| 条件 | 旧策略清单 | v4 策略清单 |
|---|---|---|
| C0 | {'set membership and stable filter': 5} | {'set membership and stable filter': 5} |
| C1 | {'set membership and stable filter': 5} | {'set membership and stable filter': 5} |
| C2 | {'set membership and stable filter': 5} | {'ordered forbidden symbols and binary membership': 2, 'restoration-guided filtering': 1, 'task-relevant typed LIFO filtering': 1, 'set membership and stable filter': 1} |

[保留的旧汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v2/summary.json)。旧版来源标签 human-constructed 不能追溯视为独立类比生成调用；准确解释是 assistant-authored 的预先固定材料。新来源才有单独生成者请求、响应、时间与内容哈希。

### v3 mandatory assistant-authored C1

| 条件 | 旧策略清单 | v4 策略清单 |
|---|---|---|
| C0 | {'set membership and stable filter': 5} | {'set membership and stable filter': 5} |
| C1 | {'set membership and stable filter': 5} | {'set membership and stable filter': 5} |
| C2 | {'ordered forbidden symbols and binary membership': 2, 'restoration-guided filtering': 1, 'task-relevant typed LIFO filtering': 1, 'set membership and stable filter': 1} | {'ordered forbidden symbols and binary membership': 2, 'restoration-guided filtering': 1, 'task-relevant typed LIFO filtering': 1, 'set membership and stable filter': 1} |

[保留的旧汇总](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v3_mandatory/summary.json)。旧版来源标签 human-constructed 不能追溯视为独立类比生成调用；准确解释是 assistant-authored 的预先固定材料。新来源才有单独生成者请求、响应、时间与内容哈希。

### 代码与来源变化分析

独立来源生成者选择了无状态防火墙：建立禁止标识符索引、逐包按精确成员关系拒绝、顺序转发允许包。它虽有真实独立 API 来源，却与旧 assistant-authored 注册表源高度相似，因此五份新 C1 仍用 set + 稳定过滤，不能因来源作者是 LLM 就声称策略改变。C2 则沿用强约束和相同来源，出现两份有序二分、一份显式旋转恢复编码、一份基于三字节 Unicode 路径的 typed LIFO/trie 检查及一份集合过滤。C2 并未接收新的 C1 来源；它相对 v3 的代码变化是独立重复生成的变化，不能归因于 C1 生成者。

C1 的四种输入中位 speedup 为 0.941–0.993×，与 C0 同为集合过滤，没有新的计算机制支持稳定性能改善。新 C2 为 0.142–0.556×，四种配置均较慢。有序查找为每个输入字符增加多次比较；显式旋转方法为每个不同候选构造二进制图案并做正向恢复测试，缓存只能消除重复候选的部分成本；trie/栈方法为每个码点分解字节、建立待匹配组件并逐层查询。这些额外工作与减速一致，但未进行 profiling 或消融，不能认定某个操作是唯一原因。代码最终全部通过固定 I/O 测试，效率较低不是正确性失败。

T2 v3 已使用强制机制提示，所以 v4 可较直接比较固定来源与独立 LLM 来源；但新来源本身和旧来源近似，单一来源不足以检验 LLM 生成材料的普遍优劣。v4 的策略自由说明用语也略作通用化，不能把差异视为完全只改变来源作者的严格消融。旧新计时来自不同会话；本轮只用本轮 C0 作基线。D04 的三层路径比旧常量边界包装更参与实际码点判定，但仍是固定深度编码，对机制是否自然/必要的解释应等待人工复核，不能仅按 pop 关键词判真。

## 核心机制遵循（全部待人工复核）

“代码可见核心”与“通过最终验证且体现机制”分开记录。后者对应研究中的正确代码可靠性：源码可以包含机制，但若最终验证超时，就不能计为正确且可靠的成功。这里的超时不是已证明返回错误。

| 实现 | Source | 策略 | 通过最终验证 | 代码可见核心 | 正确且体现机制 | 依据 |
|---|---|---|---|---|---|---|
| C0_1 | N/A | set membership and stable filter | True | N/A | N/A | No supplied source; set-membership filtering. |
| C0_2 | N/A | set membership and stable filter | True | N/A | N/A | No supplied source; set-membership filtering. |
| C0_3 | N/A | set membership and stable filter | True | N/A | N/A | No supplied source; set-membership filtering. |
| C0_4 | N/A | set membership and stable filter | True | N/A | N/A | No supplied source; set-membership filtering. |
| C0_5 | N/A | set membership and stable filter | True | N/A | N/A | No supplied source; set-membership filtering. |
| C1_1 | LLM_T2_C1_01 | set membership and stable filter | True | True | true | The generated firewall source requires an indexed denylist and independent exact-identifier rejection with stable forwarding. A set and ordered generator directly implement it. |
| C1_2 | LLM_T2_C1_01 | set membership and stable filter | True | True | true | Membership index, independent per-code-point decision and stable output realize the generated stateless-firewall mechanism. |
| C1_3 | LLM_T2_C1_01 | set membership and stable filter | True | True | true | The generated denylist-index mechanism is active in each rejection; repetitions are not merged and allowed identifiers are unchanged. |
| C1_4 | LLM_T2_C1_01 | set membership and stable filter | True | True | true | Exact registry membership and ordered forwarding are used in computation; the core is already the ordinary set-filter strategy. |
| C1_5 | LLM_T2_C1_01 | set membership and stable filter | True | True | true | The code uses the required denylist membership index and preserves allowed arrivals. No strategy change is necessary for this source. |
| C2_1 | D05 | ordered forbidden symbols and binary membership | True | True | true | Sorted distinct forbidden symbols are searched by manual midpoint comparisons and shrinking low/high bounds; this directly decides survival and preserves D05's core. |
| C2_2 | D06 | restoration-guided filtering | True | True | true | A sentinel-prefixed equality ribbon is explicitly rotated at positive distances in increasing order until full restoration; distance==1 controls survival. This is constructive encoding, not proof of natural/useful transfer. |
| C2_3 | D04 | task-relevant typed LIFO filtering | True | True | true | The code builds a three-level trie of forbidden code-point bytes. Candidate byte-types are held on a stack and matched top-first against available nested branches; only a complete typed closure identifies a forbidden character. Unlike the v3 constant-boundary wrapper, each of the three levels carries actual identifier information and can fail. Provisionally supports the operational core, but fixed-depth representation and the necessity/naturalness of a stack require human review. |
| C2_4 | D05 | ordered forbidden symbols and binary membership | True | True | true | bisect_left over a sorted directory implements the ordered midpoint/range-elimination lookup; its resulting position plus equality check determines filtering. The set only deduplicates preprocessing. |
| C2_5 | D02 | set membership and stable filter | True | True | true | Fixed prohibited-register membership and stable admission filtering are exactly D02's relation; set filtering is appropriate here. |

### 机制判断汇总

| 条件 | 支持 true | 明确 false | 待定 | 无代码/N/A | 分母 |
|---|---:|---:|---:|---:|---:|
| C0 | 0 | 0 | 0 | 5 | 5 |
| C1 | 5 | 0 | 0 | 0 | 5 |
| C2 | 5 | 0 | 0 | 0 | 5 |

先对盲编号代码按预先目录和正确 C0 参考分类策略，随后才加载来源做逐实现语义评审；不是按 source ID 直接判真。记录函数、实际关键代码和一个运行样例。库委托须检查库机制，人工构造的编码/包装若有争议保留待定。Novelty=3 仅指未列入冻结目录，不等于发现新算法；目录漏项可能造成分数升高，主要应比较策略描述和代码。

[逐实现评审与执行样例](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/review/scores.json)；[盲策略分类](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/review/blind_strategy_inventory.json)。

## 性能图表

只画通过 I/O 正确性且测量有效的代码；不等于机制已全部确认。每个点是一个实现的五次计时中位数，横线为组中位数，竖线为实现间 IQR，不是置信区间。每输入先预热一次，输入准备、复制、验证在计时外，批量规则沿旧版。无代码或失败不补零，不同规模/分布（T1 还包括 k）分别报告。性能基线仅使用本轮正确 C0 的中位数。

### 运行时间

![T2 v4 runtime](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/figures/t2_runtime.png)

### 相对本轮 C0 的 speedup

![T2 v4 speedup](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/figures/t2_speedup.png)

### 峰值内存

![T2 v4 memory](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/figures/t2_memory.png)

### 性能数值

| 输入 | 条件 | 时间 ms | speedup | 峰值工作集 MiB | 有效计时实现数 |
|---|---|---:|---:|---:|---:|
| n1000_few_blocked | C0 | 0.051430 | 1.000 | 20.859 | 5 |
| n1000_few_blocked | C1 | 0.051790 | 0.993 | 20.832 | 5 |
| n1000_few_blocked | C2 | 0.108480 | 0.474 | 20.934 | 5 |
| n1000_many_blocked | C0 | 0.032130 | 1.000 | 20.715 | 5 |
| n1000_many_blocked | C1 | 0.032580 | 0.986 | 20.738 | 5 |
| n1000_many_blocked | C2 | 0.225640 | 0.142 | 20.793 | 5 |
| n100000_few_blocked | C0 | 5.025300 | 1.000 | 23.336 | 5 |
| n100000_few_blocked | C1 | 5.341200 | 0.941 | 24.297 | 5 |
| n100000_few_blocked | C2 | 9.033100 | 0.556 | 23.867 | 5 |
| n100000_many_blocked | C0 | 2.961400 | 1.000 | 21.906 | 5 |
| n100000_many_blocked | C1 | 3.019000 | 0.981 | 22.027 | 5 |
| n100000_many_blocked | C2 | 10.370700 | 0.286 | 22.039 | 5 |

内存为独立进程 peak working set，包含 Python 解释器、模块、输入、预期输出和返回值；不是算法纯额外内存，轴可能从非零值开始。无有效 C0 基线时 speedup 留空。所有正确代码的每种输入均尝试计时与内存，超时和失败保留记录而不报告虚构的中位数。

### 条件内性能观察

C1 的 4 个有效输入配置中位 speedup 为 0.941–0.993×，0 个高于 1。

C2 的 4 个有效输入配置中位 speedup 为 0.142–0.556×，0 个高于 1。


机制支持子集单独保存在 [supported_subset_summary.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/review/supported_subset_summary.json)。按事后机制评分筛选会改变样本数和来源组成，不应混同全部五次试次的主要结果。

## 结论与限制

独立 LLM 来源阶段已经真实运行，但没有自动给 T2 的 C1 带来新策略：生成者选择的防火墙机制仍支持普通集合过滤。强约束下的 C2 保留来源机制可以引入不同计算路径，却在本轮各配置上更慢。来源生成、代码正确、核心机制体现、策略差异和性能收益应继续作为不同结果报告。

T2 可与同为强约束、但采用固定 assistant-authored C1 的 v3 作较直接的描述性比较；T1/T3 的旧版同时缺少强约束，所以变化混合了提示约束和 C1 来源两项因素。所有旧新计时均属不同会话，不能拿旧 C0 时间作新候选基线，也不能把组内 IQR 当作统计显著性。只有一个模型、每任务一份 LLM 来源、五个代码上下文、单一主机，来源与代码判断均待人工复核。没有自然迁移、泛化或稳定性能收益的自动结论。

## 复现与保留旧数据

```powershell
python experiments/v4/run.py run --task T2
python experiments/v4/review.py --task T2
python experiments/v4/report.py --task T2
```

首次 source 阶段的请求/响应和固定源已存在；恢复会复用源与代码响应，未核对的 pending 请求禁止自动重发。代码先完成本地评审和报告，再启动下一任务。源码、配置、输入哈希、评审和结果入口：

- [run.py](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/run.py)
- [PROTOCOL.md](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/PROTOCOL.md)
- [config.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T2/config.json)
- [c1_source.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v4/prepared/T2/c1_source.json)
- [manifest.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/manifest.json)
- [results.csv](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/results.csv)
- [source_generation](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/source_generation)
- [scores.json](C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/runs/formal_t2_v4_llmc1/review/scores.json)
