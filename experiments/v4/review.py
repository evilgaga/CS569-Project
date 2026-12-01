"""Blind strategy families and explicit local source-visible decisions for v4."""
import argparse,ast,random
import run as experiment
from run import ROOT,HERE,paths,read,save,old_prep,child

def classify(task,code):
    tree=ast.parse(code);calls=[ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)];names=' '.join(calls)
    if task=='T1':
        if 'merge' in names and 'bisect_left' in names:return 'patience partition and k-way merge'
        if 'enumerate' in calls and any(isinstance(n,ast.For) and any(isinstance(c,ast.For) for c in ast.walk(n) if c is not n) for n in ast.walk(tree)) and any('cost' in n.id for n in ast.walk(tree) if isinstance(n,ast.Name)):return 'minimum-cost selection dynamic programming'
        if 'nsmallest' in names or 'heapreplace' in names or 'heappushpop' in names:return 'bounded priority queue'
        if 'heappop' in names and 'heapify' in names:return 'full-input min-heap extraction'
        if 'insort' in names:return 'ordered bounded candidate list'
        if any(c.endswith('.remove') for c in calls) and 'min' in calls:return 'repeated minimum/removal'
        if 'Counter' in calls:return 'bounded-domain counting'
        if 'sorted' in calls or any(c.endswith('.sort') for c in calls):return 'full ordering and prefix'
        return 'unclassified_requires_human'
    if task=='T2':
        if 'bisect' in names or 'sorted' in calls and any(isinstance(n,ast.BinOp) and isinstance(n.op,ast.FloorDiv) for n in ast.walk(tree)):return 'ordered forbidden symbols and binary membership'
        if 'bytes' in calls and (any(c.endswith('.find') for c in calls) or any(isinstance(n,ast.Slice) for n in ast.walk(tree))):return 'restoration-guided filtering'
        if any(c.endswith('.pop') for c in calls) and any(isinstance(n,ast.List) for n in ast.walk(tree)):return 'task-relevant typed LIFO filtering'
        if any(c.endswith('.translate') for c in calls):return 'translation deletion table'
        if any(c.endswith('.replace') for c in calls):return 'successive replacement'
        if 're.sub' in calls:return 'regular expression deletion'
        if 'set' in calls or any(isinstance(n,(ast.Set,ast.SetComp)) for n in ast.walk(tree)):return 'set membership and stable filter'
        return 'unclassified_requires_human'
    if any(isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add) and isinstance(n.left,ast.Name) and isinstance(n.right,ast.Name) and n.left.id==n.right.id=='words' for n in ast.walk(tree)):return 'period discovery and scaled frequency counting'
    if any(isinstance(n,ast.Name) and n.id=='two_back' for n in ast.walk(tree)):return 'nonadjacent-plot dynamic programming ranking'
    if any(c.endswith('merge_best') for c in calls):return 'counting and divide-and-conquer top-four merge'
    if 'max' in calls and 'dict.fromkeys' in calls and any(isinstance(n,ast.Name) and n.id=='previous' for n in ast.walk(tree)):return 'LCS-derived frequency counting'
    if any(c.endswith('.most_common') for c in calls) or 'nlargest' in names or 'nsmallest' in names:return 'counting and bounded top-four selection'
    if any(c.endswith('.count') for c in calls):return 'repeated count and sorting'
    if 'sorted' in calls or any(c.endswith('.sort') for c in calls):return 'dictionary count and full sorting'
    return 'unclassified_requires_human'

def family_catalog(task,catalog):
    if task=='T3':return set(catalog)|{'counting and bounded top-four selection'}
    return set(catalog)

def main(task):
    prep,run=paths(task);experiment.freeze(task);files=sorted(run.glob('C[012]_*/final.py'));random.Random(79000+int(task[1:])).shuffle(files);key=[]
    for i,p in enumerate(files):
        b=f'B{i+1:03}';f=read(p.parent/'final.json');out=run/'review/blind'/f'{b}.py';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(ast.unparse(ast.parse(p.read_text(encoding='utf-8')))+'\n',encoding='utf-8');key.append({'blind_id':b,'implementation':p.parent.name,'correct':f['correct'],'source_id':f['source_id'],'is_c0_reference':f['condition']=='C0' and f['correct']})
    save(run/'review/private_key.json',key);save(run/'review/blind/reference_ids.json',[x['blind_id'] for x in key if x['is_c0_reference']]);save(run/'review/blind/catalog.json',read(prep/'strategy_catalog.json'))
    # Pass A only consumes blind files, reference IDs and frozen catalog.
    bl=run/'review/blind';refs=read(bl/'reference_ids.json');refstrategies={classify(task,(bl/(b+'.py')).read_text(encoding='utf-8')) for b in refs};catalog=family_catalog(task,read(bl/'catalog.json'));inventory=[]
    for p in sorted(bl.glob('*.py')):
        code=p.read_text(encoding='utf-8');s=classify(task,code);novelty=None if 'unclassified' in s or not refs else 1 if s in refstrategies else 2 if s in catalog else 3
        inventory.append({'blind_id':p.stem,'strategy':s,'novelty':novelty,'code_evidence':code,'novelty_note':'3 means absent from the frozen catalog, NOT a newly discovered algorithm. Library vs hand code alone does not establish novelty.','status':'provisional_local_static_pending_human'})
    save(run/'review/blind_strategy_inventory.json',{'labels_hidden':True,'reference_strategies':sorted(refstrategies),'catalog':sorted(catalog),'records':inventory})
    # Pass B is explicitly source-visible and case-by-case, not source-ID grading.
    by_name={x['implementation']:x for x in key};by_blind={x['blind_id']:x for x in inventory};decisions=read(HERE/f'decisions_{task}.json');scores=[]
    for p in sorted(run.glob('C[012]_*/final.json')):
        f=read(p);name=p.parent.name;d=decisions[name];b=by_name.get(name);item=by_blind[b['blind_id']] if b else None;execute=None;case=None
        if f['code_generated']:
            case={'values':[5,1,4,0],'n':2,'expected':[0,1]} if task=='T1' else {'args':['aAéa!','a!'],'expected':'Aé'} if task=='T2' else {'args':[['b','a','b','a','c']],'expected':[['b',2],['a',2],['c',1]]}
            execute=child(task,(p.parent/'final.py').read_text(encoding='utf-8'),'test',cases=[case])
        else:assert d['mechanism_adherence']=='N/A'
        scores.append({'review_schema':'v4-explicit-core-presence-and-joint-reliability','task':task,'implementation':name,'condition':f['condition'],'trial':f['trial'],'source_id':f['source_id'],'mapping_status':f['mapping_status'],'outcome':f['outcome'],'correct':f['correct'],'strategy':item['strategy'] if item else None,'novelty':item['novelty'] if item and f['correct'] else None,'core_relation_present':d.get('core_relation_present',d['mechanism_adherence']),'mechanism_adherence':d['mechanism_adherence'],'review_reason':d['reason'],'key_code':d.get('key_code'),'execution_trace':d.get('execution_trace'),'execution_case':case,'execution_result':execute,'unmappability_review':d.get('unmappability_review'),'human_reviewed':False,'status':'provisional_local_case_review_pending_human'})
    save(run/'review/scores.json',scores);print(task,'local blind inventory and explicit mechanism review complete')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=experiment.TASKS);a=p.parse_args();main(a.task)
