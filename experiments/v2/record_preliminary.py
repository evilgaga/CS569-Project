"""Record a local reviewer's decisions after reading the five raw outputs."""
import argparse
from runner import paths,read,save,TASKS

def record(task,notes):
    _,run=paths(task)
    for trial,note in enumerate(notes,1):
        folder=run/'preliminary'/f'{task}_{trial}';raw=read(folder/'response.json')['choices'][0]['message']['content'];existing=read(folder/'review.json')
        if existing.get('human_reviewed'):raise RuntimeError('Human-reviewed record must not be overwritten')
        save(folder/'review.json',{'task':task,'trial':trial,'outside_computing':note['outside_computing'],'relations_fit':note['relations_fit'],'inspectable_action':note['inspectable_action'],'source_evidence':note['source_evidence'],'relations_evidence':note['relations_evidence'],'action_evidence':note['action_evidence'],'raw_evidence_excerpt':raw[:3000],'caveats':note.get('caveats','Physical narrative may largely restate the target operation; passing minimal criteria does not establish novel domain knowledge or performance benefit.'),'status':'provisional_local_assistant_pending_human','human_reviewed':False,'review_method':'Local assistant read all five raw responses, then explicitly recorded individual decisions; no remote scoring calls.'})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',choices=list(TASKS),required=True);p.add_argument('--notes',required=True);a=p.parse_args();record(a.task,read(a.notes));print(a.task,'five explicit preliminary reviews recorded')
