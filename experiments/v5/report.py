"""Universal task report, figures and frozen-run audit."""
import argparse,collections,importlib.util,json,math,statistics
from pathlib import Path
import run as experiment
import evaluator_v5_1 as correction
correction.install()
from run import ROOT,HERE,TASKS,paths,old_prep,old_run,read,save,digest,definition
spec=importlib.util.spec_from_file_location('v5plots',HERE/'plots.py');plots=importlib.util.module_from_spec(spec);spec.loader.exec_module(plots)
def link(label,p):return f'[{label}]({Path(p).as_posix()})'
def num(x,scale=1):return 'N/A' if x is None else f'{x*scale:.3g}'
def main(t):
 prep,run=paths(t);experiment.freeze(t);s=read(run/'summary.json');scores=read(run/'review/scores.json');src=read(prep/'c1_source.json');d=dict(definition(t));analysis=read(HERE/f'analysis_{t}.json');plots.build(run)
 if t=='T7':
  d['clarification']='已由用户明确确认：非空列表必须至少选一项，全负数返回最大元素；空列表返回0。正式提示与测试从一开始即使用这一契约。'
  save(run/'metadata_errata.json',dict(field='task.json clarification',note='Frozen descriptive note retained initial pending wording; actual frozen contract, model prompts and tests already use explicitly confirmed nonempty policy. Report corrects display text only.',evaluator_or_data_changed=False))
 lines=[f'# {t} v5：{d["title"]}','','## 任务介绍','',f"MBPP/{d['mbpp_id']}，接口 `{d['interface']}`。",'',d['contract'],'',d['clarification'],'',link('原始题目/测试',old_prep(t)/'original.json')+'；'+link('固定测试与输入',old_prep(t))+'。','','## C1 独立来源与实验设置','',f"{src['title']}（{src['id']}，{src['provenance']}）",'',src['description'],'',read(prep/'source_review.json')['evidence'],'',read(prep/'source_review.json')['caveats'],'','来源生成者和代码生成者使用同一 gpt-6.1-sol、独立上下文。每任务第一份有效来源冻结共用五次；只把45–65词描述传给代码模型，不传额外mapping元数据。来源生成者未看旧来源/代码、held-out或性能。三组各5次新上下文；C1/C2必须实现核心机制或返回UNMAPPABLE无代码。模型设置温度1、reasoning low、输出4096；至多一次开发反馈修复，不提供held-out、性能或机制评分反馈。C2保留原固定库和原抽样。既有来源库实际为assistant依照用户候选构建，旧human-constructed字段不代表独立LLM生成。','',link('来源请求',ROOT/src['request_path'])+'；'+link('来源原始响应',ROOT/src['response_path'])+'；'+link('冻结清单',run/'manifest.json')+'。','','## 正确性与失败','','| 条件 | 通过 /5 | 未通过验证 | 无法映射 | 生成/解析失败 | 使用修复 |','|---|---:|---:|---:|---:|---:|']
 for a,c in s['counts'].items():lines.append(f"| {a} | {c['correct_code']} | {c['incorrect_code']} | {c['unmappable']} | {c['generation_or_parse_failure']} | {c['repairs']} |")
 lines+=['','未通过验证可能是超时/资源限制，不能自动当作已发现错误返回值；模型声明MAPPED也不代表机制评分通过。','']
 for f in s['finals']:
  if not f['correct']:lines.append(f"- {f['condition']}_{f['trial']}：{f['outcome']}；dev={f['final_dev']['status']}，held-out={f['heldout']['status']}。原始记录："+link('final.json',run/f"{f['condition']}_{f['trial']}"/'final.json'))
 lines+=['','## 策略与机制遵循','','以下为自动化代码分析及逐例本地审查的暂定评分，全部等待人工复核。盲化策略文件隐藏条件/source标签；机制审查另行读取来源。Novelty=3只表示不在预先目录，不表示发明新算法。','', '| 实现 | source ID | 策略 | Novelty | 核心关系可见 | 正确且机制遵循 | 依据 |','|---|---|---|---:|---|---|---|']
 for x in scores:lines.append(f"| {x['implementation']} | {x['source_id']} | {x['strategy']} | {x['novelty']} | {x['core_relation_present']} | {x['mechanism_adherence']} | {x['reason'].replace('|','/')} |")
 for a in ['C1','C2']:
  xs=[x for x in scores if x['condition']==a];ct=collections.Counter(str(x['mechanism_adherence']) for x in xs);lines.append(f"\n{a} reliability：true={ct['True']}/5，false={ct['False']}/5，待定={ct['None']}/5，N/A={ct['N/A']}/5。")
 lines+=['',analysis['strategy_analysis'],'','关键代码、执行例子和复核状态：'+link('scores.json',run/'review/scores.json')+'；'+link('盲化策略清单',run/'review/blind_strategy_inventory.json')+'。','','## 性能图表与测量','','同CPU/Python环境，固定输入，预热一次、计时五次，按实现取中位数，再汇总正确实现。输入生成/复制及验证均不计时；批调用规则所有条件相同。speedup=本轮正确C0实现的中位时间/候选时间。图展示各实现和组中位数/IQR；IQR不是置信区间。只有通过最终验证且测量成功的实现纳入，样本数可能不同；失败不填0。内存为独立进程peak working set，包含解释器、模块、输入、预期和返回结果，非算法纯额外内存。','','| 输入 | 条件 | 计时有效数 | 内存有效数 | 时间ms | speedup | 峰值MiB |','|---|---|---:|---:|---:|---:|---:|']
 for a in s['aggregated']:
  mem_n=sum(x['workload']==a['workload'] and x['condition']==a['condition'] and x['peak_mib'] is not None for x in s['rows'])
  lines.append(f"| {a['workload']} | {a['condition']} | {a['measured']} | {mem_n} | {num(a['median_ns'],1e-6)} | {num(a['speedup'])} | {num(a['peak_mib'])} |")
 for metric in ['runtime','speedup','memory']:lines+=['',f'![{metric}]({(run/"figures"/(t.lower()+"_"+metric+".png")).as_posix()})','',link('SVG图',(run/'figures'/(t.lower()+'_'+metric+'.svg')))]
 lines+=['','### 性能结果分析','',analysis['performance_interpretation'],'','## 旧结果比较','']
 old=old_run(t)
 if old and (old/'summary.json').exists():
  oldsummary=read(old/'summary.json');lines+=['旧版全部保留。以下为跨会话描述性比较；旧版为软机制要求/assistant固定C1，本轮同时改变提示约束和来源，不能隔离来源作者效应。性能只用各轮自身C0，不以旧C0归一化。', '',link('旧报告',old/(t+'_REPORT.md')),'']
  lines+=['| 条件 | 旧通过/5 | 新通过/5 | 旧speedup范围 | 新speedup范围 |','|---|---:|---:|---|---|']
  for a in ['C0','C1','C2']:
   ranges=[]
   for data in [oldsummary,s]:
    vs=[g['speedup'] for g in data['aggregated'] if g['condition']==a and g['speedup'] is not None];ranges.append(f'{min(vs):.3g}–{max(vs):.3g}×' if vs else 'N/A')
   oc=oldsummary['counts'][a].get('correct',oldsummary['counts'][a].get('correct_code'))
   lines.append(f"| {a} | {oc} | {s['counts'][a]['correct_code']} | {ranges[0]} | {ranges[1]} |")
  lines+=['',link('旧原始汇总',old/'summary.json'),'']
 elif (run/'evaluator_correction.json').exists():lines+=['本任务此前没有历史生成对照；本轮未修正版评估与修正版使用相同已保存输出，属于评估器修正，不是新的独立生成。详情见下。']
 else:lines+=['本任务之前没有正式结果，不能报告旧新版差异。T1–T5的历史结果均未改写。']
 if (run/'evaluator_correction.json').exists():
  correction_record=read(run/'evaluator_correction.json');prior=Path(correction_record['prior_evaluation']);lines+=['','## 评估器 v5.1 修正与影响范围','','旧策略规则误拒绝了标准映射方法引用 `Counter.__getitem__`。v5.1只允许该属性名，继续拒绝其他私有/反射属性。已对T9全部三组15个实现重新执行开发与held-out测试，并重新测量全部正确实现；源描述、测试输入和模型输出未变，无新增模型调用。每个trial按修正版开发测试选择最早通过的已有输出，不根据held-out选代码。','','C2_4原始输出在修正版中通过，因此采用原始Counter版本；旧规则触发的一次付费修复仍保留，但未作为主结果代码。表中的修复数指本轮实际选用修复；历史API修复调用数为1。旧评估全部保留，禁止与修正版计时混用。', '',link('修正与选择记录',run/'evaluator_correction.json')+'；'+link('旧评估结果',prior/'summary.json')+'；'+link('旧文件哈希快照',HERE/'t9_original_evaluation_hashes.json')+'。']
  lines[0]=lines[0].replace(' v5：',' v5.1：')
 elif (prep/'evaluator_override.json').exists():
  lines+=['','本任务从准备、生成到评估均统一使用v5.1安全__getitem__修正版，全部条件一致；未在看到本任务代码后改变策略。'];lines[0]=lines[0].replace(' v5：',' v5.1：')
 c=read(old_prep(t)/'config.json');lines+=['',f"资源上限：每个正确性子进程 {c['correctness_timeout_seconds']} 秒；每个计时/内存子进程分别 {c['benchmark_timeout_seconds']} 秒；工作集上限 {c['memory_limit_mib']} MiB。计时超时不改写已经通过的正确性结果。"]
 failures=[{'implementation':p.parent.parent.name,'workload':p.stem,'timing':read(p)['timing']['status'],'memory':read(p)['memory']['status']} for p in run.glob('C*/measurements/*.json') if read(p)['timing']['status']!='pass' or read(p)['memory']['status']!='pass']
 if failures:lines+=['','性能阶段失败（完整原始记录仍保留）：','',*['- '+str(x) for x in failures]]
 lines+=['','## 结论与待复核事项','',analysis['conclusion'],'',analysis['limitations'],'','每任务一份C1来源、五次代码生成不能估计来源质量分布；公开经典MBPP可能被模型熟悉。单模型/主机/会话结果不等于普遍因果效应。全部来源质量、Novelty和机制评级需人工复核；不因是否加速删除任务或试验。','','## 复现与文件','','```powershell',('python experiments/v5/evaluator_v5_1.py correct-t9' if t=='T9' else 'python experiments/v5/evaluator_v5_1.py run --task T10' if t=='T10' else f'python experiments/v5/run.py run --task {t}'),f'python experiments/v5/review.py --task {t}',f'python experiments/v5/report.py --task {t}','```','',link('配置',prep/'config.json')+'；'+link('CSV结果',run/'results.csv')+'；'+link('JSONL结果',run/'results.jsonl')+'；'+link('代码及原始响应',run)+'；'+link('协议',HERE/'PROTOCOL.md')+'。']
 path=run/(t+'_V5_REPORT.md');path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 artifacts=[HERE/'report.py',HERE/'review.py',HERE/'plots.py',HERE/f'decisions_{t}.json',HERE/f'analysis_{t}.json',run/'summary.json',run/'review/scores.json',path]
 if (run/'evaluator_correction.json').exists():artifacts.append(run/'evaluator_correction.json')
 if (HERE/f'blind_annotations_{t}.json').exists():artifacts.append(HERE/f'blind_annotations_{t}.json')
 save(run/'report_provenance.json',dict(utc=experiment.shared.now(),review_status='provisional_pending_human',hashes={str(p.relative_to(ROOT)):digest(p) for p in artifacts}))
 audit(t);print(path)
