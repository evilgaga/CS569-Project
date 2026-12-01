"""Primary-only ten-task overview. Does not alter any experimental record."""
import collections,csv,hashlib,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures/all10_latest';OUT.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
TASKS=[f'T{i}' for i in range(1,11)]
def runpath(t):
 if int(t[1:])<=3:return ROOT/'runs'/f'formal_{t.lower()}_v4_llmc1'
 if t=='T9':return ROOT/'runs/formal_t9_v5_1_llmc1'
 return ROOT/'runs'/f'formal_{t.lower()}_v5_llmc1'
def main():
 summaries={};scores={};hashes={};rows=[]
 for t in TASKS:
  r=runpath(t);assert read(r/'audit.json')['status']=='pass';assert read(r/'completion.json')['status']=='complete_local_pending_human'
  summaries[t]=read(r/'summary.json');scores[t]=read(r/'review/scores.json')
  for p in [r/'summary.json',r/'review/scores.json']:hashes[str(p.relative_to(ROOT))]=digest(p)
  for a in summaries[t]['aggregated']:
   b=next(x for x in summaries[t]['aggregated'] if x['workload']==a['workload'] and x['condition']=='C0')
   rs=[x for x in summaries[t]['rows'] if x['workload']==a['workload'] and x['condition']==a['condition']]
   rows.append(dict(task=t,condition=a['condition'],workload=a['workload'],size=a['size'],distribution=a['distribution'],median_runtime_ms=a['median_ns']/1e6 if a['median_ns'] is not None else None,speedup=a['speedup'],peak_mib=a['peak_mib'],memory_ratio=a['peak_mib']/b['peak_mib'] if a['peak_mib'] is not None and b['peak_mib'] else None,time_valid_n=sum(x['median_ns'] is not None for x in rs),memory_valid_n=sum(x['peak_mib'] is not None for x in rs),run=str(runpath(t))))
 correct=np.array([[summaries[t]['counts'][a]['correct_code'] for t in TASKS] for a in ['C0','C1','C2']])
 assert correct.shape==(3,10) and correct.sum()==145
 mech={};novel={}
 for t in TASKS:
  for a in ['C1','C2']:
   sc=[x for x in scores[t] if x['condition']==a];assert len(sc)==5
   mech[t,a]=[sum(x['mechanism_adherence'] is True for x in sc),sum(x['mechanism_adherence'] is False for x in sc),sum(x['mechanism_adherence'] is None for x in sc),sum(x['mechanism_adherence']=='N/A' for x in sc)]
   novel[t,a]=[sum(x['novelty']==v for x in sc) for v in [1,2,3]]+[sum(x['novelty'] is None and x['correct'] for x in sc),sum(not x['correct'] for x in sc)]
   assert sum(mech[t,a])==sum(novel[t,a])==5
 plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'path','axes.unicode_minus':False})
 fig=plt.figure(figsize=(18,13.8),layout='constrained');gs=fig.add_gridspec(3,2,height_ratios=[1.05,1.75,1.25]);axA=fig.add_subplot(gs[0,0]);axB=fig.add_subplot(gs[0,1]);axC=fig.add_subplot(gs[1,:]);axD=fig.add_subplot(gs[2,0]);axE=fig.add_subplot(gs[2,1])
 fig.suptitle('T1–T10 主实验结果总览\nC0 直接生成  ·  C1 独立 LLM 生成领域内类比  ·  C2 固定随机远域来源',fontsize=19,fontweight='bold')
 def heat(ax,values,arms,title):
  ax.imshow(values,vmin=0,vmax=5,cmap='Blues',aspect='auto');ax.set_xticks(range(10),TASKS);ax.set_yticks(range(len(arms)),arms);ax.set_title(title,loc='left',fontweight='bold',fontsize=12,pad=12)
  for sp in ax.spines.values():sp.set_visible(False)
  ax.tick_params(length=0);ax.set_xticks(np.arange(-.5,10,1),minor=True);ax.set_yticks(np.arange(-.5,len(arms),1),minor=True);ax.grid(which='minor',color='white',lw=2);ax.tick_params(which='minor',length=0)
 heat(axA,correct,['C0','C1','C2'],'(A) 正确性：通过最终测试的实现数 / 5')
 for i in range(3):
  for j in range(10):axA.text(j,i,f'{correct[i,j]}/5',ha='center',va='center',color='white' if correct[i,j]>=4 else '#172331',fontweight='bold',fontsize=12)
 axA.set_xlabel('共 145/150 通过；4 个 held-out 超时，1 个 UNMAPPABLE',labelpad=10,fontsize=10)
 mv=np.array([[mech[t,a][0] for t in TASKS] for a in ['C1','C2']]);heat(axB,mv,['C1','C2'],'(B) 机制遵循：正确且实现来源核心（全部暂定）')
 for i,a in enumerate(['C1','C2']):
  for j,t in enumerate(TASKS):
   tr,fa,un,na=mech[t,a];c='white' if tr>=4 else '#172331';axB.text(j,i-.13,f'{tr}/5',ha='center',va='center',color=c,fontweight='bold',fontsize=11);axB.text(j,i+.24,f'{fa}F {un}? {na}NA',ha='center',va='center',color=c,fontsize=7)
 axB.set_xlabel('F = false；? = 待定；NA = 无代码。C0 为 N/A，不展示。',labelpad=10,fontsize=9)
 colors={'C1':'#0072B2','C2':'#D55E00'};markers={'C1':'o','C2':'D'}
 def performance(ax,field,title,ylabel):
  ax.set_title(title,loc='left',fontweight='bold',fontsize=12,pad=12);ax.axhline(1,color='#444444',ls='--',lw=1.2,zorder=1)
  for j,t in enumerate(TASKS):
   for a,offset in [('C1',-.15),('C2',.15)]:
    rs=[r for r in rows if r['task']==t and r['condition']==a and r[field] is not None];ys=[r[field] for r in rs];x=j+offset
    if not ys:continue
    ax.plot([x,x],[min(ys),max(ys)],color=colors[a],lw=2,alpha=.8,zorder=2)
    ax.scatter(x+np.linspace(-.065,.065,len(ys)),ys,color=colors[a],marker=markers[a],s=43,alpha=.72,edgecolors='white',linewidths=.45,zorder=3)
  ax.set_xticks(range(10),TASKS);ax.set_xlim(-.6,9.6);ax.set_ylabel(ylabel);ax.set_yscale('log')
  allvals=[r[field] for r in rows if r['condition'] in colors and r[field] is not None];ax.set_ylim(min(min(allvals)*.65,.8),max(max(allvals)*1.4,1.2))
 performance(axC,'speedup','(C) 运行性能：每个点是一种固定输入配置的组中位 speedup','C0 中位时间 / 候选时间（对数轴；> 1 更快）')
 axC.text(.01,.035,'虚线 = C0 基线；竖线 = 各输入配置的最小–最大值，不是置信区间。\n不跨输入规模合并；T6 的 C1 大规模近周期输入无有效计时点。',transform=axC.transAxes,fontsize=9,va='bottom',bbox=dict(facecolor='white',alpha=.9,edgecolor='none',pad=5))
 axC.legend(handles=[Line2D([],[],color=colors[a],marker=markers[a],lw=2,label=a) for a in colors],loc='upper right',ncol=2,frameon=False)
 performance(axD,'memory_ratio','(D) 峰值进程内存：各输入配置的组中位数相对 C0','候选峰值 MiB / C0 峰值 MiB（< 1 更少）')
 memory_values=[r['memory_ratio'] for r in rows if r['condition'] in colors and r['memory_ratio'] is not None]
 axD.set_yscale('linear');axD.set_ylim(min(.95,min(memory_values)*.97),max(1.05,max(memory_values)*1.04))
 axD.set_xlabel('纵轴局部放大；包含解释器、输入、预期与结果，非算法纯额外内存。',fontsize=9,labelpad=9)
 # Memory ratios cluster near one; show numbers as ratios, not 10^x exponents.
 from matplotlib.ticker import FuncFormatter
 axD.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f'{v:g}×'));axD.yaxis.set_minor_formatter(FuncFormatter(lambda v,pos:''))
 nv=np.array([[novel[t,a][1]+novel[t,a][2] for t in TASKS] for a in ['C1','C2']]);heat(axE,nv,['C1','C2'],'(E) 策略 Novelty：不同于 C0 的数量着色（暂定）')
 for i,a in enumerate(['C1','C2']):
  for j,t in enumerate(TASKS):
   n1,n2,n3,pending,na=novel[t,a];c='white' if n2+n3>=4 else '#172331';axE.text(j,i-.14,f'{n1} / {n2} / {n3}',ha='center',va='center',color=c,fontsize=9,fontweight='bold');axE.text(j,i+.2,f'{pending}?  {na}NA',ha='center',va='center',color=c,fontsize=8)
 axE.set_xlabel('格内依次为等级 1 / 2 / 3 的实现数；? 待定，NA 未通过或无代码。\n1 同 C0 策略；2 目录内不同策略；3 仅指目录外，不代表新算法。',fontsize=9,labelpad=10)
 fig.supxlabel('仅使用各任务最新主结果；T9 为 v5.1 全条件重评版本。性能仅纳入正确且测量成功的实现，样本数可能 < 5，失败不填 0。\n来源质量、机制与 Novelty 均待人工复核；不同任务的范围不能直接平均。',fontsize=10)
 for ext in ['png','svg']:fig.savefig(OUT/f'T1_T10_results_overview.{ext}',dpi=300)
 plt.close(fig)
 payload=dict(primary_runs={t:str(runpath(t)) for t in TASKS},input_sha256=hashes,correct_counts=correct.tolist(),mechanism_counts={t:{a:mech[t,a] for a in ['C1','C2']} for t in TASKS},novelty_counts={t:{a:novel[t,a] for a in ['C1','C2']} for t in TASKS},rows=rows,notes=['Performance points are per-workload group medians, not pooled task estimates.','Ranges across workloads, not confidence intervals.','T9 uses corrected evaluator; no new generation.','Mechanism and novelty provisional; missing measurements not imputed.'])
 (OUT/'plot_data.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 with (OUT/'plot_data.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 for rel,h in hashes.items():assert digest(ROOT/rel)==h,'Experiment record modified during plotting'
 (OUT/'README.md').write_text('# T1–T10 最新主实验总图\n\nPNG用于预览，SVG可放大或用于报告。plot_data.json/CSV保存所有图点、计数及原始结果哈希。\n\n```powershell\npython experiments/analysis/plot_all10_latest.py\n```\n\nC1每任务一份独立LLM来源，五份代码共用；C2固定随机来源。C0基线为正确实现的中位时间，不是最佳C0实现。T9 C0包含4份滚动DP和1份bitset。性能仅在各任务内部、同输入配置比较。总图不替代逐输入报告和失败记录。\n',encoding='utf-8')
 print(OUT/'T1_T10_results_overview.png');print(OUT/'T1_T10_results_overview.svg');print('correct',correct.sum(),'C1 reliability',sum(mech[t,'C1'][0] for t in TASKS),'C2 reliability',sum(mech[t,'C2'][0] for t in TASKS))
if __name__=='__main__':main()
