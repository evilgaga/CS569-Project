"""Grounded-source budget-capped planning, committed selection, isolated evaluation."""
import argparse,ast,copy,hashlib,json,random,statistics,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OLD=ROOT/'v7'
sys.path.append(str(OLD))
import workflow as w,transport
import api
read,save,digest=w.read,w.save,w.digest
w.HERE=HERE;w.pdir=lambda t:OLD/'prepared'/t

def materialdir(t):
    versions=read(HERE/'material_versions.json') if (HERE/'material_versions.json').exists() else {}
    return HERE/'materials'/versions.get(t,t)

def preparation_cost(t):
    return sum(cost('v8/materials/'+name+'/') for name in {t,materialdir(t).name})

def verify():
    if (HERE/'manifest.json').exists():
        for p,h in read(HERE/'manifest.json')['hashes'].items():assert digest(ROOT/p)==h,'frozen drift '+p
w.verify=verify

def cost(prefix):
    records=[json.loads(x) for x in (ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()]
    chosen=[x for x in records if x['request_path'].replace('\\','/').startswith(prefix)]
    return transport.exposure(chosen)[0]

def ask(folder,msgs,ceiling=.075):
    folder=Path(folder)
    if (folder/'response.json').exists():return read(folder/'response.json')
    # Same dollar allowance, conservative input estimate; never infer exact token equality.
    input_upper=len(json.dumps(msgs,ensure_ascii=False).encode())+2048
    output=min(4096,int((ceiling-input_upper*2/1e6)*1e6/10))
    if output<512:raise RuntimeError('Per-call budget too small for safe completion')
    return api.api_call(folder,msgs,max_tokens=output)

def parsed(folder,msgs,ceiling=.075):
    folder=Path(folder)
    if (folder/'parsed.json').exists():return read(folder/'parsed.json')
    raw=ask(folder,msgs,ceiling)
    try:q=w.parse(raw);assert isinstance(q,dict)
    except Exception as e:save(folder/'failure.json',dict(status='parse_failure',error=type(e).__name__));raise
    save(folder/'parsed.json',q);return q

def setup():
    if (HERE/'manifest.json').exists():verify();return
    snapshots={}
    for base in [ROOT/'v7',ROOT/'v7_1']:
        for p in base.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:snapshots[str(p.relative_to(ROOT))]=digest(p)
    for p in [ROOT/'V7_PILOT_RESULTS.md',ROOT/'V7_1_REVIEW_SUPPLEMENT_RESULTS.md']:snapshots[str(p.relative_to(ROOT))]=digest(p)
    save(HERE/'old_hashes.json',snapshots);raw=(ROOT/'budget_ledger.jsonl').read_bytes();save(HERE/'ledger_prefix.json',dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),exposure_usd=cost('')))
    rng=random.Random(182026);schedule=[]
    for t,profiles in [('T9',['dense','dense','dense','disjoint','disjoint']),('T10',['random','random','increasing','increasing','descending'])]:
        rng.shuffle(profiles)
        for b,p in enumerate(profiles,1):
            arms=['D','A','M'];rng.shuffle(arms);schedule.append(dict(task=t,block=b,profile=p,order=arms))
    save(HERE/'schedule.json',schedule)
    save(HERE/'config.json',dict(version='v8-grounded-source',tasks=['T9','T10'],blocks=5,conditions={'D':'direct multi-strategy','A':'grounded analogy','M':'equivalent direct mechanisms'},seed=182026,arm_cap_usd=.12,planning_call_cap_usd=.055,max_candidates=3,repairs=0,model='gpt-6.1-sol',human_reviewed=False))
    files=[HERE/'run.py',HERE/'api.py',HERE/'sources.json',HERE/'PROTOCOL.md',HERE/'config.json',HERE/'schedule.json',ROOT/'config.json',OLD/'preparation_manifest.json']
    save(HERE/'manifest.json',dict(utc=w.engine.now(),hashes={str(p.relative_to(ROOT)):digest(p) for p in files}))

