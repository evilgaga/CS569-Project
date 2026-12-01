"""Negative-path and paired-pipeline smoke checks. No actual model requests."""
import copy,hashlib,json,math
import workflow as w
import materials
from analysis_stats import paired_summary,holm,combined_log_loss

def rejected(fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,TypeError,SyntaxError):return True
    raise AssertionError('invalid input accepted')

def main():
    w.verify();before=w.digest(w.ROOT/'budget_ledger.jsonl');results=[]
    for t in w.CONFIG['tasks']:
        bundle=materials.bundle(t);w.check_material(bundle)
        bad=copy.deepcopy(bundle);bad['candidates'][0]['direct_clause_ids']=[];rejected(lambda:w.check_material(bad))
        bad=copy.deepcopy(bundle);bad['candidates'][0]['direct']='Too short';rejected(lambda:w.check_material(bad))
        initial=dict(kind='mock_not_empirical',candidates=[dict(id=f'P{i+1}',strategy=family,mechanism='Handwritten fixture, not a model proposal.',code=code) for i,(family,code) in enumerate(w.CODE[t].items())],exhaustion_reason='')
        w.check_candidates(initial,t)
        zero=dict(candidates=[],exhaustion_reason='No coherent alternative found.');w.check_candidates(zero,t)
        rejected(lambda:w.check_candidates(dict(candidates=[],exhaustion_reason=''),t))
        order=[2,0,1];a=w.presented(bundle,'A1',order);d=w.presented(bundle,'A2',order)
        assert [x['id'] for x in a]==[x['id'] for x in d] and [x['shared_core'] for x in a]==[x['shared_core'] for x in d]
        root=w.HERE/'mock'/t
        for stage in ['initial','A0','A1','A2']:
            out=root/stage/'response.json'
            if out.exists():assert w.read(out)==initial
            else:w.save(out,initial)
            prompt=w.messages(t,next(iter(w.PROFILES[t])),stage,initial,a if stage=='A1' else d if stage=='A2' else None);w.save(root/stage/'request_messages.json',prompt)
        for family,code in w.CODE[t].items():
            checks=w.child(t,code,'test',cases=w.read(w.pdir(t)/'dev.json'),original_tests=w.read(w.pdir(t)/'original.json')['test_list']);assert checks['status']=='pass'
        dev={json.dumps(x['args'],sort_keys=True) for x in w.read(w.pdir(t)/'dev.json')};held={json.dumps(x['args'],sort_keys=True) for x in w.read(w.pdir(t)/'heldout.json')};assert not dev&held
        badcode=f"def {w.tasks.TASKS[t]['interface']}:\n return -12345\n";assert w.child(t,badcode,'test',cases=w.read(w.pdir(t)/'dev.json'),original_tests=[])['status']=='fail'
        if t=='T10':
            mutation='def longest_increasing_subsequence(arr):\n arr.append(99)\n return 1\n';assert w.child(t,mutation,'test',cases=[dict(args=[[1]],expected=1)],original_tests=[])['status']=='fail'
        reflected=f"def {w.tasks.TASKS[t]['interface']}:\n return (1).__class__\n";assert w.child(t,reflected,'test',cases=w.read(w.pdir(t)/'dev.json'),original_tests=[])['status']!='pass'
        choice=dict(selected_id='C1',comparisons=[dict(id=x,fit='Exact contract fit.',cost_prediction='Prediction only.',tradeoff='Workload dependent.') for x in ['C1','C2','C3']],reason='Synthetic fixture selection, not measured.')
        w.validate_selection(choice,['C1','C2','C3']);bad=copy.deepcopy(choice);bad['selected_id']='C9';rejected(lambda:w.validate_selection(bad,['C1','C2','C3']))
        w.save(root/'B0/response.json',dict(kind='mock_not_empirical',**choice));w.save(root/'B1/response.json',dict(kind='mock_not_empirical',**choice))
        results.append(dict(task=t,source_pairing='pass',mock_branches=3,reference_strategies=len(w.CODE[t]),dev_heldout_disjoint=True,negative_paths='pass'))
    assert paired_summary([1]*10,[0]*10,repeats=100,binary=True)['exact_p']==2/1024
    assert paired_summary([1]*10,[1]*10,repeats=100,binary=True)['exact_p']==1
    assert holm([.01,.04,.03])==[.03,.06,.06]
    assert math.isclose(combined_log_loss([1,4]),2)
    assert w.digest(w.ROOT/'budget_ledger.jsonl')==before
    w.verify();w.save(w.HERE/'offline_validation.json',dict(status='pass',kind='mock_and_handwritten_not_empirical',no_network=True,no_credential_read=True,budget_ledger_unchanged=True,statistics_checks='pass',rows=results));print('offline paired workflow and negative-path validation pass; no v7 model results')
if __name__=='__main__':main()
