"""Offline fixtures; none count as empirical model output."""
import json
import run as experiment
from run import backend,read,save,HERE,ROOT
def response(s):return {'kind':'mock','choices':[{'message':{'content':s}}]}
if __name__=='__main__':
 checks={t:backend.tasks.checks(t) for t in backend.TASKS}
 for t in experiment.TASKS:
  r=response('```json\n'+json.dumps(dict(mapping_status='UNMAPPABLE',source_core_mechanism='fixture',mapping='',plan='',reason='fixture incompatible'))+'\n```')
  meta,code=experiment.parse(t,'C2',r);assert code is None and meta['mapping_status']=='UNMAPPABLE'
  if t in ['T4','T5']:assert experiment.messages(t,'C0',1)==read(experiment.old_prep(t)/'prompts/C0_1.json')
 save(HERE/'selftest_results.json',{'kind':'mock_and_handwritten_not_empirical','status':'pass','oracle_crosschecks':checks,'unmappable_all_entrypoints':True,'old_C0_prompts_exact':True})
 print('offline selftest pass')
