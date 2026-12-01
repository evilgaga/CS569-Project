"""25 fresh analogy contexts and separate-context review. No target code calls."""
import argparse,hashlib,json,random,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;EXP=HERE.parent
sys.path.insert(0,str(EXP/'v9'))
import run as common
w=common.w;read,save,digest=common.read,common.save,common.digest
TASKS=['T1','T4','T7','T9','T10']
def contract(t):
    if t=='T1':return 'Return the smallest k values of a list as a list sorted ascending, preserving duplicates. 0<=k<=len(values); k=0 gives []; do not mutate input.'
    if t=='T4':return read(EXP/'prepared_v2/T4/task.json')['contract']
    return w.tasks.TASKS[t]['contract']
def prompt(t):
    return [dict(role='system',content='Generate one analogy in a fresh research-study context. No access to other outputs, code, tests or performance. Concise explicit design explanation, not private reasoning.'),dict(role='user',content='Task contract: '+contract(t)+'\nConstruct ONE analogy from OUTSIDE computing/software/algorithms. Do not merely rename the target algorithm or assume the source solves it. No code or algorithm names. Return JSON {source_domain,source_status:familiar_real_mechanism|constructed_thought_experiment,source_goal,source_objects,source_relations,source_actions,source_invariant,mappings:[{source_relation,target_relation,justification}],checkable_target_action,target_only_deductions,transfer_boundary,worked_example:{target_input,steps,expected_result},limitations}. Source should have its own meaningful goal, objects, relations and actions. Explicitly explain why the transferred decision preserves the target contract, including ordering/duplicates/strictness where relevant. Give a tiny checkable target example. Do not fabricate citations or claim verified factual provenance. Total <=550 English words.')]
def freeze():
    if (HERE/'manifest.json').exists():verify();return
    order=[dict(task=t,trial=i) for t in TASKS for i in range(1,6)];random.Random(102026).shuffle(order)
    save(HERE/'config.json',dict(tasks=TASKS,trials=5,model=read(EXP/'config.json')['model'],generation_tokens=2048,review_tokens=1536,seed=102026,cap_usd=1.4,human_reviewed=False))
    save(HERE/'schedule.json',order)
    for t in TASKS:save(HERE/'prompts'/f'{t}.json',prompt(t))
    files=[HERE/'run.py',HERE/'PROTOCOL.md',HERE/'config.json',HERE/'schedule.json']+list((HERE/'prompts').glob('*.json'))
    save(HERE/'manifest.json',dict(utc=w.engine.now(),hashes={str(p.relative_to(EXP)):digest(p) for p in files}));print('FROZEN probe 25 contexts',flush=True)
def verify():
    for p,h in read(HERE/'manifest.json')['hashes'].items():assert digest(EXP/p)==h
def generate():
    verify()
    for r in read(HERE/'schedule.json'):
        d=HERE/'runs'/r['task']/f"trial_{r['trial']:02}"
        if (d/'failure.json').exists():continue
        try:common.ask(d/'generation',read(HERE/'prompts'/f"{r['task']}.json"),2048,.04)
        except (ValueError,AssertionError,KeyError,TypeError) as e:save(d/'failure.json',dict(status='parse_failure',error=type(e).__name__))
        print('ANALOGY',r['task'],r['trial'],flush=True)
def review():
    verify()
    for r in read(HERE/'schedule.json'):
        d=HERE/'runs'/r['task']/f"trial_{r['trial']:02}"
        if not (d/'generation/parsed.json').exists():continue
        msgs=[dict(role='system',content='Independent critical structural-analogy reviewer in a fresh context. Judge only supplied content. No external browsing, other analogies or performance results. All labels AI provisional, human_reviewed=false. Familiarity is not verified provenance.'),dict(role='user',content='Target contract: '+contract(r['task'])+'\nAnalogy: '+json.dumps(read(d/'generation/parsed.json'))+'\nReturn JSON {criteria:{non_computing:{verdict:true|false|"uncertain",evidence},source_coherent:{verdict,evidence},mapping_correct:{verdict,evidence},checkable_action:{verdict,evidence},example_correct:{verdict,evidence}},source_sufficiency:strong|weak|invalid|uncertain,source_sufficiency_reason,counterexample_or_check,limitations,human_reviewed:false}. Each evidence <=40 words. Verify worked target example independently, not by trusting expected_result. Check hidden assumptions and generality, nesting/order/duplicates, and nonempty negative-list constraints. Coherent constructed sources may be weak but mapping-correct. Correct mapping need not specify the entire algorithm if target-only deductions/boundaries are honest. An action merely restating the desired answer is not checkable. Ordinary task constraints alone are not a rich analogy. No credit for source words with missing relational justification.')]
        try:common.ask(d/'review',msgs,1536,.04)
        except (ValueError,AssertionError,KeyError,TypeError) as e:save(d/'review_failure.json',dict(error=type(e).__name__))
        print('REVIEWED',r['task'],r['trial'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','generate','review']);a=p.parse_args();globals()[a.stage]()
