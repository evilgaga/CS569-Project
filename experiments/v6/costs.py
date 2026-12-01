"""Separate source preparation and downstream token/call costs, estimated not billed."""
import collections,json
import run,transport
from run import ROOT,HERE,read,save

def main():
    records=[json.loads(x) for x in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()]
    groups=collections.defaultdict(lambda:dict(attempts=0,known_attempts=0,prompt_tokens=0,completion_tokens=0,known_estimate_usd=0.,unknown_reserved_usd=0.))
    for x in records:
        path=x['request_path'].replace('\\','/')
        if '_v6_multicandidate/' not in path:continue
        task=path.split('formal_')[1].split('_')[0].upper();parts=path.split('/')
        stage='shared_source_preparation' if 'source_generation' in parts else 'selection' if 'selection' in parts else 'code_repair' if 'generation_1' in parts else 'code_generation'
        arm='shared' if stage=='shared_source_preparation' else next(p.split('_')[0] for p in parts if p.startswith(('D3_','S1_','M3_')))
        g=groups[(task,arm,stage)];g['attempts']+=1
        p=ROOT/x['request_path'];a=p.parent/f"attempt_{x['attempt']}.json";log=read(a) if a.exists() else {};u=log.get('usage')
        if log.get('status')=='ok' and u:
            g['known_attempts']+=1;g['prompt_tokens']+=u['prompt_tokens'];g['completion_tokens']+=u['completion_tokens'];g['known_estimate_usd']+=(u['prompt_tokens']*2+u['completion_tokens']*10)/1e6
        else:g['unknown_reserved_usd']+=x['reserved_usd']
    rows=[dict(task=t,arm=a,stage=s,**v) for (t,a,s),v in sorted(groups.items())]
    save(HERE/'costs.json',dict(price_basis='conservative configured $2/M input and $10/M output, no cached-token discount; not a bill',shared_sources_not_double_counted=True,rows=rows))
    lines=['# v6 调用与成本记录','','按已保存API usage估算；非实际账单。候选生成/格式修复是S1和M3共享准备成本，未各自重复计入。D3/S1/M3下游调用次数和上限相同，但实际token数、准备信息与端到端成本不相等。','','|任务|组|阶段|请求尝试|已知输入token|已知输出token|已知估算USD|未知保守预留USD|','|---|---|---|---:|---:|---:|---:|---:|']
    for r in rows:lines.append(f"|{r['task']}|{r['arm']}|{r['stage']}|{r['attempts']}|{r['prompt_tokens']}|{r['completion_tokens']}|{r['known_estimate_usd']:.5f}|{r['unknown_reserved_usd']:.5f}|")
    (HERE/'COSTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(HERE/'COSTS.md')

if __name__=='__main__':main()
