"""Offline integration checks for fresh contexts, repair cap and held-out secrecy."""
import tempfile
from pathlib import Path
import runner as r

calls=[];real=r.shared.api_call;task='T2'
def response(code):return {'choices':[{'message':{'content':'```python\n'+code+'```'}}]}
try:
    with tempfile.TemporaryDirectory() as td:
        def fake(folder,msgs):
            calls.append(msgs)
            return response("def remove_dirty_chars(string,second_string):\n return 'WRONG'\n" if len(calls)==1 else r.TASKS[task]['probe'])
        r.shared.api_call=fake
        f=r.run_trial(task,Path(td),'C2',1)
        assert f['correct'] and f['selected_generation']==1 and len(calls)==2
        assert len(calls[0])==2 and len(calls[1])==4 and 'heldout' not in calls[1][-1]['content'].lower()
        r.run_trial(task,Path(td),'C2',1);assert len(calls)==2
    with tempfile.TemporaryDirectory() as td:
        calls=[]
        def fake_heldout(folder,msgs):
            calls.append(msgs)
            return response("def remove_dirty_chars(string,second_string):\n if len(string)>100:return ''\n return ''.join(c for c in string if c not in set(second_string))\n")
        r.shared.api_call=fake_heldout
        f=r.run_trial(task,Path(td),'C0',1)
        assert f['final_dev']['status']=='pass' and not f['correct'] and len(calls)==1
    r.save(r.ROOT/'validation/v2_selftest.json',{'kind':'synthetic_fixture_no_API','fresh_context':True,'single_dev_repair':True,'resume_no_duplicate_generation':True,'heldout_failure_not_repaired':True,'heldout_not_sent_to_model':True})
    print('v2 integration checks passed; no real API calls or budget entries')
finally:r.shared.api_call=real
