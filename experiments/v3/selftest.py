"""Offline fixtures: no API charges, old formal runs remain untouched."""
import json,tempfile
from pathlib import Path
import run as v

def response(meta,code=None):
    text='```json\n'+json.dumps(meta)+'\n```'
    if code is not None:text+='\n```python\n'+code+'```'
    return {'choices':[{'message':{'content':text}}]}

def main():
    real_run=v.RUN;real_api=v.shared.api_call;real_eval=v.old.evaluate;checks={}
    unmap={'mapping_status':'UNMAPPABLE','source_core_mechanism':'nested LIFO matching','mapping':'','plan':'','reason':'Fixture: no coherent mapping found.'}
    try:
        for invalid in [response(unmap,v.old.TASKS['T2']['probe']),response({'mapping_status':'MAPPED','source_core_mechanism':'x','mapping':'','plan':'','reason':''})]:
            try:v.parse('C2',invalid);raise AssertionError('invalid format accepted')
            except ValueError:pass
        checks['unmappable_with_code_rejected']=True;checks['mapped_without_code_rejected']=True
        with tempfile.TemporaryDirectory() as td:
            v.RUN=Path(td);calls=[]
            def api(path,msgs):calls.append(msgs);return response(unmap)
            def no_eval(*args,**kwargs):raise AssertionError('UNMAPPABLE must not run tests')
            v.shared.api_call=api;v.old.evaluate=no_eval
            f=v.trial('C2',3);assert f['outcome']=='unmappable' and not f['code_generated'] and len(calls)==1
            v.trial('C2',3);assert len(calls)==1
        checks['unmappable_no_tests_no_repair']=True;checks['resume_no_duplicate_api']=True
        v.old.evaluate=real_eval
        with tempfile.TemporaryDirectory() as td:
            v.RUN=Path(td);calls=[]
            meta={'mapping_status':'MAPPED','source_core_mechanism':'forbidden registry exclusion','mapping':'Filter allowed occurrences in order.','plan':'Use registry membership.','reason':''}
            def api(path,msgs):
                calls.append(msgs)
                return response(meta,"def remove_dirty_chars(string,second_string):\n return 'WRONG'\n" if len(calls)==1 else v.old.TASKS['T2']['probe'])
            v.shared.api_call=api;f=v.trial('C1',1)
            assert f['correct'] and f['selected_generation']==1 and len(calls)==2
            assert len(calls[0])==2 and len(calls[1])==4 and 'heldout' not in calls[1][-1]['content'].lower()
        checks['single_development_only_repair']=True;checks['heldout_never_in_repair']=True
        assert v.snapshot_old()==v.read(v.PREP/'old_formal_hashes.json');checks['old_formal_runs_unchanged']=True
        v.save(v.PREP/'selftests.json',{'kind':'offline_synthetic_no_API','checks':checks})
        print(json.dumps(checks))
    finally:v.RUN=real_run;v.shared.api_call=real_api;v.old.evaluate=real_eval

if __name__=='__main__':main()
