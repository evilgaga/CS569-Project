"""Reasoned selection reports, primary contemporaneous controls and audit."""
import argparse,collections,importlib.util,json,math
from pathlib import Path
import run
from run import ROOT,HERE,paths,read,save,digest
spec=importlib.util.spec_from_file_location('v6plots',HERE/'plots.py');plots=importlib.util.module_from_spec(spec);spec.loader.exec_module(plots)
def link(label,p):return f'[{label}]({Path(p).as_posix()})'
def n(v,scale=1):return 'N/A' if v is None else f'{v*scale:.3g}'
def audit(t):
 run.verify(t);prep,r=paths(t);assert run.old_snapshot()==read(HERE/'old_formal_hashes.json');s=read(r/'summary.json');sc=read(r/'review/scores.json');assert len(s['finals'])==len(sc)==15
 for i in range(1,6):
  b=read(prep/f'bundles/{i}.json');rr=read(ROOT/b['response_path']);assert digest(ROOT/b['response_path'])==b['response_sha256'];assert [x['description'] for x in run.parse_sources(rr,t,i)]==[x['description'] for x in b['candidates']]
 for f in s['finals']:
  name=f"{f['condition']}_{f['trial']}";d=r/name;req=read(d/'selection/request.json');assert req['messages']==read(prep/f'selector_prompts/{name}.json');assert len(req['messages'])==2
  if (d/'selection.json').exists():
   q=run.parse_selection(t,f['condition'],f['trial'],read(d/'selection/response.json'));assert q==read(d/'selection.json');assert read(d/'selection_commit.json')['selection_sha256']==digest(d/'selection.json');assert f.get('selected_id')==(q['selected_id'] or None)
  if f['code_generated']:
   code=run.parse_code(t,read(d/f"generation_{f['code_repair']}/response.json"));assert code==(d/'final.py').read_text(encoding='utf-8');qreq=read(d/'generation_0/request.json');assert len(qreq['messages'])==4;assert f['selected_id'] in qreq['messages'][-1]['content']
  else:assert not (d/'final.py').exists()
  assert f['code_repair']<=1
 measured=list(r.glob('*/measurements/*.json'));assert len(measured)==sum(f['correct'] for f in s['finals'])*len(read(prep/'workloads.json'));samples=0;failures=[]
 for p in measured:
  m=read(p);assert m['source_sha256']==digest(p.parent.parent/'final.py')
  if m['timing']['status']=='pass':assert len(m['timing']['samples'])==5;samples+=5
  else:failures.append(dict(path=str(p),phase='timing',status=m['timing']['status']))
  if m['memory']['status']!='pass':failures.append(dict(path=str(p),phase='memory',status=m['memory']['status']))
 for x in sc:
  if x['correct'] and x['execution_result']:assert x['execution_result']['status']=='pass'
 for row in read(r/'figures/plot_data.json')['rows']:
  field={'runtime':'median_ns','speedup':'speedup','memory':'peak_mib'}[row['metric']];g=next(g for g in s['aggregated'] if g['condition']==row['condition'] and g['workload']==row['workload']);assert math.isclose(row['median'],g[field]*(1e-6 if field=='median_ns' else 1),rel_tol=1e-12)
 save(r/'audit.json',dict(status='pass',formal_trials=15,source_bundles=5,source_candidates=15,all_old_formal_files_unchanged=True,measurement_records=len(measured),raw_timing_samples=samples,performance_failures=failures,selection_committed_before_code=True,review_status='all provisional'))
 save(r/'completion.json',dict(status='complete_local_pending_human',task=t,counts=s['counts'],report=str(r/(t+'_V6_REPORT.md'))))
