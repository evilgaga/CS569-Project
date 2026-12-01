"""Reduced mock-only integration: failures, mixed benchmarks, and resume."""
import hashlib
import workflow as w
import evaluate
from analysis_stats import paired_summary

def main():
    w.verify();before=w.digest(w.ROOT/'budget_ledger.jsonl');original_dir=w.rdir;original_read=w.read
    root=w.HERE/'mock/failure_paths/initial';w.rdir=lambda t,b:root
    w.save(root/'initial/failure.json',dict(status='invalid_response',kind='mock'))
    w.branches('T9',1,None)
    assert all(w.read(root/s/'failure.json')['included_in_denominator'] for s in ['A0','A1','A2'])
    root=w.HERE/'mock/failure_paths/source';w.rdir=lambda t,b:root
    w.save(root/'initial/parsed.json',dict(candidates=[],exhaustion_reason='mock fixture'))
    w.save(root/'initial/commit.json',dict(parsed_sha256=w.digest(root/'initial/parsed.json')))
    w.save(root/'source/failure.json',dict(status='invalid_source',kind='mock'))
    w.branches('T9',1,None)
    assert (root/'A0/request_messages.json').exists() and all(w.read(root/s/'failure.json')['included_in_denominator'] for s in ['A1','A2'])
    root=w.HERE/'mock/evaluation_smoke/T10';w.rdir=lambda t,b:root
    for stage in ['initial','A0','A1','A2']:
        code=w.CODE['T10']['tails'] if stage!='A2' else 'def longest_increasing_subsequence(arr):\n return -1\n'
        q=dict(kind='mock_not_empirical',candidates=[dict(id='P1',strategy='fixture',mechanism='fixture only',code=code)],exhaustion_reason='Reduced offline fixture')
        w.save(root/stage/'parsed.json',q);w.save(root/stage/'commit.json',dict(kind='mock_not_empirical',parsed_sha256=w.digest(root/stage/'parsed.json')))
    target=w.pdir('T10')/'workloads_private.json'
    def reduced_read(path):
        q=original_read(path)
        if w.Path(path)==target:return [x for x in q if x['replicate']==1]
        return q
    w.read=reduced_read
    evaluate.evaluate('T10',1)
    assert w.read(root/'A2/evaluation/candidate_1/correctness.json')['correct'] is False
    assert not list((root/'A2').glob('evaluation/*/measurements/*.json'))
    files=list(root.glob('*/evaluation/*/measurements/*.json'))+list(root.glob('reference_measurements/*/*.json'));assert len(files)==12
    assert all(w.read(p)['timing']['status']==w.read(p)['memory']['status']=='pass' for p in files)
    hashes={str(p):w.digest(p) for p in files};evaluate.evaluate('T10',1);assert hashes=={str(p):w.digest(p) for p in files}
    w.rdir=original_dir;w.read=original_read
    assert paired_summary([1,1],[0,0],repeats=100)['exact_p']==.5
    assert paired_summary([1,1],[1,1],repeats=100)['exact_p']==1
    assert w.digest(w.ROOT/'budget_ledger.jsonl')==before;w.verify()
    w.save(w.HERE/'additional_validation.json',dict(status='pass',kind='mock_only_not_empirical',initial_failure_propagation=True,source_failure_keeps_A0=True,mixed_reference_candidate_jobs=12,incorrect_candidate_not_benchmarked=True,measurement_resume_hashes_unchanged=True,nonbinary_signflip=True,ledger_unchanged=True))
    print('mock integration pass; failures retained, incorrect code excluded from timing, mixed references and resume verified')

if __name__=='__main__':main()
