"""v4 reports: LLM source provenance, old/new comparisons and complete outcomes."""
import argparse,collections,importlib.metadata,importlib.util,json,math,re,statistics
from pathlib import Path
import run as experiment
from run import ROOT,HERE,paths,old_prep,old_run,read,save,digest,definition
plot_spec=importlib.util.spec_from_file_location('v4_plots',HERE/'plots.py');plot_module=importlib.util.module_from_spec(plot_spec);plot_spec.loader.exec_module(plot_module);build=plot_module.build

def link(label,path):return f'[{label}]({Path(path).as_posix()})'
def comparisons(task):
    runs=[('original soft fixed source',old_run(task))]
    if task=='T2':runs.append(('v3 mandatory assistant-authored C1',ROOT/'runs/formal_t2_v3_mandatory'))
    return runs

def main(task):
    prep,run=paths(task);experiment.freeze(task);s=read(run/'summary.json');scores=read(run/'review/scores.json');src=read(prep/'c1_source.json');sr=read(prep/'source_review.json');build(run);by_name={x['implementation']:x for x in scores}
    tasktext={'T1':'从整数列表中选取最小的 k 个值，按升序返回，保留重复出现且不修改原输入。原函数参数 n 即选择数 k，列表可为空或包含负数，n=0 返回空列表，n 超过长度则返回全部值的升序排列。','T2':'删除第一个 Unicode 字符串中所有在第二个字符串里出现的码点，保持剩余字符的顺序、重复次数和大小写，不做 Unicode 规范化。','T3':'对字符串 token 列表计数，返回至多四个 (word,count) 元组，频次降序，并列按首次出现的输入位置排序；空串 token 和大小写不同的 token 分别计数。'}[task]
    lines=[f"# {task} v4 报告：独立 LLM 生成 C1 类比 + 强制核心机制",'', '## 任务介绍','',f"MBPP/{definition(task)['mbpp_id']}：{tasktext}",'',f"接口：`{definition(task)['interface']}`。本轮继续使用旧版相同任务契约、全部原始测试、开发/held-out、输入种子和测量规模。",'', '## 独立的 C1 来源生成阶段','',f"来源标题：**{src['title']}**。来源 ID：`{src['id']}`；provenance：`{src['provenance']}`；provider/model：{src['provider']} / {src['model']}。",'',src['description'],'', '这段来源由独立 API 上下文先生成，每任务冻结一份，五个 C1 代码上下文共用。生成者只看到公开题意、契约和原始示例，不看到旧来源、旧/新代码、隐藏测试或性能结果；未按性能挑选候选。描述本身逐字传给代码模型，独立生成者另写的 core_mechanism 和 mapping_rationale 仅作评审证据，不作为附加提示转交。', '', '生成者自述核心机制：'+src['core_mechanism'],'', '正式代码生成前的本地来源评审：'+sr['evidence'],'', '来源局限：'+sr['caveats'],'', '上述质量判断均为暂定。一份来源共用五次，所以不能把五次 C1 代码输出解释为五份独立生成的类比；本轮总共只抽样三个计算机领域来源。', '',link('类比生成请求',ROOT/src['request_path'])+'；'+link('原始响应',ROOT/src['response_path'])+'；'+link('冻结来源 JSON',prep/'c1_source.json')+'；'+link('生成前来源评审',prep/'source_review.json')+'。','','## 主实验设置','','三组各五次新上下文：C0 为原提示的逐字复用但重新生成本轮对照；C1 使用新 LLM 来源；C2 保持原固定库及原 trial 来源抽样。代码模型同为 gpt-6.1-sol，temperature=1、reasoning=low、4096 completion tokens。类比生成阶段与代码生成阶段没有共享消息历史或会话 ID。','','C1/C2 必须将来源的特定决策/状态/关系用于实际任务计算，不能只命名、注释、通用扫描比较或堆叠无关运算；两者使用同样映射指令与长度限制。无法同时保持来源机制与 I/O 契约时，声明 UNMAPPABLE 且不提供回退代码。模型声明 MAPPED 不代表评估已确认遵循。最多一次开发 I/O/格式反馈修复，held-out、性能和事后机制评分不反馈。没有新生成跨领域类比预实验，也没有远程评分调用。','','### C2 来源记录','','| trial | source ID | 来源领域 |','|---|---|---|']
    for i in range(1,6):
        x=experiment.source(task,'C2',i);lines.append(f"| {i} | {x['id']} | {x['domain']} |")
    lines+=['','## 正确性、无法映射及失败','','| 条件 | 通过最终验证代码 /5 | UNMAPPABLE /5 | 未通过验证代码 | 格式/生成失败 | 用过修复 |','|---|---:|---:|---:|---:|---:|']
    for a,c in s['counts'].items():lines.append(f"| {a} | {c['correct_code']}/5 | {c['unmappable']}/5 | {c['incorrect_code']} | {c['generation_or_parse_failure']} | {c['repairs']} |")
    source_tests=read(prep/'validation.json');lines+=['',f"开发共 {source_tests['dev']['total']} 项，held-out 共 {source_tests['heldout']['total']} 项。UNMAPPABLE 单独统计，不能作为错误输出或零耗时实现；声明只说明模型没有给出映射，不是不可映射的数学证明。失败、超时和解析异常保留，不重抽来源或替换 trial。",'','## 策略与旧版对比','']
    for label,path in comparisons(task):
        old_s=read(path/'summary.json');old_scores=read(path/'review/scores.json');old_key={x['blind_id']:x['implementation'] for x in read(path/'review/private_key.json')} if (path/'review/private_key.json').exists() else {}
        lines+=['### '+label,'','| 条件 | 旧策略清单 | v4 策略清单 |','|---|---|---|']
        for arm in ['C0','C1','C2']:
            old_counts=collections.Counter(x.get('strategy','未分类') for x in old_scores if (x.get('implementation') or old_key.get(x.get('blind_id'),'' )).startswith(arm+'_'));new_counts=collections.Counter(x['strategy'] if x['strategy'] else '无代码' for x in scores if x['condition']==arm);lines.append(f"| {arm} | {dict(old_counts)} | {dict(new_counts)} |")
        lines+=['',link('保留的旧汇总',path/'summary.json')+'。旧版来源标签 human-constructed 不能追溯视为独立类比生成调用；准确解释是 assistant-authored 的预先固定材料。新来源才有单独生成者请求、响应、时间与内容哈希。','']
    notes=read(HERE/f'analysis_{task}.json')
    lines+=['### 代码与来源变化分析','',notes['strategy_analysis'],'',notes['performance_interpretation'],'',notes['limitations'],'','## 核心机制遵循（全部待人工复核）','','“代码可见核心”与“通过最终验证且体现机制”分开记录。后者对应研究中的正确代码可靠性：源码可以包含机制，但若最终验证超时，就不能计为正确且可靠的成功。这里的超时不是已证明返回错误。','','| 实现 | Source | 策略 | 通过最终验证 | 代码可见核心 | 正确且体现机制 | 依据 |','|---|---|---|---|---|---|---|']
    for x in scores:
        a='N/A' if x['mechanism_adherence']=='N/A' else '待定' if x['mechanism_adherence'] is None else str(x['mechanism_adherence']).lower();core='待定' if x['core_relation_present'] is None else str(x['core_relation_present']);lines.append(f"| {x['implementation']} | {x['source_id'] or 'N/A'} | {x['strategy'] or '无代码'} | {x['correct']} | {core} | {a} | {x['review_reason']} |")
    lines+=['','### 机制判断汇总','','| 条件 | 支持 true | 明确 false | 待定 | 无代码/N/A | 分母 |','|---|---:|---:|---:|---:|---:|']
    for arm in ['C0','C1','C2']:
        ss=[x for x in scores if x['condition']==arm];lines.append(f"| {arm} | {sum(x['mechanism_adherence'] is True for x in ss)} | {sum(x['mechanism_adherence'] is False for x in ss)} | {sum(x['mechanism_adherence'] is None for x in ss)} | {sum(x['mechanism_adherence']=='N/A' for x in ss)} | 5 |")
    lines+=['','先对盲编号代码按预先目录和正确 C0 参考分类策略，随后才加载来源做逐实现语义评审；不是按 source ID 直接判真。记录函数、实际关键代码和一个运行样例。库委托须检查库机制，人工构造的编码/包装若有争议保留待定。Novelty=3 仅指未列入冻结目录，不等于发现新算法；目录漏项可能造成分数升高，主要应比较策略描述和代码。','',link('逐实现评审与执行样例',run/'review/scores.json')+'；'+link('盲策略分类',run/'review/blind_strategy_inventory.json')+'。','','## 性能图表','','只画通过 I/O 正确性且测量有效的代码；不等于机制已全部确认。每个点是一个实现的五次计时中位数，横线为组中位数，竖线为实现间 IQR，不是置信区间。每输入先预热一次，输入准备、复制、验证在计时外，批量规则沿旧版。无代码或失败不补零，不同规模/分布（T1 还包括 k）分别报告。性能基线仅使用本轮正确 C0 的中位数。','']
    for name,title in [('runtime','运行时间'),('speedup','相对本轮 C0 的 speedup'),('memory','峰值内存')]:lines+=['### '+title,'',f"![{task} v4 {name}]({(run/'figures'/f'{task.lower()}_{name}.png').as_posix()})",'']
    lines+=['### 性能数值','','| 输入 | 条件 | 时间 ms | speedup | 峰值工作集 MiB | 有效计时实现数 |','|---|---|---:|---:|---:|---:|']
    for g in s['aggregated']:
        fmt=lambda v:'N/A' if v is None else f'{v:.3f}';time='N/A' if g['median_ns'] is None else f"{g['median_ns']/1e6:.6f}"
        lines.append(f"| {g['workload']} | {g['condition']} | {time} | {fmt(g['speedup'])} | {fmt(g['peak_mib'])} | {g['measured']} |")
    lines+=['','内存为独立进程 peak working set，包含 Python 解释器、模块、输入、预期输出和返回值；不是算法纯额外内存，轴可能从非零值开始。无有效 C0 基线时 speedup 留空。所有正确代码的每种输入均尝试计时与内存，超时和失败保留记录而不报告虚构的中位数。','','### 条件内性能观察','']
    for arm in ['C1','C2']:
        vs=[x['speedup'] for x in s['aggregated'] if x['condition']==arm and x['speedup'] is not None]
        lines.append(f"{arm} 的 {len(vs)} 个有效输入配置中位 speedup 为 {min(vs):.3f}–{max(vs):.3f}×，{sum(v>1 for v in vs)} 个高于 1。" if vs else arm+' 没有可报告的有效 speedup。');lines.append('')
    subset=[]
    for w in read(old_prep(task)/'workloads.json'):
        for arm in ['C0','C1','C2']:
            rs=[r for r in s['rows'] if r['workload']==w['id'] and r['condition']==arm and r['correct'] and r['median_ns'] is not None and (arm=='C0' or by_name[f"{arm}_{r['trial']}"]['mechanism_adherence'] is True)];vs=[x['median_ns'] for x in rs];subset.append({'workload':w['id'],'condition':arm,'included_trials':[r['trial'] for r in rs],'count':len(vs),'median_ns':statistics.median(vs) if vs else None,'speedup':rs[0]['c0_baseline_ns']/statistics.median(vs) if vs and rs[0]['c0_baseline_ns'] else None,'status':'provisional_supported_subset'})
    save(run/'review/supported_subset_summary.json',subset)
    lines+=['','机制支持子集单独保存在 '+link('supported_subset_summary.json',run/'review/supported_subset_summary.json')+'。按事后机制评分筛选会改变样本数和来源组成，不应混同全部五次试次的主要结果。','','## 结论与限制','',notes['conclusion'],'', 'T2 可与同为强约束、但采用固定 assistant-authored C1 的 v3 作较直接的描述性比较；T1/T3 的旧版同时缺少强约束，所以变化混合了提示约束和 C1 来源两项因素。所有旧新计时均属不同会话，不能拿旧 C0 时间作新候选基线，也不能把组内 IQR 当作统计显著性。只有一个模型、每任务一份 LLM 来源、五个代码上下文、单一主机，来源与代码判断均待人工复核。没有自然迁移、泛化或稳定性能收益的自动结论。','','## 复现与保留旧数据','','```powershell',f'python experiments/v4/run.py run --task {task}',f'python experiments/v4/review.py --task {task}',f'python experiments/v4/report.py --task {task}','```','','首次 source 阶段的请求/响应和固定源已存在；恢复会复用源与代码响应，未核对的 pending 请求禁止自动重发。代码先完成本地评审和报告，再启动下一任务。源码、配置、输入哈希、评审和结果入口：','']
    for p in [HERE/'run.py',HERE/'PROTOCOL.md',prep/'config.json',prep/'c1_source.json',run/'manifest.json',run/'results.csv',run/'source_generation',run/'review/scores.json']:lines.append('- '+link(p.name,p))
    report=run/(task+'_V4_COMPARISON_REPORT.md');report.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    save(run/'report_provenance.json',{'summary_sha256':digest(run/'summary.json'),'reporting_hashes':{p.name:digest(p) for p in [HERE/'report.py',HERE/'review.py',HERE/'plots.py',HERE/f'analysis_{task}.json',HERE/f'decisions_{task}.json']},'dependencies':{n:importlib.metadata.version(n) for n in ['matplotlib','numpy','psutil']}})
    audit(task);print(report)

