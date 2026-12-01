"""Blind provisional scoring, selected-code results, figures and reports."""
import argparse,ast,collections,csv,hashlib,json,math,random,statistics
import run as r
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from analysis_stats import paired_summary

def score(t,b):
    root=r.blockdir(t,b);key=[]
    for a in ['D','A','M']:
        p=root/a
        if not (p/'commit.json').exists():continue
        for i,c in enumerate(r.read(p/'generation/parsed.json')['candidates'],1):key.append(dict(arm=a,candidate=i,source_id=c['id'],code=c['code'],mechanism=c['mechanism']))
    random.Random(188900+int(t[1:])*10+b).shuffle(key)
    for i,c in enumerate(key,1):c['blind_id']=f'B{i:03}'
    r.save(root/'review/private_key.json',key)
    def blind(code):
        tree=ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body.pop(0)
        return ast.unparse(tree)
    packet=[dict(id=c['blind_id'],code=blind(c['code'])) for c in key]
    q=r.parsed(root/'review/strategy',[dict(role='system',content='Independent blinded code classifier. Conditions, sources, correctness and timings hidden. Provisional, not human-reviewed.'),dict(role='user',content='Task contract '+r.w.tasks.TASKS[t]['contract']+'\nCatalog '+json.dumps(r.w.tasks.TASKS[t]['catalog'])+'\nReturn JSON {items:[{id,families:[exact catalog labels or other_pending],features:[strings],evidence:string}]}. Minor variants/early checks are features, not new algorithm families. Quote executed operations <=30 words per code; no invention claim for directory-outside methods. Codes: '+json.dumps(packet))])
    assert {x['id'] for x in q['items']}=={x['id'] for x in packet}
    for x in q['items']:assert x['families'] and all(f in r.w.tasks.TASKS[t]['catalog']+['other_pending'] for f in x['families'])
    # Also audit unassisted code for mechanism overlap as a diagnostic negative control.
    # This is not called analogy reliability for D and is not a primary performance metric.
    mechanism=[dict(id=c['blind_id'],code=c['code'],declared_mechanism=c['mechanism']) for c in key]
    q=r.parsed(root/'review/mechanism_all',[dict(role='system',content='Independent source-visible implementation audit. No correctness outcomes or measured performance. All labels provisional; preserve uncertainty.'),dict(role='user',content='Sources '+json.dumps([x for x in r.read(r.HERE/'sources.json') if x['task']==t])+'\nMappings '+json.dumps(r.read(r.materialdir(t)/'mapping/parsed.json'))+'\nReturn JSON {items:[{id,source_ids:[strings],relations_preserved:true|false|null,actions_preserved:true|false|null,decisions_preserved:true|false|null,primary:true|false|null,evidence:string,execution_example:string,ambiguity:string}]}. primary true iff at least one supplied distinctive mechanism is actually realized in code, not merely mentioned or task input semantics. Partial source transfer can be true when its committed transferable mechanism is realized, but unrelated task constraints are insufficient. Separate relationships from implementation actions; leave unresolved substitutions null. Code may legitimately reject a hint; that is not correctness failure. Evidence <=35 words; example <=25 words; ambiguity <=25 words. Entries '+json.dumps(mechanism))],ceiling=.14)
    assert {x['id'] for x in q['items']}=={x['id'] for x in mechanism}
    for x in q['items']:
        for k in ['relations_preserved','actions_preserved','decisions_preserved','primary']:assert x.get(k) is None or type(x[k]) is bool
    print('SCORED',t,b,flush=True)

def measure(folder,direct=False):
    by={}
    for p in (folder if direct else folder/'measurements').glob('*.json'):
        q=r.read(p);by.setdefault(q['workload']['size'],[]).append(q)
    out=[]
    for size,qs in sorted(by.items()):
        times=[x['timing'].get('median_ns') for x in qs if x['timing']['status']=='pass'];mem=[x['memory'].get('peak_mib') for x in qs if x['memory']['status']=='pass']
        out.append(dict(size=size,time_ns=statistics.median(times) if len(times)==5 else None,peak_mib=statistics.median(mem) if len(mem)==5 else None,timed_inputs=len(times),memory_inputs=len(mem)))
    return out

