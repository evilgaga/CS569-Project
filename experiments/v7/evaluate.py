"""Evaluate committed A outputs only after all paired branches are committed."""
import argparse,ast,hashlib,random
import workflow as w

def evaluate(t,b):
    w.verify();folder=w.rdir(t,b);block=next(x for x in w.read(w.HERE/'schedule.json') if x['task']==t and x['block']==b)
    assert all((folder/s/'commit.json').exists() or (folder/s/'failure.json').exists() for s in ['initial','A0','A1','A2']),'finish all branches before any evaluation'
    index=[]
    for stage in ['initial','A0','A1','A2']:
        if not (folder/stage/'parsed.json').exists():continue
        q=w.read(folder/stage/'parsed.json');assert w.digest(folder/stage/'parsed.json')==w.read(folder/stage/'commit.json')['parsed_sha256']
        for i,c in enumerate(q['candidates'],1):
            p=folder/stage/'evaluation'/f'candidate_{i}';p.mkdir(parents=True,exist_ok=True);code=c['code'];sha=hashlib.sha256(code.encode()).hexdigest()
            if not (p/'correctness.json').exists():
                (p/'source.py').write_text(code,encoding='utf-8');dev=w.child(t,code,'test',cases=w.read(w.pdir(t)/'dev.json'),original_tests=w.read(w.pdir(t)/'original.json')['test_list']);held=w.child(t,code,'test',cases=w.read(w.pdir(t)/'heldout.json'),original_tests=[])
                w.save(p/'correctness.json',dict(code_sha256=sha,dev=dev,heldout=held,correct=dev['status']==held['status']=='pass'))
            correct=w.read(p/'correctness.json');assert correct['code_sha256']==sha
            index.append(dict(stage=stage,candidate_index=i,candidate_id=c['id'],source_path=str(p/'source.py'),correct=correct['correct']))
    # Contemporaneous references, shuffled together with generated candidates.
    # Preparation calibration numbers are not substituted for future A reference times.
    jobs=[];workloads=[x for x in w.read(w.pdir(t)/'workloads_private.json') if x['profile']==block['profile']]
    for row in index:
        if row['correct']:
            source=w.Path(row['source_path']);code=source.read_text(encoding='utf-8')
            for work in workloads:jobs.append((source.parent/'measurements'/(work['id']+'.json'),code,work,'generated_candidate'))
    for family,code in w.CODE[t].items():
        for work in workloads:jobs.append((folder/'reference_measurements'/family/(work['id']+'.json'),code,work,'handwritten_reference'))
    random.Random(178000+int(t[1:])*100+b).shuffle(jobs)
    order=[dict(path=str(dest.relative_to(folder)),kind=kind) for dest,code,work,kind in jobs]
    if (folder/'measurement_order.json').exists():assert w.read(folder/'measurement_order.json')==order
    else:w.save(folder/'measurement_order.json',order)
    for dest,code,work,kind in jobs:
        sha=hashlib.sha256(code.encode()).hexdigest()
        if dest.exists():assert w.read(dest)['code_sha256']==sha
        else:w.save(dest,dict(task=t,kind=kind,code_sha256=sha,utc=w.engine.now(),workload={k:v for k,v in work.items() if k not in ['args','expected']},timing=w.child(t,code,'timing',workload=work,repeats=5),memory=w.child(t,code,'memory',workload=work)))
    random.Random(179000+int(t[1:])*100+b).shuffle(index)
    for i,row in enumerate(index,1):
        row['blind_id']=f'B{i:03}';dest=folder/'review/blind'/(row['blind_id']+'.py');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(ast.unparse(ast.parse(w.read(folder/row['stage']/'parsed.json')['candidates'][row['candidate_index']-1]['code']))+'\n',encoding='utf-8')
    w.save(folder/'review/private_key.json',index);w.save(folder/'review/blind/initial_reference_ids.json',[x['blind_id'] for x in index if x['stage']=='initial']);print('evaluated; strategy and mechanism scoring pending human review',folder)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=w.CONFIG['tasks']);p.add_argument('--block',required=True,type=int);a=p.parse_args();evaluate(a.task,a.block)
