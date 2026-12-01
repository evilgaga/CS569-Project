"""Read-only v2/v3 comparison, new-round figures and preservation audit."""
import collections,csv,json,math,sys
from pathlib import Path
import run as pilot
from run import RUN,OLD,PREP,HERE,ROOT,read,save,digest,old
sys.path.insert(0,str(ROOT/'v2'))
from plots import figures

def link(label,p):return f'[{label}]({Path(p).as_posix()})'

def main():
    pilot.freeze();summary=read(RUN/'summary.json');scores=read(RUN/'review/scores.json');before=read(OLD/'summary.json');index={s['implementation']:s for s in scores};figures(RUN)
    lines=['# T2 新版试跑：强制实现类比核心机制（v3）','','## 任务介绍','','任务为 MBPP/18：实现 `remove_dirty_chars(string, second_string)`，删除第一个 Unicode 字符串中所有在第二个字符串里出现的码点，保持剩余字符的原始顺序、重复次数和大小写。不能修改输入，不做 Unicode 规范化。例：`remove_dirty_chars("aAéa!", "a!") == "Aé"`。本轮保留旧版 T2 的任务契约、81 项开发检查（包括三个原始测试）、308 项 held-out 检查及全部测量输入。','','## 为什么修改提示词','','旧版 C1/C2 要求写 mapping，但允许在来源不适合时优先满足任务契约；实际 T2 的 15 个实现都采用集合过滤。旧 C2 输出明确放弃了字典的中点范围缩减、轮盘的恢复决策、盒子的嵌套关系。本轮把“核心机制必须进入任务相关计算”设为显式约束，同时允许模型单独声明无法映射，不再用熟悉策略悄悄代替。旧版所有正式文件保留，不覆盖。','','## 实验设置与变更','','同一 OpenAI / gpt-6.1-sol，temperature=1、reasoning=low、输出上限 4096 tokens；同一 C1 来源、C2 的 D05/D06/D04/D05/D02 抽样顺序、开发/held-out 测试、输入规模、计时与内存方法。每组五次新上下文，共 15 次。C0 提示与旧版逐字一致，但重新生成五个同轮对照；C1/C2 使用完全相同的新映射指令。没有额外生成类比预实验，也没有远程评分调用。旧五个 T2 类比预实验仍保留在旧目录。','','C1/C2 现在必须输出 JSON 中的 `mapping_status`、来源核心机制、最多 120 词 mapping、最多 120 词计划和原因。`MAPPED` 还需给出 Python 代码；`UNMAPPABLE` 则必须解释冲突且不输出代码。普通比较、循环、命名、未使用状态或无关计算不能代替核心关系。正确性与来源约束都要满足，不能以更快为由放弃来源机制。','', '无法映射声明不触发强制重试，不填充替代试次，不计入有运行时间的实现。已生成代码或格式错误最多接受一次开发 I/O/格式反馈修复；held-out、性能和事后机制评分不反馈给模型。模型声明 MAPPED 不等于评估器判定遵循，声明 UNMAPPABLE 也不证明映射数学上不可能。','','完整新指令：'+link('C1 示例请求',PREP/'prompts/C1_1.json')+'；'+link('C2 示例请求',PREP/'prompts/C2_1.json')+'；'+link('冻结协议',HERE/'PROTOCOL.md')+'。','','## 生成、正确性与无法映射结果','','| 条件 | 正确代码 / 全部试次 | 模型声明无法映射 | 错误代码 | 格式/生成失败 | 使用修复 |','|---|---:|---:|---:|---:|---:|']
    for arm,c in summary['counts'].items():lines.append(f"| {arm} | {c['correct_code']}/5 | {c['unmappable']}/5 | {c['incorrect_code']} | {c['generation_or_parse_failure']} | {c['repairs']} |")
    lines+=['','本轮全部 15 个实现首次通过原始、开发和 held-out 测试，无修复、超时或测量失败。真实输出没有触发 UNMAPPABLE 分支；该分支的无代码、无测试、无自动重试与恢复逻辑已通过独立离线 fixture 验证，不把 fixture 当真实结果。','','## 策略是否发生变化？','','| 条件 / 来源 | 旧版 v2 | 新版 v3 | 观察 |','|---|---|---|---|', '| C0，5 次 | 集合过滤 | 集合过滤 | 没有改变 |','| C1，5 次，CS02 禁止注册表 | 集合过滤 | 集合过滤 | 原策略已实现来源机制，不需要为不同而改 |','| C2_1，D05 纸质字典 | 集合过滤 | 排序禁止字符 + bisect_left 查找 | 区间缩减机制进入实际成员决策 |','| C2_2，D06 图案轮盘 | 集合过滤 | 二进制图案 + 首次正向恢复距离 | 恢复距离决定保留，并缓存每个字符的结果 |','| C2_3，D04 嵌套盒子 | 集合过滤 | 字典查询外加两层 typed LIFO 检查 | 代码形态改变，但迁移是否实质成立待复核 |','| C2_4，D05 纸质字典 | 集合过滤 | 排序禁止字符 + 手写二分循环 | 中点比较与左右区间更新直接决定排除 |','| C2_5，D02 安检黑名单 | 集合过滤 | 集合过滤 | 来源和普通过滤策略本来就吻合 |','','新 C2 中三例明确出现不同的机制化计算路径，两例二分属于同一策略家族；另有一例栈包装存在争议，一例保持原策略。不能把“提示更强”理解成“每个实现都必须与 C0 不同”：CS02/D02 与集合过滤本来就是相同机制。策略清单先在盲编号代码上分类，再单独加载来源做语义核对；本轮策略目录在生成前扩展，Novelty 不宜直接与旧目录的分值作因果比较。','','## 核心机制逐项核对（暂定，待人工复核）','','| 条件 | 支持遵循 | 明确未遵循 | 待定 | 不适用/无代码 |','|---|---:|---:|---:|---:|']
    for arm in ['C0','C1','C2']:
        ss=[s for s in scores if s['condition']==arm];lines.append(f"| {arm} | {sum(s['mechanism_adherence'] is True for s in ss)} | {sum(s['mechanism_adherence'] is False for s in ss)} | {sum(s['mechanism_adherence'] is None for s in ss)} | {sum(s['mechanism_adherence']=='N/A' for s in ss)} |")
    lines+=['','C1 暂定 5/5，C2 暂定 4/5 有支持、1/5 待定；没有把待定当作成功或失败。全部标签都等待人工复核。旧版 C2 只有匹配黑名单的 1/5 暂定为 true，新版改善主要来自两份字典机制和一份旋转机制的代码变化，而不是把所有 MAPPED 声明直接判真。','','### 字典来源：没有再用集合成员查询代替区间缩减','','C2_1 中 `sorted(set(second_string))` 的 set 只用于预处理去重，真正排除字符的是 `bisect_left(directory, char)` 和插入位置后的相等判断。C2_4 用显式 `low/high/middle` 循环实现同一关系。这与旧版声明“排序和页码标记没有必要，集合查询更快”形成可检查的区别。', '',link('C2_1 完整代码',RUN/'C2_1/final.py')+'；'+link('C2_4 完整代码',RUN/'C2_4/final.py')+'；'+link('本机 bisect 实现依据',RUN/'review/bisect_evidence.json')+'。','','### 轮盘来源：构造性编码确实参与过滤，但不代表自然或高效迁移','','C2_2 对每个不同候选字符，构造 `ribbon = b"\\x00" + bytes(other == character for other in second_string)`，再计算 `(ribbon + ribbon).find(ribbon, 1)`。它利用“首次恢复距离为 1，当且仅当整个图案恒定”的性质，以距离是否为 1 决定字符是否保留。开头的 0 保证当禁止串全部等于候选字符时，图案不会全为 1 而误判。','','例如禁止串为 `a!`：候选 `a` 的图案为 `[0,1,0]`，首次恢复距离为 3，应删除；候选 `A` 的图案为 `[0,0,0]`，首次恢复距离为 1，应保留。返回距离进入 `survives[character]` 并控制输出，因而不是只在注释提到旋转。另用 255 个 sentinel+二进制图案穷举，比对暴力旋转 oracle 与 find 的首次匹配，并检查距离为 1 与没有命中标记的等价性，全部通过。这是事后的独立机制检查，未反馈给模型、未改变正式测试。','','这种编码明显是为满足提示而构造的，不应据此宣称领域知识自然迁移、新算法发现或性能改进。', '',link('C2_2 完整代码',RUN/'C2_2/final.py')+'；'+link('255 项机制编码检查',RUN/'review/restoration_encoding_check.json')+'。','','### 嵌套盒子来源：需要保留一个争议案例','','C2_3 先建立 `available_lids` 字典，再对每个字符构造 `[boundary, char]` 两层“开容器”。依次提供字符对应盖子与 boundary，检查 `opened[-1]` 类型、pop 并要求结束时为空；是否接受该闭合过程控制字符去留。形式上确实有 LIFO 和类型匹配，也不是完全未使用的栈。','','但两层结构是围绕字典 get 人为构造的，外层 boundary 在到达时总能匹配，输入并不产生可变嵌套关系。它可能属于“用盒子机制重新表达成员判定”，也可能只是本轮提示明确禁止的机制外壳。当前证据不足以自动裁决，所以单独标记“待人工判断”，不计入严格遵循成功。这个案例说明强制提示可能增加形式上的机制动作，而语义有效性仍需人工判断。', '',link('C2_3 完整代码',RUN/'C2_3/final.py')+'；'+link('逐实现评审依据与执行样例',RUN/'review/scores.json')+'。','','## 性能图表','','以下图只纳入 I/O 正确的代码，每个点为一个实现；包含 C2_3 待定机制案例，因此是“正确代码的描述性性能”，不是五份机制均被确认的结果。横线为组中位数，误差线为实现间 IQR，不是置信区间。各图按同样输入和原定批量规则执行一轮预热、五次计时；峰值内存来自独立子进程并包含解释器、输入、预期输出和返回值。', '']
    for metric,title in [('runtime','运行时间'),('speedup','相对本轮 C0 的 speedup'),('memory','峰值内存')]:lines+=['### '+title,'',f"![T2 v3 {metric}]({(RUN/'figures'/('t2_'+metric+'.png')).as_posix()})",'']
    lines+=['### 性能与策略分析','']
    for arm in ['C1','C2']:
        vals=[g['speedup'] for g in summary['aggregated'] if g['condition']==arm and g['speedup'] is not None];lines+=[f"{arm} 在四种输入上的组内中位 speedup 范围为 {min(vals):.3f}–{max(vals):.3f}×（相对新生成的本轮 C0），其中 {sum(v>1 for v in vals)} 种高于 1。",'']
    lines+=['新版 C2 的代码策略更分散，但没有因此更快。排序后查找禁止字符需要预处理，并为每个输入字符做有序查找；手写二分还包含 Python 层循环和索引更新。旋转编码要为每个不同候选构造匹配图案并搜索恢复位置，虽然缓存减少了重复计算，仍增加了元数据和字典访问。嵌套包装对每个字符创建状态并调用辅助函数。这些额外操作提供了与减速一致的源码解释；没有 profiling 或消融，不能精确分配各项耗时或证明某一操作是唯一原因。','','C1 保持注册表过滤，与 C0 的主要计算相同。不同空串快捷路径不影响本轮非空性能输入，不能用这些边界分支解释全部计时差异。更长的 mapping 和 JSON 输出不计入 Python 函数运行时间。', '', '旧版与新版不是同一会话的配对计时；本报告只用新 C0 作新实现的基线。提示修订还改变了状态输出格式，模型也使用新上下文且 API 为可变别名。因此本次说明“强约束伴随可检查的策略变化”，不能从单次 n=5 试跑证明提示的普遍效果。没有随机来源更快或机制遵循必然加速的证据。','','### 正确代码的完整组内中位数','','| 输入 | 条件 | 时间 ms | Speedup | 峰值内存 MiB | 产生测量的实现数 |','|---|---|---:|---:|---:|---:|']
    for a in summary['aggregated']:lines.append(f"| {a['workload']} | {a['condition']} | {a['median_ns']/1e6:.6f} | {a['speedup']:.3f} | {a['peak_mib']:.3f} | {a['measured']} |")
    compliant=[]
    for w in read(old.paths('T2')[0]/'workloads.json'):
        for arm in ['C0','C1','C2']:
            rs=[r for r in summary['rows'] if r['workload']==w['id'] and r['condition']==arm and r['correct'] and (arm=='C0' or index[f"{arm}_{r['trial']}"]['mechanism_adherence'] is True)];values=[r['median_ns'] for r in rs if r['median_ns'] is not None]
            import statistics
            compliant.append({'workload':w['id'],'condition':arm,'included_trials':[r['trial'] for r in rs],'count':len(values),'median_ns':statistics.median(values) if values else None,'speedup':rs[0]['c0_baseline_ns']/statistics.median(values) if values else None,'status':'provisional_compliant_subset_excludes_pending'})
    save(RUN/'review/compliant_subset_summary.json',compliant)
    lines+=['','机制遵循子集另存 '+link('compliant_subset_summary.json',RUN/'review/compliant_subset_summary.json')+'：C0 全部作为基线，C1 五份，C2 四份（排除待定 C2_3）。这是一项按事后机制判断筛选的描述性子集，样本数和来源组成变化，不能与全部五次结果混用。','','## 当前结论','','本轮检验支持：旧提示确实允许模型放弃来源核心关系；把该关系提升为强约束后，C2 不再全部收敛于集合过滤，至少两例有序查找和一例旋转编码出现了可核对的机制变化。C1 无变化是因为原集合方案已满足注册表机制。与此同时，更多机制动作没有转化为更好性能，并出现了需要人工区分“有效迁移”与“为遵循提示包装机制”的案例。','','本轮 UNMAPPABLE 声明为 0/5（C1）和 0/5（C2），不意味着所有随机来源总能合理映射；模型选择构造编码也可能掩盖语义不自然的问题。不得用代码通过测试替代机制评分，也不得把模型 MAPPED 声明直接当成可靠性 true。当前所有评审仍为暂定。','','## 复现与原结果保留','','```powershell','python experiments/v3/run.py run','python experiments/v3/mechanism_checks.py','python experiments/v3/review.py','python experiments/v3/report.py','```','','run 会复用已有响应和测量，核对冻结核心。review 会生成本地暂定评分，人工修改后不应覆盖。原 T2 报告：'+link('旧版 T2_REPORT.md',OLD/'T2_REPORT.md')+'。新提示、原始请求响应、代码和状态均在新目录；原 T1–T5 正式文件逐项哈希核对，未被覆盖。']
    report=RUN/'T2_V3_COMPARISON_REPORT.md';report.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    enriched=[r|{'mechanism_adherence':index[f"{r['condition']}_{r['trial']}"]['mechanism_adherence'],'strategy':index[f"{r['condition']}_{r['trial']}"]['strategy'],'human_reviewed':False} for r in summary['rows']]
    with (RUN/'results_with_review.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(enriched[0]));w.writeheader();w.writerows(enriched)
    save(RUN/'report_provenance.json',{'reporting_hashes':{p.name:digest(p) for p in [HERE/'report.py',HERE/'review.py',HERE/'mechanism_decisions.json',HERE/'mechanism_checks.py']},'source_summary_sha256':digest(RUN/'summary.json')})
    audit();print(report)

def audit():
    pilot.freeze();assert pilot.snapshot_old()==read(PREP/'old_formal_hashes.json'),'Prior formal files changed'
    s=read(RUN/'summary.json');scores=read(RUN/'review/scores.json');assert len(s['finals'])==15 and len(scores)==15
    for f in s['finals']:
        name=f"{f['condition']}_{f['trial']}";folder=RUN/name;req=read(folder/'generation_0/request.json');assert req['messages']==read(PREP/f'prompts/{name}.json')
        if f['condition']=='C0':assert req['messages']==read(old.paths('T2')[0]/f'prompts/{name}.json')
        assert f['selected_generation']<=1
        original_source=old.source('T2',f['condition'],f['trial']);assert f['source_id']==(original_source['id'] if original_source else None)
        meta,code=pilot.parse(f['condition'],read(folder/f"generation_{f['selected_generation']}/response.json"))
        if code:assert code==(folder/'final.py').read_text(encoding='utf-8')
        if f['outcome']=='unmappable':assert not (folder/'final.py').exists() and not list((folder/'measurements').glob('*.json'))
        if f['correct']:assert f['final_dev']['total']==81 and f['heldout']['total']==308
    measured=list(RUN.glob('C*/measurements/*.json'));assert len(measured)==sum(f['correct'] for f in s['finals'])*4
    for p in measured:
        x=read(p);assert x['timing']['status']=='pass' and x['memory']['status']=='pass' and len(x['timing']['samples'])==5;assert x['source_sha256']==digest(p.parent.parent/'final.py')
    for score in scores:
        if score['execution_result']:assert score['execution_result']['status']=='pass'
        assert not score['human_reviewed']
    for r in s['rows']:
        if r['speedup'] is not None:assert math.isclose(r['speedup'],r['c0_baseline_ns']/r['median_ns'])
    save(RUN/'audit.json',{'status':'pass','formal_trials':15,'correct_code':sum(f['correct'] for f in s['finals']),'unmappable_declarations':sum(f['outcome']=='unmappable' for f in s['finals']),'measurement_records':len(measured),'raw_timing_samples':len(measured)*5,'all_prior_formal_files_unchanged':True,'old_formal_file_count':len(read(PREP/'old_formal_hashes.json')),'C0_prompt_identical':True,'source_assignments_unchanged':True,'evaluator_and_inputs_unchanged':True,'mechanism_reviews':'provisional; C2_3 pending interpretation','core_ribbon_check':read(RUN/'review/restoration_encoding_check.json')['status']})

if __name__=='__main__':main()