def audit(task):
    prep,run=paths(task);experiment.freeze(task);assert experiment.old_snapshot()==read(HERE/'old_formal_hashes.json'),'Prior formal records changed';s=read(run/'summary.json');scores=read(run/'review/scores.json');assert len(s['finals'])==15 and len(scores)==15
    src=read(prep/'c1_source.json');req=read(ROOT/src['request_path']);assert req['messages'][:2]==read(prep/'source_generator_prompt.json');assert len(req['messages']) in [2,4];assert digest(ROOT/src['response_path'])==src['source_response_sha256'];assert 45<=len(src['description'].split())<=65
    for f in s['finals']:
        folder=run/f"{f['condition']}_{f['trial']}";req=read(folder/'generation_0/request.json');assert len(req['messages'])==2;assert req['messages']==read(prep/f"prompts/{f['condition']}_{f['trial']}.json")
        if f['condition']=='C0':assert req['messages']==read(old_prep(task)/f"prompts/C0_{f['trial']}.json")
        elif f['condition']=='C1':assert src['description'] in req['messages'][1]['content'] and f['source_id']==src['id']
        else:assert experiment.source(task,'C2',f['trial'])['description'] in req['messages'][1]['content']
        assert f['selected_generation']<=1
        meta,code=experiment.parse(task,f['condition'],read(folder/f"generation_{f['selected_generation']}/response.json"))
        if code:assert code==(folder/'final.py').read_text(encoding='utf-8')
        if f['outcome']=='unmappable':assert not (folder/'final.py').exists()
    measured=list(run.glob('C*/measurements/*.json'));expected=sum(f['correct'] for f in s['finals'])*len(read(old_prep(task)/'workloads.json'));assert len(measured)==expected
    failures=[];samples=0
    for p in measured:
        m=read(p);assert m['source_sha256']==digest(p.parent.parent/'final.py')
        if m['timing']['status']=='pass':assert len(m['timing']['samples'])==5;samples+=5
        else:failures.append({'path':str(p),'phase':'timing','status':m['timing']['status']})
        if m['memory']['status']!='pass':failures.append({'path':str(p),'phase':'memory','status':m['memory']['status']})
    for g in read(run/'figures/plot_data.json')['rows']:
        field={'runtime':'median_ns','speedup':'speedup','memory':'peak_mib'}[g['metric']];factor=1e-6 if field=='median_ns' else 1;a=next(a for a in s['aggregated'] if a['condition']==g['condition'] and a['workload']==g['workload']);assert math.isclose(g['median'],a[field]*factor,rel_tol=1e-12)
    for x in scores:
        assert not x['human_reviewed']
        if x['correct']:assert x['execution_result']['status']=='pass'
    save(run/'audit.json',{'status':'pass','formal_trials':15,'correct_code':sum(f['correct'] for f in s['finals']),'unmappable':sum(f['outcome']=='unmappable' for f in s['finals']),'measurement_records':len(measured),'raw_timing_samples':samples,'measurement_failures':failures,'independent_LLM_source_verified':True,'C1_source_shared_by_five_trials':True,'C0_prompt_identical':True,'old_formal_files_unchanged':True,'old_formal_file_count':len(read(HERE/'old_formal_hashes.json')),'all_review_pending_human':True})
    save(run/'completion.json',{'status':'complete_local_pending_human','task':task,'report':str(run/(task+'_V4_COMPARISON_REPORT.md')),'audit':'pass','independent_LLM_source':src_id(task),'outcomes':s['counts']})

def src_id(task):return read(paths(task)[0]/'c1_source.json')['id']
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=experiment.TASKS);a=p.parse_args();main(a.task)
