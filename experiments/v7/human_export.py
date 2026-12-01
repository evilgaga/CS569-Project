"""Editable provisional review export; preserve human-entered fields on regeneration."""
import csv,json
import workflow as w

def export(t):
    root=w.HERE/'runs'/t;rows=w.read(root/'candidate_results.json');out=root/'human_review.csv';previous={}
    if out.exists():
        with out.open(encoding='utf-8-sig',newline='') as f:previous={(x['block'],x['blind_id']):x for x in csv.DictReader(f)}
    flat=[]
    for r in rows:
        m=r.get('mechanism') or {};x=dict(task=t,block=r['block'],blind_id=r['blind_id'],stage=r['stage'],families=json.dumps(r['families']),correct=r['correct'],near_optimal=r['near_optimal'],novelty=r.get('novelty'),source_ids=json.dumps(m.get('source_ids',[])),relations_preserved=m.get('relations_preserved'),actions_preserved=m.get('actions_preserved'),decisions_preserved=m.get('decisions_preserved'),committed_core_realized=m.get('committed_core_realized'),primary=m.get('primary'),evidence=m.get('evidence'),execution_example=m.get('execution_example'),ambiguity=m.get('ambiguity'),code_file=r['source_file'],ai_status='provisional_not_human_reviewed')
        old=previous.get((str(r['block']),r['blind_id']),{})
        x['verified_dev_case']=json.dumps(r.get('verified_dev_example'),ensure_ascii=False);x['ai_execution_example_status']='illustrative_not_separately_executed; use verified_dev_case for actual passing test evidence'
        for k in ['reviewer','human_family','human_novelty','human_relations','human_actions','human_decisions','human_primary','human_comment','review_date']:x[k]=old.get(k,'')
        flat.append(x)
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(flat[0]) if flat else ['task']);writer.writeheader();writer.writerows(flat)
    for b in range(1,11):
        folder=w.rdir(t,b);inv=w.read(folder/'review/strategy_scores.json')['items'];dest=folder/'review/blind/strategy_inventory.json';w.save(dest,dict(status='provisional_code_only',items=inv));w.save(folder/'review/blind/catalog.json',w.tasks.TASKS[t]['catalog'])
    return out

def export_materials():
    dest=w.HERE/'material_human_review.csv';old={};rows=[]
    if dest.exists():
        with dest.open(encoding='utf-8-sig',newline='') as f:old={(x['task'],x['material']):x for x in csv.DictReader(f)}
    for t in ['T9','T10']:
        files=[(f'block_{b:03}',w.rdir(t,b)/'material_review.json') for b in range(1,11)]+[('B_original',w.pdir(t)/'B_material_review.json'),('B_v2',w.HERE/'runs'/t/'B_material_review_v2.json')]
        for name,p in files:
            if not p.exists():continue
            q=w.read(p);r=dict(task=t,material=name,ai_status=q['status'],human_reviewed=False,checks=json.dumps(q['checks'],ensure_ascii=False),issues=json.dumps(q.get('issues'),ensure_ascii=False),evidence=json.dumps(q.get('evidence'),ensure_ascii=False),review_file=str(p),raw_material_sha256=q['raw_response_sha256'])
            previous=old.get((t,name),{})
            for k in ['reviewer','human_accept','human_comment','review_date']:r[k]=previous.get(k,'')
            rows.append(r)
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return dest
