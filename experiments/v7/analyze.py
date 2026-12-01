"""B analysis against frozen reference implementations; no invented A labels."""
import argparse,math,statistics
import workflow as w
from analysis_stats import paired_summary,combined_log_loss,holm

def main():
    w.verify();summary=w.read(w.HERE/'calibration/summary.json');schedule=w.read(w.HERE/'schedule.json');brows=[];effects=[]
    for block in schedule:
        t,b,profile=block['task'],block['block'],block['profile'];families=list(w.CODE[t]);ref=[x for x in summary['rows'] if x['task']==t and x['profile']==profile]
        for stage in ['B0','B1']:
            folder=w.rdir(t,b)/stage
            if not (folder/'parsed.json').exists():brows.append(dict(task=t,block=b,condition=stage,status='not_run'));continue
            q=w.validate_selection(w.read(folder/'parsed.json'),['C1','C2','C3']);assert w.digest(folder/'parsed.json')==w.read(folder/'commit.json')['parsed_sha256']
            i=int(q['selected_id'][1:])-1;family=families[block['candidate_order'][i]]
            losses=[x['median_ns'][family]/x['best_measured_ns'] for x in ref if x['ranking_status']=='complete'];complete=len(losses)==2
            brows.append(dict(task=t,block=b,condition=stage,status='pass' if complete else 'pending_censored_ranking',family=family,per_scale_losses=losses,combined_loss=combined_log_loss(losses) if complete else None,near_fastest=all(x<=w.CONFIG['practical_equivalence_ratio'] for x in losses) if complete else None))
    for t in w.CONFIG['tasks']:
        pairs=[]
        for b in range(1,11):
            rows={x['condition']:x for x in brows if x['task']==t and x['block']==b}
            if all(rows[a]['status']=='pass' for a in ['B0','B1']):pairs.append(rows)
        if len(pairs)==10:
            effect=paired_summary([math.log(x['B1']['combined_loss']) for x in pairs],[math.log(x['B0']['combined_loss']) for x in pairs]);effects.append(dict(task=t,contrast='B1-B0 log loss; negative favors analogy',**effect))
    if len(effects)==2:
        for effect,p in zip(effects,holm([x['exact_p'] for x in effects])):effect['holm_p']=p
    w.save(w.HERE/'analysis/B_results.json',dict(status='not_run' if not effects else 'partial_or_complete_see_rows',reference_kind='handwritten_implementation_selection_only',rows=brows,effects=effects))
    w.save(w.HERE/'analysis/A_status.json',dict(status='not_run_pending_production_outputs_and_blinded_code_family_review',primary_contrasts=['A1-A0','A1-A2'],unit='paired block',do_not_infer_family_from_model_claim=True))
    print('analysis exported; absent real runs remain not_run, A human strategy review required')

if __name__=='__main__':main()
