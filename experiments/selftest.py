"""No API calls: validate repair, context isolation, heldout secrecy and resume."""
import json,tempfile
from pathlib import Path
import engine as e

original=e.api_call
checks={}
def response(code):return {'choices':[{'message':{'content':'```python\n'+code+'\n```'},'finish_reason':'stop'}],'usage':None}
try:
    with tempfile.TemporaryDirectory() as td:
        requests=[]
        def fake(folder,msgs,mock=False):
            requests.append(msgs)
            return response('def small_nnum(list1,n):\n return []' if len(requests)==1 else 'def small_nnum(list1,n):\n return sorted(list1)[:n]')
        e.api_call=fake
        result=e.run_trial(Path(td),'C2',1,True)
        assert result['correct'] and result['selected_generation']==1 and len(requests)==2
        assert len(requests[0])==2 and len(requests[1])==4
        feedback=requests[1][-1]['content']
        assert 'heldout' not in feedback.lower() and 'Development-test feedback only' in feedback
        checks['one_dev_repair_with_fresh_initial_context']=True
        e.run_trial(Path(td),'C2',1,True)
        assert len(requests)==2;checks['resume_no_duplicate_generation']=True
    with tempfile.TemporaryDirectory() as td:
        requests=[]
        def fail(folder,msgs,mock=False):requests.append(msgs);return response('def small_nnum(list1,n):\n return []')
        e.api_call=fail
        result=e.run_trial(Path(td),'C0',1,True)
        assert not result['correct'] and len(requests)==2;checks['repair_limit_enforced']=True
    with tempfile.TemporaryDirectory() as td:
        requests=[]
        def heldfail(folder,msgs,mock=False):
            requests.append(msgs);return response('def small_nnum(list1,n):\n return [] if len(list1)>1000 else sorted(list1)[:n]')
        e.api_call=heldfail
        result=e.run_trial(Path(td),'C1',1,True)
        assert result['final_dev']['status']=='pass' and not result['correct'] and len(requests)==1
        checks['heldout_failure_never_triggers_repair']=True
    e.save(e.ROOT/'validation/selftest.json',{'kind':'mock_no_api','checks':checks,'utc':e.now()})
    print(json.dumps(checks))
finally:e.api_call=original