def audit(t):
 prep,run=paths(t);experiment.freeze(t);assert experiment.old_snapshot()==read(HERE/'old_formal_hashes.json');s=read(run/'summary.json');scores=read(run/'review/scores.json');assert len(s['finals'])==len(scores)==15
 source=read(prep/'c1_source.json');req=read(ROOT/source['request_path']);assert req['messages'][:2]==read(prep/'source_generator_prompt.json');assert digest(ROOT/source['response_path'])==source['source_response_sha256']
 for f in s['finals']:
  folder=run/f"{f['condition']}_{f['trial']}";request=read(folder/'generation_0/request.json');assert len(request['messages'])==2;assert request['messages']==read(prep/f"prompts/{f['condition']}_{f['trial']}.json");assert request['model']=='gpt-6.1-sol';assert f['selected_generation']<=1
  if f['condition']=='C0':assert request['messages']==read(old_prep(t)/f"prompts/C0_{f['trial']}.json")
  if f['condition']=='C1':assert source['description'] in request['messages'][1]['content']
  try:meta,code=experiment.parse(t,f['condition'],read(folder/f"generation_{f['selected_generation']}/response.json"))
  except (ValueError,SyntaxError):assert f['outcome']=='generation_or_parse_failure';code=None
  if code:assert code==(folder/'final.py').read_text(encoding='utf-8')
  else:assert not (folder/'final.py').exists()
 measured=list(run.glob('C*/measurements/*.json'));assert len(measured)==sum(f['correct'] for f in s['finals'])*len(read(old_prep(t)/'workloads.json'));failures=[];samples=0
 for p in measured:
  m=read(p);assert m['source_sha256']==digest(p.parent.parent/'final.py')
  if m['timing']['status']=='pass':assert len(m['timing']['samples'])==5;samples+=5
  else:failures.append(dict(path=str(p),phase='timing',status=m['timing']['status']))
  if m['memory']['status']!='pass':failures.append(dict(path=str(p),phase='memory',status=m['memory']['status']))
 for row in read(run/'figures/plot_data.json')['rows']:
  field={'runtime':'median_ns','speedup':'speedup','memory':'peak_mib'}[row['metric']];a=next(x for x in s['aggregated'] if x['workload']==row['workload'] and x['condition']==row['condition']);assert math.isclose(row['median'],a[field]*(1e-6 if field=='median_ns' else 1),rel_tol=1e-12)
 for score in scores:
  if score['execution_result'] and score['correct']:assert score['execution_result']['status']=='pass'
 audit=dict(status='pass',formal_trials=15,old_formal_files_unchanged=True,old_file_count=len(read(HERE/'old_formal_hashes.json')),measurement_records=len(measured),raw_timing_samples=samples,measurement_failures=failures,all_reviews_pending_human=True)
 save(run/'audit.json',audit);save(run/'completion.json',dict(status='complete_local_pending_human',task=t,report=str(run/(t+'_V5_REPORT.md')),counts=s['counts'],audit='pass'))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',required=True);main(p.parse_args().task)
