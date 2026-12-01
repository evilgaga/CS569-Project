"""Local fixture checks; no model calls or formal outputs manufactured."""
import ast,json
import run as r
from pathlib import Path

if __name__=='__main__':
    r.verify();assert len(r.read(r.HERE/'sources.json'))==4
    for t in ['T9','T10']:
        schedule=[x for x in r.read(r.HERE/'schedule.json') if x['task']==t];assert len(schedule)==5 and all(sorted(x['order'])==['A','D','M'] for x in schedule)
        source_code=next(iter(r.w.CODE[t].values()));code=ast.parse(source_code);assert code
        dev=r.w.child(t,source_code,'test',cases=r.read(r.w.pdir(t)/'dev.json'),original_tests=r.read(r.w.pdir(t)/'original.json')['test_list']);assert dev['status']=='pass'
        work=r.read(r.w.pdir(t)/'workloads_private.json')[0]
        timing=r.w.child(t,source_code,'timing',workload=work,repeats=5);assert timing['status']=='pass' and len(timing['samples'])==5
        mem=r.w.child(t,source_code,'memory',workload=work);assert mem['status']=='pass' and mem['peak_mib']>0
    r.save(r.HERE/'selftest.json',dict(status='passed',kind='local_handwritten_fixture_not_model_experiment',model_calls=0,checks=['fixed schedules','isolated task interfaces/dev tests','timing 5 samples','peak memory']))
    print('LOCAL FIXTURES PASSED')
