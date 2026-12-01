"""Offline protocol fixtures, explicitly not real experimental outputs."""
import copy,json
import run
def fake(q):return {'kind':'mock','choices':[{'message':{'content':'```json\n'+json.dumps(q)+'\n```'}}]}
def main():
 cs=[]
 for t in ['T6','T9','T10']:
  old=run.read(run.ROOT/f'v5/prepared/{t}/c1_source.json');cs.append(dict(source_domain='computing',title=old['title'],description=old['description'],core_mechanism='offline fixture mechanism',mapping_rationale='offline fixture mapping'))
 out=run.parse_sources(fake(dict(candidates=cs)),'T6',1);assert len(out)==3
 bad=copy.deepcopy(cs);bad[0]['description']='too short'
 try:run.parse_sources(fake(dict(candidates=bad)),'T6',1);raise AssertionError('Bad length accepted')
 except ValueError:pass
 evals=[dict(id=f'P{i}',mechanism='fixture strategy',fit_reason='fixture exact contract',time_complexity='O(n)',space_complexity='O(n)',python_cost='fixture overhead',applicable_regimes='fixture all profiles',rejection_or_advantage='fixture comparison') for i in range(1,4)]
 q=dict(status='SELECTED',selected_id='P2',evaluations=evals,ranking=['P2','P1','P3'],selection_reason='fixture lower predicted cost',selected_core='fixture mechanism',mapping='fixture mapping',plan='fixture plan');assert run.parse_selection('T6','D3',1,fake(q))['selected_id']=='P2'
 q['ranking']=['P1','P2','P3']
 try:run.parse_selection('T6','D3',1,fake(q));raise AssertionError('Winner/ranking mismatch accepted')
 except ValueError:pass
 old_packet=run.packet;run.packet=lambda t,a,i:[dict(id='A1'),dict(id='A2'),dict(id='A3')]
 q.update(status='UNMAPPABLE',selected_id='',evaluations=[dict(e,id='A'+str(i)) for i,e in enumerate(evals,1)],ranking=['A1','A2','A3'],selection_reason='fixture incompatible all candidates')
 assert run.parse_selection('T6','M3',1,fake(q))['status']=='UNMAPPABLE';run.packet=old_packet
 run.save(run.HERE/'selftest_results.json',dict(kind='mock_not_empirical',status='pass',tests=['three source cards','invalid source length rejected','complete comparison','committed winner must match ranking','UNMAPPABLE without code']))
 print('v6 offline protocol tests passed')
if __name__=='__main__':main()
