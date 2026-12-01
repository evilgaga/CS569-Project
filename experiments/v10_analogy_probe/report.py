"""Offline probe summaries. Codex checks are kept distinct from blind AI review."""
import csv,json,statistics,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v9'))
import run as common
p=types.SimpleNamespace(HERE=HERE,read=common.read,save=common.save,TASKS=['T1','T4','T7','T9','T10'],common=common)
H=p.HERE;read,save=p.read,p.save
CRITERIA=['non_computing','source_coherent','mapping_correct','checkable_action','example_correct']
def main():
    rows=[];packets=[];checks=read(H/'codex_checks.json') if (H/'codex_checks.json').exists() else {}
    for r in read(H/'schedule.json'):
        ident=f"{r['task']}_{r['trial']:02}";folder='T7_contract_corrected' if r['task']=='T7' and (H/'t7_contract_amendment.json').exists() else r['task'];d=H/'runs'/folder/f"trial_{r['trial']:02}"
        q=read(d/'generation/parsed.json') if (d/'generation/parsed.json').exists() else None;review=read(d/'review/parsed.json') if (d/'review/parsed.json').exists() else None
        row=dict(id=ident,task=r['task'],trial=r['trial'],generated=q is not None,reviewed=review is not None,human_reviewed=False)
        for c in CRITERIA:row[c]=review.get('criteria',{}).get(c,{}).get('verdict','uncertain') if review else 'uncertain'
        row['effective_ai_review']=all(row[c] is True for c in CRITERIA);row['source_sufficiency']=review.get('source_sufficiency','uncertain') if review else 'uncertain';row['codex_checked']=ident in checks;row['codex_effective']=checks.get(ident,{}).get('effective');row['codex_notes']=checks.get(ident,{}).get('notes','');row['source_domain']=q.get('source_domain','') if q else '';row['source_status']=q.get('source_status','') if q else '';row['codex_source_sufficiency']=checks.get(ident,{}).get('source_sufficiency','pending')
        rows.append(row);packets.append(dict(id=ident,analogy=q,review=review,codex_check=checks.get(ident)))
    save(H/'review_packets.json',packets);save(H/'results.json',rows)
    with (H/'results.csv').open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    groups={t:dict(generated=sum(x['generated'] for x in rows if x['task']==t),reviewed=sum(x['reviewed'] for x in rows if x['task']==t),effective_ai=sum(x['effective_ai_review'] for x in rows if x['task']==t),codex_effective=sum(x['codex_effective'] is True for x in rows if x['task']==t),codex_checked=sum(x['codex_checked'] for x in rows if x['task']==t),criteria={c:sum(x[c] is True for x in rows if x['task']==t) for c in CRITERIA},source_sufficiency={v:sum(x['source_sufficiency']==v for x in rows if x['task']==t) for v in ['strong','weak','invalid','uncertain']},denominator=5) for t in p.TASKS}
    budget_path=H.parent/'v9/budget_final.json'
    save(H/'summary.json',dict(groups=groups,effective_ai=sum(x['effective_ai_review'] for x in rows),effective_codex=sum(x['codex_effective'] is True for x in rows),checked_codex=sum(x['codex_checked'] for x in rows),denominator=25,constructed_sources=sum(x['source_status']=='constructed_thought_experiment' for x in rows),independent_external_grounding='not verified',budget=read(budget_path) if budget_path.exists() else p.common.costs(),human_reviewed=False));print(json.dumps(groups,indent=2))
if __name__=='__main__':main()