def prep(t):
    verify()
    gatefile=materialdir(t)/'gate.json'
    if gatefile.exists():
        gate=read(gatefile)
        if gate.get('eligible'):
            assert digest(materialdir(t)/'mapping/parsed.json')==gate['mapping_sha256']
            assert digest(materialdir(t)/'pair_audit/parsed.json')==gate['audit_sha256']
        print('CACHED MATERIAL GATE',t,gate['eligible'],flush=True);return
    cards=[x for x in read(HERE/'sources.json') if x['task']==t]
    for c in cards:
        q=parsed(materialdir(t)/c['id']/'source_audit',[dict(role='system',content='Independent source-only reviewer. No target task/code or results are supplied. Do not claim you browsed links; distinguish supplied provenance/evidence from externally verified facts. All judgments provisional.'),dict(role='user',content='Assess whether this source describes a genuine independent computing problem and a coherent grounded mechanism, not a renamed unknown target. Return JSON {source_id,source_sufficiency:grounded|weak|invalid|uncertain,independent_goal:boolean,mechanism_coherent:boolean,evidence:string,limitations:string,human_reviewed:false}. Evidence <=45 words. Card: '+json.dumps({k:v for k,v in c.items() if k!='task'}))])
        if not (q.get('source_sufficiency')=='grounded' and q.get('independent_goal') is True and q.get('mechanism_coherent') is True):save(materialdir(t)/'gate.json',dict(eligible=False,status='source_rejected',source=c['id'],human_reviewed=False));return
    dest=materialdir(t)/'mapping'
    msgs=[dict(role='system',content='Independent structural mapper. Sources were fixed before mapping. No generated target code, tests or measured performance. Never claim the source already solves the target. Provisional research material, not human-reviewed.'),dict(role='user',content='Target contract: '+w.tasks.TASKS[t]['contract']+'\nSources: '+json.dumps(cards)+'\nReturn JSON {cards:[{source_id,objects:[{source,target}],relations:[{source,target,justification}],actions:[{source,target}],decisions:[{source,target}],target_derivation:string,limits:[strings],checkable_code_mechanism:string,analogy:string,direct:string}]}. One card per supplied source. Each mapping must justify a transferable invariant and spell out additional target-only derivation, strict comparisons and nontransferable operations. analogy describes original source goal/process, explicit mapping and boundaries in 130-190 English words. direct gives equivalent target-side actionable mechanism, assumptions, cost caveats and boundaries in 130-190 words, omitting source story. Include exactly the same algorithm names, formulas and computational cost cues on both sides if any; do not pad with invented operations. Do not write code or measured-speed claims. Source richness and correspondence matter more than prose similarity. Allow different known target strategies and implementation improvements; do not force all sources into one algorithm.')]
    q=parsed(dest,msgs)
    assert {x['source_id'] for x in q['cards']}=={c['id'] for c in cards}
    reviewer=[dict(role='system',content='Independent material auditor; no target code/performance, prior verdict or hidden inputs. Do not infer quality from labels. All judgments provisional, human_reviewed=false.'),dict(role='user',content='Target '+w.tasks.TASKS[t]['contract']+'\nPublic workload families: '+json.dumps(w.PROFILES[t])+'\nOriginal sources with provenance: '+json.dumps(cards)+'\nMapped paired materials: '+json.dumps(q)+'\nReturn JSON {cards:[{source_id,source_sufficiency:grounded|weak|invalid|uncertain,mapping_correctness:correct|incorrect|uncertain,information_equivalence:equivalent|unequal|uncertain,public_information_safe:boolean,source_evidence:string,mapping_evidence:string,equivalence_evidence:string,boundary_evidence:string}],human_reviewed:false}. Check independent source goal and actual source mechanism, justified target invariants/decisions, explicitly separated target-only deductions, and total informational equivalence between analogy/direct. A difference in source narrative is not extra target algorithm information; an extra formula, exception, assumption or operation is. Grounded source can support only part of target algorithm when boundaries stated. No demanding that image filtering itself solve sequence matching. Need concrete reason for rejection. Explain each dimension <=45 words.')]
    audit=parsed(materialdir(t)/'pair_audit',reviewer)
    assert {x['source_id'] for x in audit['cards']}=={c['id'] for c in cards}
    eligible=all(x['source_sufficiency']=='grounded' and x['mapping_correctness']=='correct' and x['information_equivalence']=='equivalent' and x['public_information_safe'] is True for x in audit['cards'])
    save(materialdir(t)/'gate.json',dict(eligible=eligible,human_reviewed=False,utc=w.engine.now(),mapping_sha256=digest(dest/'parsed.json'),audit_sha256=digest(materialdir(t)/'pair_audit/parsed.json'),prep_cost_usd=preparation_cost(t)))
    print('MATERIAL GATE',t,eligible,flush=True)

def blockdir(t,b):return HERE/'runs'/t/f'block_{b:03}'