def summarize(t):
    rows=[];blocks=[]
    for block in [x for x in r.read(r.HERE/'schedule.json') if x['task']==t]:
        root=r.blockdir(t,block['block']);key=r.read(root/'review/private_key.json');strategy={x['id']:x for x in r.read(root/'review/strategy/parsed.json')['items']};mp=root/'review/mechanism_all/parsed.json'
        if not mp.exists():mp=root/'review/mechanism/parsed.json'
        mechanism={x['id']:x for x in r.read(mp)['items']}
        for c in key:
            p=root/c['arm'];e=p/'evaluation'/f"candidate_{c['candidate']}";correct=r.read(e/'correctness.json');commit=r.read(p/'commit.json');mm=mechanism.get(c['blind_id'])
            rows.append(dict(task=t,block=block['block'],profile=block['profile'],arm=c['arm'],candidate=c['candidate'],blind_id=c['blind_id'],selected=c['source_id']==commit['selected_id'],correct=correct['correct'],dev_status=correct['dev']['status'],heldout_status=correct['heldout']['status'],families=strategy[c['blind_id']]['families'],features=strategy[c['blind_id']].get('features',[]),strategy_evidence=strategy[c['blind_id']].get('evidence'),mechanism=mm,reliability_correct_code=(None if c['arm']=='D' else False if not correct['correct'] else mm.get('primary') if mm else None),baseline_mechanism_overlap=(mm.get('primary') if mm and correct['correct'] else False if not correct['correct'] else None) if c['arm']=='D' else None,performance=measure(e),source_file=str(e/'source.py'),solver_cost_usd=commit['solver_cost_usd'],allocated_prep_usd=commit['allocated_prep_usd'],human_reviewed=False))
        for a in ['D','A','M']:
            submitted=[x for x in rows if x['block']==block['block'] and x['arm']==a];selected=next((x for x in submitted if x['selected']),None);blocks.append(dict(task=t,block=block['block'],profile=block['profile'],arm=a,submitted=len(submitted),correct_candidates=sum(x['correct'] for x in submitted),selected_correct=bool(selected and selected['correct']),selected_candidate=selected['candidate'] if selected else None,solver_cost_usd=selected['solver_cost_usd'] if selected else None))
    for x in rows:
        x['verified_dev_case']=r.read(r.w.pdir(t)/'dev.json')[0] if x['dev_status']=='pass' else None
        x['mechanism_example_status']='LLM illustrative example not separately executed; verified_dev_case comes from actual passing isolated dev tests'
        mm=x['mechanism']
        flags=[mm.get(k) for k in ['relations_preserved','actions_preserved','decisions_preserved']] if mm else [None]
        x['mechanism_all_dimensions']=False if any(v is False for v in flags) else None if any(v is None for v in flags) else True
        ds=[f for y in rows if y['block']==x['block'] and y['arm']=='D' for f in y['families']]
        x['novelty']=None if 'other_pending' in x['families'] else 1 if all(f in ds for f in x['families']) else 2
        for perf in x['performance']:
            dd=[p['time_ns'] for y in rows if y['arm']=='D' and y['selected'] and y['correct'] and y['profile']==x['profile'] for p in y['performance'] if p['size']==perf['size'] and p['time_ns'] is not None]
            base=statistics.median(dd) if dd else None;perf['D_selected_profile_baseline_ns']=base;perf['speedup_vs_D']=base/perf['time_ns'] if base and perf['time_ns'] else None
    reference={}
    for b in range(1,6):
        for family in r.w.CODE[t]:
            for p in measure(r.blockdir(t,b)/'reference_measurements'/family,direct=True):
                if p['time_ns']:reference.setdefault((b,p['size']),[]).append(p['time_ns'])
    for x in rows:
        for p in x['performance']:
            refs=reference.get((x['block'],p['size']),[]);best=min(refs) if len(refs)==3 else None;p['reference_best_ns']=best;p['ratio_to_reference_best']=p['time_ns']/best if best and p['time_ns'] else None
        ratios=[p['ratio_to_reference_best'] for p in x['performance']];x['near_reference']=all(v is not None and v<=1.10 for v in ratios) if x['correct'] and len(ratios)==2 else False if not x['correct'] else None
    effects=[]
    for a,baseline in [('A','D'),('M','D'),('A','M')]:
        selected={(x['block'],x['arm']):x for x in rows if x['selected']};ratios=[];pairs=[]
        for b in range(1,6):
            d=selected.get((b,baseline));h=selected.get((b,a))
            if not d or not h or not d['correct'] or not h['correct']:continue
            dt={x['size']:x['time_ns'] for x in d['performance']};ht={x['size']:x['time_ns'] for x in h['performance']}
            if len(dt)==len(ht)==2 and dt.keys()==ht.keys() and all(dt[z] and ht[z] for z in dt):ratios.append(statistics.mean(math.log(dt[z]/ht[z]) for z in dt));pairs.append(b)
        effects.append(dict(contrast=a+' vs '+baseline,valid_pairs=pairs,missing_pairs=[b for b in range(1,6) if b not in pairs],geometric_speedup=math.exp(statistics.mean(ratios)) if ratios else None,paired_log_speedup=paired_summary(ratios,[0]*len(ratios)) if ratios else None))
        if effects[-1]['paired_log_speedup']:effects[-1]['paired_log_speedup']['interval']='percentile bootstrap; exploratory at n='+str(len(ratios))
    counts={a:dict(contexts=5,committed=sum((r.blockdir(t,b)/a/'commit.json').exists() for b in range(1,6)),selected_correct=sum(x['arm']==a and x['selected_correct'] for x in blocks),submitted=sum(x['arm']==a for x in rows),correct_candidates=sum(x['arm']==a and x['correct'] for x in rows),solver_cost_usd=sum(x['solver_cost_usd'] or 0 for x in blocks if x['arm']==a)) for a in ['D','A','M']}
    for a,c in counts.items():
        c['selected_mechanism']=None if a=='D' else {str(z):sum(x['arm']==a and x['selected'] and x['reliability_correct_code'] is z for x in rows) for z in [True,False,None]}
        c['secondary_selected_near_reference']=sum(x['arm']==a and x['selected'] and x['near_reference'] is True for x in rows)
    dest=r.HERE/'runs'/t;r.save(dest/'candidate_results.json',rows);r.save(dest/'block_results.json',blocks);r.save(dest/'summary.json',dict(task=t,counts=counts,effects=effects,human_reviewed=False))
    def csvout(path,items):
        previous={}
        if path.exists():
            with path.open(encoding='utf-8-sig',newline='') as f:previous={(x['block'],x['blind_id']):x for x in csv.DictReader(f)}
        flat=[]
        for x in items:
            v={k:json.dumps(y,ensure_ascii=False) if isinstance(y,(dict,list)) else y for k,y in x.items()};prior=previous.get((str(x['block']),x['blind_id']),{})
            for k in ['human_family','human_novelty','human_relations','human_actions','human_primary','reviewer','human_comment']:v[k]=prior.get(k,'')
            flat.append(v)
        with path.open('w',encoding='utf-8-sig',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(flat[0]));wr.writeheader();wr.writerows(flat)
    csvout(dest/'candidate_results.csv',rows);return rows,blocks,counts,effects

