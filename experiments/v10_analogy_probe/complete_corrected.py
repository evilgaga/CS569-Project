"""Repair a discovered T7 input-contract error, preserving all original records."""
import argparse,importlib.util,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;EXP=H.parent
sys.path.insert(0,str(EXP/'v9'))
import run as common
spec=importlib.util.spec_from_file_location('probe_original',H/'run.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
read,save=common.read,common.save
def freeze():
    if (H/'t7_contract_amendment.json').exists():return
    contract=read(EXP/'v5/inputs/T7/task.json')['contract'];old=read(H/'prompts/T7.json');new=json.loads(json.dumps(old).replace('PENDING_T7_USER_CONTRACT',contract))
    save(H/'prompts/T7_corrected.json',new)
    save(H/'t7_contract_amendment.json',dict(utc=common.w.engine.now(),reason='Legacy Python task library contains PENDING_T7_USER_CONTRACT although confirmed contract exists in v5/inputs/T7/task.json. All five T7 trials repeated with corrected task input, not sampled by analogy quality. Old T7 paths remain for ledger/provenance and are excluded as setup invalid.',affected=['T7'],contract_sha256=common.digest(EXP/'v5/inputs/T7/task.json'),prompt_sha256=common.digest(H/'prompts/T7_corrected.json'),new_path='runs/T7_contract_corrected',old_path='runs/T7',old_manifest_sha256=common.digest(H/'manifest.json'),remaining_tasks_unchanged=True))
def generate():
    assert common.digest(H/'prompts/T7_corrected.json')==read(H/'t7_contract_amendment.json')['prompt_sha256']
    for i in range(1,6):
        d=H/'runs/T7_contract_corrected'/f'trial_{i:02}'
        if (d/'failure.json').exists():continue
        try:common.ask(d/'generation',read(H/'prompts/T7_corrected.json'),2048,.04)
        except (ValueError,AssertionError,TypeError,KeyError) as e:save(d/'failure.json',dict(error=type(e).__name__))
        print('CORRECTED T7 GENERATED',i,flush=True)
def review():
    # Same original rubric and reviewer messages, dispatch T7 to corrected paths.
    original_contract=p.contract;original_read=p.read;original_ask=p.common.ask
    p.contract=lambda t:read(EXP/'v5/inputs/T7/task.json')['contract'] if t=='T7' else original_contract(t)
    def remap(path):
        path=Path(path)
        try:rel=path.relative_to(H/'runs/T7');return H/'runs/T7_contract_corrected'/rel
        except ValueError:return path
    # The original existence check must see originals too; all five originals are
    # retained, so corrected runs are required complete before this stage.
    p.read=lambda path:original_read(remap(path))
    p.common.ask=lambda folder,*a,**kw:original_ask(remap(folder),*a,**kw)
    p.review()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','generate','review']);a=ap.parse_args();globals()[a.stage]()