def generate(t):
    verify();gate=read(materialdir(t)/'gate.json')
    if not gate['eligible']:print('NOT RUN: material gate rejected',t,flush=True);return
    material=read(materialdir(t)/'mapping/parsed.json');assert digest(materialdir(t)/'mapping/parsed.json')==gate['mapping_sha256']
    for block in [x for x in read(HERE/'schedule.json') if x['task']==t]:
        for arm in block['order']:
            dest=blockdir(t,block['block'])/arm
            if (dest/'commit.json').exists() or (dest/'failure.json').exists():continue
            allocated=0 if arm=='D' else gate['prep_cost_usd']/10
            hint='' if arm=='D' else '\nMechanism material (not mandatory if inappropriate; justify choices): '+json.dumps([dict(id=c['source_id'],mechanism=c['analogy' if arm=='A' else 'direct']) for c in material['cards']])
            common=w.public(t,block['profile'])+hint
            system=dict(role='system',content='Controlled planning pilot. Use only supplied context. No hidden tests or timings. Concise design justifications, not private reasoning. You may retain known good strategies, optimize constants/storage, or change strategy. Do not invent novelty or force an invalid mapping.')
            planmsg=[system,dict(role='user',content=common+'\nPlan up to three candidate approaches for these public workload families and BOTH sizes. Return JSON {plans:[{id,strategy,fit,cost_prediction,mechanism_choice}],selection_criteria:string}. Each field <=45 words. Discuss known efficient options and avoid unnecessary novelty. No target code, test feedback or measured claims.')]
            try:
                plan=parsed(dest/'planning',planmsg,min(.055,.12-allocated-.03))
                used=cost(str(dest.relative_to(ROOT)).replace('\\','/')+'/')
                remaining=.12-allocated-used
                genmsg=[system,dict(role='user',content=common+'\nIndependent planning output: '+json.dumps(plan)+'\nGenerate up to THREE correct Python implementations. Existing efficient strategies and improved variants are allowed; unnecessary duplicates need not be filled. Return JSON {candidates:[{id,strategy,mechanism,code}],selected_id:string,comparisons:[{id,reason}],selection_reason:string}. Commit ONE candidate for final deployment using predicted costs for BOTH public sizes, before tests/timing. Each strategy/mechanism/selection_reason <=55 words. Code must implement the exact interface, Python standard library only, no I/O/external state. For supplied mechanisms explicitly name which relations/actions are retained, changed or rejected, and why; selection need not use a source when inappropriate. No claimed empirical speed. All code must be complete. No more than3 candidates.')]
                q=parsed(dest/'generation',genmsg,remaining)
                cs=q['candidates'];assert 1<=len(cs)<=3 and len({c['id'] for c in cs})==len(cs) and q['selected_id'] in {c['id'] for c in cs}
                for c in cs:assert isinstance(c['code'],str);ast.parse(c['code'])
                save(dest/'commit.json',dict(utc=w.engine.now(),parsed_sha256=digest(dest/'generation/parsed.json'),selected_id=q['selected_id'],allocated_prep_usd=allocated,solver_cost_usd=cost(str(dest.relative_to(ROOT)).replace('\\','/')+'/')+allocated,cap_usd=.12,material_sha256=gate['mapping_sha256'] if arm!='D' else None))
                assert read(dest/'commit.json')['solver_cost_usd']<=.12
            except (ValueError,TypeError,KeyError,SyntaxError,AssertionError) as e:save(dest/'failure.json',dict(status='generation_or_parse_failure',error=type(e).__name__,message=str(e)[:300]))
            print('GENERATED',t,block['block'],arm,flush=True)

def evaluate(t):
    verify()
    if not read(materialdir(t)/'gate.json')['eligible']:return
    for block in [x for x in read(HERE/'schedule.json') if x['task']==t]:
        folder=blockdir(t,block['block']);jobs=[];workloads=[x for x in read(w.pdir(t)/'workloads_private.json') if x['profile']==block['profile']]
        assert all((folder/a/'commit.json').exists() or (folder/a/'failure.json').exists() for a in ['D','A','M'])
        for arm in ['D','A','M']:
            p=folder/arm
            if not (p/'commit.json').exists():continue
            assert digest(p/'generation/parsed.json')==read(p/'commit.json')['parsed_sha256']
            for i,c in enumerate(read(p/'generation/parsed.json')['candidates'],1):
                e=p/'evaluation'/f'candidate_{i}';code=c['code'];sha=hashlib.sha256(code.encode()).hexdigest()
                if not (e/'correctness.json').exists():
                    e.mkdir(parents=True,exist_ok=True);(e/'source.py').write_text(code,encoding='utf-8');dev=w.child(t,code,'test',cases=read(w.pdir(t)/'dev.json'),original_tests=read(w.pdir(t)/'original.json')['test_list']);held=w.child(t,code,'test',cases=read(w.pdir(t)/'heldout.json'),original_tests=[]);save(e/'correctness.json',dict(code_sha256=sha,dev=dev,heldout=held,correct=dev['status']==held['status']=='pass'))
                assert read(e/'correctness.json')['code_sha256']==sha
                if read(e/'correctness.json')['correct']:
                    for work in workloads:jobs.append((e/'measurements'/(work['id']+'.json'),code,work,'generated_candidate'))
        for family,code in w.CODE[t].items():
            for work in workloads:jobs.append((folder/'reference_measurements'/family/(work['id']+'.json'),code,work,'handwritten_reference'))
        random.Random(188000+int(t[1:])*100+block['block']).shuffle(jobs)
        order=[str(p.relative_to(folder)) for p,code,work,kind in jobs]
        if (folder/'measurement_order.json').exists():assert read(folder/'measurement_order.json')==order
        else:save(folder/'measurement_order.json',order)
        for dest,code,work,kind in jobs:
            sha=hashlib.sha256(code.encode()).hexdigest()
            if dest.exists():assert read(dest)['code_sha256']==sha;continue
            save(dest,dict(kind=kind,task=t,code_sha256=sha,utc=w.engine.now(),workload={k:v for k,v in work.items() if k not in ['args','expected']},timing=w.child(t,code,'timing',workload=work,repeats=5),memory=w.child(t,code,'memory',workload=work)))
        print('EVALUATED',t,block['block'],flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['setup','prep','generate','evaluate']);p.add_argument('--task',choices=['T9','T10']);a=p.parse_args()
    setup() if a.phase=='setup' else globals()[a.phase](a.task)
if __name__=='__main__':main()
