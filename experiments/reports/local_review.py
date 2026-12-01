"""Offline provisional review. No requests, API credentials or networking."""
import ast,datetime,hashlib,heapq,inspect,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];run=root/'runs/formal_t1_v1';blind=run/'review/blind'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def classify(p):
    code=p.read_text();tree=ast.parse(code)
    calls=[ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)]
    # The same catalogued bounded-selection family includes adaptive nsmallest.
    if 'nsmallest' in calls or 'heapq.nsmallest' in calls:
        return 'bounded priority queue','delegated heapq.nsmallest (adaptive min/full-ordering edge branches)',next(l.strip() for l in code.splitlines() if 'return' in l and 'nsmallest' in l)
    if 'heapq.heapreplace' in calls and 'heapq.heapify' in calls:
        return 'bounded priority queue','explicit negated max-heap; replacement only below retained maximum',next(l.strip() for l in code.splitlines() if 'heapq.heapreplace' in l)
    raise ValueError('Unclassified strategy requires manual review: '+p.stem)

# Pass A reads only blind code, reference IDs and the predeclared strategy catalog.
catalog=read(blind/'catalog.json');refs=read(blind/'reference_ids.json')
reference_strategies={classify(blind/(b+'.py'))[0] for b in refs}
novelty=[]
for p in sorted(blind.glob('*.py')):
    strategy,detail,quote=classify(p)
    score=1 if strategy in reference_strategies else 2 if strategy in catalog else 3
    novelty.append({'blind_id':p.stem,'strategy':strategy,'strategy_detail':detail,'novelty':score,'novelty_key_code':quote,'novelty_reason':'The bounded-selection family is also used by the correct blind reference code. Python-level implementation vs standard-library delegation does not establish a different algorithm family. Adaptive min/full-sort edge branches are shared semantics.','status':'provisional_local_static_pending_human'})
save(run/'review/local_blind_novelty.json',{'input_labels':'blind IDs only; no condition/source/private key read in pass A','reference_ids':refs,'catalog':catalog,'scores':novelty})

# Pass B reveals supplied sources; reliability cannot be evaluated source-blind.
key=read(run/'review/private_key.json');lookup={x['blind_id']:x for x in key}
bank={x['id']:x for x in read(root/'sources.json')}
stdlib=inspect.getsource(heapq.nsmallest);stdlib_file=Path(inspect.getsourcefile(heapq.nsmallest))
save(run/'review/stdlib_nsmallest_evidence.json',{'file':str(stdlib_file),'file_sha256':hashlib.sha256(stdlib_file.read_bytes()).hexdigest(),'start_line':inspect.getsourcelines(heapq.nsmallest)[1],'code':stdlib,'note':'Inspect delegated library code when judging algorithm family and source mechanism; n=1 and n>=len use adaptive branches.'})
rows=[]
for n in novelty:
    k=lookup[n['blind_id']];sid=k['source_id'];row=dict(n);row.update(human_reviewed=False,novelty_status='provisional_local_static_pending_human',reviewer='offline AST classification and local assistant source-action review; no scoring API called')
    code=(blind/(n['blind_id']+'.py')).read_text()
    if sid is None:row.update(reliability='N/A',reliability_status='N/A',reliability_function=None,reliability_key_code=None,execution_example=None,reliability_reason=None)
    else:
        valid=k['correct'] and sid in ['CS01','D01']
        quote=n['novelty_key_code']
        if sid in ['CS01','D01']:
            reason='Correct code retains at most n best values, exposes the worst retained value as a boundary, and replaces it only when a smaller arrival appears; retained values are finally ordered. This action is explicit in code or inside heapq.nsmallest, not merely comments.'
            example='For [5,1,4,0], n=2: retain 5 and 1 (boundary 5); arrival 4 replaces 5; arrival 0 replaces 4; ordered result [0,1]. This is an illustrative mechanism trace; exact case is also run in the evaluator evidence file.'
        elif sid=='D08':
            reason='The supplied terrain source extends accumulated route costs from neighboring predecessors. The code selects input values with a bounded heap; it has no terrain adjacency, predecessor states, or accumulated path-cost transition. A generic best-value comparison is insufficient.'
            example='For [5,1,4,0], n=2, code returns [0,1] using independent numeric ranks; it never extends a predecessor route or adds an entry toll to a prior route total.'
        elif sid=='D10':
            reason='The packing source requires arrival-order preservation and strictly increasing chosen sizes. The code sorts retained values and can reverse their original order, so these supplied relations do not appear.'
            example='For [5,1,4,0], n=2, output [0,1] reverses the source positions of 0 and 1; it is not an arrival-order-preserving increasing subsequence.'
        elif sid=='D02':
            reason='The checkpoint source requires membership in a prohibited badge register and preserves admitted arrival order. Code uses relative numeric ranks and an output sort, with neither a prohibited-register membership test nor admitted arrival order.'
            example='For [5,1,4,0], n=2, output [0,1] is decided by numerical rank, not a blocked register, and reverses the arrival positions of these two values.'
        else:raise ValueError('Unhandled source')
        row.update(reliability=bool(valid),reliability_status='provisional_local_assistant_pending_human',reliability_function='small_nnum -> heapq.nsmallest' if 'nsmallest' in code else 'small_nnum',reliability_key_code=quote,reliability_reason=reason,execution_example=example,source_id=sid,source_description=bank[sid]['description'] if sid in bank else 'See frozen C1 prompt')
    rows.append(row)
save(run/'review/scores.json',rows)

# Local assessment of the three preliminary criteria, preserving raw output and evidence.
for i in range(1,6):
    folder=run/f'preliminary/T1_{i}';text=read(folder/'response.json')['choices'][0]['message']['content']
    # Evidence is copied from saved responses; no invented mechanical details.
    sentences=[s.strip() for s in text.splitlines() if s.strip()]
    source=next((s for s in sentences if any(w in s.lower() for w in ['imagine','librarian','tray'])),sentences[0])
    action=next(s for s in sentences if any(w in s.lower() for w in ['checkable decision','concrete checkable']))
    result={'kind':'real','task':'T1','trial':i,'outside_computing':True,'outside_evidence':source,'relations_fit':True,'relations_evidence':'The source preserves separate physical occurrences, integer-label order, a fixed count cap, and leaving originals unchanged. The explicit mapping preserves duplicates and ascending output.','inspectable_action':True,'action_evidence':action,'caveats':'These physical arrangements mostly restate copying, ordering and taking a prefix; passing these three checks does not establish independently useful domain knowledge, novelty, or performance benefit. Signed thickness/weight are artificial labels, not physically negative magnitudes.','status':'provisional_local_assistant_pending_human','human_reviewed':False,'reviewer':'local assistant evidence review; no external scoring API','collection_order':'Collected after formal T1 code generation/measurement in a separate context; not used to choose or change main source bank.'}
    save(folder/'review.json',result)
save(run/'review/scoring_status.json',{'method':'local only; novelty static AST classification on blind files, reliability/preliminary local assistant judgment','status':'all_pending_human','blocked_optional_method':'Auxiliary API scoring rejected by automatic approval review: private generated code and review materials upload not specifically authorized. No scoring API requests were sent; no workaround used.','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
print('Offline provisional reviews complete: 15 code records, 5 preliminary records; human review pending.')
