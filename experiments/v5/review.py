"""Blind code-only classification, explicit source-visible provisional mechanism review."""
import argparse,ast,random
import run as experiment
import evaluator_v5_1 as correction
correction.install()
from run import ROOT,HERE,paths,read,save,definition,child
def classify(t,code):
 tree=ast.parse(code);calls=[ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)];s=' '.join(calls)
 if t=='T4':
  if 'bisect' in s:return 'sparse LCS via increasing positions'
  if 'bytearray' in calls:return 'repeated adjacent pair reduction'
  if any(isinstance(n,ast.Name) and n.id=='previous' for n in ast.walk(tree)) and 'max' in calls:return 'LCS closing-run validation'
  if any(isinstance(n,ast.Name) and n.id=='period' for n in ast.walk(tree)):return 'period compression and stack matching'
  if '.replace' in s:return 'repeated adjacent pair reduction'
  if '.pop' in s and '.append' in s:return 'stack-based typed LIFO matching'
 if t=='T5':
  if any(isinstance(n,ast.Name) and n.id=='ribbon' for n in ast.walk(tree)):return 'rotation-restoration membership encoding'
  if 'abs' in calls and 'min' in calls:return 'minimum-cost membership dynamic programming'
  if any(isinstance(n,ast.Name) and n.id=='longest_without_item' for n in ast.walk(tree)):return 'increasing-subsequence length difference membership'
  if 'sum' in calls and any(isinstance(n,ast.NotIn) for n in ast.walk(tree)):return 'stable exclusion and count comparison'
  if 'bisect' in s:return 'bisect boundary lookup'
  if any(isinstance(n,ast.FloorDiv) for n in ast.walk(tree)):return 'iterative binary search'
  if 'set' in calls:return 'set construction and membership'
  if any(isinstance(n,ast.In) for n in ast.walk(tree)):return 'linear membership scan'
  if any(isinstance(n,ast.For) for n in ast.walk(tree)):return 'linear explicit loop'
 if t=='T6':
  if any(isinstance(n,ast.Name) and n.id=='best_two_back' for n in ast.walk(tree)):return 'divisor testing with nonadjacent mismatch dynamic programming'
  if 'bisect' in s:return 'rotation validation via sparse LCS/LIS'
  if any(isinstance(n,ast.SetComp) for n in ast.walk(tree)):return 'blacklist-filtered rotation candidates'
  if '.find' in s or '.index' in s:return 'doubled string search'
  if any(isinstance(n,ast.Name) and n.id in ['pi','lps','prefix','failure'] for n in ast.walk(tree)):return 'prefix function periodicity'
  if any(isinstance(n,ast.Name) and n.id in ['z','Z'] for n in ast.walk(tree)):return 'Z function periodicity'
  if any(c.endswith('isqrt') for c in calls) or any(isinstance(n,ast.Compare) and isinstance(n.left,ast.BinOp) and isinstance(n.left.op,ast.Mod) and any(isinstance(c,ast.Constant) and c.value==0 for c in n.comparators) for n in ast.walk(tree)):return 'divisor periodicity test'
  if any(isinstance(n,ast.For) for n in ast.walk(tree)):return 'rotation enumeration'
 if 'cache' in s:return 'memoized recursion'
 if t=='T7':
  if any(c.endswith('feasible') for c in calls):return 'parametric binary search with dynamic-programming feasibility'
  if any(c.endswith('multiply') for c in calls):return 'period compression and max-plus transition exponentiation'
  if any(isinstance(n,ast.For) and any(isinstance(c,ast.For) for c in ast.walk(n) if c is not n) for n in ast.walk(tree)) and any(isinstance(n,ast.Name) and n.id=='two_ahead' for n in ast.walk(tree)):return 'weighted common-subsequence dynamic programming'
  return 'take skip dynamic programming'
 if t=='T8':
  if any(c.endswith('feasible') for c in calls):return 'parametric binary search with grid dynamic programming'
  if any(isinstance(n,ast.Name) and n.id=='incoming' for n in ast.walk(tree)) and '.pop' in s:return 'exhaustive path recursion'
  return 'rolling row dynamic programming'
 if t=='T9':
  if '.bit_count' in s:return 'bitset LCS'
  if 'bisect' in s:return 'sparse matching subsequence algorithm'
  if any(isinstance(n,ast.Name) and n.id=='memo' for n in ast.walk(tree)) and '.pop' in s:return 'memoized recursion'
  return 'rolling row dynamic programming'
 if t=='T10':
  if any(isinstance(n,ast.Name) and n.id=='ending_channels' for n in ast.walk(tree)):return 'encoded subsequence-length channels and rotation search'
  if 'bisect' in s:return 'patience tails and binary search'
  if any(isinstance(n,ast.Name) and n.id=='tree' for n in ast.walk(tree)) and any(isinstance(n,ast.BitAnd) for n in ast.walk(tree)):return 'coordinate compressed tree'
  if any(isinstance(n,ast.For) and any(isinstance(c,ast.For) for c in ast.walk(n) if c is not n) for n in ast.walk(tree)):return 'quadratic endpoint dynamic programming'
 if t in ['T7','T8','T9']:return 'dynamic programming (manual blind subtype review required)'
 return 'unclassified_requires_human'
