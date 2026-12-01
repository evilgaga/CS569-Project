"""Offline raw-data reaggregation or fresh subprocess replay to a separate folder."""
import argparse,json,statistics,sys,platform
from pathlib import Path
import run as r
def portable():
    original_items=r.items
    def verify():
        for name,h in r.read(r.HERE/'manifest.json')['hashes'].items():assert r.digest(r.EXP/name.replace('\\','/'))==h,'Frozen drift '+name
    def items(stage):
        if stage!='extension':yield from original_items(stage);return
        for row in r.read(r.HERE/'existing_candidates.json'):yield dict(row,code=(r.HERE/row['path'].replace('\\','/')).read_text(encoding='utf-8'))
    r.verify=verify;r.items=items
def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['extension','new'],default='new');p.add_argument('--benchmark',action='store_true');p.add_argument('--include-references',action='store_true');p.add_argument('--limit',type=int);p.add_argument('--out',type=Path);args=p.parse_args();r.verify();out=(args.out or r.ROOT/'reproduction_runs/v9'/args.stage).resolve()
    assert not out.is_relative_to(r.EXP.resolve()),'Keep fresh output outside frozen experiments'
    out.mkdir(parents=True,exist_ok=True);rows=[];work=r.read(r.HERE/'workloads_private.json');items=list(r.items(args.stage))
    if args.limit:items=items[:args.limit]
    if args.include_references:
        items.extend(dict(id='ref_'+family,code=code) for family,code in r.w.CODE['T9'].items())
    fresh_checks={}
    if args.benchmark:
        base=r.EXP/'v7/prepared/T9';eligible={}
        for c in items:
            dev=r.w.child('T9',c['code'],'test',cases=r.read(base/'dev.json'),original_tests=r.read(base/'original.json')['test_list']);held=r.w.child('T9',c['code'],'test',cases=r.read(base/'heldout.json')+work,original_tests=[]);fresh_checks[c['id']]=dict(dev=dev,heldout=held,status='pass' if dev['status']==held['status']=='pass' else 'fail')
            if fresh_checks[c['id']]['status']=='pass':eligible[c['id']]=c
        by_work={x['id']:x for x in work};order=[x for x in r.read(r.HERE/'evaluation'/args.stage/'measurement_order.json') if x['candidate'] in eligible];r.save(out/'measurement_order.json',order)
        for job in order:
            c=eligible[job['candidate']];w=by_work[job['workload']];dest=out/c['id']/(w['id']+'.json');sha=r.hashlib.sha256(c['code'].encode()).hexdigest()
            if not dest.exists():
                timing=r.w.child('T9',c['code'],'timing',workload=w,repeats=5);memory=r.w.child('T9',c['code'],'memory',workload=w)
                if platform.system()!='Windows':memory.update(status='unsupported_peak_method',peak_mib=None,method='Current RSS snapshot is not comparable to original Windows peak working set')
                r.save(dest,dict(code_sha256=sha,timing=timing,memory=memory))
            assert r.read(dest)['code_sha256']==sha,'fresh cache source mismatch'
    for c in items:
        original=r.HERE/'evaluation'/args.stage/c['id'];row=dict(id=c['id'],correct=r.read(original/'correctness.json')['correct'],cell_times_ns={})
        if args.benchmark:
            check=fresh_checks[c['id']];row['fresh_correctness']=check
            if check['status']!='pass':rows.append(row);continue
        for prof in r.PROFILES:
            for n in [100,1000]:
                vals=[]
                for w in [x for x in work if x['profile']==prof and x['size']==n]:
                    dest=out/c['id']/(w['id']+'.json')
                    if args.benchmark:
                        q=r.read(dest)
                    else:q=r.read(original/'measurements'/(w['id']+'.json')) if row['correct'] else None
                    if q and q['timing']['status']=='pass':vals.append(q['timing']['median_ns'])
                if len(vals)==3:row['cell_times_ns'][f'{prof}_{n}']=statistics.median(vals)
        rows.append(row);print(c['id'],len(row['cell_times_ns']),'cells',flush=True)
    r.save(out/'summary.json',dict(mode='fresh_local_benchmark' if args.benchmark else 'offline_raw_reaggregation',api_calls=0,rows=rows,full_run=not args.limit));print('Saved',out)
if __name__=='__main__':portable();main()
