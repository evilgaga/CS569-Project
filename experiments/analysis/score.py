"""Provisional LLM scoring in fresh contexts, with a separate blind novelty pass."""
import ast,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import engine as e

def json_output(result):
    text=e.response_text(result).strip()
    if text.startswith('```'):text='\n'.join(text.splitlines()[1:-1])
    return json.loads(text)

def call(path,system,data):
    return json_output(e.api_call(path,[{'role':'system','content':system},{'role':'user','content':json.dumps(data)}]))

def main():
    run=e.ROOT/'runs'/'formal_t1_v1'
    key=e.read(run/'review/private_key.json');bl=run/'review/blind'
    correct={x['blind_id']:x['correct'] for x in key}
    ids=[x['blind_id'] for x in key]
    refs=[(bl/(b+'.py')).read_text() for b in e.read(bl/'reference_ids.json')]
    novelty={}
    for j in range(0,len(ids),5):
        batch=ids[j:j+5]
        data={'task_contract':e.CONTRACT,'strategy_catalog':e.CATALOG,'reference_implementations':refs,'candidates':[{'blind_id':b,'correct':correct[b],'code':(bl/(b+'.py')).read_text()} for b in batch]}
        system='You are a provisional code-strategy reviewer. The condition and analogy source labels are hidden. Identify actual algorithm strategies including inside standard library calls. Rate novelty 1 if the strategy matches ANY correct reference implementation, 2 if a different known strategy from catalog, 3 only if absent from catalog. Adaptive strategies count as their actual branches, not superficial variable names. For incorrect code set novelty null. Return ONLY a JSON array with one object per candidate: blind_id, strategy, novelty, key_code (verbatim short lines), reason. Do not infer an analogy or experimental condition.'
        result=call(run/f'review/model_calls/novelty_{j//5}',system,data)
        for x in result:novelty[x['blind_id']]=x
    reliability={}
    analogy=[x for x in key if x['source_id']]
    for j in range(0,len(analogy),5):
        batch=analogy[j:j+5];data=[]
        for x in batch:
            arm,trial=x['implementation'].split('_');s=e.source(arm,int(trial))
            data.append({'blind_id':x['blind_id'],'correct':x['correct'],'source_description':s['description'],'code':(bl/(x['blind_id']+'.py')).read_text()})
        system='You are a provisional analogy-reliability reviewer. Return ONLY a JSON array with one object per candidate: blind_id, reliability (true/false), function, key_code (verbatim short lines), execution_example, reason. True requires CORRECT executable code to implement a distinctive supplied relation, action or decision, not just vocabulary, comments, a generic loop, arbitrary one-to-one objects, or a plan claim. Whole-input sorting does not implement a bounded admission/replacement buffer. A threshold kept during arrivals can implement a qualifying cutoff. If the supplied mechanism has multiple distinctive constraints, explain which are or are not realized. False if incorrect. Give a tiny concrete execution showing the claimed code action or showing missing behavior. Source is visible for this reliability pass; novelty was scored separately without source or condition labels.'
        result=call(run/f'review/model_calls/reliability_{j//5}',system,data)
        for x in result:reliability[x['blind_id']]=x
    scores=[]
    for x in key:
        b=x['blind_id'];n=novelty[b];r=reliability.get(b)
        scores.append({'blind_id':b,'strategy':n['strategy'],'novelty':n['novelty'],'novelty_key_code':n['key_code'],'novelty_reason':n['reason'],'novelty_status':'provisional_llm_pending_human','reliability':r['reliability'] if r else 'N/A','reliability_function':r['function'] if r else None,'reliability_key_code':r['key_code'] if r else None,'execution_example':r['execution_example'] if r else None,'reliability_reason':r['reason'] if r else None,'reliability_status':'provisional_llm_pending_human' if r else 'N/A','reviewer_model':e.config()['model'],'human_reviewed':False})
    e.save(run/'review/scores.json',scores)
    data=[{'trial':i,'output':e.response_text(e.read(run/f'preliminary/T1_{i}/response.json'))} for i in range(1,6)]
    system='Evaluate preliminary cross-domain analogies against the supplied target. Return ONLY a JSON array, one object per trial: trial, outside_computing (boolean), outside_evidence, relations_fit (boolean), relations_evidence, inspectable_action (boolean), action_evidence, caveats. An analogy source must be noncomputing; mapping must preserve ordering, multiplicity and selection decisions where relevant; there must be a concrete action/decision observable in code. These are provisional judgments pending human review. Do not evaluate generated Python, because this preliminary study only generates analogies.'
    result=call(run/'review/model_calls/preliminary',system,{'contract':e.CONTRACT,'outputs':data})
    for x in result:
        x.update(status='provisional_llm_pending_human',reviewer_model=e.config()['model'],human_reviewed=False)
        e.save(run/f"preliminary/T1_{x['trial']}/review.json",x)
    print('Provisional scores saved; all require human review')

if __name__=='__main__':main()