def main(t):
 prep,r=paths(t);run.verify(t);s=read(r/'summary.json');sc=read(r/'review/scores.json');analysis=read(HERE/f'analysis_{t}.json');plots.build(r);td=run.tasks.TASKS[t]
 lines=[f'# {t} 多类比候选与有依据选择实验（v6）','','## 任务与设计','',td['title']+f"，MBPP/{td['mbpp_id']}，接口 `{td['interface']}`。",'',td['contract'],'','公开给全部条件的工作负载画像：'+run.PROFILE[t],'','D3：无类比，提出3种策略后选择；S1：同一包中固定随机抽取1个类比并实现；M3：比较包中3份类比并选择1份实现。每任务5个独立候选包，每包3份计算机领域来源；S1/M3配对共享包，输入顺序和单来源索引在生成前抽样固定。代码模型先独立输出选择JSON，提交后才生成一个实现，不能在修复时换来源。','','新鲜开发/held-out/benchmark种子，沿用原契约、独立oracle、相同规模、预热/重复与v5.1评估器。每组5次新上下文，gpt-6.1-sol/温度1/reasoning low/4096输出上限相同。选择与代码调用每组各一次，至多一次开发代码修复。来源准备额外成本另记，不能称全流水线成本严格相等。没有开发性能反馈选来源，也没有生成3份代码后外部择优。','','## 候选包与选择记录','','| 包 | 来源 ID | 标题 | 首份有效描述词数 |','|---|---|---|---:|']
 for i in range(1,6):
  for c in read(prep/f'bundles/{i}.json')['candidates']:lines.append(f"| {i} | {c['id']} | {c['title']} | {c['word_count']} |")
 lines+=['',read(prep/'source_review.json')['evidence'],'',read(prep/'source_review.json')['caveats'],'','| 实现 | 承诺选择 | 选择依据（模型预测） |','|---|---|---|']
 for f in s['finals']:lines.append(f"| {f['condition']}_{f['trial']} | {f.get('selected_id') or f['outcome']} | {f.get('selection',{}).get('selection_reason',f.get('error','')).replace('|','/')} |")
 lines+=['','逐项fit、时间/空间预测、CPython成本、完整ranking、所选/未选来源及原始请求：'+link('正式运行目录',r)+'。这些是模型的事前理由，不是已经测得的证据。','','## 正确性与失败','','| 条件 | 通过/5 | 无法映射 | 失败/未验证 | 选用修复数 |','|---|---:|---:|---:|---:|']
 for a,c in s['counts'].items():lines.append(f"| {a} | {c['correct']} | {c['unmappable']} | {c['failed']} | {c['repairs']} |")
 for f in s['finals']:
  if not f['correct']:lines+=['',f"{f['condition']}_{f['trial']}：{f['outcome']}；dev={f.get('final_dev',{}).get('status')}；held-out={f.get('heldout',{}).get('status')}。超时不等于已发现错误返回值。"]
 lines+=['','## 策略与所选核心机制','','全部评分为本地暂定，待人工复核。Novelty参照本轮D3；等级3只是预先目录之外，不代表发明算法。','','| 实现 | 策略 | Novelty | 核心可见 | 正确且遵循 | 依据 |','|---|---|---:|---|---|---|']
 for x in sc:lines.append(f"| {x['implementation']} | {x['strategy']} | {x['novelty']} | {x['core_relation_present']} | {x['mechanism_adherence']} | {x['reason'].replace('|','/')} |")
 lines+=['',analysis['strategy_analysis'],'',link('逐字代码、执行例子、评分依据',r/'review/scores.json')]
 for a in ['S1','M3']:
  xx=[x for x in sc if x['condition']==a];lines+=['',f"{a} 主机制评分（总分母5）：true={sum(x['mechanism_adherence'] is True for x in xx)}，false={sum(x['mechanism_adherence'] is False for x in xx)}，歧义待判={sum(x['mechanism_adherence'] is None for x in xx)}。所有评分均待人工复核。"]
 if any(x.get('grading_ambiguity') for x in sc):
  lines+=['','关系保留、来源动作保留与承诺实现单独记录；None为待判定，不填成false或true。','','|实现|来源关系保留|具体来源动作保留|事前承诺核心实现|评分边界|','|---|---|---|---|---|']
  for x in sc:
   if x.get('grading_ambiguity'):lines.append(f"|{x['implementation']}|{x['core_relation_present']}|{x['source_actions_preserved']}|{x['committed_core_realized']}|{x['grading_ambiguity']}|")
  decision=HERE/f'grading_resolution_{t}.json'
  if decision.exists():lines+=['',link('用户确认的评分处理记录',decision)]
 lines+=['','## 性能图表','','基线为本轮正确D3实现的中位时间；speedup>1更快。每点一个实现的5次计时中位数，组汇总中位数/IQR，IQR非置信区间。设置相同输入、独立子进程、预热1次、重复5次；输入生成/复制和验证不计时。每个测试或计时/内存进程15秒，上限1024MiB。只对正确代码测性能，失败不填0，计时和内存有效数可不同。内存为进程peak working set，含解释器、模块、输入、预期和返回对象，非纯额外空间；纵轴可能局部放大。','','| 配置 | 条件 | 计时n | 时间ms | speedup | 峰值MiB |','|---|---|---:|---:|---:|---:|']
 for a in s['aggregated']:lines.append(f"| {a['workload']} | {a['condition']} | {a['measured']} | {n(a['median_ns'],1e-6)} | {n(a['speedup'])} | {n(a['peak_mib'])} |")
 for metric in ['runtime','speedup','memory']:lines+=['',f'![{metric}]({(r/"figures"/(t.lower()+"_"+metric+".png")).as_posix()})','',link('SVG',r/'figures'/(t.lower()+'_'+metric+'.svg'))]
 lines+=['','## 性能与选择分析','',analysis['performance_analysis'],'','## 结论与限制','',analysis['conclusion'],'',analysis['limitations'],'','只实现了被选方案，未选来源没有反事实代码时间，不能声称模型选中了实测最优来源。S1与M3共享候选包，但选中材料不同；D3已有3策略规划，因此是比历史C0更强的新对照。新实验公开工作负载画像，使用新种子；旧单来源结果仅作历史背景，不作因果基线。三个任务、每任务五包、单模型，不构成跨任务普遍效果证明。','','## 复现与文件','','```powershell',f'python experiments/v6/run.py run --task {t}',f'python experiments/v6/review.py --task {t}',f'python experiments/v6/report.py --task {t}','```','',link('配置',prep/'config.json')+'；'+link('抽样记录',prep/'sampling.json')+'；'+link('CSV',r/'results.csv')+'；'+link('冻结清单',r/'manifest.json')+'；'+link('协议',HERE/'PROTOCOL.md')]
 p=r/(t+'_V6_REPORT.md');p.write_text('\n'.join(lines)+'\n',encoding='utf-8');prov=[HERE/'report.py',HERE/'review.py',HERE/'plots.py',HERE/f'analysis_{t}.json',HERE/f'decisions_{t}.json',r/'summary.json',r/'review/scores.json',p];decision=HERE/f'grading_resolution_{t}.json'
 if decision.exists():prov.append(decision)
 save(r/'report_provenance.json',dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in prov},utc=run.shared.now()));audit(t);print(p)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',required=True);main(p.parse_args().task)
