"""Blind strategy inventory; explicit case-by-case mechanism decisions imported separately."""
import ast,collections,json,random,sys
from pathlib import Path
import run as pilot
from run import RUN,PREP,ROOT,read,save,digest,old

def classify(code):
    tree=ast.parse(code);calls=[ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)]
    if any('bisect' in c for c in calls) or any(isinstance(n,ast.BinOp) and isinstance(n.op,ast.FloorDiv) for n in ast.walk(tree)) and 'sorted' in calls:return 'ordered forbidden symbols and binary membership'
    if any(c.endswith('.translate') for c in calls):return 'translation deletion table'
    if any(c.endswith('.replace') for c in calls):return 'successive replacement'
    if any('re.sub'==c or c.endswith('.sub') for c in calls):return 'regular expression deletion'
    if 'bytes' in calls and any(c.endswith('.find') for c in calls):return 'restoration-guided filtering'
    if any(c.endswith('.pop') for c in calls) and (any(c.endswith('.append') for c in calls) or any(isinstance(n,ast.List) for n in ast.walk(tree))):return 'task-relevant typed LIFO filtering'
    if 'set' in calls or any(isinstance(n,(ast.Set,ast.SetComp)) for n in ast.walk(tree)):return 'set membership and stable filter'
    if any(isinstance(n,ast.While) for n in ast.walk(tree)) and any(isinstance(n,ast.Mod) for n in ast.walk(tree)):return 'restoration-guided filtering'
    return 'unclassified_requires_human'

def strategy_pass():
    files=sorted(RUN.glob('C[012]_*/final.py'));random.Random(78002).shuffle(files);key=[]
    for i,p in enumerate(files):
        b=f'B{i+1:03}';code=ast.unparse(ast.parse(p.read_text(encoding='utf-8')))+'\n';out=RUN/'review/blind'/f'{b}.py';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(code,encoding='utf-8');f=read(p.parent/'final.json');key.append({'blind_id':b,'implementation':p.parent.name,'correct':f['correct'],'source_id':f['source_id'],'is_c0_reference':f['condition']=='C0' and f['correct']})
    save(RUN/'review/private_key.json',key);save(RUN/'review/blind/reference_ids.json',[x['blind_id'] for x in key if x['is_c0_reference']]);save(RUN/'review/blind/catalog.json',read(PREP/'strategy_catalog.json'))
    # Blind classification consumes no condition/source key.
    blind=RUN/'review/blind';refs=read(blind/'reference_ids.json');ref_strategies={classify((blind/(b+'.py')).read_text(encoding='utf-8')) for b in refs};catalog=read(blind/'catalog.json');inventory=[]
    for p in sorted(blind.glob('*.py')):
        code=p.read_text(encoding='utf-8');s=classify(code);novelty=None if 'unclassified' in s else 1 if s in ref_strategies else 2 if s in catalog else 3
        inventory.append({'blind_id':p.stem,'strategy':s,'novelty':novelty,'key_code':code,'status':'provisional_local_static_pending_human'})
    save(RUN/'review/blind_strategy_inventory.json',{'labels_hidden':True,'reference_strategies':sorted(ref_strategies),'catalog':catalog,'records':inventory});return inventory,key

def main():
    pilot.freeze();inventory,key=strategy_pass();by_name={x['implementation']:x for x in key};inv={x['blind_id']:x for x in inventory};decisions=read(Path(__file__).with_name('mechanism_decisions.json'));scores=[]
    for p in sorted(RUN.glob('C[012]_*/final.json')):
        f=read(p);name=p.parent.name;decision=decisions[name];b=by_name.get(name);strategy=inv[b['blind_id']]['strategy'] if b else None
        if f['outcome']=='unmappable':
            assert decision['mechanism_adherence']=='N/A'
            execution=None;novelty=None
        else:
            assert (p.parent/'final.py').exists();example={'args':['aAéa!','a!'],'expected':'Aé'};execution=old.child('T2',(p.parent/'final.py').read_text(encoding='utf-8'),'test',cases=[example]);novelty=inv[b['blind_id']]['novelty']
        scores.append({'implementation':name,'blind_id':b['blind_id'] if b else None,'condition':f['condition'],'trial':f['trial'],'source_id':f['source_id'],'outcome':f['outcome'],'mapping_status':f['mapping_status'],'correct':f['correct'],'strategy':strategy,'novelty':novelty,'mechanism_adherence':decision['mechanism_adherence'],'review_reason':decision['reason'],'key_code':decision.get('key_code'),'execution_trace':decision.get('execution_trace'),'execution_case':None if execution is None else example,'execution_result':execution,'unmappability_review':decision.get('unmappability_review'),'human_reviewed':False,'status':'provisional_local_case_review_pending_human'})
    save(RUN/'review/scores.json',scores)
    # Correctness and mechanism compliance remain separate, including all failed/unmapped trials.
    finals=read(RUN/'implementation_results.json');review_by_name={s['implementation']:s for s in scores}
    annotated=[]
    for f in finals:
        score=review_by_name[f"{f['condition']}_{f['trial']}"]
        annotated.append(f|{'mechanism_adherence':score['mechanism_adherence'],'strict_mechanism_success':f['correct'] and score['mechanism_adherence'] is True,'review_status':score['status']})
    save(RUN/'review/annotated_implementation_results.json',annotated)
    print('Blind strategy inventory and individual local mechanism review saved; human review pending')
if __name__=='__main__':main()
