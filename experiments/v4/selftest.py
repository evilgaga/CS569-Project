"""No API calls: source format, task parsers, independence and no-code handling."""
import json
import run as experiment

def response(text):return {'choices':[{'message':{'content':text}}]}
checks={}
for task in experiment.TASKS:
    p=experiment.old_prep(task)
    for i in range(1,6):assert experiment.messages(task,'C0',i)==experiment.read(p/f'prompts/C0_{i}.json')
    unmap={'mapping_status':'UNMAPPABLE','source_core_mechanism':'fixture','mapping':'','plan':'','reason':'No coherent fixture mapping.'}
    assert experiment.parse(task,'C2',response('```json\n'+json.dumps(unmap)+'\n```'))[1] is None
    code='def small_nnum(list1,n):\n return sorted(list1)[:n]\n' if task=='T1' else experiment.v2.TASKS[task]['probe']
    assert experiment.parse(task,'C0',response('```python\n'+code+'```'))[1].strip()==code.strip()
    assert len(experiment.source_messages(task))==2
checks.update(C0_prompts_unchanged_all_tasks=True,task_entrypoint_parsers=True,unmappable_no_code=True,source_fresh_two_message_context=True)
try:
    experiment.parse_source(response('```json\n'+json.dumps({'source_domain':'computing','source_title':'bad','description':'Too short','core_mechanism':'x','mapping_rationale':'x'})+'\n```'))
    raise AssertionError('Invalid source length accepted')
except ValueError:pass
checks['invalid_source_format_rejected']=True
experiment.save(experiment.HERE/'selftest_results.json',{'kind':'offline_fixture_no_API','checks':checks})
print(json.dumps(checks))
