"""Verify preparation only; never asserts real study completion."""
import json
import workflow as w

def main():
    w.verify();offline=w.read(w.HERE/'offline_validation.json');assert offline['status']=='pass'
    schedule=w.read(w.HERE/'schedule.json');assert len(schedule)==20
    for t in w.CONFIG['tasks']:
        blocks=[x for x in schedule if x['task']==t];assert len(blocks)==10
        for b in blocks:
            assert set(b['candidate_order'])=={0,1,2} and set(b['a_order'])=={'A0','A1','A2'} and set(b['b_order'])=={'B0','B1'}
            for stage in ['source','initial','B0','B1']:
                prompt=w.read(w.pdir(t)/f"prompts/block_{b['block']:03}/{stage}.json");assert len(prompt)==2
                text=json.dumps(prompt)
                assert 'workloads_private' not in text and 'median_ns' not in text and 'best_measured_ns' not in text
        assert len(w.read(w.pdir(t)/'B_materials.json')['candidates'])==3
    cal=w.read(w.HERE/'calibration/summary.json');assert cal['measurement_records']==150
    ledger=[json.loads(x) for x in (w.ROOT/'budget_ledger.jsonl').read_text(encoding='utf-8').splitlines()]
    assert not any(x['request_path'].replace('\\','/').startswith('v7/') for x in ledger),'v7 calls exist; preparation-only audit no longer applicable'
    assert not list((w.HERE/'runs').glob('*/block_*/initial/commit.json')),'target outputs exist'
    evidence=dict(status='pass',scope='preparation_only_no_real_v7_model_results',old_formal_records_unchanged=True,no_v7_paid_calls=True,paired_blocks=20,fixed_prompt_files=80,source_packets_to_generate=20,handwritten_candidate_implementations=6,reference_measurement_records=150,raw_reference_timing_samples=cal['raw_timing_samples'],reference_timing_failures=cal['timing_failures'],reference_memory_failures=cal['memory_failures'],offline_checks_pass=True,source_equivalence_human_review='pending',A_strategy_family_review='not_run',C_full_budget_experiment='design_only',manifest_sha256=w.digest(w.HERE/'preparation_manifest.json'),ledger_sha256=w.digest(w.ROOT/'budget_ledger.jsonl'))
    w.save(w.HERE/'preparation_audit.json',evidence);print('preparation audit pass; actual A/B/C results remain not_run')
if __name__=='__main__':main()