def report(t):
    rr,bb,counts,effects=summarize(t);root=r.HERE/'runs'/t;out=root/'figures';out.mkdir(exist_ok=True);colors={'D':'#0072B2','A':'#D55E00','M':'#009E73'};profiles=list(r.w.PROFILES[t]);sizes=[30,300] if t=='T9' else [100,3000]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'path'})
    plotdata=[]
    for metric,label,field,scale in [('runtime','Selected runtime (ms)','time_ns',1e-6),('memory','Selected peak working set (MiB)','peak_mib',1),('speedup','Speedup vs correct selected D / same profile','speedup_vs_D',1)]:
        fig,axes=plt.subplots(len(profiles),2,figsize=(10,3*len(profiles)),squeeze=False,layout='constrained')
        for j,p in enumerate(profiles):
            for k,size in enumerate(sizes):
                ax=axes[j,k];sample_counts=[]
                for i,a in enumerate(['D','A','M']):
                    vv=[v[field]*scale for x in rr if x['arm']==a and x['selected'] and x['correct'] and x['profile']==p for v in x['performance'] if v['size']==size and v.get(field) is not None]
                    if vv:ax.scatter([i+(z-(len(vv)-1)/2)*.08 for z in range(len(vv))],vv,color=colors[a]);ax.plot([i-.14,i+.14],[statistics.median(vv)]*2,color=colors[a],lw=3)
                    sample_counts.append(len(vv));plotdata.append(dict(metric=metric,profile=p,size=size,arm=a,values=vv))
                ax.set_xticks([0,1,2],[name+'\n(runs='+str(n)+')' for name,n in zip(['D direct','A analogy','M direct hint'],sample_counts)]);ax.set_title(p+' / n='+str(size));ax.set_ylabel(label)
                if metric=='runtime':ax.set_yscale('log')
                if metric=='speedup':ax.axhline(1,ls='--',color='gray')
        fig.suptitle(t+' v8 / '+label);fig.supxlabel('Model commits selection before tests/timing. Points are independent solver runs, not timing repetitions.',fontsize=8)
        for ext in ['png','svg']:fig.savefig(out/(metric+'.'+ext),dpi=220)
        plt.close(fig)
    r.save(out/'plot_data.json',dict(candidate_results_sha256=r.digest(root/'candidate_results.json'),rows=plotdata))
    lines=[f'# {t} v8：有独立来源的强类比规划预实验','','## 任务','',r.w.tasks.TASKS[t]['title']+'，MBPP/'+str(r.w.tasks.TASKS[t]['mbpp_id'])+'，接口 `'+r.w.tasks.TASKS[t]['interface']+'`。','',r.w.tasks.TASKS[t]['contract'],'','## 方法与材料','', 'D直接多策略规划；A有出处来源+显式映射；M等价直接机制。每条件5个独立上下文、同block相同公开输入族和私有测试负载。先规划，再最多3份完整代码并提交最终选择；允许保留、优化既有策略，无强制新族、无修复或测试反馈。新运行不是复用v7响应；旧结果完整留档。模型gpt-6.1-sol，temperature1、reasoning low、输出上限4096。来源是研究助手依原始文献整理，独立LLM做来源审核、映射、配对审核，不是完全自动检索器，也未经人工最终复核。','', '每组每block API成本上限$0.12，含A/M均摊材料准备API成本。D材料成本0。实际费用不同，下表单列，不把相同上限说成花费完全相等；来源人工整理和网页检索时间未货币化。评分是研究评估成本，另计全项目账本。','']
    for c in r.read(r.materialdir(t)/'mapping/parsed.json')['cards']:
        source=next(x for x in r.read(r.HERE/'sources.json') if x['id']==c['source_id']);lines += ['### '+c['source_id'],'',source['independent_problem'],'','出处：['+source['document']+']('+source['provenance']+')','', '映射与目标新增推导：'+c['target_derivation'],'','代码可检查机制：'+c['checkable_code_mechanism'],'','边界：'+' '.join(c['limits']),'']
    lines += ['## 正确性与费用','','|组|所选正确/5|候选正确/提交|求解器API费用（含均摊准备）|','|---|---:|---:|---:|']
    for a,c in counts.items():lines.append(f"|{a}|{c['selected_correct']}/5|{c['correct_candidates']}/{c['submitted']}|${c['solver_cost_usd']:.4f}|")
    lines += ['','错误/超时不进入性能图，也不填0；完整5个上下文分母不变。所选代码在看到测试/计时前冻结，不能以候选池最快者替换它。','','## 性能图表','']
    lines+=['所选代码双规模均在同期最快手写参照1.10倍内的覆盖（次要诊断，D/A/M）：'+str({a:counts[a]['secondary_selected_near_reference'] for a in ['D','A','M']})+'，分母各5。该指标依赖预选的3份手写实现，不代表理论最优。','']
    for metric in ['runtime','speedup','memory']:lines += ['!['+metric+']('+str((out/(metric+'.png')).as_posix())+')','']
    lines += ['各输入预热1次、计时5次取中位，再取同规模5输入中位；D基线为同输入族正确所选实现的中位数，不跨族汇总绝对时间。Windows峰值working set包含解释器、输入、预期和结果，不是纯辅助空间。有效配对对比按同block两个规模几何汇总，缺失对明确列出。','','## 策略与机制','', '|组|实际候选策略族（多标签）|正确且实现来源机制 true/false/pending|','|---|---|---|']
    for a in ['D','A','M']:
        xx=[x for x in rr if x['arm']==a];fam=dict(collections.Counter(f for x in xx for f in x['families']));faith='N/A' if a=='D' else '/'.join(str(sum(x['reliability_correct_code'] is z for x in xx)) for z in [True,False,None]);lines.append('|'+a+'|'+str(fam)+'|'+faith+'|')
    lines+=['','最终所选代码的机制复合指标（true/false/pending，分母各5）：'+str({a:counts[a]['selected_mechanism'] for a in ['A','M']})+'。候选池评分与最终选择评分分开，不能把多份候选当独立试次。','']
    lines+=['直接组所选代码与同一来源机制的重合（true/false/pending，诊断负对照，不叫类比reliability）：'+str({str(z):sum(x['arm']=='D' and x['selected'] and x['baseline_mechanism_overlap'] is z for x in rr) for z in [True,False,None]})+'。若D也有同一机制，A中出现该机制不能证明类比导致了它。该诊断在观察到部分生成策略重合后加入，属于探索性解释。','']
    lines+=['上述primary允许保留一个明确可迁移的来源机制部件，并不等于完整照搬映射后的全部目标算法。所选代码关系/动作/决策三项同时确认（true/false/pending）另列：'+str({a:{str(z):sum(x['arm']==a and x['selected'] and x['mechanism_all_dimensions'] is z for x in rr) for z in [True,False,None]} for a in ['D','A','M']})+'；原始证据与歧义保留供人工复核。','']
    lines += ['','机制分母为实际候选；false包括正确性未过，原始mechanism.primary与correct可分别筛选。M是直接机制提示的遵循情况。目录外策略维持pending，不宣称发明算法；关系/动作替换歧义由人工复核。','','## 配对结果与分析','','```json',json.dumps(effects,ensure_ascii=False,indent=2),'```','']
    extra=r.HERE/f'interpretation_{t}.json'
    if extra.exists():lines += list(r.read(extra).values())
    else:lines += ['这轮已允许模型保留高效方法，性能变化可能来自选型、常数或输入族早退，必须按代码分别解释。A对D同时改变了获得机制材料与来源表述；A对M才能讨论叙事/结构映射的额外作用。真实独立来源不保证新算法或更快，来源只支撑明确可迁移部分。']
    lines += ['','仅每任务5个block，输入族内仅1–3个点，区间和p值只能探索性描述；每任务共用同一2张来源卡，5次目标生成不等于5份独立材料。来源先由研究助手检索整理，不证明LLM自主发现强来源的能力。对T10修订前材料的拒绝和人工表述补齐保留版本，准备费用计入。模型生成/审核同源、沿用已观察过的任务和负载、预算实际使用差异、强基线天花板，均限制因果结论。不能把来源被暂定审核通过当作人工确认或性能保证。模型ID不是固定权重快照；可重放原始请求响应和评估，不保证重新调用逐字相同。','','[逐候选CSV与人工复核]('+str((root/'candidate_results.csv').as_posix())+') · [原始JSON]('+str((root/'candidate_results.json').as_posix())+') · [材料审核]('+str((r.materialdir(t)/'pair_audit/parsed.json').as_posix())+') · [冻结协议]('+str((r.HERE/'PROTOCOL.md').as_posix())+')']
    dest=root/(t+'_V8_REPORT.md');dest.write_text('\n'.join(lines)+'\n',encoding='utf-8');r.save(root/'completion.json',dict(status='complete_pending_human',human_reviewed=False,report=str(dest)));print(dest,flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['score','report']);p.add_argument('--task',required=True);a=p.parse_args();r.verify()
    if a.phase=='score':
        with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda b:score(a.task,b),range(1,6)))
    else:report(a.task)
if __name__=='__main__':main()
