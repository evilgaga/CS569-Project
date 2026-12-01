"""Code-only inventory; explicit selected-source adherence decisions are separate."""
import argparse,ast,random
import run
from run import ROOT,HERE,read,save,paths,digest
ns={'ast':ast};tree=ast.parse((ROOT/'v5/review.py').read_text(encoding='utf-8'));node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='classify');exec(compile(ast.Module(body=[node],type_ignores=[]),'existing_static_classifier','exec'),ns);classify=ns['classify']
def main(t,inventory_only=False):
 run.verify(t);prep,r=paths(t);files=sorted(r.glob('*/final.py'));random.Random(601000+int(t[1:])).shuffle(files);keys=[];inventory=[]
 annotations=read(HERE/f'blind_annotations_{t}.json') if (HERE/f'blind_annotations_{t}.json').exists() else {}
 for i,p in enumerate(files):
  b=f'B{i+1:03}';code=ast.unparse(ast.parse(p.read_text(encoding='utf-8')))+'\n';dst=r/'review/blind'/f'{b}.py';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(code,encoding='utf-8');f=read(p.parent/'final.json');keys.append(dict(blind_id=b,implementation=p.parent.name,is_reference=f['condition']=='D3' and f['correct']));item=dict(blind_id=b,strategy=classify(t,code),code_evidence=code,status='provisional_code_only_pending_human');item.update(annotations.get(b,{}));inventory.append(item)
 save(r/'review/private_key.json',keys);save(r/'review/blind/reference_ids.json',[x['blind_id'] for x in keys if x['is_reference']]);save(r/'review/blind/catalog.json',read(prep/'strategy_catalog.json'));save(r/'review/blind_inventory.json',inventory)
 if inventory_only:print(t,'blind inventory complete');return
 dec=read(HERE/f'decisions_{t}.json');by={k['implementation']:inventory[i] for i,k in enumerate(keys)};refs={by[k['implementation']]['strategy'] for k in keys if k['is_reference']};catalog=read(prep/'strategy_catalog.json');scores=[]
 for a in run.ARMS:
  for i in range(1,6):
   name=f'{a}_{i}';f=read(r/name/'final.json');d=dec[name];iv=by.get(name);strategy=iv['strategy'] if iv else None;novelty=None if not f['correct'] or not iv or not refs or 'unclassified' in strategy else 1 if strategy in refs else 2 if strategy in catalog else 3;case=d.get('execution_case');codepath=r/name/'final.py';ex=run.child(t,codepath.read_text(encoding='utf-8'),'test',cases=[case]) if case and codepath.exists() else None;source=None
   if a!='D3' and f.get('selected_id'):source=next(s for s in read(prep/f'bundles/{i}.json')['candidates'] if s['id']==f['selected_id'])
   assert not (d['mechanism_adherence'] is True and not f['correct'])
   scores.append(dict(task=t,implementation=name,condition=a,trial=i,correct=f['correct'],outcome=f['outcome'],selected_id=f.get('selected_id'),selected_source_title=source['title'] if source else None,strategy=strategy,novelty=novelty,core_relation_present=d.get('core_relation_present',d['mechanism_adherence']),mechanism_adherence=d['mechanism_adherence'],reason=d['reason'],key_code=codepath.read_text(encoding='utf-8') if codepath.exists() else None,source_file=str(codepath) if codepath.exists() else None,source_sha256=digest(codepath) if codepath.exists() else None,execution_case=case,execution_trace=d.get('execution_trace'),execution_result=ex,human_reviewed=False,status='provisional_pending_human'))
 for x in scores:
  d=dec[x['implementation']]
  x['source_actions_preserved']=d.get('source_actions_preserved')
  x['committed_core_realized']=d.get('committed_core_realized')
  x['grading_ambiguity']=d.get('grading_ambiguity')
 save(r/'review/scores.json',scores);print(t,'explicit review records complete')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',required=True);p.add_argument('--inventory-only',action='store_true');a=p.parse_args();main(a.task,a.inventory_only)