def main(t,inventory_only=False):
 experiment.freeze(t);prep,run=paths(t);files=sorted(run.glob('C*/final.py'));random.Random(79000+int(t[1:])).shuffle(files);key=[];inventory=[]
 for i,p in enumerate(files):
  code=ast.unparse(ast.parse(p.read_text(encoding='utf-8')))+'\n';bid=f'B{i+1:03}';dst=run/'review/blind'/f'{bid}.py';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(code,encoding='utf-8');key.append(dict(blind_id=bid,implementation=p.parent.name));inventory.append(dict(blind_id=bid,strategy=classify(t,code),code_evidence=code,status='provisional_blind_static_pending_human'))
 annotation_path=HERE/f'blind_annotations_{t}.json'
 annotations=read(annotation_path) if annotation_path.exists() else {}
 for item in inventory:
  if item['blind_id'] in annotations:item.update(annotations[item['blind_id']])
 save(run/'review/private_key.json',key);save(run/'review/blind/catalog.json',read(prep/'strategy_catalog.json'));save(run/'review/blind_strategy_inventory.json',inventory)
 if inventory_only:print(t,'blind inventory saved before source-visible review');return
 dec=read(HERE/f'decisions_{t}.json');by_name={k['implementation']:inventory[i] for i,k in enumerate(key)};finals=[read(p) for p in sorted(run.glob('C*/final.json'))];c0={by_name[f"C0_{f['trial']}"]['strategy'] for f in finals if f['condition']=='C0' and f['correct']};catalog=set(read(prep/'strategy_catalog.json'));scores=[]
 for f in finals:
  name=f"{f['condition']}_{f['trial']}";d=dec[name];inv=by_name.get(name);strategy=inv['strategy'] if inv else None;novelty=None if not f['correct'] or not inv or not c0 or 'unclassified' in strategy or 'required' in strategy else 1 if strategy in c0 else 2 if strategy in catalog else 3;case=d.get('execution_case');result=None
  if case and f['code_generated']:result=child(t,(run/name/'final.py').read_text(encoding='utf-8'),'test',cases=[case])
  mech=d['mechanism_adherence'];core=d.get('core_relation_present',mech)
  assert f['condition']!='C0' or mech=='N/A'
  assert not (mech is True and not f['correct'])
  scores.append(dict(function=definition(t)['function'],implementation=name,condition=f['condition'],trial=f['trial'],source_id=f['source_id'],correct=f['correct'],outcome=f['outcome'],strategy=strategy,novelty=novelty,core_relation_present=core,mechanism_adherence=mech,reason=d['reason'],key_code=d.get('key_code'),execution_trace=d.get('execution_trace'),execution_case=case,execution_result=result,human_reviewed=False,status='provisional_pending_human'))
 refs=[x['blind_id'] for x in key if x['implementation'].startswith('C0_') and read(run/x['implementation']/'final.json')['correct']];save(run/'review/blind/reference_ids.json',refs)
 for x in scores:
  p=run/x['implementation']/'final.py'
  if p.exists():
   x['review_code_locator']=x['key_code'];x['key_code']=p.read_text(encoding='utf-8');x['key_code_verbatim']=True;x['source_file']=str(p);x['source_sha256']=experiment.digest(p)
 save(run/'review/scores.json',scores);print(t,'review records saved')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',required=True);p.add_argument('--inventory-only',action='store_true');a=p.parse_args();main(a.task,a.inventory_only)
